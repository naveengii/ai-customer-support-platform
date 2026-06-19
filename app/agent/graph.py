from typing import TypedDict, List
from uuid import UUID
from sqlalchemy import select
from app.models.tables import Message, Ticket
from app.core.config import settings
from app.rag.documents import search_documents
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
import asyncio
from langgraph.graph import StateGraph, END

class AgentState(TypedDict):
    conversation_id : UUID
    user_message : str
    tenant_id : str
    history : List[dict]
    category : str
    chunks : list[str]
    decision : str
    ai_response : str
    db : object

client = ChatGroq(api_key=settings.GROQ_API_KEY, model="llama-3.1-8b-instant")

async def retrieve_context(state:AgentState)->dict:
    db = state["db"]
    conversation_id = state["conversation_id"]
    query = select(Message).where(Message.conversation_id==conversation_id)
    result = await db.execute(query)
    final = result.scalars().all()
    history = [{"role":f.role, "content":f.content} for f in final]
    return{"history":history}

async def classifier(state:AgentState)->dict:
    query = state["user_message"]
    decision = [
        SystemMessage(content="youre a classifier, based on user message identify the query in billing or technical or general or complaint. after confirm give only these four words . not more than that single word"),
        HumanMessage(content=query)
    ]
    response = await client.ainvoke(decision)
    final = response.content.strip()
    return{"category":final}

async def rag_search(state:AgentState)->dict:
    query = state["user_message"]
    tenant_id = state["tenant_id"]
    chunks = search_documents(tenant_id,query)
    return{"chunks":chunks}

async def decision_node(state:AgentState)->dict:
    chunks = state["chunks"]
    query = state["user_message"]
    message = [
        SystemMessage(content="youre a decision maker of comparing usermessage and chunks. give one word answer if its matches give 'answer' or give 'escalate'"),
        HumanMessage(content=f"query:{query}\n\n chunks:{chunks}")
    ]
    response = await client.ainvoke(message)
    final = response.content.strip().lower()
    return{"decision":final}

async def escalate(state:AgentState)->dict:
    db = state["db"]
    conversation_id = state["conversation_id"]
    message = Ticket(conversation_id=conversation_id, status="open")
    db.add(message)
    await db.commit()
    return{"ai_response":"your request has been escalated"}

async def generate_response(state:AgentState)->dict:
    message = [SystemMessage(content="you are a helpful customer support assistant")]
    message.extend([
        HumanMessage(content=h["content"]) if h["role"]=="user"
        else AIMessage(content=h["content"])
        for h in state["history"]
    ])
    message.append(HumanMessage(content=state["user_message"]))
    response = await client.ainvoke(message)
    return{"ai_response":response.content}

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
    graph.add_node("classifier",classifier)
    graph.add_node("rag_search",rag_search)
    graph.add_node("decision_node",decision_node)
    graph.add_node("escalate",escalate)
    graph.add_node("generate_response", generate_response)
    graph.add_node("save_response", save_response)

    graph.set_entry_point("retrieve_context")

    graph.add_edge("retrieve_context","classifier")
    graph.add_edge("classifier","rag_search")
    graph.add_edge("rag_search","decision_node")
    graph.add_conditional_edges(
        "decision_node",
        lambda state:state["decision"],
        {
            "answer":"generate_response",
            "escalate":"escalate"
        }
    )
    graph.add_edge("escalate","save_response")
    graph.add_edge("generate_response","save_response")
    graph.add_edge("save_response",END)

    return graph.compile()

agent = build_graph()