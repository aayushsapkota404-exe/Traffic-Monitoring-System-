"""Domain model for a possible speeding event in the offline demo."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from enum import Enum


class ReviewStatus(str, Enum):
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass(frozen=True)
class SpeedViolation:
    """A possible violation; an officer must review it before any action."""

    case_id: str
    detected_at: datetime
    track_id: int
    vehicle_type: str
    measured_speed_kmh: float
    speed_limit_kmh: float
    camera_id: str
    measurement_distance_metres: float
    measurement_duration_seconds: float
    status: ReviewStatus = ReviewStatus.PENDING_REVIEW

    def to_dict(self) -> dict[str, object]:
        data = asdict(self)
        data["detected_at"] = self.detected_at.isoformat()
        data["status"] = self.status.value
        return data
