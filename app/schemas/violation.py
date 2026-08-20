"""Future API response format for reviewed violation records."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class ViolationResponse(BaseModel):
    case_id: str
    detected_at: datetime
    track_id: int
    vehicle_type: str
    measured_speed_kmh: float
    speed_limit_kmh: float
    camera_id: str
    status: Literal["pending_review", "approved", "rejected"]
