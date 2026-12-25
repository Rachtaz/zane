# 03　api.ts 已经改完，保持原样

[frontend/src/services/api.ts](../frontend/src/services/api.ts) 第 46～49 行已经根据资料数量选择接口。这几行是你文件里已有的逻辑，**不用再写一次**。

```ts
const url = document_ids.length > 0 ? '/ai/rag' : '/ai'
return http.post<{ answer: string }>(url, {
  question, document_ids, mode, history,
})
```

现在要改的是 [AiView.vue](../frontend/views/AiView.vue) 第 29 行 `chatApi.ask` 的第二个参数。把 `[]` 换成 `selectedIds.value` 即可。

```ts
const response = await chatApi.ask(question, selectedIds.value, 'fast', history)
```

页面的变量名是 `selectedIds`，它按位置传给 `ask` 的第二个形参 `document_ids`，最后以 `document_ids` 为键放进 JSON。`http.ts` 已经加上 `/api` 前缀和登录令牌。

| 现有函数 | 请求 | 什么时候用 |
|---|---|---|
| `courseApi.list()` | GET `/api/courses` | 页面打开时获取课程 |
| `documentApi.list()` | GET `/api/documents` | 获取资料后在页面筛选 |
| `chatApi.ask(...)` | POST `/api/ai` | 没选文件 |
| `chatApi.ask(...)` | POST `/api/ai/rag` | 选了至少一份文件 |
| `noteApi.create(...)` | POST `/api/notes` | 用户确认保存笔记 |

`auth.ts`、`http.ts`、`router.ts` 和 `Layout.vue` 都不需要改。

[回到修改清单](./00-从这里开始.md)
