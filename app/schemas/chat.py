from pydantic import BaseModel
from uuid import UUID
from enum import Enum
from datetime import datetime

class RoleEnum(str, Enum):
    user = "user"
    assistant = "assistant"

class ConversationCreate(BaseModel):
    title : str

class MessageCreate(BaseModel):
    content : str
    role : RoleEnum

class MessageResponse(BaseModel):
    id : UUID
    conversation_id : UUID
    role : RoleEnum
    content : str
    created_at : datetime
    model_config = {"from_attributes":True}
