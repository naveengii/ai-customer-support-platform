from typing import TypedDict, List
from uuid import UUID
from sqlalchemy import select
from app.models.tables import Message
from app.core.config import settings
from groq import Groq
import asyncio
from langgraph.graph import StateGraph, END

class AgentState(TypedDict):
    conversation_id : UUID
    user_message : str
    history : List[dict]
    ai_response : str
    db : object

client = Groq(api_key=settings.GROQ_API_KEY)

async def retrieve_context(state:AgentState)->dict:
    db = state['db']
    conversation_id = state['conversation_id']
    query = select(Message).where(Message.conversation_id==conversation_id)
    result = await db.execute(query)
    final = result.scalars().all()
    history = [{"role":f.role, "content":f.content} for f in final]
    return{"history":history}

async def generate_response(state:AgentState)->dict:
    message = [
        {"role":"system", "content":"youre a helpful customer support assistant"}
    ]
    message.extend(state["history"])
    message.append({"role":"user", "content":state["user_message"]})
    response = await asyncio.to_thread(
        client.chat.completions.create,
        model="llama-3.1-8b-instant",
        messages=message
    )
    ai_response = response.choices[0].message.content
    return{"ai_response":ai_response}

async def save_response(state:AgentState)->dict:
    db = state["db"]
    conversation_id = state["conversation_id"]
    response = state["ai_response"]
    message = Message(conversation_id=conversation_id, role="assistant", content=response)
    db.add(message)
    await db.commit()
    await db.refresh(message)
    return {"ai_response":response}

def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("retrieve_context", retrieve_context)
    graph.add_node("generate_response", generate_response)
    graph.add_node("save_response", save_response)

    graph.set_entry_point("retrieve_context")

    graph.add_edge("retrieve_context","generate_response")
    graph.add_edge("generate_response","save_response")
    graph.add_edge("save_response",END)

    return graph.compile()

agent = build_graph()