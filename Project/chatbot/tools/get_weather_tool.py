from langchain.tools import tool
import requests

from config import OPEN_WEATHER_API_KEY as API_KEY

@tool
def get_weather(city: str) -> str:
    """Get the current weather of a given city."""

    if not API_KEY:
        return "OpenWeather API key is missing."

    url = "https://api.openweathermap.org/data/2.5/weather"

    try:
        response = requests.get(
            url,
            params={
                "q": city,
                "appid": API_KEY,
                "units": "metric"
            },
            timeout=10
        )

        data = response.json()

        if response.status_code != 200:
            return f"Weather error: {data.get('message', 'Unknown error')}"

        temp = data["main"]["temp"]
        description = data["weather"][0]["description"]

        return f"Weather in {city}: {description}, {temp}°C"

    except requests.RequestException as error:
        return f"Weather request failed: {error}"
