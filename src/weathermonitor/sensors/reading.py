from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class WeatherReading:
    device_id: str
    address: int
    timestamp: datetime
    temperature: float | None = None
    humidity: float | None = None
    wind_speed: float | None = None
    wind_dir: float | None = None
    pressure: float | None = None
    raw: dict[str, Any] = field(default_factory=dict)
