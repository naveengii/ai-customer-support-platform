from fastapi import APIRouter,Depends
from app.schemas.auth import UserRegister, UserLogin, UserResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.auth import register_user, login_user

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserResponse)
async def register(data:UserRegister, db:AsyncSession=Depends(get_db)):
    return await register_user(db, data)

@router.post("/login")
async def login(data:UserLogin, db:AsyncSession=Depends(get_db)):
    return await login_user(db, data)