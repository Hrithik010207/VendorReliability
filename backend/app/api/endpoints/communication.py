"""
Communication Endpoints
Module 7: Internal Messaging, Cross-Department Discussions, Shared Files & Audit Logs
"""
from typing import Any, List, Optional
import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api import deps
from app.models.communication import (
    Message, Discussion, DiscussionParticipant, DiscussionReply, SharedFile, ActivityLog
)
from app.schemas import communication as schemas

router = APIRouter()


# ─── MESSAGES ────────────────────────────────────────────────────────────────

@router.get("/messages", response_model=List[schemas.MessageOut])
def get_messages(
    conversation_id: Optional[str] = None,
    user_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(deps.get_db),
) -> Any:
    q = db.query(Message)
    if conversation_id:
        q = q.filter(Message.conversation_id == conversation_id)
    elif user_id:
        q = q.filter((Message.sender_id == user_id) | (Message.receiver_id == user_id))
    return q.order_by(Message.timestamp.asc()).offset(skip).limit(limit).all()


@router.post("/messages", response_model=schemas.MessageOut)
def send_message(
    payload: schemas.MessageCreate,
    db: Session = Depends(deps.get_db),
) -> Any:
    msg = Message(**payload.model_dump())
    db.add(msg)
    
    # Log activity
    log = ActivityLog(
        log_id=f"LOG-{uuid.uuid4().hex[:8].upper()}",
        user_id=payload.sender_id,
        user_name=payload.sender_name,
        user_role=payload.sender_role,
        action="Message Sent",
        module_name="Communication",
        related_entity_type=payload.related_entity_type,
        related_entity_number=payload.related_entity_number,
    )
    db.add(log)
    db.commit()
    db.refresh(msg)
    return msg


@router.put("/messages/{message_id}/read")
def mark_message_read(
    message_id: int,
    db: Session = Depends(deps.get_db),
) -> Any:
    msg = db.query(Message).filter(Message.id == message_id).first()
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found")
    msg.read_status = True
    db.commit()
    return {"success": True, "message_id": message_id}


# ─── DISCUSSIONS ─────────────────────────────────────────────────────────────

@router.get("/discussions", response_model=List[schemas.DiscussionOut])
def get_discussions(
    status: Optional[str] = None,
    entity_type: Optional[str] = None,
    entity_number: Optional[str] = None,
    db: Session = Depends(deps.get_db),
) -> Any:
    q = db.query(Discussion)
    if status and status != "All":
        q = q.filter(Discussion.status == status)
    if entity_type:
        q = q.filter(Discussion.related_entity_type == entity_type)
    if entity_number:
        q = q.filter(Discussion.related_entity_number == entity_number)
    
    discussions = q.order_by(Discussion.created_at.desc()).all()
    results = []
    for d in discussions:
        replies = db.query(DiscussionReply).filter(DiscussionReply.discussion_id == d.discussion_id).order_by(DiscussionReply.timestamp.asc()).all()
        participants = db.query(DiscussionParticipant).filter(DiscussionParticipant.discussion_id == d.discussion_id).all()
        results.append({
            "id": d.id,
            "discussion_id": d.discussion_id,
            "title": d.title,
            "created_by_id": d.created_by_id,
            "created_by_name": d.created_by_name,
            "created_by_role": d.created_by_role,
            "created_at": d.created_at,
            "status": d.status,
            "related_entity_type": d.related_entity_type,
            "related_entity_number": d.related_entity_number,
            "replies": replies,
            "participants": [{"user_id": p.user_id, "name": p.name, "role": p.role} for p in participants],
        })
    return results


@router.post("/discussions", response_model=schemas.DiscussionOut)
def create_discussion(
    payload: schemas.DiscussionCreate,
    db: Session = Depends(deps.get_db),
) -> Any:
    disc = Discussion(
        discussion_id=payload.discussion_id,
        title=payload.title,
        created_by_id=payload.created_by_id,
        created_by_name=payload.created_by_name,
        created_by_role=payload.created_by_role,
        related_entity_type=payload.related_entity_type,
        related_entity_number=payload.related_entity_number,
        status=payload.status or "Open",
    )
    db.add(disc)

    # Add participants
    if payload.participants:
        for p in payload.participants:
            db.add(DiscussionParticipant(
                discussion_id=payload.discussion_id,
                user_id=p.user_id,
                name=p.name,
                role=p.role,
            ))
    
    # Add initial message as first reply if provided
    if payload.initial_message:
        db.add(DiscussionReply(
            discussion_id=payload.discussion_id,
            sender_id=payload.created_by_id,
            sender_name=payload.created_by_name,
            sender_role=payload.created_by_role,
            content=payload.initial_message,
        ))

    db.commit()
    db.refresh(disc)
    replies = db.query(DiscussionReply).filter(DiscussionReply.discussion_id == disc.discussion_id).all()
    participants = db.query(DiscussionParticipant).filter(DiscussionParticipant.discussion_id == disc.discussion_id).all()
    return {
        "id": disc.id,
        "discussion_id": disc.discussion_id,
        "title": disc.title,
        "created_by_id": disc.created_by_id,
        "created_by_name": disc.created_by_name,
        "created_by_role": disc.created_by_role,
        "created_at": disc.created_at,
        "status": disc.status,
        "related_entity_type": disc.related_entity_type,
        "related_entity_number": disc.related_entity_number,
        "replies": replies,
        "participants": [{"user_id": p.user_id, "name": p.name, "role": p.role} for p in participants],
    }


@router.post("/discussions/{discussion_id}/replies", response_model=schemas.DiscussionReplyOut)
def reply_discussion(
    discussion_id: str,
    payload: schemas.DiscussionReplyBase,
    db: Session = Depends(deps.get_db),
) -> Any:
    disc = db.query(Discussion).filter(Discussion.discussion_id == discussion_id).first()
    if not disc:
        raise HTTPException(status_code=404, detail="Discussion not found")
    
    reply = DiscussionReply(
        discussion_id=discussion_id,
        sender_id=payload.sender_id,
        sender_name=payload.sender_name,
        sender_role=payload.sender_role,
        content=payload.content,
    )
    db.add(reply)
    db.commit()
    db.refresh(reply)
    return reply


# ─── SHARED FILES ────────────────────────────────────────────────────────────

@router.get("/files", response_model=List[schemas.SharedFileOut])
def get_shared_files(
    entity_type: Optional[str] = None,
    entity_number: Optional[str] = None,
    file_type: Optional[str] = None,
    db: Session = Depends(deps.get_db),
) -> Any:
    q = db.query(SharedFile)
    if entity_type:
        q = q.filter(SharedFile.related_entity_type == entity_type)
    if entity_number:
        q = q.filter(SharedFile.related_entity_number == entity_number)
    if file_type and file_type != "All":
        q = q.filter(SharedFile.file_type == file_type)
    return q.order_by(SharedFile.uploaded_at.desc()).all()


@router.post("/files", response_model=schemas.SharedFileOut)
def upload_shared_file(
    payload: schemas.SharedFileCreate,
    db: Session = Depends(deps.get_db),
) -> Any:
    sf = SharedFile(**payload.model_dump())
    db.add(sf)
    db.commit()
    db.refresh(sf)
    return sf


# ─── ACTIVITY LOGS ───────────────────────────────────────────────────────────

@router.get("/activity-logs", response_model=List[schemas.ActivityLogOut])
def get_activity_logs(
    user_id: Optional[str] = None,
    module_name: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(deps.get_db),
) -> Any:
    q = db.query(ActivityLog)
    if user_id:
        q = q.filter(ActivityLog.user_id == user_id)
    if module_name and module_name != "All":
        q = q.filter(ActivityLog.module_name == module_name)
    return q.order_by(ActivityLog.timestamp.desc()).offset(skip).limit(limit).all()
