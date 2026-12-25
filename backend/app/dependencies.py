# 检验jwt合法性

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi.security import OAuth2PasswordBearer

from app.database import get_db
from app.errors import BusinessError
from app.models import User
from app.utils.auth import decode_token


oauth=OAuth2PasswordBearer(tokenUrl="/api/auth/login")

#这是验证token和数据库里的一致性
async def user_from_token(db:AsyncSession,token:str,kind:str):
    claims=decode_token(token,kind)
    user=await db.get(User,claims["sub"])
    if not user or not user.is_active or user.token_version !=claims["ver"]:
        raise BusinessError("登录状态已失效，请重新登录", 401)
    return user

#去请求头拿token
# 这个可以让系统去验证jwt
async def get_current_user(token: str =Depends(oauth),db:AsyncSession=Depends(get_db)):
    return await user_from_token(db,token,"access")

