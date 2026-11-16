"""
Notification Endpoints
Module 9: In-App Alerts, System Broadcasts & Alert Preferences
"""
from typing import Any, List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api import deps
from app.models.notification import Notification, NotificationSetting
from app.schemas import notification as schemas

router = APIRouter()


@router.get("/", response_model=List[schemas.NotificationOut])
def get_notifications(
    role: Optional[str] = None,
    user_id: Optional[str] = None,
    unread_only: bool = False,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(deps.get_db),
) -> Any:
    q = db.query(Notification)
    if role and role != "All":
        q = q.filter((Notification.role == role) | (Notification.role == "All"))
    if user_id:
        q = q.filter((Notification.user_id == user_id) | (Notification.user_id == None))
    if unread_only:
        q = q.filter(Notification.is_read == False)
    return q.order_by(Notification.timestamp.desc()).offset(skip).limit(limit).all()


@router.post("/", response_model=schemas.NotificationOut)
def create_notification(
    payload: schemas.NotificationCreate,
    db: Session = Depends(deps.get_db),
) -> Any:
    notif = Notification(**payload.model_dump())
    db.add(notif)
    db.commit()
    db.refresh(notif)
    return notif


@router.put("/{notification_id}/read")
def mark_read(
    notification_id: int,
    db: Session = Depends(deps.get_db),
) -> Any:
    notif = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found")
    notif.is_read = True
    db.commit()
    return {"success": True, "notification_id": notification_id}


@router.put("/read-all")
def mark_all_read(
    role: Optional[str] = None,
    db: Session = Depends(deps.get_db),
) -> Any:
    q = db.query(Notification).filter(Notification.is_read == False)
    if role and role != "All":
        q = q.filter((Notification.role == role) | (Notification.role == "All"))
    count = q.update({Notification.is_read: True}, synchronize_session=False)
    db.commit()
    return {"success": True, "marked_count": count}


@router.get("/settings/{user_id}", response_model=schemas.NotificationSettingOut)
def get_settings(
    user_id: str,
    db: Session = Depends(deps.get_db),
) -> Any:
    setting = db.query(NotificationSetting).filter(NotificationSetting.user_id == user_id).first()
    if not setting:
        setting = NotificationSetting(user_id=user_id)
        db.add(setting)
        db.commit()
        db.refresh(setting)
    return setting


@router.put("/settings/{user_id}", response_model=schemas.NotificationSettingOut)
def update_settings(
    user_id: str,
    payload: schemas.NotificationSettingUpdate,
    db: Session = Depends(deps.get_db),
) -> Any:
    setting = db.query(NotificationSetting).filter(NotificationSetting.user_id == user_id).first()
    if not setting:
        setting = NotificationSetting(user_id=user_id)
        db.add(setting)
    
    update_data = payload.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        setattr(setting, field, val)
    
    db.commit()
    db.refresh(setting)
    return setting
