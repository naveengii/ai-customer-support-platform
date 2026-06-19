from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends,APIRouter, WebSocket
from app.dependencies.auth import get_current_user
from app.core.database import get_db
from app.models.tables import User
from app.schemas.chat import ConversationCreate, MessageCreate
from app.services.chat import save_conversation, save_message, process_message
from uuid import UUID
from app.agent.graph import agent

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("/conversation")
async def create_conversation (data:ConversationCreate,db:AsyncSession=Depends(get_db),current_user:User=Depends(get_current_user)):
    user = await save_conversation(db,current_user.id,data.title)
    return user

@router.post("/conversation/{conversation_id}/messages")
async def add_messages(data:MessageCreate,conversation_id:UUID, db:AsyncSession=Depends(get_db), current_user:User=Depends(get_current_user)):
    user = await process_message(db, current_user, conversation_id, data.content)
    return {"ai_response":user}

@router.websocket("/conversation/{conversation_id}/ws")
async def websocket_chat(websocket:WebSocket,conversation_id:UUID,db:AsyncSession=Depends(get_db)):
    await websocket.accept()
    try: 
        while True:
            user_message = await websocket.receive_text()
            response = await process_message(db, None, conversation_id, user_message)
            await websocket.send_text(response)
    except Exception:
        await websocket.close()