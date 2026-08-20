"""Save local demo evidence for later officer review.

Production evidence storage needs encryption, immutable audit logs, retention
rules, access control, and chain-of-custody safeguards.
"""

from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np

from app.models.violation import SpeedViolation


class LocalEvidenceStore:
    """Write one image and one JSON record per possible violation."""

    def __init__(self, base_directory: Path) -> None:
        self.base_directory = base_directory

    def save(self, violation: SpeedViolation, frame: np.ndarray) -> tuple[Path, Path]:
        self.base_directory.mkdir(parents=True, exist_ok=True)
        image_path = self.base_directory / f"{violation.case_id}.jpg"
        record_path = self.base_directory / f"{violation.case_id}.json"

        if not cv2.imwrite(str(image_path), frame):
            raise RuntimeError(f"Could not write evidence image: {image_path}")

        record = violation.to_dict()
        record["evidence_image"] = image_path.name
        record_path.write_text(json.dumps(record, indent=2), encoding="utf-8")
        return image_path, record_path
