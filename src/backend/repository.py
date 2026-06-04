from datetime import datetime

from backend.models import Reading


class ReadingRepository:
    def __init__(self) -> None:
        self.readings: list[Reading] = []

    def add(self, reading: Reading) -> Reading:
        self.readings.append(reading)
        return reading

    def nearest(self, measured_at: datetime) -> Reading | None:
        if not self.readings:
            return None
        return min(self.readings, key=lambda reading: abs(reading.measured_at - measured_at))
