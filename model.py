from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from prophet import Prophet

# 🔹 Random Forest (Prediction)
def train_random_forest(df):

    features = ['T2M','RH2M','PRECTOT','ALLSKY','hour','HOLIDAY','AC','FANS','LIGHTS']
    
    X = df[features]
    y = df['ENERGY_kWh']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

    model = RandomForestRegressor(n_estimators=100)
    model.fit(X_train, y_train)

    return model

# 🔹 Prophet (Forecasting)
def train_prophet(df):

    df_prophet = df[['DATETIME','ENERGY_kWh']]
    df_prophet.columns = ['ds','y']

    model = Prophet()
    model.fit(df_prophet)

    future = model.make_future_dataframe(periods=24)
    forecast = model.predict(future)

    return forecast