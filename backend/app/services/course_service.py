from sqlalchemy import select
from app.models import Course
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.common import owned
# 查看用户的所有课程
async def list_courses(db:AsyncSession,user_id:str):
    listc=(await db.scalars(select(Course).where(Course.user_id==user_id).order_by(Course.created_at.desc()))).all()
    return list(listc)    

async def create_course(db,user_id:str,title:str,description:str):
    course=Course(user_id=user_id,title=title,description=description)
    db.add(course)
    await db.commit()
    await db.refresh(course)
    return course

async def update_course(db,user_id:str,course_id: str,title:str,description:str):
    course=await owned(db,Course,course_id,user_id)
    course.title,course.description=title,description
    await db.commit()
    await db.refresh(course)
    return course

async def delete_course(db,user_id:str,course_id:str):
    course=await owned(db,Course,course_id,user_id)
    await db.delete(course)
    await db.commit()