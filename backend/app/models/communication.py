"""
Communication Models
Module 7: Messages, Discussions, Shared Files & Activity Audit Logs
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, BigInteger
from app.database import Base


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(String(64), index=True, nullable=False)
    sender_id = Column(String(64), nullable=False)
    sender_name = Column(String(128), nullable=False)
    sender_role = Column(String(64), nullable=False)
    receiver_id = Column(String(64), index=True, nullable=False)
    receiver_name = Column(String(128), nullable=False)
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    read_status = Column(Boolean, default=False)
    related_entity_type = Column(String(32), nullable=True) # e.g. 'Vendor', 'Procurement Request', 'Purchase Order', 'Contract'
    related_entity_number = Column(String(64), nullable=True)


class Discussion(Base):
    __tablename__ = "discussions"

    id = Column(Integer, primary_key=True, index=True)
    discussion_id = Column(String(64), unique=True, index=True, nullable=False)
    title = Column(String(255), nullable=False)
    created_by_id = Column(String(64), nullable=False)
    created_by_name = Column(String(128), nullable=False)
    created_by_role = Column(String(64), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(32), default="Open") # 'Open', 'Resolved', 'Closed'
    related_entity_type = Column(String(32), nullable=False)
    related_entity_number = Column(String(64), nullable=False)


class DiscussionParticipant(Base):
    __tablename__ = "discussion_participants"

    id = Column(Integer, primary_key=True, index=True)
    discussion_id = Column(String(64), index=True, nullable=False)
    user_id = Column(String(64), nullable=False)
    name = Column(String(128), nullable=False)
    role = Column(String(64), nullable=False)


class DiscussionReply(Base):
    __tablename__ = "discussion_replies"

    id = Column(Integer, primary_key=True, index=True)
    discussion_id = Column(String(64), index=True, nullable=False)
    sender_id = Column(String(64), nullable=False)
    sender_name = Column(String(128), nullable=False)
    sender_role = Column(String(64), nullable=False)
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)


class SharedFile(Base):
    __tablename__ = "shared_files"

    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(String(64), unique=True, index=True, nullable=False)
    file_name = Column(String(255), nullable=False)
    file_type = Column(String(32), nullable=False) # 'PDF', 'Excel', 'Word', 'Image', 'ZIP', 'Other'
    file_size_bytes = Column(BigInteger, default=0)
    file_size_label = Column(String(32), default="0 KB")
    storage_url = Column(Text, nullable=False)
    uploaded_by_id = Column(String(64), nullable=False)
    uploaded_by_name = Column(String(128), nullable=False)
    uploaded_by_role = Column(String(64), nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    related_entity_type = Column(String(32), nullable=False)
    related_entity_number = Column(String(64), nullable=False)
    description = Column(Text, nullable=True)


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    log_id = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(String(64), nullable=False)
    user_name = Column(String(128), nullable=False)
    user_role = Column(String(64), nullable=False)
    action = Column(String(64), nullable=False)
    module_name = Column(String(64), nullable=False)
    related_entity_type = Column(String(32), nullable=True)
    related_entity_number = Column(String(64), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    ip_address = Column(String(45), default="127.0.0.1")
