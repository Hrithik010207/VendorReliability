from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class NotificationBase(BaseModel):
    user_id: Optional[str] = None
    role: str
    title: str
    message: str
    category: Optional[str] = "System"
    priority: Optional[str] = "Medium"
    action_url: Optional[str] = None
    related_module: Optional[str] = None
    entity_id: Optional[str] = None


class NotificationCreate(NotificationBase):
    pass


class NotificationOut(NotificationBase):
    id: int
    is_read: bool
    timestamp: datetime
    model_config = ConfigDict(from_attributes=True)


class NotificationSettingBase(BaseModel):
    user_id: str
    email_alerts: Optional[bool] = True
    sms_alerts: Optional[bool] = False
    in_app_alerts: Optional[bool] = True
    po_alerts: Optional[bool] = True
    delivery_alerts: Optional[bool] = True
    compliance_alerts: Optional[bool] = True
    contract_expiry_days: Optional[int] = 30


class NotificationSettingUpdate(BaseModel):
    email_alerts: Optional[bool] = None
    sms_alerts: Optional[bool] = None
    in_app_alerts: Optional[bool] = None
    po_alerts: Optional[bool] = None
    delivery_alerts: Optional[bool] = None
    compliance_alerts: Optional[bool] = None
    contract_expiry_days: Optional[int] = None


class NotificationSettingOut(NotificationSettingBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
