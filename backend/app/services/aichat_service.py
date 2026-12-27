#  return aichat_service.aichat(data,user_id)

from app.utils import mimo


async def aichat(data,user_id:str):
    # if data.context:
    #     answer=await mimo.chz(data.question,data.history,data.context)
    # else:
    answer=await mimo.chz(data.question,data.history)
    return { "answer": answer}

async def ragaichat(data,user_id:str,contexts:str):
    answer=await mimo.chz(data.question,data.history,contexts)
    return { "answer": answer}
