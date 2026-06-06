import pytest
from pydantic import ValidationError

from backend.models import Reading
from backend.repository import ReadingRepository
from client.open_meteo import map_current_reading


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


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("temperature_celsius", 90),
        ("humidity_percent", 140),
        ("pressure_hpa", 2000),
    ],
)
def test_weather_validation(field, value):
    data = valid_reading()
    data["weather"][field] = value
    with pytest.raises(ValidationError):
        Reading.model_validate(data)


def test_repository_returns_nearest_reading():
    repository = ReadingRepository()
    repository.add(Reading.model_validate(valid_reading("2026-06-01T10:00:00")))
    repository.add(Reading.model_validate(valid_reading("2026-06-01T14:00:00")))
    nearest = repository.nearest(Reading.model_validate(valid_reading("2026-06-01T13:20:00")).measured_at)
    assert nearest.measured_at.hour == 14


def test_open_meteo_mapping_uses_clear_field_names():
    source_data = {
        "weather": {"current": {"temperature_2m": 20, "relative_humidity_2m": 50, "surface_pressure": 1000}},
        "pollution": {
            "current": {
                "time": "2026-06-01T12:00",
                "pm10": 12,
                "pm2_5": 8,
                "nitrogen_dioxide": 20,
                "ozone": 70,
            }
        },
    }
    reading = map_current_reading(source_data, "Warsaw")
    assert reading["pollution"]["pm25_micrograms_per_m3"] == 8
