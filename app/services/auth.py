from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.tables import User
from app.schemas.auth import UserRegister, UserLogin
from fastapi import HTTPException
from datetime import datetime, timezone, timedelta
from jose import jwt
from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)

def hash_password(password):
    return pwd_context.hash(password)
def verify_password(plain, hashed):
    return pwd_context.verify(plain,hashed)

def create_access_token(data:dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc)+timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, settings.ALGORITHM)

def create_refresh_token(data:dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc)+timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp":expire})
    return jwt.encode(to_encode,settings.REFRESH_SECRET_KEY, settings.ALGORITHM)

async def register_user(db:AsyncSession, data:UserRegister):
    result = await db.execute(select(User).where(User.email==data.email))
    existing_user = result.scalar_one_or_none()
    if existing_user:
        raise HTTPException(status_code=400, detail="email already registered")
    new_user = User(email=data.email, hashed_password=hash_password(data.password))
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

async def login_user(db:AsyncSession, data:UserLogin):
    result = await db.execute(select(User).where(User.email==data.email))
    user = result.scalar_one_or_none()
    if not user :
        raise HTTPException(status_code=404, detail="user not found")
    if not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="invalid credentials")
    token = create_access_token(data={"sub":str(user.id)})
    return{
        "access_token":token, 
        "refresh_token":create_refresh_token(data={"sub":str(user.id)}),
        "token_type":"bearer"
        }