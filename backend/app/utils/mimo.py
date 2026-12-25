from openai import AsyncOpenAI
from app.config import settings
from app.agent import study_prompt
# async def aichat(data,user:User):
#     mimo.chz(data.question,data.history)



client = AsyncOpenAI(
    api_key=settings.mimo_api_key,
    base_url="https://api.xiaomimimo.com/v1"
)
async def chz(question,history,context:str=""):
    completion = await client.chat.completions.create(
    model="mimo-v2.6-pro",
    # messages=[
    #     {
    #         "role": "system",
    #         "content": "你是一名专业的AI学习助手。请遵守以下要求：1. 使用中文回答。2. 使用通俗易懂的语言解释知识点。3. 遇到编程问题时提供代码示例。4. 使用Markdown格式回答。5. 不确定的内容不要编造。6.不要输出带格式的内容"
    #     },
    #     {
    #         "role": "user",
    #         "content": f"之前问过的{history}新问的问题{question}"
    #     }
    # ],

    messages=study_prompt.build_messages(question,history,context),
    max_completion_tokens=1024,
    temperature=1.0,
    top_p=0.95,
    stream=False,
    stop=None,
    frequency_penalty=0,
    presence_penalty=0  
    )
    return completion.choices[0].message.content
