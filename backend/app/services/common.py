from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.errors import BusinessError
from app.models import *

# 只给关系表用的验证课程资源存在
async def owned(db:AsyncSession,model,resouce_id:str,user_id:str):
    row=await db.scalar(select(model).where(model.id==resouce_id,model.user_id==user_id.id))
    if row is None:
        raise BusinessError("资源不存在",404)
    return row

# 验证课程id存在
async def check_course(db:AsyncSession,course_id:str|None,user_id:str)->None:
    if course_id:
        await owned(db,Course,course_id,user_id)
    
            