from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends,APIRouter
from app.dependencies.auth import get_current_user
from app.core.database import get_db
from app.models.tables import User
from app.schemas.chat import ConversationCreate, MessageCreate
from app.services.chat import save_conversation, save_message
from uuid import UUID
from app.agent.graph import agent

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("/conversation")
async def create_conversation (data:ConversationCreate,db:AsyncSession=Depends(get_db),current_user:User=Depends(get_current_user)):
    user = await save_conversation(db,current_user.id,data.title)
    return user

@router.post("/conversation/{conversation_id}/messages")
async def add_messages(data:MessageCreate,conversation_id:UUID, db:AsyncSession=Depends(get_db), current_user:User=Depends(get_current_user)):
    result = await agent.ainvoke({
        "conversation_id":conversation_id,
        "user_message": data.content,
        "history" : [],
        "ai_response":"",
        "db": db
    })
    user = await save_message(db, conversation_id, data.role, data.content)
    return {"ai_response":result["ai_response"]}