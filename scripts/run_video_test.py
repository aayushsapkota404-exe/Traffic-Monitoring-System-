"""Run the vehicle-detection prototype on one road video."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.vision.vehicle_detector import process_video


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Detect cars, motorcycles, buses, and trucks in a road video."
    )
    parser.add_argument(
        "video",
        help="Name of a video inside data/input_videos, or its full path.",
    )
    parser.add_argument(
        "--confidence",
        type=float,
        default=0.40,
        help="Detection confidence from 0 to 1 (default: 0.40).",
    )
    args = parser.parse_args()

    supplied_path = Path(args.video)
    input_path = supplied_path if supplied_path.is_file() else PROJECT_ROOT / "data" / "input_videos" / supplied_path
    output_path = PROJECT_ROOT / "data" / "processed" / f"detected_{input_path.stem}.mp4"

    print(f"Processing: {input_path}")
    summary = process_video(input_path, output_path, confidence=args.confidence)
    print(f"Finished. Frames processed: {summary.frames_processed}")
    print(f"Vehicle detections: {summary.detections_found}")
    print(f"Output video: {summary.output_path}")


if __name__ == "__main__":
    main()
