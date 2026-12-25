#   return note_service.creatnote(data.title,data.course_id,data.content,db,user)
from itertools import count
from math import e
from sqlalchemy import select, update
from tabnanny import check
from unittest import async_case

from fastapi import Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.errors import BusinessError


from app.api import note
from app.models import Note, User
from app.services.common import check_course, owned
async def creatnote(title:str,course_id:str|None,content:str,db:AsyncSession,user:User):
    note=Note(user_id=user.id,course_id=course_id,title=title,content=content)
    db.add(note)
    await db.commit()
    await db.refresh(note)
    return note

async def listnote(course_id:str,db:AsyncSession,user:User): 
    query=select(Note).where(Note.user_id==user.id)
    if course_id:
        await check_course(db,course_id,user.id)
        query=query.where(Note.course_id==course_id)
    return list((await db.scalars(query.order_by(Note.created_at.desc()))).all())

# async def owned(db:AsyncSession,model,resouce_id:str,user_id:str):
async def deletenote(id,db,user):
    query=await owned(db,Note,id,user)
    await db.delete(query)
    await db.commit()


# note_service.appendnote(data.id,data.content,db,user)

async def appendnote(id:str,content:str,db:AsyncSession,user:User):
    try:
        query=select(Note).where(Note.id==id,Note.user_id==user.id)
        a=await db.scalar(query)
        a.content+="\n"+content
        await db.commit()
    except:
        await db.rollback()
        raise BusinessError("更新错误",404)

async def updatenote(id:str,content:str,db:AsyncSession,user:User):
    try:
        query=select(Note).where(Note.id==id,Note.user_id==user.id)
        a=await db.scalar(query)
        a.content=content
        await db.commit()
    except:
        await db.rollback()
        raise BusinessError("更新错误",404)
    