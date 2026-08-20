from app.vision.vehicle_tracker import BoundingBox, CentroidTracker, VehicleDetection


def detection(x1: int, y1: int, x2: int, y2: int) -> VehicleDetection:
    return VehicleDetection("car", 0.95, BoundingBox(x1, y1, x2, y2))


def test_tracker_keeps_id_for_nearby_car() -> None:
    tracker = CentroidTracker(max_distance=100)
    first = tracker.update([detection(100, 100, 200, 180)])
    second = tracker.update([detection(110, 103, 210, 183)])
    assert first[0].track_id == second[0].track_id


def test_tracker_assigns_new_id_for_distant_car() -> None:
    tracker = CentroidTracker(max_distance=50)
    first = tracker.update([detection(100, 100, 200, 180)])
    second = tracker.update([detection(400, 100, 500, 180)])
    assert first[0].track_id != second[0].track_id
