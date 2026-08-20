"""Vehicle detection for recorded road video.

This is the first prototype module.  It detects common road vehicles and
draws their bounding boxes; it does not read number plates or owner data.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
from ultralytics import YOLO


# COCO class IDs used by the standard YOLO model.
VEHICLE_CLASSES = {2: "car", 3: "motorcycle", 5: "bus", 7: "truck"}


@dataclass(frozen=True)
class DetectionSummary:
    """Basic information about a completed video-processing run."""

    frames_processed: int
    detections_found: int
    output_path: Path


def process_video(
    input_path: Path,
    output_path: Path,
    model_name: str = "yolo11n.pt",
    confidence: float = 0.40,
) -> DetectionSummary:
    """Detect vehicles in *input_path* and write an annotated MP4 video.

    ``yolo11n.pt`` is a compact pre-trained model. On the first run,
    Ultralytics downloads it automatically.
    """
    if not input_path.is_file():
        raise FileNotFoundError(f"Video not found: {input_path}")
    if not 0 < confidence <= 1:
        raise ValueError("confidence must be greater than 0 and at most 1")

    capture = cv2.VideoCapture(str(input_path))
    if not capture.isOpened():
        raise RuntimeError(f"Could not open video: {input_path}")

    fps = capture.get(cv2.CAP_PROP_FPS) or 25.0
    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if width <= 0 or height <= 0:
        capture.release()
        raise RuntimeError("Video has invalid dimensions")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(
        str(output_path),
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height),
    )
    if not writer.isOpened():
        capture.release()
        raise RuntimeError(f"Could not create output video: {output_path}")

    model = YOLO(model_name)
    frames_processed = 0
    detections_found = 0

    try:
        while True:
            ok, frame = capture.read()
            if not ok:
                break

            result = model(frame, classes=list(VEHICLE_CLASSES), conf=confidence, verbose=False)[0]
            annotated_frame = frame.copy()

            for box in result.boxes:
                class_id = int(box.cls[0])
                score = float(box.conf[0])
                x1, y1, x2, y2 = (int(value) for value in box.xyxy[0].tolist())
                label = f"{VEHICLE_CLASSES[class_id]} {score:.0%}"
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 220, 0), 2)
                cv2.putText(
                    annotated_frame,
                    label,
                    (x1, max(25, y1 - 8)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (0, 220, 0),
                    2,
                    cv2.LINE_AA,
                )
                detections_found += 1

            cv2.putText(
                annotated_frame,
                "Vehicle detection prototype",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.85,
                (0, 220, 0),
                2,
                cv2.LINE_AA,
            )
            writer.write(annotated_frame)
            frames_processed += 1
    finally:
        capture.release()
        writer.release()

    return DetectionSummary(frames_processed, detections_found, output_path)
