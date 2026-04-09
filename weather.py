import requests

API_KEY = "5220de31e3fd3804e8b7edb9bf54a115"   # put your OpenWeather API key
CITY = "Visakhapatnam"

def get_weather():
    url = f"http://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units=metric"
    
    response = requests.get(url)
    data = response.json()

    weather = {
        "temp": data["main"]["temp"],
        "humidity": data["main"]["humidity"],
        "rain": data.get("rain", {}).get("1h", 0),
        "cloud": data["clouds"]["all"]
    }

    return weather