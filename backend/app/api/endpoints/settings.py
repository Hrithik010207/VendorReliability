"""
Settings Management Endpoint
Persists and retrieves system-wide organization, currency, timezone, and date format preferences.
"""
from typing import Any, Dict
from pydantic import BaseModel
from fastapi import APIRouter

router = APIRouter()

# Global in-memory system settings with fallback defaults
SYSTEM_SETTINGS: Dict[str, Any] = {
    "org_name": "VendorIQ Enterprise Pvt Ltd",
    "gst_org_num": "27AAAAA1111A1Z1",
    "pan_org": "AAAAA1111A",
    "currency": "INR (₹)",
    "timezone": "Asia/Kolkata (IST)",
    "fiscal_year": "April – March",
    "language": "English",
    "date_format": "DD/MM/YYYY"
}

class SystemSettingsSchema(BaseModel):
    org_name: str
    gst_org_num: str
    pan_org: str
    currency: str
    timezone: str
    fiscal_year: str
    language: str
    date_format: str

@router.get("/")
def get_settings() -> Dict[str, Any]:
    return SYSTEM_SETTINGS

@router.put("/")
def update_settings(payload: SystemSettingsSchema) -> Dict[str, Any]:
    global SYSTEM_SETTINGS
    SYSTEM_SETTINGS.update(payload.dict())
    return {
        "message": "Settings updated successfully",
        "settings": SYSTEM_SETTINGS
    }
