from backend.app import create_app
from client import open_meteo as open_meteo_client


def valid_reading(measured_at="2026-06-01T12:00:00"):
    return {
        "measured_at": measured_at,
        "station_name": "Warsaw",
        "weather": {"temperature_celsius": 20, "humidity_percent": 50, "pressure_hpa": 1000},
        "pollution": {
            "pm10_micrograms_per_m3": 12,
            "pm25_micrograms_per_m3": 8,
            "nitrogen_dioxide_micrograms_per_m3": 20,
            "ozone_micrograms_per_m3": 70,
        },
    }


def test_backend_saves_and_returns_nearest_reading():
    flask_client = create_app().test_client()
    assert flask_client.post("/readings", json=valid_reading("2026-06-01T10:00:00")).status_code == 201
    assert flask_client.post("/readings", json=valid_reading("2026-06-01T14:00:00")).status_code == 201

    weather_response = flask_client.get("/readings/nearest?measured_at=2026-06-01T13:00:00&kind=weather")
    pollution_response = flask_client.get("/readings/nearest?measured_at=2026-06-01T13:00:00&kind=pollution")

    assert weather_response.status_code == 200
    assert pollution_response.status_code == 200
    assert weather_response.get_json()["weather"]["temperature_celsius"] == 20
    assert pollution_response.get_json()["pollution"]["pm25_micrograms_per_m3"] == 8


def test_client_fetches_maps_and_sends_reading(monkeypatch):
    sent = {}

    def fake_get_json(url, params):
        if url == open_meteo_client.AIR_QUALITY_URL:
            return {
                "current": {
                    "time": "2026-06-01T12:00",
                    "pm10": 12,
                    "pm2_5": 8,
                    "nitrogen_dioxide": 20,
                    "ozone": 70,
                }
            }
        return {"current": {"temperature_2m": 20, "relative_humidity_2m": 50, "surface_pressure": 1000}}

    def fake_post_json(url, data):
        sent["url"] = url
        sent["data"] = data
        return data

    monkeypatch.setattr(open_meteo_client, "get_json", fake_get_json)
    monkeypatch.setattr(open_meteo_client, "post_json", fake_post_json)

    config = {
        "name": "Warsaw",
        "latitude": 52.2297,
        "longitude": 21.0122,
        "timezone": "Europe/Warsaw",
        "backend_url": "http://test",
    }
    source_data = open_meteo_client.fetch_open_meteo_data(config)
    reading = open_meteo_client.map_current_reading(source_data, config["name"])
    saved = open_meteo_client.send_reading(reading, config["backend_url"])

    assert sent["url"] == "http://test/readings"
    assert saved["station_name"] == "Warsaw"
