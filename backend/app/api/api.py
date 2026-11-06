from fastapi import APIRouter
from app.api.endpoints import auth, vendors, procurement, reliability, settings

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(vendors.router, prefix="/vendors", tags=["vendors"])
api_router.include_router(procurement.router, prefix="/procurement", tags=["procurement"])
api_router.include_router(reliability.router, prefix="/reliability", tags=["reliability"])
api_router.include_router(settings.router, prefix="/settings", tags=["settings"])
