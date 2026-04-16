from pydantic import BaseModel, ConfigDict
from typing import Optional, Any
from datetime import datetime

class MessageWebhook(BaseModel):
    platform: str
    account_id: str
    sender_id: str
    sender_name: Optional[str] = "Unknown"
    message_text: str
    is_from_customer: bool = True
    timestamp: Optional[datetime] = None

class UnansweredMessageResponse(BaseModel):
    id: str
    platform: str
    account_id: str
    sender_name: Optional[str]
    sender_id: str
    last_message: str
    message_timestamp: datetime
    status: str
    priority_level: Optional[str]
    intent: Optional[str]
    suggested_reply: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
