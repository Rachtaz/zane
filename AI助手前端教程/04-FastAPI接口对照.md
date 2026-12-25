# 04　前端代码对应的 FastAPI 接口和服务层

这里只对照后端已有代码，不需要为了下拉框新增路由。`/api` 来自 [main.py](../backend/app/main.py)，`/ai` 来自 [aichat.py](../backend/app/api/aichat.py) 的 `APIRouter`。

## 1. 接口清单

| 方法和完整路径 | 接收位置 | 用途 |
|---|---|---|
| `GET /api/courses` | [courses.py](../backend/app/api/courses.py) 的 `List_courses` | 当前用户的课程列表 |
| `GET /api/documents` | [documents.py](../backend/app/api/documents.py) 的 `list_document` | 返回 ID、文件名、课程 ID、大小等，不含正文 |
| `POST /api/documents/upload` | 同文件的 `upload_document` | `file` 用 `File(...)`，`course_id` 用 `Form(None)` |
| `POST /api/ai` | [aichat.py](../backend/app/api/aichat.py) 的 `aichatpost` | 普通聊天 |
| `POST /api/ai/rag` | 同文件的 `ragchatpost` | 先检索用户选择的文件 |
| `POST /api/notes` | [note.py](../backend/app/api/note.py) 的 `creatnote` | 接收 `NoteIn`，新建笔记 |

### 四种传参对照

| 前端写法 | 数据在哪里 | FastAPI 怎么取 |
|---|---|---|
| `http.get('/documents', { params: { course_id: id } })` | URL 的 `?course_id=...` | `course_id: str \| None = None` |
| `http.post('/ai/rag', body)` | JSON 请求体 | `data: aiin`，再读 `data.document_ids` |
| `http.post('/documents/upload', form)` | FormData 表单 | `file: UploadFile = File(...)` 和 `course_id: str \| None = Form(None)` |
| `http.delete('/notes/' + id)` | URL 路径的一部分 | `@router.delete("/{id}")` 和参数 `id: str` |

`params` 是 Axios 配置名，不需要在 Python 里定义一个同名参数。JSON 中的字段要对应 Pydantic 模型，表单中的键要对应 `File` 或 `Form` 形参，路径占位符要对应函数参数。

## 2. 聊天请求体对应的 Python 类型

[backend/app/api/aichat.py](../backend/app/api/aichat.py) 已有以下模型。

```python
class ChatTurn(BaseModel):
    question: str
    answer: str

class aiin(BaseModel):
    question: str
    document_ids: list[str]
    mode: Literal["fast"]
    history: list[ChatTurn]
```

| [前端 send()](./02-TypeScript和Vue调用.md) | [api.ts 发出的 JSON 键](./03-前端API和Axios.md) | Python 取值 |
|---|---|---|
| `draft.value.trim()` | `question` | `data.question` |
| `selectedIds.value` | `document_ids` | `data.document_ids` |
| `'fast'` | `mode` | `data.mode` |
| `history` | `history` | `data.history`，每轮有 `turn.question` 和 `turn.answer` |

当前课程只筛选可选文件。后端根据文件 ID 和登录用户查资料，`course_id` 不需要作为聊天参数。`context` 由 RAG 产生。

## 3. API 层和服务层怎样衔接

在 [aichat.py](../backend/app/api/aichat.py) 找到 `ragchatpost`。下面是这段逻辑的精简写法，便于对照，保留现有「未命中转普通聊天」行为。当前接口已经能接收前端传来的 ID，这段不需要重复注册。

```python
@router.post("/rag")
async def ragchatpost(
    data: aiin,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    files = []
    for document_id in data.document_ids:
        doc = await owned(db, Document, document_id, user)
        path = document_service.stored_path(doc.file_path)
        files.append((path, doc.filename))

    ragreply = rag.retrieve(data.question, files)
    if not ragreply:
        return await aichat_service.aichat(data, user)

    contexts = "".join(doc.page_content + "\n" for doc in ragreply)
    return await aichat_service.ragaichat(data, user, contexts)
```

[aichat_service.py](../backend/app/services/aichat_service.py) 里两个函数最终都返回 `{"answer": answer}`。

```python
async def aichat(data, user: User):
    answer = await mimo.chz(data.question, data.history)
    return {"answer": answer}

async def ragaichat(data, user: User, contexts: str):
    answer = await mimo.chz(data.question, data.history, contexts)
    return {"answer": answer}
```

[mimo.py](../backend/app/utils/mimo.py) 中的 `messages=study_prompt.build_messages(question, history, context)` 会组装消息。原 API 层的 `prompts = ...` 没有被使用，因此精简写法省掉了这一行。前端收到的 `response.data.answer` 是最终的回答正文。

## 4. 保存笔记时多传一个课程字段

[NoteIn](../backend/app/api/note.py) 需要 `title`、`content` 和可选的 `course_id`。`noteApi.create` 把它们放在 JSON 请求体中。

```ts
await noteApi.create({
  title: note.title.trim(),
  content: note.content.trim(),
  course_id: note.course_id || null,
})
```

## 5. 为什么前端先查资料再筛课程

[documents.py](../backend/app/api/documents.py) 给 `list_documents` 传入的 `user_id.id` 是字符串。带课程查询时，[document_service.py](../backend/app/services/document_service.py) 会把这个值传给 `check_course`，而 [common.py](../backend/app/services/common.py) 的 `owned` 还会读取 `user_id.id`，可能触发字符串没有 `id` 属性的异常。页面先用 `documentApi.list()` 获取当前用户的资料，再在 `visibleDocs` 中筛选课程。

[文件清单](./00-从这里开始.md) · [下拉框](./01-下拉框和页面组件.md)
