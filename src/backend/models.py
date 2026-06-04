from datetime import datetime

from pydantic import BaseModel, Field


class WeatherData(BaseModel):
    temperature_celsius: float = Field(ge=-90, le=60)
    humidity_percent: float = Field(ge=0, le=100)
    pressure_hpa: float = Field(ge=800, le=1100)


class PollutionData(BaseModel):
    pm10_micrograms_per_m3: float
    pm25_micrograms_per_m3: float
    nitrogen_dioxide_micrograms_per_m3: float
    ozone_micrograms_per_m3: float


class Reading(BaseModel):
    measured_at: datetime
    station_name: str
    weather: WeatherData
    pollution: PollutionData
