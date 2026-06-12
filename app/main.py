from fastapi import FastAPI
from app.routers.auth import router as auth_router
from app.routers.chat import router as chat_router

app = FastAPI(
    title="AI Customer Support Platform",
    version="1.0.0"
)

app.include_router(auth_router)
app.include_router(chat_router)

@app.get("/health")
async def health():
    return {"status":"ok"}