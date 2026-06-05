import argparse
import json
import os
from urllib.parse import urlencode
from urllib.request import Request, urlopen


AIR_QUALITY_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
WEATHER_FIELDS = [
    "temperature_2m",
    "relative_humidity_2m",
    "surface_pressure",
]
POLLUTION_FIELDS = [
    "pm10",
    "pm2_5",
    "nitrogen_dioxide",
    "ozone",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fetch air quality data and send it to the backend.")
    parser.add_argument("--station-name", default=os.getenv("STATION_NAME", "Warsaw"))
    parser.add_argument("--latitude", type=float, default=float(os.getenv("STATION_LATITUDE", "52.2297")))
    parser.add_argument("--longitude", type=float, default=float(os.getenv("STATION_LONGITUDE", "21.0122")))
    parser.add_argument("--timezone", default=os.getenv("STATION_TIMEZONE", "Europe/Warsaw"))
    parser.add_argument("--backend-url", default=os.getenv("BACKEND_URL", "http://127.0.0.1:5000"))
    return parser.parse_args()


def station_config(args: argparse.Namespace | None = None) -> dict[str, str | float]:
    if args is None:
        args = parse_args()
    return {
        "name": args.station_name,
        "latitude": args.latitude,
        "longitude": args.longitude,
        "timezone": args.timezone,
        "backend_url": args.backend_url,
    }


def fetch_open_meteo_data(config: dict) -> dict:
    params = {
        "latitude": config["latitude"],
        "longitude": config["longitude"],
        "timezone": config["timezone"],
        "past_days": 1,
    }
    weather = get_json(WEATHER_URL, {**params, "current": ",".join(WEATHER_FIELDS)})
    pollution = get_json(AIR_QUALITY_URL, {**params, "current": ",".join(POLLUTION_FIELDS)})
    return {"weather": weather, "pollution": pollution}


def map_current_reading(source_data: dict, station_name: str) -> dict:
    weather = source_data["weather"]["current"]
    pollution = source_data["pollution"]["current"]
    return {
        "measured_at": pollution["time"],
        "station_name": station_name,
        "weather": {
            "temperature_celsius": weather["temperature_2m"],
            "humidity_percent": weather["relative_humidity_2m"],
            "pressure_hpa": weather["surface_pressure"],
        },
        "pollution": {
            "pm10_micrograms_per_m3": pollution["pm10"],
            "pm25_micrograms_per_m3": pollution["pm2_5"],
            "nitrogen_dioxide_micrograms_per_m3": pollution["nitrogen_dioxide"],
            "ozone_micrograms_per_m3": pollution["ozone"],
        },
    }


def send_reading(reading: dict, backend_url: str) -> dict:
    return post_json(f"{backend_url}/readings", reading)


def get_json(url: str, params: dict) -> dict:
    full_url = f"{url}?{urlencode(params)}"
    with urlopen(full_url, timeout=10) as response:
        return json.load(response)


def post_json(url: str, data: dict) -> dict:
    body = json.dumps(data).encode("utf-8")
    request = Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(request, timeout=10) as response:
        return json.load(response)


def main() -> None:
    args = parse_args()
    config = station_config(args)
    source_data = fetch_open_meteo_data(config)
    reading = map_current_reading(source_data, config["name"])
    saved_reading = send_reading(reading, config["backend_url"])
    print(saved_reading)


if __name__ == "__main__":
    main()
