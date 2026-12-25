#  return aichat_service.aichat(data,user)

from app.models import User
from app.utils import mimo


async def aichat(data,user:User):
    # if data.context:
    #     answer=await mimo.chz(data.question,data.history,data.context)
    # else:
    answer=await mimo.chz(data.question,data.history)
    return { "answer": answer}

async def ragaichat(data,user:User,contexts:str):
    answer=await mimo.chz(data.question,data.history,contexts)
    return { "answer": answer}
