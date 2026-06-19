from fastapi import FastAPI
from app.routers.auth import router as auth_router
from app.routers.chat import router as chat_router
from app.routers.file import router as file_router
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
import os
from app.core.config import settings

@asynccontextmanager
async def lifespan(app:FastAPI):
    os.environ["LANGCHAIN_TRACING_V2"] = settings.LANGCHAIN_TRACING_V2
    os.environ["LANGCHAIN_API_KEY"] = settings.LANGCHAIN_API_KEY
    os.environ["LANGCHAIN_PROJECT"] = settings.LANGCHAIN_PROJECT
    yield

app = FastAPI(
    title="AI Customer Support Platform",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(file_router)

@app.get("/health")
async def health():
    return {"status":"ok"}