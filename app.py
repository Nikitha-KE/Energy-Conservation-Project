import streamlit as st
import datetime
from preprocess import preprocess_data
from model import train_random_forest
from anomaly import detect_anomalies
from email_alert import send_email
from weather import get_weather

st.set_page_config(layout="wide")

# -------------------------
# LOAD DATA
# -------------------------
df = preprocess_data()
model = train_random_forest(df)
df = detect_anomalies(df)

# -------------------------
# LIVE WEATHER
# -------------------------
weather = get_weather()

temp = weather["temp"]
humidity = weather["humidity"]
rain = weather["rain"]
cloud = weather["cloud"]

current_hour = datetime.datetime.now().hour
today = datetime.datetime.now().strftime("%d %B %Y")
day_name = datetime.datetime.now().strftime("%A")

# -------------------------
# HEADER
# -------------------------
st.title("🌍 Smart Energy Monitoring System")
st.write(f"{today}")
st.write(f"Today: {day_name}")

# -------------------------
# MODEL
# -------------------------
features = ['T2M','RH2M','PRECTOT','ALLSKY','hour','HOLIDAY','AC','FANS','LIGHTS']
df['predicted'] = model.predict(df[features])

threshold = df['ENERGY_kWh'].quantile(0.75)
latest = df.groupby('HOUSE_ID').last().reset_index()

# -------------------------
# LAYOUT
# -------------------------
col1, col2, col3 = st.columns([1,1,2])

# -------------------------
# ALL HOUSES
# -------------------------
with col1:
    st.markdown("## ⚡ All Houses")

    for _, row in latest.iterrows():
        color = "🟢" if row['predicted'] <= threshold else "🔴"
        st.write(f"{color} {row['HOUSE_ID']} ({round(row['predicted'],2)} kWh)")

        if st.button(f"Select {row['HOUSE_ID']}", key=row['HOUSE_ID']):
            st.session_state['house'] = row['HOUSE_ID']

# -------------------------
# HIGH ENERGY HOUSES
# -------------------------
with col2:
    st.markdown("## 🚨 High Energy Houses")

    high = latest[latest['predicted'] > threshold]

    for _, row in high.iterrows():
        if st.button(row['HOUSE_ID'], key="high_"+row['HOUSE_ID']):
            st.session_state['house'] = row['HOUSE_ID']

# -------------------------
# SELECTED HOUSE
# -------------------------
with col3:

    if 'house' not in st.session_state:
        st.session_state['house'] = latest.iloc[0]['HOUSE_ID']

    house = st.session_state['house']
    house_data = latest[latest['HOUSE_ID'] == house].iloc[0]

    st.markdown(f"## 🏠 House: {house}")

    # MEMBERS
    st.markdown("### 👨‍👩‍👧 Members")
    st.write(f"{house_data['MEMBERS']} Members")

    # HOLIDAY
    st.markdown("### Day Type")
    st.success("🎉 Holiday" if house_data['HOLIDAY'] == 1 else "🏢 Working Day")

    # -------------------------
    # WEATHER
    # -------------------------
    st.markdown("### 🌦 Conditions")

    c1, c2, c3 = st.columns(3)
    c1.metric("🌡 Temp", f"{round(temp,2)} °C")
    c2.metric("💧 Humidity", f"{round(humidity,2)} %")
    c3.metric("🌧 Rain", f"{round(rain,2)}")

    c4, c5, c6 = st.columns(3)
    c4.metric("🔻 Min", f"{round(temp-2,2)} °C")
    c5.metric("🔺 Max", f"{round(temp+2,2)} °C")
    c6.metric("☁ Cloud", f"{round(cloud,2)}")

    # -------------------------
    # RECOMMENDATION LOGIC
    # -------------------------
    rec = ""
    recommendation_flag = False

    if temp < 25 and house_data['AC'] > 0:
        rec += "❄ Turn OFF AC (cool weather)\n"
        recommendation_flag = True

    if house_data['FANS'] > 2:
        rec += "🌀 Reduce fan usage\n"
        recommendation_flag = True

    if cloud < 30 and 6 <= current_hour <= 18:
        rec += "💡 Turn OFF lights (bright outside)\n"
        recommendation_flag = True

    if current_hour >= 22 or current_hour <= 5:
        if house_data['LIGHTS'] > 2:
            rec += "🌙 Multiple lights detected at night → Consider reducing usage\n"
            recommendation_flag = True

    if rain > 2 or humidity > 75:
        rec += "🧺 Avoid washing (rain/humidity)\n"
        recommendation_flag = True

    # -------------------------
    # ENERGY STATUS (FIXED POSITION)
    # -------------------------
    st.markdown("### ⚡ Energy Status")

    pred = house_data['predicted']

    if pred > threshold:
        status = "HIGH"
        st.error(f"🚨 HIGH ENERGY: {round(pred,2)} kWh")

    elif recommendation_flag:
        status = "NORMAL_OPT"
        st.warning(f"⚠ Can be Optimized ({round(pred,2)} kWh)")

    else:
        status = "GOOD"
        st.success(f"✅ Optimal ({round(pred,2)} kWh)")

    # -------------------------
    # SMART RECOMMENDATION (DIFFERENT STYLE)
    # -------------------------
    st.markdown("### 💡 Smart Recommendation")

    if status == "HIGH":
        st.error("🚨 Immediate Action Required")
        st.markdown(rec)

    elif status == "NORMAL_OPT":
        st.warning("⚠ Suggested Improvements")
        st.markdown(rec)

    else:
        st.success("No action needed")

    # -------------------------
    # APPLIANCE IMPACT
    # -------------------------
    st.markdown("### ⚡ Appliance Impact")

    load = (
        house_data['FANS']*0.3 +
        house_data['AC']*2 +
        house_data['LIGHTS']*0.1 +
        house_data['TV']*0.5 +
        house_data['WASHING']*1.5
    )

    st.write(f"{round(load,2)} kWh")

    # -------------------------
    # EMAIL ALERT (INSIDE UI)
    # -------------------------
    st.markdown("### 📩 Email Alert System")

    if status in ["HIGH", "NORMAL_OPT"]:

        if status == "HIGH":
            subject = "🚨 HIGH ENERGY ALERT"
        else:
            subject = "⚠ Energy Optimization Suggestion"

        message = f"""
Energy Alert for {house}

Energy: {round(pred,2)} kWh

Weather:
Temp: {temp}°C
Humidity: {humidity}%

Recommendations:
{rec}
"""

        success = send_email(house_data['EMAIL'], subject, message)

        if success:
            st.success("📩 Email Sent Successfully")
        else:
            st.error("❌ Email Failed")

    else:
        st.success("No alert needed")