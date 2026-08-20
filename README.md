# Traffic Monitoring System

A Python-based prototype for analysing recorded road video. The project detects
common vehicles, tracks them across frames, estimates speed through a calibrated
two-line measurement zone, and saves potential speeding events for human review.

> **Demo and research use only:** This repository does not connect to any
> government database and contains no real vehicle-owner information. Its local
> vehicle records are fictional. It must not be used to issue traffic penalties.

## Current features

- Detects cars, motorcycles, buses, and trucks in recorded video using YOLO.
- Assigns temporary tracking IDs to vehicles across video frames.
- Calculates average speed between two configured, real-world reference lines.
- Flags readings above a configured speed limit as `pending_review`.
- Saves an annotated output video, evidence image, and JSON case record.
- Includes a small local FastAPI demo registry with fictional vehicle records.

## Project structure

```text
app/
  api/          # Future dashboard/API routes and local demo API
  models/       # Internal violation records
  schemas/      # Validated API response formats
  services/     # Violation rules and local evidence storage
  vision/       # Detection, tracking, and speed-calculation modules
data/
  input_videos/ # Your local test videos (not committed)
  processed/    # Generated annotated videos (not committed)
evidence/
  review_queue/ # Generated pending-review cases (not committed)
scripts/        # Commands that run the video prototypes
tests/          # Unit tests
```

## Requirements

- Python 3.10 or later
- A virtual environment
- A road video placed in `data/input_videos/`

Install the dependencies:

```bash
pip install -r requirements.txt
```

## Run vehicle detection

Place a video such as `road_test.mp4` inside `data/input_videos/`, then run:

```bash
python scripts/run_video_test.py road_test.mp4
```

The annotated output is saved to:

```text
data/processed/detected_road_test.mp4
```

## Run the speed-measurement demo

The measurement uses two virtual lines in the video. `--first-line` and
`--second-line` are pixel positions, while `--distance-metres` must be the
physically surveyed distance between those two road locations.

```bash
python scripts/run_speed_demo.py road_test.mp4 \
  --first-line 300 \
  --second-line 500 \
  --distance-metres 10 \
  --speed-limit 50
```

The command produces:

- `data/processed/speed_demo_road_test.mp4`
- `evidence/review_queue/` containing an image and JSON record for each
  possible speeding event.

## Run the local demo API

This API is optional and serves fictional records only:

```bash
uvicorn app.main:app --reload
```

Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) and try a demo
lookup such as `BA 2 PA 1234`.

## Accuracy, privacy, and safety

Speed readings in this prototype are estimates. A real deployment would require
certified speed hardware, professionally surveyed road measurements, camera and
time calibration, accuracy validation, secure evidence handling, audit trails,
human review, and formal legal authorisation.

Never add real owner data, contact details, official registry exports, or access
credentials to this repository. A future official registry integration must use
an authorised API, strong access controls, and applicable privacy safeguards.

## License

This project is licensed under the [MIT License](LICENSE).
