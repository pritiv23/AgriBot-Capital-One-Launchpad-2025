"""Market price workflow using data.gov.in (Agmarknet daily mandi prices).

Prices are in Rs per quintal. Field / filter names can change -- check the
dataset page on data.gov.in if you get empty results.
"""
import requests
from config import DATA_GOV_API_KEY, MANDI_RESOURCE_ID

URL = f"https://api.data.gov.in/resource/{MANDI_RESOURCE_ID}"


def get_mandi_price(commodity: str, state: str | None = None, district: str | None = None) -> dict:
    if not DATA_GOV_API_KEY:
        return {"error": "DATA_GOV_API_KEY not set in .env"}
    params = {"api-key": DATA_GOV_API_KEY, "format": "json", "limit": 50,
              "filters[commodity]": commodity.title()}
    if state:
        params["filters[state]"] = state.title()
    if district:
        params["filters[district]"] = district.title()
    r = requests.get(URL, params=params, timeout=15)
    r.raise_for_status()
    records = r.json().get("records", [])
    if not records:
        return {"commodity": commodity, "message": "No price data found today for this filter."}
    rows = [{
        "market": x.get("market"), "district": x.get("district"), "state": x.get("state"),
        "variety": x.get("variety"), "date": x.get("arrival_date"),
        "min": x.get("min_price"), "max": x.get("max_price"), "modal": x.get("modal_price"),
    } for x in records[:15]]
    modal = [float(x["modal"]) for x in rows if x["modal"]]
    return {"commodity": commodity, "unit": "Rs/quintal", "markets": rows,
            "avg_modal_price": round(sum(modal) / len(modal), 2) if modal else None}


if __name__ == "__main__":
    import json
    print(json.dumps(get_mandi_price("Tomato", "Andhra Pradesh"), indent=2))
