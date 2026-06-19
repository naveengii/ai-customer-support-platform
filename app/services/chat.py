from sqlalchemy.ext.asyncio import AsyncSession
from app.models.tables import Conversation, Message, User
from app.agent.graph import agent
from app.core.redis import get_cached_response, set_cached_response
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

async def process_message(db:AsyncSession, user:User, conversation_id:UUID, user_message:str):
    cache_key = f"{str(user.id)}:{user_message}"
    cached = await get_cached_response(cache_key)
    if cached:
        return cached.decode("utf-8")
    await save_message(db, conversation_id, "user", user_message)
    result = await agent.ainvoke({
        "conversation_id":conversation_id,
        "user_message":user_message,
        "tenant_id":str(user.id),
        "history":[],
        "category":"",
        "chunks":[],
        "decision":"",
        "ai_response":"",
        "db":db
    })
    response = result["ai_response"]
    await set_cached_response(cache_key, response)
    return response