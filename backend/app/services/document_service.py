import asyncio
import logging
from pathlib import Path

from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import UPLOAD_ROOT, settings
from app.errors import BusinessError
from app.models import Document
from app.services.common import check_course, owned
logger = logging.getLogger(__name__)
# 存文件的路径
def stored_path(relative:str) -> Path:
    path=(UPLOAD_ROOT/relative).resolve()
    if not path.is_relative_to(UPLOAD_ROOT):
        raise BusinessError("文件位置无效")
    return path




async def list_documents(db:AsyncSession,user_id:str,course_id:str|None):
    query=select(Document).where(Document.user_id==user_id)
    if course_id:
        await check_course(db,course_id,user_id)
        query=query.where(Document.course_id==course_id)
    return list((await db.scalars(query.order_by(Document.created_at.desc()))).all())


async def upload_document(db:AsyncSession,user_id:str,filename:str,content:bytes,course_id:str|None):
    await check_course(db,course_id,user_id)
    filename=Path(filename.replace("\\","/")).name[:255]
    extension=Path(filename).suffix.lower()
    if extension not in{".txt", ".md", ".pdf", ".docx", ".pptx"}:
        raise BusinessError("不支持这种后缀")
    if not content:
        raise BusinessError("没有内容")
    if len(content)>settings.max_file_size:
        raise BusinessError("文件太大")
    relative=f"{user_id.id}/{uuid4().hex}{extension}"
    path=stored_path(relative)
    ss=path.parent
    
    await asyncio.to_thread(path.parent.mkdir,parents=True,exist_ok=True)
    await asyncio.to_thread(path.write_bytes,content)
    doc=Document(user_id=user_id.id,course_id=course_id,filename=filename,file_path=relative,file_size=len(content))
    db.add(doc)
    try:
        await db.commit()
    except Exception:
        await db.rollback()
        await asyncio.to_thread(path.unlink,missing_ok=True)
        raise
    await db.refresh(doc)
    return doc

async def delete_document(db:AsyncSession,user_id:str,document_id:str):
    doc=await owned(db,Document,document_id,user_id)
    path=stored_path(doc.file_path)
    await db.delete(doc)
    await db.commit()
    try:
        await asyncio.to_thread(path.unlink,missing_ok=True)
    except OSError:
        logger.exception("Document row deleted but file cleanup failed")