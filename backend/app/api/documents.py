from ast import Return
from datetime import datetime
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends, UploadFile,File,Form
from pydantic import BaseModel, ConfigDict
from app import dependencies
from app.database import get_db
from app.dependencies import get_current_user
from app.services import document_service
from app.models import User

router = APIRouter(prefix="/documents", tags=["资料"])

class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    course_id: str | None
    filename: str
    file_size: int
    status: str
    created_at: datetime


# db:AsyncSession,user_id:str,course_id:str|None
@router.get("",response_model=List[DocumentOut])
async def list_document(user:User=Depends(get_current_user),course_id:str|None=None,db:AsyncSession=Depends(get_db)):
    return await document_service.list_documents(db,user.id,course_id)
    
# upload_document(db:AsyncSession,user_id:str,filename:str,content:bytes,course_id:str|None):
@router.post("/upload")
async def upload_document(file:UploadFile=File(...),course_id:str|None=Form(None),user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    return await document_service.upload_document(db,user.id,file.filename,await file.read(),course_id)

# async def delete_document(db:AsyncSession,user_id:str,document_id:str):
#   remove: (id: string) => http.delete(`/documents/${id}`),
@router.delete("/{documentid}")
async def delect(documentid:str,user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    return await document_service.delete_document(db,user.id,documentid)



    