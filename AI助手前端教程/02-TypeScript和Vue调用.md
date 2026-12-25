# 02　给 AiView.vue 补上 TS 变量和接口调用

下面是 [修改清单](./00-从这里开始.md) 的前四步，都写在 [AiView.vue](../frontend/views/AiView.vue) 现有的 `<script setup lang="ts">` 内。不要重复声明已有变量或新增第二个脚本标签。

### 1. 文件顶部，改两行导入，新增一行

**替换第 2 行**，在已有的 `nextTick, ref` 旁补上 `computed, onMounted`。

```ts
import { computed, nextTick, onMounted, ref } from 'vue'
```

**替换第 4 行**，补上获取课程和资料的 API。紧接着新增第二行类型导入。

```ts
import { chatApi, courseApi, documentApi, type ChatTurn } from '../src/services/api'
import type { Course, Document as StudyDocument } from '../src/types'
```

保留原来的 `ElMessage` 和 `errorMessage`。`StudyDocument` 是资料类型的别名。

### 2. 在第 11 行 `const panel = ...` 下面新增变量

放在 `scrollToBottom()` 之前。如果你已经写了 `selectedIds`，保留一份即可。

```ts
const courses = ref<Course[]>([])
const documents = ref<StudyDocument[]>([])
const courseId = ref('')
const selectedIds = ref<string[]>([])
```

前两个存下拉框里的所有选项，后两个存用户当前选中的 ID。它们要让模板和 `send()` 都能访问，所以放在函数外。

### 3. 在这四个变量下面新增加载和筛选逻辑

**新增**下面的代码，打开页面时获取课程和资料。现有 `scrollToBottom()` 保留在这段后面。

```ts
onMounted(async () => {
  try {
    const [courseRes, docRes] = await Promise.all([
      courseApi.list(),
      documentApi.list(),
    ])
    courses.value = courseRes.data
    documents.value = docRes.data
  } catch (error) {
    ElMessage.error(errorMessage(error))
  }
})
```

**接着新增** `visibleDocs`。选课时只显示该课程的文件。未选课程时显示全部符合条件的资料。

```ts
const visibleDocs = computed(() =>
  documents.value.filter(doc =>
    (!courseId.value || doc.course_id === courseId.value) &&
    /\.(md|txt)$/i.test(doc.filename) &&
    doc.file_size > 0 && doc.file_size <= 256 * 1024
  )
)
```

这里按现有 `rag.py` 的限制筛掉空文件、超过 256 KiB 的文件和非 TXT、MD 文件。后端负责检查 UTF-8 编码。

### 4. 在 `send()` 的 `try` 里，只替换第 29 行

找到原来的调用。

```ts
const response = await chatApi.ask(question, [], 'fast', history)
```

把第二个参数 `[]` 换成 `selectedIds.value`。

```ts
const response = await chatApi.ask(question, selectedIds.value, 'fast', history)
```

这样 `api.ts` 才能根据选中文件的数量切换请求地址。下一行 `turns.value.push(...)`、`catch` 和 `finally` 全部保留。

接下来只需按 [01](./01-下拉框和页面组件.md) 插入两个选择框。

## 可选项　切换文件后，保留旧消息但不发送旧历史

只在你需要自动隔离话题时加这三处。这样切换资料后，已经显示的消息仍能查看。

1. 在第 2 行的 Vue 导入中追加 `watch`。在 `const selectedIds = ...` 后新增以下代码。

```ts
const historyStart = ref(0)
watch([courseId, selectedIds], () => {
  historyStart.value = turns.value.length
}, { deep: true })
```

2. 在 `send()` 里找到 `const history = turns.value.slice(-3)`，替换成下面这一行。若也做了 [05 保存笔记](./05-保存回答到笔记.md)，继续保留那一节的 `.map(...)`。

```ts
const history = turns.value.slice(historyStart.value).slice(-3)
```

3. 在 `startOver()` 的 `turns.value = []` 后新增 `historyStart.value = 0`。否则新对话可能继续跳过开头几轮。

[回到修改清单](./00-从这里开始.md)
