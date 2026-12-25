# Vue 3 常用组件模板

在 VS Code 按 **Ctrl + Shift + V** 预览这份文档。想看看控件长什么样，可以双击同目录的 [Vue组件预览.html](Vue组件预览.html)，选左侧组件，直接试用或复制代码。预览页读取现有的 `frontend/node_modules`，不用启动后端。

**先试聊天输入框**　打开预览页，搜索 `elchat`，输入一段文字后按 Ctrl + Enter。这里使用本地模拟回复，接入真实模型见 [AI 聊天功能开发教程](AI聊天功能开发教程.md)。

## 快速插入

在 VS Code 中打开整个 `study-clean` 文件夹，右下角语言模式选 Vue。快捷模板保存在 [.vscode/vue-study.code-snippets](.vscode/vue-study.code-snippets)，只在这个工作区使用。

1. 在空白的 `.vue` 文件输入 `vpage`。按 Ctrl + 空格，在提示中选中模板，按 Enter 或 Tab 插入。按 Tab 切换填写位置。想直接试完整聊天页面，可以在空白文件输入 `vaichat`。
2. 在 `<script setup lang="ts">` 内输入 `elinputjs`，插入变量和导入。这个后缀表示脚本片段，代码使用 TypeScript。
3. 在 `<template>` 内输入 `elinput`，插入输入框和标题预览。两边共用 `title` 这个变量。
4. 如果 Ctrl + 空格被输入法占用，按 F1 搜索「插入代码片段」（Insert Snippet），按模板名称找。首次添加片段后仍没有提示，可执行「开发人员: 重新加载窗口」。

**在现有页面里添加多个控件时**，每个页面保留一个 `<script setup>` 和一个根 `<template>`。同一个 `ref` 只导入一次，例如把两个导入合并成 `import { ref, computed } from 'vue'`。变量重名时同时修改脚本里的定义和模板里的引用。预览页支持分别复制两部分。

## 读懂最常见的几种写法

| 写法 | 用途 | 例子 |
|---|---|---|
| `v-model` | 让输入控件和变量同步 | `v-model="title"` |
| `{{ }}` | 把变量显示成文字 | `{{ title }}` |
| `:` | 绑定变量或表达式 | `:rows="4"`、`:disabled="busy"` |
| `@` | 监听事件 | `@click="save"`、`@keyup.enter="search"` |
| `v-if` | 满足条件时才渲染 | `v-if="visible"` |
| `v-for` | 遍历一组数据 | `v-for="note in notes" :key="note.id"` |
| `class` | 设置布局和间距 | `class="flex items-center justify-between"` |
| `#header` | 填写组件提供的具名插槽 | 卡片标题、弹窗底部等 |

`const title = ref('')` 创建一个响应式变量。脚本里用 `title.value` 读取或修改，模板中直接写 `title`。调整宽度和间距时，把 Tailwind 类写进 `class`。有些组件的 `ref<...>` 写了多种类型，是为了兼容 Element Plus 的事件类型。例如 `ref<number | undefined>(30)` 允许数字框被清空。

项目的 `main.ts` 已全局注册 Element Plus，图标、`ElMessage` 等仍按示例导入。

## 模板目录

| 分类 | 模板和脚本快捷词 | 跳转 |
|---|---|---|
| 输入 | `elinput` · `elinputjs` | [普通输入框](#demo-1) |
| 输入 | `elpassword` · `elpasswordjs` | [密码框](#demo-2) |
| 输入 | `eltextarea` · `eltextareajs` | [多行文本框](#demo-3) |
| 输入 | `elsearch` · `elsearchjs` | [搜索框](#demo-4) |
| 输入 | `elnumber` · `elnumberjs` | [数字输入框](#demo-5) |
| 输入 | `eldate` · `eldatejs` | [日期选择器](#demo-6) |
| 输入 | `eltime` · `eltimejs` | [时间选择器](#demo-7) |
| 输入 | `elfile` · `elfilejs` | [文件选择框](#demo-8) |
| 选择 | `elselect` · `elselectjs` | [下拉单选](#demo-9) |
| 选择 | `elmulti` · `elmultijs` | [下拉多选](#demo-10) |
| 选择 | `elradio` · `elradiojs` | [单选按钮](#demo-11) |
| 选择 | `elcheck` · `elcheckjs` | [复选框](#demo-12) |
| 选择 | `elchecks` · `elchecksjs` | [复选框组](#demo-13) |
| 选择 | `elswitch` · `elswitchjs` | [开关](#demo-14) |
| 选择 | `elslider` · `elsliderjs` | [滑块](#demo-15) |
| 操作 | `elbutton` · `elbuttonjs` | [基础按钮](#demo-16) |
| 操作 | `eldelete` · `eldeletejs` | [删除图标与确认](#demo-17) |
| 操作 | `elloading` · `elloadingjs` | [加载按钮](#demo-18) |
| 操作 | `elmessage` · `elmessagejs` | [消息提示](#demo-19) |
| 操作 | `eldialog` · `eldialogjs` | [弹窗编辑](#demo-20) |
| 操作 | `eldrawer` · `eldrawerjs` | [侧边抽屉](#demo-21) |
| 操作 | `eltooltip` · `eltooltipjs` | [悬停提示](#demo-22) |
| 展示 | `elcard` · `elcardjs` | [卡片](#demo-23) |
| 展示 | `eltable` · `eltablejs` | [数据表格](#demo-24) |
| 展示 | `elpager` · `elpagerjs` | [分页列表](#demo-25) |
| 展示 | `eltabs` · `eltabsjs` | [标签页](#demo-26) |
| 展示 | `elcollapse` · `elcollapsejs` | [折叠面板](#demo-27) |
| 展示 | `eltag` · `eltagjs` | [可删除标签](#demo-28) |
| 展示 | `elprogress` · `elprogressjs` | [进度条](#demo-29) |
| 展示 | `elempty` · `elemptyjs` | [空状态](#demo-30) |
| 组合 | `elrow` · `elrowjs` | [标题与按钮两端对齐](#demo-31) |
| 组合 | `elform` · `elformjs` | [表单与校验](#demo-32) |
| 组合 | `elchat` · `elchatjs` | [AI 聊天输入区](#demo-33) |
| 组合 | `elpreview` · `elpreviewjs` | [正文实时预览](#demo-34) |

## 完整示例

以下每个代码块都可以单独放进一个空白的 `.vue` 文件。所有操作仅用于本地练习。关闭或刷新预览会还原示例数据，选择文件不会上传。

<a id="demo-1"></a>

### 1. 普通输入框

用 v-model 绑定变量。试着输入标题，再点右侧的清除按钮。

模板用 `elinput`，脚本用 `elinputjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const title = ref('')
</script>

<template>
  <el-input v-model="title" placeholder="请输入笔记标题" clearable />
  <p>当前标题：{{ title || '还没填写' }}</p>
</template>
```

<a id="demo-2"></a>

### 2. 密码框

show-password 会显示可切换的眼睛图标。练习时请用虚构的密码。

模板用 `elpassword`，脚本用 `elpasswordjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const password = ref('')
</script>

<template>
  <el-input
    v-model="password"
    type="password"
    placeholder="请输入练习密码"
    show-password
    autocomplete="off"
  />
</template>
```

<a id="demo-3"></a>

### 3. 多行文本框

rows 是初始行数。maxlength 限制字数，show-word-limit 显示计数。

模板用 `eltextarea`，脚本用 `eltextareajs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const content = ref('')
</script>

<template>
  <el-input
    v-model="content"
    type="textarea"
    :rows="5"
    maxlength="500"
    show-word-limit
    placeholder="写下今天的学习心得"
  />
</template>
```

<a id="demo-4"></a>

### 4. 搜索框

点击搜索或按回车都会调用 search()。这个示例只筛选本地数据。

模板用 `elsearch`，脚本用 `elsearchjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const keyword = ref('')
const courses = ['Python 基础', 'Vue 组件', 'Python 异步编程']
const results = ref([...courses])
const search = () => {
  const term = keyword.value.trim().toLowerCase()
  results.value = courses.filter(name => name.toLowerCase().includes(term))
}
</script>

<template>
  <form @submit.prevent="search">
    <el-input v-model="keyword" placeholder="试试 Python" clearable @clear="search">
      <template #append>
        <el-button native-type="submit">搜索</el-button>
      </template>
    </el-input>
  </form>
  <ul>
    <li v-for="name in results" :key="name">{{ name }}</li>
  </ul>
  <p v-if="!results.length">没有匹配的课程</p>
</template>
```

<a id="demo-5"></a>

### 5. 数字输入框

数字属性前面加冒号，限制范围和步长。

模板用 `elnumber`，脚本用 `elnumberjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const minutes = ref<number | undefined>(30)
</script>

<template>
  <el-input-number v-model="minutes" :min="5" :max="120" :step="5" />
  <span> 分钟</span>
</template>
```

<a id="demo-6"></a>

### 6. 日期选择器

value-format 决定变量中保存的格式。这里保存年月日字符串。

模板用 `eldate`，脚本用 `eldatejs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const deadline = ref('')
</script>

<template>
  <el-date-picker v-model="deadline" type="date"
    value-format="YYYY-MM-DD" placeholder="选择截止日期" />
  <p>截止日期：{{ deadline || '未设置' }}</p>
</template>
```

<a id="demo-7"></a>

### 7. 时间选择器

format 控制显示，value-format 决定传给后端的值。

模板用 `eltime`，脚本用 `eltimejs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const reminder = ref('19:30')
</script>

<template>
  <el-time-picker v-model="reminder" format="HH:mm" value-format="HH:mm"
    placeholder="选择提醒时间" />
  <p>提醒时间：{{ reminder || '未设置' }}</p>
</template>
```

<a id="demo-8"></a>

### 8. 文件选择框

选择文件后读取 File 对象。这里只显示文件信息，未上传任何文件。

模板用 `elfile`，脚本用 `elfilejs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const selected = ref<File | null>(null)
const pickFile = (event: Event) => {
  const input = event.target as HTMLInputElement
  selected.value = input.files?.[0] ?? null
}
</script>

<template>
  <input type="file" accept=".txt,.md,.pdf,.docx,.pptx" @change="pickFile" />
  <p v-if="selected">{{ selected.name }} · {{ selected.size }} 字节</p>
</template>
```

<a id="demo-9"></a>

### 9. 下拉单选

label 决定用户看见的文字，value 决定实际保存的值。

模板用 `elselect`，脚本用 `elselectjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const courseId = ref('')
const courses = [
  { id: 'c1', title: 'Python 基础' },
  { id: 'c2', title: 'Vue 组件' },
]
</script>

<template>
  <el-select v-model="courseId" placeholder="请选择所属课程" clearable>
    <el-option v-for="item in courses" :key="item.id"
      :label="item.title" :value="item.id" />
  </el-select>
  <p>课程 ID：{{ courseId || '未选择' }}</p>
</template>
```

<a id="demo-10"></a>

### 10. 下拉多选

多选使用数组。以后引用多份资料时，可以把这个数组作为 document_ids 传给后端。

模板用 `elmulti`，脚本用 `elmultijs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const documentIds = ref<string[]>([])
const files = [
  { id: 'd1', name: '第一章.pdf' },
  { id: 'd2', name: '课堂笔记.md' },
  { id: 'd3', name: '练习题.txt' },
]
</script>

<template>
  <el-select v-model="documentIds" multiple clearable placeholder="选择资料">
    <el-option v-for="file in files" :key="file.id"
      :label="file.name" :value="file.id" />
  </el-select>
  <p>已选 ID：{{ documentIds.join(', ') || '无' }}</p>
</template>
```

<a id="demo-11"></a>

### 11. 单选按钮

多个选项共用一个变量，点击后只会选中一个。

模板用 `elradio`，脚本用 `elradiojs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const level = ref<string | number | boolean | undefined>('basic')
</script>

<template>
  <el-radio-group v-model="level">
    <el-radio value="basic">基础</el-radio>
    <el-radio value="advanced">进阶</el-radio>
  </el-radio-group>
  <p>当前难度：{{ level }}</p>
</template>
```

<a id="demo-12"></a>

### 12. 复选框

单个复选框通常绑定布尔值。这里用它控制按钮能否点击。

模板用 `elcheck`，脚本用 `elcheckjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const agreed = ref<boolean | string | number>(false)
</script>

<template>
  <el-checkbox v-model="agreed">我已检查内容</el-checkbox>
  <el-button type="primary" :disabled="!agreed" @click="agreed = false">
    确认并重置
  </el-button>
</template>
```

<a id="demo-13"></a>

### 13. 复选框组

同一组复选框使用数组保存所有被选中的值。

模板用 `elchecks`，脚本用 `elchecksjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const topics = ref<(string | number)[]>(['vue'])
</script>

<template>
  <el-checkbox-group v-model="topics">
    <el-checkbox value="vue">Vue</el-checkbox>
    <el-checkbox value="python">Python</el-checkbox>
    <el-checkbox value="sql">SQL</el-checkbox>
  </el-checkbox-group>
  <p>选中了 {{ topics.length }} 项</p>
</template>
```

<a id="demo-14"></a>

### 14. 开关

开关默认绑定 true 或 false。通过 v-if 控制提示文字。

模板用 `elswitch`，脚本用 `elswitchjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const enabled = ref<boolean | string | number>(true)
</script>

<template>
  <el-switch v-model="enabled" active-text="开启提醒" inactive-text="关闭" />
  <p v-if="enabled">已开启学习提醒</p>
</template>
```

<a id="demo-15"></a>

### 15. 滑块

用 :min、:max 和 :step 控制可选范围和间隔。

模板用 `elslider`，脚本用 `elsliderjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const goal = ref<number | number[]>(40)
</script>

<template>
  <el-slider v-model="goal" :min="10" :max="100" :step="10" />
  <p>每日目标：{{ goal }} 道题</p>
</template>
```

<a id="demo-16"></a>

### 16. 基础按钮

type 控制配色，plain 使用浅色样式，round 增加圆角，link 显示成文字。

模板用 `elbutton`，脚本用 `elbuttonjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const count = ref(0)
</script>

<template>
  <el-button type="primary" @click="count++">点击 {{ count }} 次</el-button>
  <el-button type="success" plain round @click="count = 0">重置</el-button>
  <el-button type="danger" link @click="count = 0">清零</el-button>
</template>
```

<a id="demo-17"></a>

### 17. 删除图标与确认

图标按钮配上确认框。这里只移除本地示例，点击恢复即可重新练习。

模板用 `eldelete`，脚本用 `eldeletejs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'
import { Delete } from '@element-plus/icons-vue'

const visible = ref(true)
</script>

<template>
  <el-popconfirm v-if="visible" title="确定移除这条示例吗？"
    confirm-button-text="确定" cancel-button-text="取消" @confirm="visible = false">
    <template #reference>
      <el-button type="danger" plain circle :icon="Delete">
        <span class="sr-only">删除示例</span>
      </el-button>
    </template>
  </el-popconfirm>
  <el-button v-else link type="primary" @click="visible = true">恢复示例</el-button>
</template>
```

<a id="demo-18"></a>

### 18. 加载按钮

请求开始时设置 busy，结束时在 finally 中恢复。此处用计时器模拟等待。

模板用 `elloading`，脚本用 `elloadingjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'

const busy = ref(false)
const save = async () => {
  if (busy.value) return
  busy.value = true
  try {
    await new Promise(resolve => setTimeout(resolve, 800))
    ElMessage.success('模拟保存完成')
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <el-button type="primary" :loading="busy" @click="save">
    {{ busy ? '保存中' : '保存笔记' }}
  </el-button>
</template>
```

<a id="demo-19"></a>

### 19. 消息提示

ElMessage 是脚本里调用的函数。把提示放在提交成功或捕获错误的分支里。

模板用 `elmessage`，脚本用 `elmessagejs`。

```vue
<script setup lang="ts">
import {  } from 'vue'
import { ElMessage } from 'element-plus'

const notifySuccess = () => ElMessage.success('保存成功')
const notifyError = () => ElMessage.error('请先填写标题')
</script>

<template>
  <el-button type="success" plain @click="notifySuccess">成功提示</el-button>
  <el-button type="danger" plain @click="notifyError">错误提示</el-button>
</template>
```

<a id="demo-20"></a>

### 20. 弹窗编辑

用布尔值控制弹窗。打开时复制原值，点取消不会改动已经保存的标题。

模板用 `eldialog`，脚本用 `eldialogjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const open = ref(false)
const title = ref('Vue 学习笔记')
const draft = ref('')
const edit = () => {
  draft.value = title.value
  open.value = true
}
const save = () => {
  title.value = draft.value.trim()
  open.value = false
}
</script>

<template>
  <p>{{ title }}</p>
  <el-button type="primary" plain @click="edit">修改标题</el-button>
  <el-dialog v-model="open" title="修改标题" width="min(420px, 92vw)">
    <el-input v-model="draft" maxlength="120" placeholder="输入新标题" />
    <template #footer>
      <el-button @click="open = false">取消</el-button>
      <el-button type="primary" :disabled="!draft.trim()" @click="save">确定</el-button>
    </template>
  </el-dialog>
</template>
```

<a id="demo-21"></a>

### 21. 侧边抽屉

适合放筛选器或当前笔记的详情。

模板用 `eldrawer`，脚本用 `eldrawerjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const drawerOpen = ref(false)
</script>

<template>
  <el-button @click="drawerOpen = true">查看详情</el-button>
  <el-drawer v-model="drawerOpen" title="笔记详情" size="min(380px, 90vw)">
    <p>所属课程：Python 基础</p>
    <p>标签：异步编程</p>
  </el-drawer>
</template>
```

<a id="demo-22"></a>

### 22. 悬停提示

鼠标悬停时解释按钮用途。

模板用 `eltooltip`，脚本用 `eltooltipjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const pinned = ref(false)
</script>

<template>
  <el-tooltip :content="pinned ? '取消置顶' : '把这条笔记放到最前面'" placement="top">
    <el-button @click="pinned = !pinned">{{ pinned ? '已置顶' : '置顶' }}</el-button>
  </el-tooltip>
</template>
```

<a id="demo-23"></a>

### 23. 卡片

用 #header 放标题，正文写在卡片内部。

模板用 `elcard`，脚本用 `elcardjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const courseTitle = ref('Python 异步编程')
</script>

<template>
  <el-card shadow="hover">
    <template #header>{{ courseTitle }}</template>
    <p>学习目标：理解 async 和 await。</p>
    <el-tag type="success">进行中</el-tag>
  </el-card>
</template>
```

<a id="demo-24"></a>

### 24. 数据表格

data 绑定数组，prop 填属性名，#default 让你拿到当前行 row。

模板用 `eltable`，脚本用 `eltablejs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const rows = ref([
  { id: 1, title: 'Python 基础', count: 5 },
  { id: 2, title: 'Vue 组件', count: 8 },
])
const picked = ref('')
</script>

<template>
  <el-table :data="rows" stripe row-key="id">
    <el-table-column prop="title" label="课程" min-width="110" />
    <el-table-column prop="count" label="笔记数" width="80" />
    <el-table-column label="操作" width="75">
      <template #default="{ row }">
        <el-button link type="primary" @click="picked = row.title">选择</el-button>
      </template>
    </el-table-column>
  </el-table>
  <p>已选：{{ picked || '无' }}</p>
</template>
```

<a id="demo-25"></a>

### 25. 分页列表

用 computed 计算当前页的内容。这里所有数据都在本地。

模板用 `elpager`，脚本用 `elpagerjs`。

```vue
<script setup lang="ts">
import { ref, computed } from 'vue'

const page = ref(1)
const pageSize = 3
const items = Array.from({ length: 12 }, (_, i) => '笔记 ' + (i + 1))
const current = computed(() => {
  const start = (page.value - 1) * pageSize
  return items.slice(start, start + pageSize)
})
</script>

<template>
  <ul>
    <li v-for="item in current" :key="item">{{ item }}</li>
  </ul>
  <el-pagination v-model:current-page="page" :page-size="pageSize"
    :total="items.length" layout="prev, pager, next" />
</template>
```

<a id="demo-26"></a>

### 26. 标签页

每个 name 唯一，v-model 保存当前选中的 name。

模板用 `eltabs`，脚本用 `eltabsjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const activeTab = ref<string | number>('note')
</script>

<template>
  <el-tabs v-model="activeTab">
    <el-tab-pane label="我的笔记" name="note">本周新建 3 条笔记</el-tab-pane>
    <el-tab-pane label="课程资料" name="files">已上传 2 份资料</el-tab-pane>
  </el-tabs>
</template>
```

<a id="demo-27"></a>

### 27. 折叠面板

点击问题展开答案，用数组记住已展开的条目。

模板用 `elcollapse`，脚本用 `elcollapsejs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'
import type { CollapseModelValue } from 'element-plus'

const expanded = ref<CollapseModelValue>(['one'])
</script>

<template>
  <el-collapse v-model="expanded">
    <el-collapse-item title="v-model 有什么用？" name="one">
      输入内容改变时，绑定的变量也跟着变化。
    </el-collapse-item>
    <el-collapse-item title="怎么监听点击？" name="two">
      使用 @click 绑定一个函数。
    </el-collapse-item>
  </el-collapse>
</template>
```

<a id="demo-28"></a>

### 28. 可删除标签

监听 close 事件，从数组移除对应项。

模板用 `eltag`，脚本用 `eltagjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const tags = ref(['Vue', 'FastAPI', 'SQL'])
</script>

<template>
  <el-space wrap>
    <el-tag v-for="tag in tags" :key="tag" closable
      @close="tags = tags.filter(item => item !== tag)">
      {{ tag }}
    </el-tag>
    <el-button link @click="tags = ['Vue', 'FastAPI', 'SQL']">恢复</el-button>
  </el-space>
</template>
```

<a id="demo-29"></a>

### 29. 进度条

percentage 的范围是 0 到 100。

模板用 `elprogress`，脚本用 `elprogressjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const percent = ref(30)
</script>

<template>
  <el-progress :percentage="percent" />
  <el-button @click="percent = Math.min(percent + 10, 100)">完成一题</el-button>
  <el-button @click="percent = 0">重置</el-button>
</template>
```

<a id="demo-30"></a>

### 30. 空状态

列表长度为 0 时显示引导，用 v-else 显示已有内容。

模板用 `elempty`，脚本用 `elemptyjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const notes = ref<string[]>([])
</script>

<template>
  <el-empty v-if="!notes.length" description="还没有笔记" :image-size="80">
    <el-button type="primary" @click="notes.push('我的第一篇笔记')">新建示例</el-button>
  </el-empty>
  <div v-else>
    <p v-for="note in notes" :key="note">{{ note }}</p>
    <el-button @click="notes = []">清空示例</el-button>
  </div>
</template>
```

<a id="demo-31"></a>

### 31. 标题与按钮两端对齐

Tailwind 的 flex、items-center 和 justify-between 都写在 class 里。truncate 让长标题显示省略号。

模板用 `elrow`，脚本用 `elrowjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const notes = ref([
  { id: 1, title: 'Python 学习笔记' },
  { id: 2, title: 'Vue 路由与组件' },
])
</script>

<template>
  <div v-for="note in notes" :key="note.id"
    class="flex items-center justify-between gap-3 border-b py-3">
    <span class="min-w-0 truncate" :title="note.title">{{ note.title }}</span>
    <el-button class="shrink-0" type="danger" plain round size="small"
      @click="notes = notes.filter(item => item.id !== note.id)">
      删除
    </el-button>
  </div>
  <p v-if="!notes.length">示例已清空</p>
</template>
```

<a id="demo-32"></a>

### 32. 表单与校验

reactive 管理多个字段。@submit.prevent 阻止浏览器刷新。

模板用 `elform`，脚本用 `elformjs`。

```vue
<script setup lang="ts">
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'

const form = reactive({ title: '', content: '' })
const saved = ref('')
const submit = () => {
  if (!form.title.trim()) {
    ElMessage.warning('请先填写标题')
    return
  }
  saved.value = form.title.trim()
  ElMessage.success('已在本页记录标题')
}
</script>

<template>
  <form @submit.prevent="submit">
    <label for="note-title">标题（必填）</label>
    <el-input id="note-title" v-model="form.title" maxlength="120" clearable />
    <label for="note-content" class="mt-3 block">正文</label>
    <el-input id="note-content" v-model="form.content" type="textarea" :rows="3" />
    <el-button class="mt-3" native-type="submit" type="primary">提交示例</el-button>
  </form>
  <p v-if="saved">上次提交：{{ saved }}</p>
</template>
```

<a id="demo-33"></a>

### 33. AI 聊天输入区

Enter 换行，Ctrl + Enter 发送。这里用本地回显练习，接入真实模型时再调用 chatApi.ask()。

模板用 `elchat`，脚本用 `elchatjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const question = ref('')
const messages = ref<string[]>([])
const send = () => {
  const text = question.value.trim()
  if (!text) return
  messages.value.push(text)
  question.value = ''
}
</script>

<template>
  <div v-for="(text, index) in messages" :key="index">
    <p class="whitespace-pre-wrap break-words">我：{{ text }}</p>
    <p>模拟回复：已收到 {{ text.length }} 个字符。</p>
  </div>
  <el-input v-model="question" type="textarea" :rows="3"
    placeholder="输入问题，Ctrl + Enter 发送"
    @keydown.ctrl.enter.prevent="send" />
  <div class="mt-3 flex items-center justify-between gap-3">
    <el-button link @click="messages = []">清空对话</el-button>
    <el-button type="primary" :disabled="!question.trim()" @click="send">
      发送
    </el-button>
  </div>
</template>
```

<a id="demo-34"></a>

### 34. 正文实时预览

输入和展示使用同一个变量。双花括号会按纯文本显示内容。

模板用 `elpreview`，脚本用 `elpreviewjs`。

```vue
<script setup lang="ts">
import { ref } from 'vue'

const text = ref('第一行\n第二行')
</script>

<template>
  <el-input v-model="text" type="textarea" :rows="3" placeholder="请输入正文" />
  <el-card class="mt-3" shadow="never">
    <template #header>实时预览</template>
    <div class="whitespace-pre-wrap break-words">{{ text || '等待输入' }}</div>
  </el-card>
</template>
```
