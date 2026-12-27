
from sqlite3 import dbapi2
from unittest import async_case
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Body,Depends
from app.database import get_db
from app.models import User
from app.services import note_service
from app.dependencies import get_current_user


router = APIRouter(prefix="/notes", tags=["资料"])


class NoteIn(BaseModel):
    title:str
    course_id:str| None=None
    content:str 

class Noteappend(BaseModel):
    id:str
    content:str

class NoteSave(BaseModel):
    title: str
    content: str
    course_id:str|None=None 

@router.get("")
async def listnote(course_id:str|None=None,db:AsyncSession=Depends(get_db),user:User=Depends(get_current_user)):
    return await note_service.listnote(course_id,db,user.id)
    
    


@router.post("")
async def creatnote(data:NoteIn,db:AsyncSession=Depends(get_db),user:User=Depends(get_current_user)):
    return await note_service.creatnote(data.title,data.course_id,data.content,db,user.id)

@router.delete("/{id}")
async def deletenote(id:str,db:AsyncSession=Depends(get_db),user:User=Depends(get_current_user)):
    return await note_service.deletenote(id,db,user.id)

@router.post("/append")
async def appendnote(data:Noteappend,db:AsyncSession=Depends(get_db),user:User=Depends(get_current_user)):
    return await note_service.appendnote(data.id,data.content,db,user.id)

# update: (id: string, data: NoteSave) => http.put<Note>(`/notes/${id}`, data),
# export interface NoteSave { title: string; content: string; course_id: string | null }
@router.patch("/{id}")
async def updatanote(id:str,content:str=Body(...,embed=True),db:AsyncSession=Depends(get_db),user:User=Depends(get_current_user)):
    return await note_service.updatenote(id,content,db,user.id)