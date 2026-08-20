"""Assign stable IDs to vehicles detected in consecutive video frames.

This lightweight tracker is for the offline prototype only. A production system
needs a validated multi-object tracker and site-specific accuracy testing.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import hypot


@dataclass(frozen=True)
class BoundingBox:
    """A vehicle box in image-pixel coordinates."""

    x1: int
    y1: int
    x2: int
    y2: int

    @property
    def centre(self) -> tuple[float, float]:
        return ((self.x1 + self.x2) / 2, (self.y1 + self.y2) / 2)


@dataclass(frozen=True)
class VehicleDetection:
    vehicle_type: str
    confidence: float
    box: BoundingBox


@dataclass(frozen=True)
class TrackedVehicle:
    track_id: int
    vehicle_type: str
    confidence: float
    box: BoundingBox


class CentroidTracker:
    """Match detections using vehicle type and bounding-box centre.

    ``max_distance`` is measured in pixels and must be adjusted for each
    camera's resolution and road viewpoint.
    """

    def __init__(self, max_distance: float = 90.0, max_missing_frames: int = 12) -> None:
        if max_distance <= 0:
            raise ValueError("max_distance must be greater than zero")
        if max_missing_frames < 0:
            raise ValueError("max_missing_frames cannot be negative")
        self.max_distance = max_distance
        self.max_missing_frames = max_missing_frames
        self._next_id = 1
        self._tracks: dict[int, TrackedVehicle] = {}
        self._missing_frames: dict[int, int] = {}

    def update(self, detections: list[VehicleDetection]) -> list[TrackedVehicle]:
        """Return current-frame detections with stable tracker-assigned IDs."""
        unmatched_track_ids = set(self._tracks)
        result: list[TrackedVehicle] = []

        for detection in sorted(detections, key=lambda item: item.confidence, reverse=True):
            track_id = self._find_best_match(detection, unmatched_track_ids)
            if track_id is None:
                track_id = self._next_id
                self._next_id += 1

            tracked = TrackedVehicle(track_id, detection.vehicle_type, detection.confidence, detection.box)
            self._tracks[track_id] = tracked
            self._missing_frames[track_id] = 0
            unmatched_track_ids.discard(track_id)
            result.append(tracked)

        self._age_unmatched_tracks(unmatched_track_ids)
        return result

    def _find_best_match(self, detection: VehicleDetection, candidate_ids: set[int]) -> int | None:
        best_id: int | None = None
        best_distance = self.max_distance
        detection_x, detection_y = detection.box.centre

        for track_id in candidate_ids:
            previous = self._tracks[track_id]
            if previous.vehicle_type != detection.vehicle_type:
                continue
            previous_x, previous_y = previous.box.centre
            distance = hypot(detection_x - previous_x, detection_y - previous_y)
            if distance < best_distance:
                best_id, best_distance = track_id, distance
        return best_id

    def _age_unmatched_tracks(self, track_ids: set[int]) -> None:
        for track_id in track_ids:
            self._missing_frames[track_id] += 1
            if self._missing_frames[track_id] > self.max_missing_frames:
                del self._tracks[track_id]
                del self._missing_frames[track_id]
