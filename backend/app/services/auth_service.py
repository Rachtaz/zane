from sqlalchemy.exc import IntegrityError

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.errors import BusinessError
from app.models import User
from app.utils.auth import hash_password, token_pair, verify_password

# class User(Base):
#     __tablename__="users"
#     id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
#     username:Mapped[str]=mapped_column(String(32),unique=True,index=True)
#     email:Mapped[str]=mapped_column(String(256),unique=True,index=True)
#     display_name:Mapped[str]=mapped_column(String(32),default="",server_default="")
#     password_hash:Mapped[str]=mapped_column(String(128))
#     token_version:Mapped[int]=mapped_column(Integer,default=0, server_default="0")
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("true"))
#     created_at:Mapped[datetime]=mapped_column(DateTime,server_default=func.now())

async def register_user(db:AsyncSession,username:str,email:str,password:str)-> User:
    user=User(username=username.lower(),email=email.lower(),password_hash=await hash_password(password))
    db.add(user)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise BusinessError("用户名或邮箱已被注册", 409) from None
    await db.refresh(user)
    return user

async def login_user(db:AsyncSession,username:str,password:str)->dict:
    user=await db.scalar(select(User).where(User.username==username.strip().lower()))
    if not user or not user.is_active or not await verify_password(password,user.password_hash):
        raise BusinessError("用户名或密码错误", 401) from None
    return token_pair(user)

