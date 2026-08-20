"""Start point for the local Traffic Enforcement Demo API."""

from fastapi import FastAPI

from app.api.routes_health import router as health_router
from app.api.routes_vehicles import router as vehicles_router

app = FastAPI(
    title="Traffic Enforcement Demo",
    version="0.1.0",
    description="Local prototype only. All vehicle records are fictional.",
)
app.include_router(health_router)
app.include_router(vehicles_router, prefix="/api/v1")
