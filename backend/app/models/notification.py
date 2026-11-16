"""
Notification Models
Module 9: In-App Alerts, System Notifications & User Alert Preferences
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from app.database import Base


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(64), nullable=True) # None = broadcast to role
    role = Column(String(64), nullable=False) # 'Administrator', 'Procurement Manager', etc.
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    category = Column(String(64), default="System") # 'Procurement', 'Contract', 'Delivery', 'Compliance', 'Security'
    priority = Column(String(32), default="Medium") # 'Low', 'Medium', 'High', 'Critical'
    is_read = Column(Boolean, default=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    action_url = Column(String(255), nullable=True)
    related_module = Column(String(64), nullable=True)
    entity_id = Column(String(64), nullable=True)


class NotificationSetting(Base):
    __tablename__ = "notification_settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(64), unique=True, index=True, nullable=False)
    email_alerts = Column(Boolean, default=True)
    sms_alerts = Column(Boolean, default=False)
    in_app_alerts = Column(Boolean, default=True)
    po_alerts = Column(Boolean, default=True)
    delivery_alerts = Column(Boolean, default=True)
    compliance_alerts = Column(Boolean, default=True)
    contract_expiry_days = Column(Integer, default=30)
