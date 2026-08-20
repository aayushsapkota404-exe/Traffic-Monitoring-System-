"""API data formats for the local demonstration registry."""

from pydantic import BaseModel, Field


class VehicleLookupResponse(BaseModel):
    """Only fictional, minimum-necessary vehicle information for a demo."""

    registration_number: str = Field(examples=["BA 2 PA 1234"])
    owner_display_name: str
    vehicle_type: str
    make_model: str
    registration_status: str
    source: str = "local demo registry — fictional data"
