# 在学习助手里做一个能连续追问的 AI 聊天页

**第一遍先做第 1～5 步。** 不用申请密钥，先让浏览器发出问题、收到模拟回答。第 6 步只换后端的回答逻辑，就能接上真实模型。

学完后，登录学习助手，点击侧栏的「AI 助手」，你可以这样连续提问。

> **你**　我在学 SQLAlchemy。请用一句话解释 `db.scalar()`。  
> **AI**　它执行查询，并取第一行的第一列。查询的是 ORM 实体时，你会得到一个实体对象。  
> **你**　那它和刚才那个方法的复数形式有什么区别？  
> **AI**　`db.scalars()` 给你一组标量结果，可以用 `.all()` 取出全部。

第二次提问没有写出方法名。模型能理解“刚才那个方法”，靠的是我们把上一轮问答也发给了它。

这版默认使用普通问答，每次等整条回复生成后再显示。页面保留当前对话，每次最多附带最近 3 轮。**刷新或离开聊天页会清空记录**，暂时不建聊天表，也不读取你的笔记和上传文件。原来的登录功能仍然需要 PostgreSQL。

## 先看懂一条消息怎么走

```text
在 ChatView.vue 输入问题，点击「发送」
  ↓ send() 调用 chatApi.ask()
frontend/src/services/api.ts 发出 POST /chat/ask
  ↓ http.ts 自动加上 /api 和登录凭证
浏览器请求 http://127.0.0.1:5174/api/chat/ask
  ↓ Vite 把 /api 请求转发到 8001
backend/app/api/chat.py 校验登录，接收 JSON
  ↓ await chat_service.ask_ai(...)
backend/app/services/chat_service.py 生成回答
  ↓ 返回 {"answer": "..."}
Vue 把 response.data.answer 显示在页面里
```

和你写笔记时一样，前端发一个普通对象，后端用 Pydantic 模型接收。这里没有文件上传，不用 `Form()` 或 `File()`。

| 操作 | 项目内的文件 | 你要做的事 |
|---|---|---|
| 新建 | `backend/app/services/chat_service.py` | 先写模拟回答，最后替换成模型调用 |
| 新建 | `backend/app/api/chat.py` | 定义请求体、返回值和登录校验 |
| 追加 | [backend/app/main.py](backend/app/main.py) | 注册聊天路由 |
| 局部替换 | [frontend/src/services/api.ts](frontend/src/services/api.ts) | 给已有的 `chatApi` 增加历史问答 |
| 新建 | `frontend/views/ChatView.vue` | 输入问题、显示回答、清空对话 |
| 追加 | [frontend/src/router.ts](frontend/src/router.ts) 和 [frontend/views/Layout.vue](frontend/views/Layout.vue) | 接入现有布局和菜单 |
| 第 6 步再改 | [backend/app/config.py](backend/app/config.py) 和 `backend/.env` | 让后端读取模型密钥 |

## 1. 先写一个不用花钱的模拟回答

新建 `backend/app/services/chat_service.py`，写入下面的完整代码。

```python
async def ask_ai(question: str, history: list[dict[str, str]]) -> str:
    return f"模拟回复：收到「{question}」，已带上 {len(history)} 轮历史。"
```

`question` 是这次的问题。`history` 只放之前已经回答成功的问答。第一次发送时它是空列表，第二次才会有一条记录。

先用这两行的好处是，页面只要显示“模拟回复”，就能确认浏览器、路由、登录校验和返回值已经连通。

## 2. 让 FastAPI 接收问题

新建 `backend/app/api/chat.py`，写入下面的完整代码。

```python
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field, field_validator

from app.dependencies import get_current_user
from app.models import User
from app.services import chat_service

router = APIRouter(prefix="/chat", tags=["AI 助手"])


class Turn(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    answer: str = Field(min_length=1, max_length=12000)


class ChatIn(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    history: list[Turn] = Field(default_factory=list, max_length=3)
    document_ids: list[str] = Field(default_factory=list, max_length=0)
    mode: Literal["fast"] = "fast"

    @field_validator("question", mode="before")
    @classmethod
    def trim_question(cls, value):
        return value.strip() if isinstance(value, str) else value


class ChatOut(BaseModel):
    answer: str


@router.post("/ask", response_model=ChatOut)
async def ask(data: ChatIn, user: User = Depends(get_current_user)):
    history = [turn.model_dump() for turn in data.history]
    answer = await chat_service.ask_ai(data.question, history)
    return ChatOut(answer=answer)
```

### 这里的参数从哪里来？

| 写法 | 你可以怎么理解 |
|---|---|
| `data: ChatIn` | FastAPI 把 JSON 请求体转成一个对象。形参叫 `data`，前端无需再套一层 `data` |
| `user: User = Depends(get_current_user)` | 复用登录校验，前端不用提交用户 ID |
| `Field(default_factory=list)` | 没有传这个字段时，给本次请求一个新的空列表 |
| `turn.model_dump()` | 把一轮问答从 Pydantic 对象转成普通字典 |
| `return ChatOut(answer=answer)` | 前端拿到的 JSON 中有一个名为 `answer` 的字段 |

项目原来的 `chatApi` 已经有 `document_ids` 和 `mode`。目前只允许空资料列表和 `fast`，这样选择了尚未实现的功能就会得到明确的 422。以后实现资料检索和深度研究后再放开限制。

### 把聊天路由接到主程序

打开 [backend/app/main.py](backend/app/main.py)，在其他路由的导入下面加一行。

```python
from app.api.chat import router as chat_router
```

在文件末尾，和其他 `include_router` 放在一起。

```python
app.include_router(chat_router, prefix="/api")
```

最终路径由三段拼起来，`/api` 来自 `main.py`，`/chat` 来自 `APIRouter`，`/ask` 来自 `@router.post`。

**第一个检查点**　保存文件。从项目根目录打开 VS Code，选择「Python 调试程序: FastAPI」按 F5。已经在调试就按 Ctrl + Shift + F5。打开 [后端接口文档](http://127.0.0.1:8001/docs)，搜索 `POST /api/chat/ask`。看不到这条路由时，先核对导入和注册，暂时不用查 Vue。

## 3. 复用你已经写好的 chatApi

打开 [frontend/src/services/api.ts](frontend/src/services/api.ts)，找到文件末尾的 `export const chatApi = ...`，**只替换原来的 chatApi 那一段**。保留文件开头的 `import http from './http'` 和课程、资料、笔记接口。

```ts
export interface ChatTurn {
  question: string
  answer: string
}

export const chatApi = {
  ask: (
    question: string,
    document_ids: string[],
    mode: 'fast',
    history: ChatTurn[] = [],
  ) => http.post<{ answer: string }>('/chat/ask', {
    question, document_ids, mode, history,
  }),
}
```

这里保留原来前三个参数的位置，增加第 4 个参数 `history`。旧版预留的 `deep_research` 先从类型中去掉。等后端支持后再加回来。

例如，执行 `chatApi.ask('什么是 await？', [], 'fast')` 时，请求体如下。

```json
{
  "question": "什么是 await？",
  "document_ids": [],
  "mode": "fast",
  "history": []
}
```

`http.post<{ answer: string }>` 中尖括号里的内容给 TypeScript 提供返回值提示。真正发出去的是路径后面的对象。[http.ts](frontend/src/services/http.ts) 已经配置了 `baseURL: '/api'`，所以这里只写 `'/chat/ask'`。

## 4. 写一个能输入、追问和清空的聊天页面

新建 `frontend/views/ChatView.vue`，和 `NotesView.vue` 放在同一个文件夹。下面是完整文件。

```vue
<script setup lang="ts">
import { nextTick, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { chatApi, type ChatTurn } from '../src/services/api'
import { errorMessage } from '../src/services/http'

const draft = ref('')
const turns = ref<ChatTurn[]>([])
const pending = ref('')
const busy = ref(false)
const panel = ref<HTMLDivElement | null>(null)

async function scrollToBottom() {
  await nextTick()
  if (panel.value) panel.value.scrollTop = panel.value.scrollHeight
}

async function send() {
  const question = draft.value.trim()
  if (!question || busy.value) return

  const history = turns.value.slice(-3)
  busy.value = true
  pending.value = question
  draft.value = ''
  await scrollToBottom()

  try {
    const response = await chatApi.ask(question, [], 'fast', history)
    turns.value.push({ question, answer: response.data.answer })
  } catch (error) {
    draft.value = question
    ElMessage.error(errorMessage(error))
  } finally {
    pending.value = ''
    busy.value = false
    await scrollToBottom()
  }
}

function startOver() {
  if (busy.value) return
  turns.value = []
  draft.value = ''
}
</script>

<template>
  <section class="mx-auto max-w-3xl">
    <header class="mb-4 flex items-center justify-between">
      <h2 class="text-2xl font-semibold">AI 助手</h2>
      <el-button :disabled="busy" @click="startOver">新对话</el-button>
    </header>

    <el-card shadow="never">
      <div ref="panel" class="h-[50vh] overflow-y-auto pr-2" role="log">
        <div v-if="!turns.length && !pending" class="py-12 text-center">
          <p class="mb-3 text-lg">今天想弄懂什么？</p>
          <el-button plain @click="draft = '举例说明 Python 中 await 的作用'">
            试试问一个 Python 问题
          </el-button>
        </div>

        <article v-for="(turn, index) in turns" :key="index" class="mb-6">
          <p class="ml-auto w-fit max-w-[85%] whitespace-pre-wrap break-words rounded-xl bg-blue-50 p-3">{{ turn.question }}</p>
          <p class="mt-3 text-sm font-semibold text-blue-700">AI 助手</p>
          <p class="mt-1 whitespace-pre-wrap break-words leading-7">{{ turn.answer }}</p>
        </article>

        <div v-if="busy">
          <p class="ml-auto w-fit max-w-[85%] whitespace-pre-wrap break-words rounded-xl bg-blue-50 p-3">{{ pending }}</p>
          <p class="mt-3 text-gray-500">正在回答…</p>
        </div>
      </div>

      <el-input
        v-model="draft"
        type="textarea"
        :rows="3"
        :disabled="busy"
        maxlength="2000"
        show-word-limit
        placeholder="输入问题，Ctrl + Enter 发送"
        @keydown.ctrl.enter.prevent="send"
      />
      <div class="mt-3 flex items-center justify-between gap-3">
        <small class="text-gray-500">仅保留本页对话，追问时附带最近 3 轮。</small>
        <el-button type="primary" :loading="busy" :disabled="!draft.trim()" @click="send">
          发送
        </el-button>
      </div>
    </el-card>
  </section>
</template>
```

### 读懂 send() 就能理解多轮聊天

1. `draft` 存输入框里的文字。`trim()` 去掉首尾空白，`busy` 防止连点两次。
2. `turns.value.slice(-3)` 复制最近 3 轮已完成的问答。新问题单独放进 `question`，避免模型收到两次。
3. `pending` 先把本次问题显示到页面。收到回答后，`push()` 才把这一整轮放进 `turns`。
4. 请求失败时，把问题放回输入框。用户可以修改后重试，失败请求不会混入历史。
5. 这里用 `{{ turn.answer }}` 显示纯文本，`whitespace-pre-wrap` 保留换行。模型回答中的 HTML 会作为文字显示。

## 5. 加上菜单，完成第一次对话

打开 [frontend/src/router.ts](frontend/src/router.ts)，在其他页面导入的下面加上这一行。

```ts
import ChatView from '../views/ChatView.vue'
```

找到 `component: Layout` 所在的路由。你的 `children` 目前挤在一行，可以把 **`children: [` 到对应的 `]`** 替换成下面这段。保留外面的路由对象和 `router.beforeEach`。

```ts
children: [
  { path: '/DashboardView', component: DashboardView },
  { path: 'courses', component: CoursesView },
  { path: 'documents', component: DocumentsView },
  { path: 'notes', component: NotesView },
  { path: 'chat', component: ChatView },
  { path: 'profile', component: ProfileView },
]
```

打开 [frontend/views/Layout.vue](frontend/views/Layout.vue)，在「笔记」那行下面、`</el-menu>` 之前加上菜单项。

```vue
<el-menu-item index="/chat">AI 助手</el-menu-item>
```

`/chat` 是浏览器页面地址，`/api/chat/ask` 是发送问题的接口。把页面放到 `Layout` 的子路由里，切换到聊天页时还能看到左侧菜单和顶部用户名。

### 现在可以打开页面了

如果 Vite 已经在运行，直接打开页面。否则在项目根目录另开一个 PowerShell 终端，运行下面两行。

```powershell
Set-Location .\frontend
npm.cmd run dev
```

1. 确认后端终端显示 `Application startup complete`，打开 [登录页](http://127.0.0.1:5174/login)，用项目账号登录。
2. 点击「AI 助手」。如果登录后停在空白首页，直接打开 [聊天页](http://127.0.0.1:5174/chat)。当前路由没有给 `/` 配置默认子页面。
3. 输入“什么是 await？”，点发送。应看到“模拟回复：收到「什么是 await？」，已带上 0 轮历史。”
4. 再发送“举个例子”，应显示 1 轮历史。点击「新对话」后再发一次，应重新显示 0 轮。

**第二个检查点**　按 F12，打开「网络」，筛选 `ask`。点击第二次请求，在「负载 / Payload」中找 `history[0].question`，它应当是第一句。在「响应 / Response」中找 `answer`。两处都对就可以换真实模型了。

## 6. 让 DeepSeek 生成真实回答

这里以 DeepSeek 为例。项目的 `backend/requirements.txt` 已有 `httpx`，现有虚拟环境也已经安装，可以直接向模型发送异步 HTTP 请求。

**费用和隐私**　接入后，问题和最近最多 3 轮问答会发送给 DeepSeek，调用可能产生费用。先用普通学习问题测试，别输入密码、令牌或敏感资料。从模拟模式切换后，记得点一次「新对话」，避免把模拟回答带给模型。

### 6.1 让后端读到密钥

在 [DeepSeek 开放平台](https://platform.deepseek.com/api_keys) 创建 API Key，确认账户具备可用额度。在 **`backend/.env`** 末尾加一行，把占位内容换成自己的密钥。保留原来的数据库和 JWT 配置。

```dotenv
DEEPSEEK_API_KEY=在这里填入自己的密钥
```

你的项目根目录也有一个 `.env`。当前 `config.py` 指向 `BACKEND_DIR / ".env"`，所以这一步要编辑的是 `backend` 文件夹里的那份。密钥只放在后端，不要写入 Vue、`VITE_*` 变量、聊天消息或截图。

在 [backend/app/config.py](backend/app/config.py) 的 `class Settings(BaseSettings):` 内，和 `database_url` 同级，增加以下两行。注意保留四个空格的缩进。

```python
    deepseek_api_key: str = ""
    deepseek_model: str = "deepseek-flash"
```

浏览器发给 FastAPI 的登录令牌用来确认“谁在使用学习助手”。FastAPI 发给 DeepSeek 的密钥用来确认“哪个开发者账号在调用模型”。两者各自使用，别把浏览器的请求头直接转发给模型。

### 6.2 替换模拟回答

把第 1 步的 `backend/app/services/chat_service.py` **整个文件替换** 成下面的内容。接口函数的参数保持一致，前端和 `chat.py` 都不用重写。

```python
import httpx

from app.config import settings
from app.errors import BusinessError

CHAT_URL = "https://api.deepseek.com/chat/completions"


async def ask_ai(question: str, history: list[dict[str, str]]) -> str:
    key = settings.deepseek_api_key.strip()
    if not key:
        raise BusinessError("后端还没有配置 DEEPSEEK_API_KEY", 503)

    messages = [
        {"role": "system", "content": "你是学习助手。请用中文回答，先讲结论，再举一个简短的例子。"}
    ]
    for turn in history:
        messages.append({"role": "user", "content": turn["question"]})
        messages.append({"role": "assistant", "content": turn["answer"]})
    messages.append({"role": "user", "content": question})

    payload = {
        "model": settings.deepseek_model,
        "messages": messages,
        "thinking": {"type": "disabled"},
        "stream": False,
        "max_tokens": 1024,
    }
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(60.0, connect=10.0)) as client:
            response = await client.post(
                CHAT_URL,
                headers={"Authorization": f"Bearer {key}"},
                json=payload,
            )
        response.raise_for_status()
    except httpx.TimeoutException as exc:
        raise BusinessError("AI 响应超时，请稍后重试", 504) from exc
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        if status == 429:
            raise BusinessError("AI 请求过于频繁，请稍后再试", 429) from exc
        if status == 401:
            raise BusinessError("模型平台拒绝了后端密钥，请检查配置", 502) from exc
        if status == 402:
            raise BusinessError("模型平台余额不足，请检查账户额度", 502) from exc
        raise BusinessError(f"模型平台返回 HTTP {status}", 502) from exc
    except httpx.RequestError as exc:
        raise BusinessError("后端无法连接模型平台，请检查网络", 502) from exc

    try:
        body = response.json()
        choice = body["choices"][0]
        answer = choice["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise BusinessError("模型响应格式异常", 502) from exc

    if not isinstance(answer, str) or not answer.strip():
        raise BusinessError("模型没有返回有效文字，请换个问法", 502)
    if choice.get("finish_reason") == "length":
        answer += "\n\n（回答达到长度上限，可以追问“请继续”。）"
    return answer.strip()
```

### 6.3 重点看懂两个地方

**第一处是 `messages` 的顺序。** 假设前面已经聊过一轮，第二次发送给模型的消息结构如下。

```json
[
  {"role": "system", "content": "你是学习助手。请用中文回答，先讲结论，再举一个简短的例子。"},
  {"role": "user", "content": "什么是 await？"},
  {"role": "assistant", "content": "await 会等待一个可等待对象完成。"},
  {"role": "user", "content": "结合我的笔记查询举个例子。"}
]
```

`system` 是后端给模型的行为说明，`user` 表示用户说的话，`assistant` 表示模型之前的回答。这里用最近 3 轮控制输入量，更早的内容虽然还显示在页面里，模型却没有收到。详见 [DeepSeek 多轮对话说明](https://api-docs.deepseek.com/zh-cn/guides/multi_round_chat/)。

**第二处是 `body["choices"][0]["message"]["content"]`。** `response.json()` 把模型返回的 JSON 转成 Python 数据。先取 `choices` 列表里的第一个候选回答，再取它的 `message` 对象，最后取正文 `content`。路由把正文包成 `{"answer": "..."}`，Vue 用 `response.data.answer` 读取。

本例选择非思考模式，`stream=False` 表示一次接收整条回答。`max_tokens` 控制生成量，和汉字数没有一一对应关系。模型名和参数可在 [首次调用 API](https://api-docs.deepseek.com/zh-cn/) 与 [对话接口参数](https://api-docs.deepseek.com/zh-cn/api/create-chat-completion/) 中核对。

### 6.4 验证一次真正的追问

保存并按 Ctrl + Shift + F5 重启后端。你当前的 F5 配置没有 `--reload`，而且 `Settings` 有缓存。只改 Python 或后端 `.env` 时，Vite 可以继续运行。

1. 在聊天页点「新对话」，发送“请记住我这次的练习代号是蓝鲸七号。只回复收到。”
2. 再发“我的练习代号是什么？”，观察它能否回答“蓝鲸七号”。
3. 打开 F12，在第二次请求的 `history` 里核对第一轮。再点「新对话」，确认下次请求的 `history` 回到 `[]`。

如果尚未申请密钥，保持第 1 步的模拟文件就可以练习前后端。切换为真实文件后，缺少密钥会得到 503，其他页面仍能使用。

## 7. 出错时，从请求一路查到代码

先看浏览器 F12 → 网络 → `ask`。同时记下请求方法、地址、状态码和响应中的 `detail`。截图时隐藏 `Authorization` 和密钥。

| 看到的现象 | 第一个要检查的地方 |
|---|---|
| 点发送后没有请求 | 看输入是否全是空格、`busy` 是否一直为真、控制台是否报错 |
| 页面空白或菜单没出现 | 确认 `ChatView.vue` 在 `frontend/views`，聊天路由位于 `Layout.children` 中，浏览器打开的是 `/chat` |
| 401 | 重新登录学习助手，检查浏览器请求是否带上本项目登录令牌 |
| 404 | 打开 `8001/docs` 核对 `POST /api/chat/ask`，检查是否重复拼接了 `/api` |
| 405 | 确认请求方法是 POST。直接在地址栏打开接口会发送 GET |
| 422 | 在响应中看 `detail[0].loc`。例如 `["body", "question"]` 指向请求体的提问字段。检查 `history` 最多 3 轮、`document_ids` 为空、`mode` 为 `fast` |
| 500 | 看后端终端最下面的异常类型，再往上找自己的 `backend/app` 文件和行号。若 Vite 提示连接被拒绝，检查 8001 是否已启动 |
| 502 / 503 / 504 / 429 | 先读 `detail`。本例将密钥、额度、网络和超时分别显示，模型平台的 401 会转换为 502，避免与学习助手的登录失败混淆 |
| 能回答但记不住上一句 | 看第二次请求是否有 `history`，然后核对后端 `messages` 是否按顺序加入了之前的回答 |

模型平台的状态码含义可以查 [DeepSeek 错误码](https://api-docs.deepseek.com/zh-cn/quick_start/error_codes/)。

### 练习用 F5 看一次数据怎么传递

| 断点打在哪一行 | 暂停时看什么 |
|---|---|
| `chat.py` 的 `history = [turn.model_dump() ...]` | 鼠标悬停到 `data`，展开 `question`、`history`。此时还没有执行这一行 |
| `chat_service.py` 的 `payload = {` | 在“监视”里看 `messages`，确认最后一项是新问题。不要展开密钥或完整请求头 |
| `chat.py` 的 `return ChatOut(answer=answer)` | 看 `answer` 的内容，确认模型回复已经传回路由 |

在函数体内部打断点。F10 执行当前行，F11 进入自己写的函数，F5 继续。遇到 422 时 FastAPI 会在运行路由函数前拦住请求，先看浏览器响应。

## 8. 做完这一版，再接你的笔记和资料

- **保存为笔记**。在回答旁边加按钮，把 `turn.question.slice(0, 120)` 作为标题、`turn.answer` 作为正文、`course_id: null` 交给现有的 `noteApi.create()`。
- **聊天记录**。要让刷新后还能继续聊，可以增加会话表和消息表。后端按当前用户校验会话归属，再从数据库取历史。当前页面传来的历史只用于对话上下文，不能当作身份或权限依据。
- **资料问答**。先选一份 TXT 或 Markdown 文件。后端核对资料归属后才读取内容，按问题找相关段落，向用户标明引用来源。仅发送 `document_ids` 不会让模型自动读到硬盘上的文件。
- **开放给其他人使用前**。给每个账号设置请求频率和用量额度，控制模型开销，避免把完整问答和密钥写入日志。

**完成标准**　你能独立说清楚两件事：第二次请求为什么带有上一轮回答，以及为什么前端能拿到 AI 的文字却看不到模型密钥。
