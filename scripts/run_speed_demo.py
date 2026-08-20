"""Run the complete offline vehicle-speed demonstration on a saved road video.

No number-plate OCR, owner lookup, or real personal information is used here.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2
from ultralytics import YOLO

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.services.evidence_service import LocalEvidenceStore
from app.services.violation_service import create_speed_violation
from app.vision.speed_calculator import SpeedMeasurementZone, TwoLineSpeedCalculator
from app.vision.vehicle_detector import VEHICLE_CLASSES
from app.vision.vehicle_tracker import BoundingBox, CentroidTracker, VehicleDetection


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Offline calibrated speed-measurement demonstration.")
    parser.add_argument("video", help="Video filename in data/input_videos, or its full path.")
    parser.add_argument("--first-line", type=float, required=True, help="First line position in pixels.")
    parser.add_argument("--second-line", type=float, required=True, help="Second line position in pixels.")
    parser.add_argument("--distance-metres", type=float, required=True, help="Surveyed distance between lines.")
    parser.add_argument("--speed-limit", type=float, required=True, help="Speed limit in km/h.")
    parser.add_argument("--camera-id", default="DEMO-CAMERA-01")
    parser.add_argument("--axis", choices=("x", "y"), default="y")
    parser.add_argument("--confidence", type=float, default=0.40)
    return parser.parse_args()


def draw_measurement_lines(frame: object, zone: SpeedMeasurementZone) -> None:
    image = frame  # OpenCV image; retained as object to avoid extra typing dependencies.
    if zone.axis == "y":
        cv2.line(image, (0, int(zone.first_line)), (image.shape[1], int(zone.first_line)), (0, 210, 255), 2)
        cv2.line(image, (0, int(zone.second_line)), (image.shape[1], int(zone.second_line)), (0, 210, 255), 2)
    else:
        cv2.line(image, (int(zone.first_line), 0), (int(zone.first_line), image.shape[0]), (0, 210, 255), 2)
        cv2.line(image, (int(zone.second_line), 0), (int(zone.second_line), image.shape[0]), (0, 210, 255), 2)


def main() -> None:
    args = parse_args()
    supplied_path = Path(args.video)
    input_path = supplied_path if supplied_path.is_file() else PROJECT_ROOT / "data" / "input_videos" / supplied_path
    if not input_path.is_file():
        raise FileNotFoundError(f"Video not found: {input_path}")

    capture = cv2.VideoCapture(str(input_path))
    fps = capture.get(cv2.CAP_PROP_FPS) or 25.0
    width, height = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH)), int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
    output_path = PROJECT_ROOT / "data" / "processed" / f"speed_demo_{input_path.stem}.mp4"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(str(output_path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
    if not capture.isOpened() or not writer.isOpened():
        raise RuntimeError("Could not open the input video or create the output video")

    zone = SpeedMeasurementZone(args.axis, args.first_line, args.second_line, args.distance_metres)
    tracker = CentroidTracker()
    speed_calculator = TwoLineSpeedCalculator(zone, fps)
    evidence_store = LocalEvidenceStore(PROJECT_ROOT / "evidence" / "review_queue")
    model = YOLO("yolo11n.pt")
    frame_index = 0
    possible_violations = 0

    try:
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            result = model(frame, classes=list(VEHICLE_CLASSES), conf=args.confidence, verbose=False)[0]
            detections = []
            for box in result.boxes:
                class_id = int(box.cls[0])
                x1, y1, x2, y2 = (int(value) for value in box.xyxy[0].tolist())
                detections.append(VehicleDetection(VEHICLE_CLASSES[class_id], float(box.conf[0]), BoundingBox(x1, y1, x2, y2)))

            annotated = frame.copy()
            draw_measurement_lines(annotated, zone)
            tracked_vehicles = tracker.update(detections)
            for vehicle in tracked_vehicles:
                box = vehicle.box
                cv2.rectangle(annotated, (box.x1, box.y1), (box.x2, box.y2), (0, 220, 0), 2)
                cv2.putText(annotated, f"{vehicle.vehicle_type} #{vehicle.track_id}", (box.x1, max(25, box.y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 220, 0), 2)

            for reading in speed_calculator.update(frame_index, tracked_vehicles):
                violation = create_speed_violation(reading, args.speed_limit, args.camera_id)
                if violation:
                    possible_violations += 1
                    evidence_store.save(violation, annotated)
                    cv2.putText(annotated, f"REVIEW: {reading.speed_kmh:.1f} km/h", (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)
            writer.write(annotated)
            frame_index += 1
    finally:
        capture.release()
        writer.release()

    print(f"Output video: {output_path}")
    print(f"Possible violations saved for review: {possible_violations}")


if __name__ == "__main__":
    main()
