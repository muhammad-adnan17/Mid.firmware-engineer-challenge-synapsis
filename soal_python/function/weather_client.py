"""
OpenWeather API client + JSON persister for temperature and humidity.
Reads API key from env OPENWEATHER_API_KEY and uses metric units.
"""
import json
import os
import time
from datetime import datetime, timezone, timedelta
import urllib.request
import urllib.parse

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "log")
DATA_FILE = os.path.join(LOG_DIR, "data_weather.json")

def _tzJakartaNowStr():
    tz = timezone(timedelta(hours=7))
    return datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")

class WeatherSampler:
    def __init__(self, city_name: str):
        self.city_name = city_name
        self.api_key = os.getenv("OPENWEATHER_API_KEY", "")
        if not self.api_key:
            print("[Warning] OPENWEATHER_API_KEY not set; sampling will fail against real API.")

    def sampleOnce(self):
        base = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": self.city_name,
            "appid": self.api_key,
            "units": "metric",
        }
        url = f"{base}?{urllib.parse.urlencode(params)}"
        try:
            with urllib.request.urlopen(url, timeout=10) as resp:
                status = resp.status
                body = resp.read().decode("utf-8")
        except Exception as exc:
            print(f"{_tzJakartaNowStr()} - Failed Running Sampling Data Weather with Status Code N/A - {exc}")
            return None

        if status == 200:
            data = json.loads(body)
            temp = data.get("main", {}).get("temp")
            humidity = data.get("main", {}).get("humidity")
            result = {
                "timestamp_utc": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                "city": self.city_name,
                "temp_c": temp,
                "humidity_pct": humidity,
            }
            # persist
            os.makedirs(LOG_DIR, exist_ok=True)
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            print(f"{_tzJakartaNowStr()} - Success Running Sampling Data Weather with Result Temperature {temp} °C & Humidity {humidity} %")
            return result
        else:
            try:
                j = json.loads(body)
                msg = j.get("message", "Unknown")
            except Exception:
                msg = body[:200]
            print(f"{_tzJakartaNowStr()} - Failed Running Sampling Data Weather with Status Code {status} - {msg}")
            return None

def readLastWeather():
    if not os.path.exists(DATA_FILE):
        return None
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)
