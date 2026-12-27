from os import path
from typing import Literal

from fastapi import APIRouter, Depends
from opentelemetry import context
from pydantic import BaseModel
from sqlalchemy import literal

from app.api import documents
from app.database import get_db
from app.dependencies import get_current_user
from app.models import Document, User
from app.services import aichat_service
from sqlalchemy.ext.asyncio import AsyncSession
from app.agent import rag,study_prompt
from app.services import document_service
from app.services.common import owned
router = APIRouter(prefix="/ai", tags=["ai聊天"])



# export const chatApi = {
#   ask: (
#     question: string,
#     document_ids: string[],
#     mode: 'fast',
#     history: ChatTurn[] = [],
#   ) => http.post<{ answer: string }>('/chat/ask', {
#     question, document_ids, mode, history,
#   }),
# }
class ChatTurn(BaseModel):
    question: str
    answer: str

class aiin(BaseModel):
    question:str
    document_ids:list[str]
    mode:Literal["fast"]
    history:list[ChatTurn]
    
@router.post("")
async def aichatpost(data:aiin,user:User=Depends(get_current_user)):
    return await aichat_service.aichat(data,user.id)


# async def owned(db:AsyncSession,model,resouce_id:str,user_id:str):
# def build_messages(question:str,history:list,context:str=""):
@router.post("/rag")
async def ragchatpost(data:aiin,user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    files = []
    for document_id in data.document_ids:
        ss = await owned(db, Document, document_id, user.id)
        path = document_service.stored_path(ss.file_path)
        files.append((path, ss.filename))
    ragreply=rag.retrieve(data.question,files)
    contexts=""
    for i in ragreply:
        contexts+=i.page_content+"\n"
    if not ragreply:
        return await aichat_service.aichat(data,user.id)
    prompts=study_prompt.build_messages(data.question,data.history,context=contexts)
   
    return await aichat_service.ragaichat(data,user.id,contexts)
