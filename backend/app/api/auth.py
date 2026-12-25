



from datetime import datetime
import re
from unittest import async_case
from urllib import response
from fastapi.security import OAuth2, OAuth2PasswordRequestForm
from opentelemetry.trace import StatusCode
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator
from sqlalchemy import select
from app.database import get_db
from app.dependencies import get_current_user, user_from_token
from app.errors import BusinessError
from app.models import User
from app.services.auth_service import login_user, register_user
from app.dependencies import oauth
from app.utils.auth import hash_password, token_pair, verify_password

router=APIRouter(prefix="/auth",tags=["用户认证"])

class RegisterIn(BaseModel):
    username:str=Field(pattern=r"^[a-zA-Z0-9_]{3,32}$")
    email:EmailStr
    password:str=Field(min_length=8,max_length=64)
    confirm_password:str
    @field_validator("password")
    @classmethod
    def validate_passwords(cls,value:str)->str:
        if len(value.encode())>72 or len(value.encode())<8:
            raise ValueError("密码长度必须在8到72个字符之间")    
        return value
    @model_validator(mode="after")
    def passwords_match(self):
        if self.password!=self.confirm_password:
            raise ValueError("密码和确认密码不匹配")
        return self

class UserOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:str
    username:str
    email:EmailStr
    display_name:str
    created_at:datetime

class TokenOut(BaseModel):
    access_token:str
    refresh_token:str
    token_type:str="bearer"

class ProfileIn(BaseModel):
    display_name:str=Field(max_length=64)

class PasswordIn(BaseModel):
    old_password:str
    new_password:str=Field(min_length=8,max_length=64)
    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls,value:str)->str:
        return RegisterIn.validate_passwords(value)

# async def register_user(db:AsyncSession,username:str,email:str,password:str)-> User:
@router.post("/register",response_model=UserOut,status_code=201)
async def register(data:RegisterIn,db:AsyncSession=Depends(get_db)):
    return await register_user(db,data.username,data.email,data.password)

# async def login_user(db:AsyncSession,username:str,password:str)->dict:
@router.post("/login",response_model=TokenOut,status_code=201)
async def login(db:AsyncSession=Depends(get_db),form:OAuth2PasswordRequestForm=Depends()):
    return await login_user(db,form.username,form.password)

# async def user_from_token(db:AsyncSession,token:str,kind:str):
@router.post("/refresh",response_model=TokenOut)
async def refresh(db:AsyncSession=Depends(get_db),token:str=Depends(oauth)):
    user=await user_from_token(db,token,"refresh")
    return token_pair(user)

# async def get_current_user(token: str =Depends(oauth),db:AsyncSession=Depends(get_db)):
@router.get("/me",response_model=UserOut)
async def me(user:User=Depends(get_current_user)):
    return user

@router.put("/me")
async def update_me(data:ProfileIn,db:AsyncSession=Depends(get_db),user:User=Depends(get_current_user)):
    user.display_name=data.display_name.strip()
    await db.commit()
    await db.refresh(user)
    return user

@router.post("/logout")
async def logout(db:AsyncSession=Depends(get_db),user:User=Depends(get_current_user)):
    user.token_version+=1
    await db.commit()
    return Response(status_code=204)


# async def verify_password(password:str,stored:str):
@router.post("/password")
async def change_password(data:PasswordIn,db:AsyncSession=Depends(get_db),user:User=Depends(get_current_user)):
    # sqlpassword=await db.scalar(select(User.password_hash).where(User.id==user.id))
    # hasholdpassword=hash_password(data.old_password)
    if not await verify_password(data.old_password,user.password_hash):
        raise BusinessError("密码错了")
    user.password_hash=await hash_password(data.new_password)
    user.token_version+=1
    await db.commit()
    return Response(status_code=204)
 