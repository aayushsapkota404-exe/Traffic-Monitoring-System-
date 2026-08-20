"""Vehicle-lookup routes for the local demonstration registry."""

from fastapi import APIRouter, HTTPException

from app.schemas.vehicle import VehicleLookupResponse
from app.services.vehicle_registry import demo_vehicle_registry

router = APIRouter(prefix="/vehicles", tags=["demo vehicle registry"])


@router.get("/{registration_number}", response_model=VehicleLookupResponse)
def get_vehicle(registration_number: str) -> VehicleLookupResponse:
    """Return a fictional record only; this is not a government lookup."""
    vehicle = demo_vehicle_registry.find_vehicle(registration_number)
    if vehicle is None:
        raise HTTPException(404, "Vehicle not found in the local demo registry.")
    return vehicle
