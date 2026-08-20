"""Rules for creating reviewable speeding events."""

from datetime import datetime, timezone
from uuid import uuid4

from app.models.violation import SpeedViolation
from app.vision.speed_calculator import SpeedReading


def create_speed_violation(
    reading: SpeedReading,
    speed_limit_kmh: float,
    camera_id: str,
) -> SpeedViolation | None:
    """Create a pending-review case only when the speed is over the limit."""
    if speed_limit_kmh <= 0:
        raise ValueError("speed_limit_kmh must be greater than zero")
    if not camera_id.strip():
        raise ValueError("camera_id cannot be empty")
    if reading.speed_kmh <= speed_limit_kmh:
        return None

    return SpeedViolation(
        case_id=f"DEMO-{uuid4().hex[:10].upper()}",
        detected_at=datetime.now(timezone.utc),
        track_id=reading.track_id,
        vehicle_type=reading.vehicle_type,
        measured_speed_kmh=reading.speed_kmh,
        speed_limit_kmh=speed_limit_kmh,
        camera_id=camera_id.strip(),
        measurement_distance_metres=reading.distance_metres,
        measurement_duration_seconds=reading.elapsed_seconds,
    )
