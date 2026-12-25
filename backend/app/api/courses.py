from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, Response

from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.services import course_service


router=APIRouter(prefix="/courses",tags=["课程"])

class CourseIn(BaseModel):
    title:str=Field(default="",max_length=120)
    description:str=Field(default="",max_length=5000)
    @field_validator("title")
    @classmethod
    def nonblank(cls,value:str):
        if not value.strip():
            raise ValueError("标题不能为空白")
        return value

class CourseOut(BaseModel):
    # 可以接收orm对象
    model_config=ConfigDict(from_attributes=True)
    id:str
    title:str
    description:str
    created_at:datetime


@router.get("",response_model=List[CourseOut])
async def List_courses(db:AsyncSession=Depends(get_db),user:User=Depends(get_current_user)):
    return await course_service.list_courses(db,user.id)


# async def create_course(db,user_id:str,title:str,description:str):
@router.post("",response_model=CourseOut,status_code=201)
async def create_course(data:CourseIn,db:AsyncSession=Depends(get_db),user:User=Depends(get_current_user)):
    return await course_service.create_course(db,user.id,**data.model_dump())

# async def update_course(db,user_id:str,course_id: str,title:str,description:str):
@router.put("/{course_id}",response_model=CourseOut)
async def update_course(course_id:str,data:CourseIn,db:AsyncSession=Depends(get_db),user:User=Depends(get_current_user)):
    return await course_service.update_course(db,user.id,course_id,**data.model_dump())

# async def delete_course(db,user_id:str,course_id:str):
@router.delete("/{course_id}")
async def delete_course(course_id:str,db:AsyncSession=Depends(get_db),user:User=Depends(get_current_user)):
    await course_service.delete_course(db,user.id,course_id)
    return Response(status_code=204)

