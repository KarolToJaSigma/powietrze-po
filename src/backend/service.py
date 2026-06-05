from datetime import datetime

from backend.models import Reading
from backend.repository import ReadingRepository


class ReadingService:
    def __init__(self, repository: ReadingRepository) -> None:
        self.repository = repository

    def save(self, data: dict) -> Reading:
        reading = Reading.model_validate(data)
        return self.repository.add(reading)

    def nearest(self, measured_at: datetime, kind: str) -> dict:
        if kind not in {"weather", "pollution"}:
            raise ValueError("kind must be weather or pollution")

        reading = self.repository.nearest(measured_at)
        if reading is None:
            raise LookupError("no readings saved")

        selected_data = getattr(reading, kind).model_dump()
        return {
            "measured_at": reading.measured_at.isoformat(),
            "station_name": reading.station_name,
            kind: selected_data,
        }
