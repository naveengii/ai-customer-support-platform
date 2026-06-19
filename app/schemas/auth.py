from pydantic import BaseModel, EmailStr
from uuid import UUID
from datetime import datetime

class UserRegister(BaseModel):
    email : EmailStr
    password : str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id : UUID
    email : EmailStr
    role : str
    is_active : bool
    created_at : datetime
    model_config = {"from_attributes":True}