import os, json, requests
def get_weather(latitude: float, longitude: float) -> str:
    key = os.getenv("OPENWEATHER_MAP_API_KEY")
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={latitude}&lon={longitude}&appid={key}&units=metric"
    response = requests.get(url)
    data = response.json()
    return json.dumps({
        "weather": data['weather'][0]['description'],
        "temperature": data['main']['temp']
    })
