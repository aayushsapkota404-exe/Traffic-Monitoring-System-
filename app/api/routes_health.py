"""Health route used to verify that the API is running."""

from fastapi import APIRouter

router = APIRouter(tags=["system"])


@router.get("/health")
def health() -> dict[str, str | bool]:
    return {"status": "ok", "demo_mode": True}
