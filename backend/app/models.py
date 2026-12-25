from datetime import UTC, datetime
import email
from uuid import uuid4
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, func, text
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

def new_id()->str:
    return str(uuid4())

class User(Base):
    __tablename__="users"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    username:Mapped[str]=mapped_column(String(32),unique=True,index=True)
    email:Mapped[str]=mapped_column(String(256),unique=True,index=True)
    display_name:Mapped[str]=mapped_column(String(32),default="",server_default="")
    password_hash:Mapped[str]=mapped_column(String(128))
    token_version:Mapped[int]=mapped_column(Integer,default=0, server_default="0")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("true"))
    created_at:Mapped[datetime]=mapped_column(DateTime,server_default=func.now())

class Course(Base):
    __tablename__="courses"
    id:Mapped[str]=mapped_column(String(36),primary_key=True,index=True,default=new_id)
    user_id:Mapped[str]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"),index=True)
    title:Mapped[str]=mapped_column(String(120))
    description:Mapped[str]=mapped_column(Text,default="",server_default="")
    created_at:Mapped[datetime]=mapped_column(DateTime,server_default=func.now())

class Document(Base):
    __tablename__="documents"
    id:Mapped[str]=mapped_column(String(36),primary_key=True,index=True,default=new_id)
    user_id:Mapped[str]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"),index=True)
    course_id:Mapped[str|None]=mapped_column(ForeignKey("courses.id",ondelete="SET NULL"),index=True)
    filename:Mapped[str]=mapped_column(String(36))
    file_path: Mapped[str] = mapped_column(String(160))
    file_size: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20), default="uploaded", server_default="uploaded")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class Note(Base):
    __tablename__="notes"
    id:Mapped[str]=mapped_column(String(36),primary_key=True,index=True,default=new_id)
    user_id:Mapped[str]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"),index=True)
    course_id:Mapped[str|None]=mapped_column(ForeignKey("courses.id",ondelete="SET NULL"),index=True)
    title:Mapped[str]=mapped_column(String(120))
    content:Mapped[str]=mapped_column(Text,default="",server_default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=lambda: datetime.now(UTC))
