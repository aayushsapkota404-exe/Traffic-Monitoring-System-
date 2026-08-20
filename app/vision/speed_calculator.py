"""Two-line speed measurement for a calibrated road-camera installation.

This module is suitable for demonstrating the workflow, not for issuing real
penalties. Any enforcement use requires certified hardware, surveyed line
distance, clock validation, site testing, and the approval process required by
the responsible authority.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from app.vision.vehicle_tracker import TrackedVehicle


@dataclass(frozen=True)
class SpeedMeasurementZone:
    """Two virtual camera lines separated by a surveyed real-world distance.

    The lines span the full image. With ``axis='y'``, their values are vertical
    pixel positions; with ``axis='x'``, they are horizontal pixel positions.
    """

    axis: Literal["x", "y"]
    first_line: float
    second_line: float
    distance_metres: float

    def __post_init__(self) -> None:
        if self.first_line == self.second_line:
            raise ValueError("measurement lines must be in different positions")
        if self.distance_metres <= 0:
            raise ValueError("distance_metres must be greater than zero")


@dataclass(frozen=True)
class SpeedReading:
    track_id: int
    vehicle_type: str
    speed_kmh: float
    elapsed_seconds: float
    distance_metres: float
    start_frame: int
    finish_frame: int


class TwoLineSpeedCalculator:
    """Calculate a vehicle's average speed while it crosses a measurement zone."""

    def __init__(self, zone: SpeedMeasurementZone, frames_per_second: float) -> None:
        if frames_per_second <= 0:
            raise ValueError("frames_per_second must be greater than zero")
        self.zone = zone
        self.frames_per_second = frames_per_second
        self._previous_positions: dict[int, float] = {}
        self._entry_frames: dict[int, int] = {}
        self._finished_track_ids: set[int] = set()

    def update(self, frame_index: int, vehicles: list[TrackedVehicle]) -> list[SpeedReading]:
        """Process one frame and return any completed speed readings."""
        readings: list[SpeedReading] = []
        for vehicle in vehicles:
            if vehicle.track_id in self._finished_track_ids:
                continue

            position = self._position(vehicle)
            previous_position = self._previous_positions.get(vehicle.track_id)
            self._previous_positions[vehicle.track_id] = position
            if previous_position is None:
                continue

            if vehicle.track_id not in self._entry_frames:
                if self._crossed(previous_position, position, self.zone.first_line):
                    self._entry_frames[vehicle.track_id] = frame_index
                continue

            if self._crossed(previous_position, position, self.zone.second_line):
                reading = self._build_reading(vehicle, self._entry_frames[vehicle.track_id], frame_index)
                if reading is not None:
                    readings.append(reading)
                    self._finished_track_ids.add(vehicle.track_id)
        return readings

    def _position(self, vehicle: TrackedVehicle) -> float:
        centre_x, centre_y = vehicle.box.centre
        return centre_y if self.zone.axis == "y" else centre_x

    @staticmethod
    def _crossed(previous_position: float, current_position: float, line: float) -> bool:
        """Return true when a frame-to-frame movement crosses a virtual line."""
        return (previous_position - line) * (current_position - line) <= 0 and previous_position != current_position

    def _build_reading(
        self,
        vehicle: TrackedVehicle,
        start_frame: int,
        finish_frame: int,
    ) -> SpeedReading | None:
        elapsed_seconds = (finish_frame - start_frame) / self.frames_per_second
        if elapsed_seconds <= 0:
            return None
        speed_kmh = (self.zone.distance_metres / elapsed_seconds) * 3.6
        return SpeedReading(
            track_id=vehicle.track_id,
            vehicle_type=vehicle.vehicle_type,
            speed_kmh=round(speed_kmh, 2),
            elapsed_seconds=round(elapsed_seconds, 3),
            distance_metres=self.zone.distance_metres,
            start_frame=start_frame,
            finish_frame=finish_frame,
        )
