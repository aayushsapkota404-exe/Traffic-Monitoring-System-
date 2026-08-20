"""Temporary local registry. Do not add real personal or government data."""

from app.schemas.vehicle import VehicleLookupResponse


class DemoVehicleRegistry:
    """In-memory registry containing deliberately fictional records."""

    _vehicles = {
        "BA2PA1234": {"registration_number": "BA 2 PA 1234", "owner_display_name": "Demo Owner A", "vehicle_type": "Private car", "make_model": "Demo Sedan", "registration_status": "Active"},
        "BA3CHA5678": {"registration_number": "BA 3 CHA 5678", "owner_display_name": "Demo Owner B", "vehicle_type": "Motorcycle", "make_model": "Demo Motorcycle", "registration_status": "Active"},
        "GA1KHA4321": {"registration_number": "GA 1 KHA 4321", "owner_display_name": "Demo Owner C", "vehicle_type": "Public bus", "make_model": "Demo Bus", "registration_status": "Verification required"},
    }

    def find_vehicle(self, registration_number: str) -> VehicleLookupResponse | None:
        key = "".join(char for char in registration_number.upper() if char.isalnum())
        record = self._vehicles.get(key)
        return VehicleLookupResponse(**record) if record else None


demo_vehicle_registry = DemoVehicleRegistry()
