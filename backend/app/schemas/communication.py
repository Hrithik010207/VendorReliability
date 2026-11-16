from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict


class MessageBase(BaseModel):
    conversation_id: str
    sender_id: str
    sender_name: str
    sender_role: str
    receiver_id: str
    receiver_name: str
    content: str
    related_entity_type: Optional[str] = None
    related_entity_number: Optional[str] = None


class MessageCreate(MessageBase):
    pass


class MessageOut(MessageBase):
    id: int
    timestamp: datetime
    read_status: bool
    model_config = ConfigDict(from_attributes=True)


class DiscussionParticipantBase(BaseModel):
    user_id: str
    name: str
    role: str


class DiscussionReplyBase(BaseModel):
    sender_id: str
    sender_name: str
    sender_role: str
    content: str


class DiscussionReplyCreate(DiscussionReplyBase):
    discussion_id: str


class DiscussionReplyOut(DiscussionReplyBase):
    id: int
    discussion_id: str
    timestamp: datetime
    model_config = ConfigDict(from_attributes=True)


class DiscussionBase(BaseModel):
    discussion_id: str
    title: str
    created_by_id: str
    created_by_name: str
    created_by_role: str
    related_entity_type: str
    related_entity_number: str
    status: Optional[str] = "Open"


class DiscussionCreate(DiscussionBase):
    participants: Optional[List[DiscussionParticipantBase]] = []
    initial_message: Optional[str] = None


class DiscussionOut(DiscussionBase):
    id: int
    created_at: datetime
    replies: List[DiscussionReplyOut] = []
    participants: List[DiscussionParticipantBase] = []
    model_config = ConfigDict(from_attributes=True)


class SharedFileBase(BaseModel):
    file_id: str
    file_name: str
    file_type: str
    file_size_bytes: int
    file_size_label: str
    storage_url: str
    uploaded_by_id: str
    uploaded_by_name: str
    uploaded_by_role: str
    related_entity_type: str
    related_entity_number: str
    description: Optional[str] = None


class SharedFileCreate(SharedFileBase):
    pass


class SharedFileOut(SharedFileBase):
    id: int
    uploaded_at: datetime
    model_config = ConfigDict(from_attributes=True)


class ActivityLogBase(BaseModel):
    log_id: str
    user_id: str
    user_name: str
    user_role: str
    action: str
    module_name: str
    related_entity_type: Optional[str] = None
    related_entity_number: Optional[str] = None
    ip_address: Optional[str] = "127.0.0.1"


class ActivityLogCreate(ActivityLogBase):
    pass


class ActivityLogOut(ActivityLogBase):
    id: int
    timestamp: datetime
    model_config = ConfigDict(from_attributes=True)
