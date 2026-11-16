from fastapi import APIRouter
from app.api.endpoints import (
    auth, vendors, procurement, reliability, settings, ai,
    contracts, communication, performance, notifications
)

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(vendors.router, prefix="/vendors", tags=["vendors"])
api_router.include_router(procurement.router, prefix="/procurement", tags=["procurement"])
api_router.include_router(reliability.router, prefix="/reliability", tags=["reliability"])
api_router.include_router(contracts.router, prefix="/contracts", tags=["contracts"])
api_router.include_router(communication.router, prefix="/communication", tags=["communication"])
api_router.include_router(performance.router, prefix="/performance", tags=["performance"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(settings.router, prefix="/settings", tags=["settings"])
api_router.include_router(ai.router, prefix="/ai", tags=["ai"])
