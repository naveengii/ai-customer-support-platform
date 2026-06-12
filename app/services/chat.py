from sqlalchemy.ext.asyncio import AsyncSession
from app.models.tables import Conversation, Message
from uuid import UUID

async def save_conversation(db:AsyncSession, user_id:UUID, title:str):
    new_conversation = Conversation(user_id=user_id, title=title)
    db.add(new_conversation)
    await db.commit()
    await db.refresh(new_conversation)
    return new_conversation

async def save_message(db:AsyncSession, conversation_id:UUID, role:str, content:str):
    message = Message(conversation_id=conversation_id,role=role, content=content)
    db.add(message)
    await db.commit()
    await db.refresh(message)
    return message