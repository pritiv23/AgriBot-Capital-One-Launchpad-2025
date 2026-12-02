"""Weather workflow using Open-Meteo (free, no API key)."""
import requests

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def geocode(place: str):
    r = requests.get(GEO_URL, params={"name": place, "count": 1, "country": "IN"}, timeout=10)
    r.raise_for_status()
    results = r.json().get("results") or []
    if not results:
        return None
    g = results[0]
    return {"name": g["name"], "state": g.get("admin1"), "lat": g["latitude"], "lon": g["longitude"]}


def farm_advisories(day: dict) -> list[str]:
    """Simple rule-based agronomy hints the LLM can build on."""
    tips = []
    if day["rain_mm"] >= 10:
        tips.append("Heavy rain expected: postpone pesticide/fertilizer spraying and irrigation.")
    elif day["rain_mm"] >= 2:
        tips.append("Light rain likely: irrigation can probably be skipped.")
    if day["tmax"] >= 38:
        tips.append("Heat stress risk: irrigate in the evening, mulch, protect young plants.")
    if day["tmin"] <= 4:
        tips.append("Frost risk: light irrigation in the evening helps protect crops.")
    if day["wind_kmh"] >= 30:
        tips.append("Strong winds: avoid spraying; stake tall crops.")
    return tips


def get_weather(location: str, days: int = 3) -> dict:
    loc = geocode(location)
    if not loc:
        return {"error": f"Could not find location '{location}'."}
    days = max(1, min(int(days), 7))
    params = {
        "latitude": loc["lat"], "longitude": loc["lon"], "timezone": "auto", "forecast_days": days,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,"
                 "precipitation_probability_max,wind_speed_10m_max",
    }
    r = requests.get(FORECAST_URL, params=params, timeout=10)
    r.raise_for_status()
    d = r.json()["daily"]
    forecast = []
    for i, date in enumerate(d["time"]):
        day = {
            "date": date,
            "tmax": d["temperature_2m_max"][i],
            "tmin": d["temperature_2m_min"][i],
            "rain_mm": d["precipitation_sum"][i] or 0,
            "rain_prob": d["precipitation_probability_max"][i],
            "wind_kmh": d["wind_speed_10m_max"][i],
        }
        day["advisories"] = farm_advisories(day)
        forecast.append(day)
    return {"location": loc, "forecast": forecast}


if __name__ == "__main__":
    import json
    print(json.dumps(get_weather("Guntur", 3), indent=2))
