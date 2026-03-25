from pydantic import BaseModel, Field
from fastapi import FastAPI, HTTPException
from loguru import logger
import requests
import uvicorn


from helpers.config import env

app = FastAPI()

class WeatherResponse(BaseModel):
    city: str
    temperature: float
    feels_like: float
    humidity: int
    description: str

api_key = env["weather"]["api_key"]
url = "https://api.openweathermap.org/data/2.5/weather"


@app.get("/weather", response_model=WeatherResponse)
def _get_weather(location: str):
    params = {
        "q": location,
        "appid": api_key,
        "units": "metric", # do C
        "lang":"vi"
    }
    
    try:
        r = requests.get(url=url,params=params,timeout=5)
        r.raise_for_status()
        d = r.json()
        # Format output
        # {
        # 'coord': {'lon': 105.8412, 'lat': 21.0245}, 
        # 'weather': [{'id': 803, 'main': 'Clouds', 'description': 'mây cụm', 'icon': '04d'}], 
        # 'base': 'stations', 
        # 'main': {'temp': 26, 'feels_like': 26, 'temp_min': 26, 'temp_max': 26, 'pressure': 1013, 'humidity': 73, 'sea_level': 1013, 'grnd_level': 1012}, 
        # 'visibility': 10000, 
        # 'wind': {'speed': 4.89, 'deg': 162, 'gust': 6.68}, 
        # 'clouds': {'all': 84}, 
        # 'dt': 1774406327, 
        # 'sys': {'type': 1, 'id': 9308, 'country': 'VN', 'sunrise': 1774392993, 'sunset': 1774436928}, 
        # 'timezone': 25200, 
        # 'id': 1581130, 
        # 'name': 'Hà Nội', 
        # 'cod': 200
        # }
        # logger.debug(d)
        
        if r.status_code != 200:
            detail = d.get("message", "Unknown error from provider")
            logger.warning(f"Weather API returned non-200: {d}")
            raise HTTPException(status_code=r.status_code, detail=detail)
        return WeatherResponse(
            city=d.get("name"),
            temperature=d["main"]["temp"],
            feels_like=d["main"]["feels_like"],
            humidity=d["main"]["humidity"],
            description=d["weather"][0]["description"]
        )

    except requests.exceptions.RequestException as e:
        logger.error(f"Request error: {e}")

if __name__ == "__main__":
    # chạy flask hay dùng cái này.
    uvicorn.run(app, host="127.0.0.1", port=8000)