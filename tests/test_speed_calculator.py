from app.vision.speed_calculator import SpeedMeasurementZone, TwoLineSpeedCalculator
from app.vision.vehicle_tracker import BoundingBox, TrackedVehicle


def vehicle_at_y(y: int) -> TrackedVehicle:
    return TrackedVehicle(1, "car", 0.95, BoundingBox(100, y - 20, 200, y + 20))


def test_speed_from_calibrated_two_line_zone() -> None:
    zone = SpeedMeasurementZone(axis="y", first_line=100, second_line=200, distance_metres=10)
    calculator = TwoLineSpeedCalculator(zone, frames_per_second=10)

    calculator.update(0, [vehicle_at_y(90)])
    calculator.update(1, [vehicle_at_y(110)])
    calculator.update(5, [vehicle_at_y(190)])
    readings = calculator.update(6, [vehicle_at_y(210)])

    assert len(readings) == 1
    assert readings[0].speed_kmh == 72.0
    assert readings[0].elapsed_seconds == 0.5
