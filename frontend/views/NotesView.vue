<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { Delete, EditPen, Expand, Fold, Folder, Plus, Reading, Search, Tickets } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import MarkdownIt from 'markdown-it'
import { courseApi, noteApi } from '../src/services/api'
import { errorMessage } from '../src/services/http'
import { confirmDelete } from '../src/utils/confirm'
import type { Course, Note } from '../src/types'
const route = useRoute()
const courses = ref<Course[]>([])
const notes = ref<Note[]>([])
const editing = ref('')
const busy = ref(false)
const loading = ref(true)
const keyword = ref('')
const courseFilter = ref('')
const narrow = window.matchMedia('(max-width: 960px)')
const listOpen = ref(!narrow.matches)
const mode = ref<'preview' | 'split' | 'edit'>('preview')
const form = reactive({ title: '', content: '', course_id: '' })
const markdown = new MarkdownIt({ html: false, breaks: true })
const preview = computed(() => markdown.render(form.content))
const current = computed(() => notes.value.find(item => item.id === editing.value))
const dirty = computed(() =>
  form.title !== (current.value?.title ?? '') ||
  form.content !== (current.value?.content ?? '') ||
  form.course_id !== (current.value?.course_id ?? '')
)
const filteredNotes = computed(() => {
  const word = keyword.value.trim().toLowerCase()
  return notes.value.filter(item => {
    const course = item.course_id || 'uncategorized'
    const matchesCourse = !courseFilter.value || course === courseFilter.value
    const matchesWord = !word || item.title.toLowerCase().includes(word) || item.content.toLowerCase().includes(word)
    return matchesCourse && matchesWord
  })
})
function courseName(id: string | null) {
  return courses.value.find(course => course.id === id)?.title || '未分类'
}
function dateLabel(value: string) {
  return new Date(value).toLocaleDateString('zh-CN')
}

async function load() { notes.value = (await noteApi.list()).data }
function openNote(note?: Note) {
  editing.value = note?.id || ''
  form.title = note?.title || ''
  form.content = note?.content || ''
  form.course_id = note?.course_id || ''
  mode.value = note ? 'preview' : 'edit'
  if (narrow.matches) listOpen.value = false
}

async function selectNote(note?: Note) {
  if (busy.value || loading.value) return
  if (note && note.id === editing.value) {
    if (narrow.matches) listOpen.value = false
    return
  }
  if (dirty.value) {
    try {
      await ElMessageBox.confirm('切换后会丢失还没保存的修改。', '放弃当前修改？', {
        confirmButtonText: '放弃修改', cancelButtonText: '继续编辑',
      })
    } catch { return }
  }
  openNote(note)
}

async function save() {
  if (busy.value || loading.value) return
  if (!form.title.trim()) {
    ElMessage.warning('请填写笔记标题')
    return
  }
  busy.value = true
  try {
    const data = { ...form, course_id: form.course_id || null }
    if (editing.value) {
      await noteApi.update(editing.value, data)
    } else {
      const response = await noteApi.create(data)
      editing.value = response.data.id
    }
    await load()
    if (dirty.value) {
      ElMessage.warning('部分修改未保存，请核对标题、课程和正文')
      return
    }
    keyword.value = ''
    mode.value = 'preview'
    ElMessage.success('笔记已保存')
  } catch (error) { ElMessage.error(errorMessage(error)) }
  finally { busy.value = false }
}
async function remove(note: Note) {
  if (!await confirmDelete(`删除笔记“${note.title}”？`)) return
  busy.value = true
  try {
    await noteApi.remove(note.id)
    await load()
    openNote(filteredNotes.value[0] || notes.value[0])
  }
  catch (error) { ElMessage.error(errorMessage(error)) }
  finally { busy.value = false }
}
onMounted(async () => {
  try {
    const [courseRes, noteRes] = await Promise.all([courseApi.list(), noteApi.list()])
    courses.value = courseRes.data
    notes.value = noteRes.data
    openNote(notes.value.find(item => item.id === route.query.note) || notes.value[0])
  } catch (error) { ElMessage.error(errorMessage(error)) }
  finally { loading.value = false }
})
</script>
<template>
  <section class="notebook" aria-label="笔记管理" v-loading="loading">
    <button v-if="listOpen" class="scrim" aria-label="关闭笔记列表" @click="listOpen = false" />
    <aside v-show="listOpen" class="library" id="note-list">
      <div class="library-head">
        <h2>我的笔记</h2>
        <el-button type="primary" :icon="Plus" :disabled="busy" @click="selectNote()">新建笔记</el-button>
      </div>
      <el-input v-model="keyword" :prefix-icon="Search" clearable placeholder="搜索标题或正文" aria-label="搜索笔记" />
      <el-select v-model="courseFilter" class="course-filter" clearable filterable
        placeholder="全部课程" aria-label="按课程筛选笔记" :value-on-clear="''">
        <template #prefix><el-icon><Folder /></el-icon></template>
        <el-option label="全部课程" value="" />
        <el-option label="未分类" value="uncategorized" />
        <el-option v-for="course in courses" :key="course.id" :label="course.title" :value="course.id" />
      </el-select>
      <div class="note-list">
        <button v-for="note in filteredNotes" :key="note.id" class="note-link"
          :aria-current="note.id === editing" :title="note.title" :disabled="busy" @click="selectNote(note)">
          <strong class="truncate">{{ note.title }}</strong>
          <span class="note-meta"><span class="truncate">{{ courseName(note.course_id) }}</span>
            <time>{{ dateLabel(note.updated_at) }}</time>
          </span>
        </button>
        <div v-if="!loading && !filteredNotes.length" class="hint">
          <p>{{ keyword || courseFilter ? '没有匹配的笔记' : '还没有笔记' }}</p>
          <el-button v-if="keyword || courseFilter" link type="primary" class="mt-2"
            @click="keyword = ''; courseFilter = ''">清除筛选</el-button>
        </div>
      </div>
    </aside>

    <div class="paper">
      <header class="tools">
        <button class="icon-action" :title="listOpen ? '收起笔记列表' : '展开笔记列表'"
          :aria-expanded="listOpen" aria-controls="note-list" @click="listOpen = !listOpen">
          <el-icon><Fold v-if="listOpen" /><Expand v-else /></el-icon>
        </button>
        <div class="modes" role="group" aria-label="显示方式">
          <button :aria-pressed="mode === 'preview'" @click="mode = 'preview'"><el-icon><Reading /></el-icon>预览</button>
          <button :aria-pressed="mode === 'split'" @click="mode = 'split'"><el-icon><Tickets /></el-icon>分栏</button>
          <button :aria-pressed="mode === 'edit'" @click="mode = 'edit'"><el-icon><EditPen /></el-icon>编辑</button>
        </div>
        <div class="actions">
          <span v-if="dirty" class="status">未保存</span>
          <button v-if="current" class="icon-action remove" title="删除笔记" :disabled="busy" @click="remove(current)">
            <el-icon><Delete /></el-icon>
          </button>
          <el-button v-if="mode !== 'preview' || dirty" type="primary" :loading="busy" @click="save">保存笔记</el-button>
        </div>
      </header>
      <div v-if="mode !== 'preview'" class="fields">
        <input v-model="form.title" maxlength="120" aria-label="笔记标题" placeholder="输入笔记标题" :disabled="busy" />
        <el-select v-model="form.course_id" clearable :value-on-clear="''" placeholder="选择课程" aria-label="所属课程" :disabled="busy">
          <el-option v-for="course in courses" :key="course.id" :label="course.title" :value="course.id" />
        </el-select>
      </div>
      <div class="panes" :class="mode">
        <textarea v-if="mode !== 'preview'" v-model="form.content" class="editor" :disabled="busy"
          aria-label="Markdown 正文" placeholder="在这里写笔记，支持 Markdown…" @keydown.ctrl.enter.prevent="save" />
        <article v-if="mode !== 'edit'" :key="editing" class="reader" aria-label="笔记预览">
          <div class="page">
            <header v-if="mode === 'preview'" class="heading">
              <h1>{{ form.title || '未命名笔记' }}</h1>
              <div class="metadata">
                <span><el-icon><Folder /></el-icon>{{ courseName(form.course_id) }}</span>
                <span v-if="current">更新于 {{ dateLabel(current.updated_at) }}</span>
                <span>{{ form.content.trim().length }} 字符</span>
              </div>
            </header>
            <div v-if="form.content.trim()" class="markdown" v-html="preview" />
            <p v-else class="hint">{{ mode === 'split' ? '输入正文后，这里会实时显示预览。' : '暂无正文，点击「编辑」开始记录。' }}</p>
          </div>
        </article>
      </div>
    </div>
  </section>
</template>

<style scoped>
.notebook {
  --el-color-primary: #126451;
  --el-color-primary-light-3: #287d68;
  --el-color-primary-dark-2: #104f43;
  --line: #e1ebe5;
  --muted: #667d75;
  position: relative;
  display: flex;
  height: var(--work-height);
  min-height: 410px;
  overflow: hidden;
  background: white;
  border: 1px solid #d3e2da;
  border-radius: 15px;
  box-shadow: 0 5px 22px #254c3d08;
  color: #193e34;
}
.notebook :deep(.el-button) { border-radius: 8px; padding: 8px 12px; }
.library, .paper { display: flex; flex-direction: column; min-width: 0; }
.library {
  width: clamp(220px, 18vw, 270px);
  flex-shrink: 0;
  background: #f8fbf9;
  border-right: 1px solid var(--line);
  padding: 0 14px;
}
.library-head, .tools, .fields, .actions, .metadata, .metadata span, .note-meta, .modes, .modes button, .icon-action {
  display: flex;
  align-items: center;
  gap: 8px;
}
.library-head, .note-meta { justify-content: space-between; }
.library-head { min-height: 68px; }
.library-head h2 { font-size: 17px; font-weight: 650; }
.course-filter { margin-top: 9px; flex-shrink: 0; }
.library :deep(.el-input__wrapper), .fields :deep(.el-select__wrapper) {
  border-radius: 8px;
  min-height: 36px;
  box-shadow: 0 0 0 1px #dce7e2 inset;
}
.note-list { overflow-y: auto; margin: 14px -6px 0; padding: 0 2px 12px; }
.note-link { width: 100%; padding: 13px 12px; text-align: left; border-radius: 9px; margin-bottom: 3px; }
.note-link strong { display: block; font-size: 14px; font-weight: 550; }
.note-meta { color: var(--muted); font-size: 12px; margin-top: 7px; }
.note-link:hover, .icon-action:hover { background: #edf4f0; }
.note-link[aria-current="true"] { color: #0c5c48; background: #dff0e7; box-shadow: inset 3px 0 #238269; }
.note-link[aria-current="true"] .note-meta { color: #476f61; }
.paper { flex: 1; }
.tools { padding: 12px 20px; min-height: 66px; gap: 16px; border-bottom: 1px solid var(--line); }
.icon-action { justify-content: center; width: 32px; height: 32px; border-radius: 7px; color: var(--muted); font-size: 18px; }
.remove:hover { color: #b33d38; background: #fff1ef; }
.actions { margin-left: auto; }
.status { color: #996120; font-size: 13px; }
.modes { padding: 3px; gap: 2px; background: #eef4f0; border-radius: 9px; }
.modes button { gap: 6px; font-size: 14px; padding: 5px 13px; color: #577067; border-radius: 7px; }
.modes button:hover { color: #125742; }
.modes button[aria-pressed="true"] { background: white; color: var(--pine); font-weight: 600; box-shadow: 0 1px 4px #1c4a3824; }
.fields { padding: 16px 24px; border-bottom: 1px solid var(--line); }
.fields input { flex: 1; min-width: 0; font-size: 21px; font-weight: 600; background: transparent; }
.fields .el-select { max-width: 38%; width: 180px; }
.panes { min-height: 0; flex: 1; display: grid; grid-template: minmax(0,1fr) / minmax(0,1fr); }
.split { grid-template-columns: minmax(0, 38fr) minmax(0, 62fr); }
.editor { width: 100%; height: 100%; resize: none; padding: 24px; line-height: 1.85; color: #30463f; }
.split .editor { background: #fbfcfb; border-right: 1px solid var(--line); font-size: 14px; }
.editor:focus { outline: none; box-shadow: inset 0 0 0 2px #a1cbba; }
.reader { overflow: auto; overflow-wrap: anywhere; padding: clamp(24px, 3.6vw, 64px); }
.page { max-width: 880px; margin: 0 auto; }
.split .reader { padding: 24px; }
.heading { border-bottom: 1px solid var(--line); margin-bottom: 26px; padding-bottom: 22px; }
.heading h1 { font-size: clamp(24px, 2.2vw, 34px); font-weight: 700; line-height: 1.4; }
.metadata { flex-wrap: wrap; gap: 8px 20px; margin-top: 14px; color: var(--muted); font-size: 13px; }
.metadata span:first-child { color: var(--pine); gap: 5px; }
.hint { text-align: center; padding: 28px 0; color: var(--muted); font-size: 14px; }

.scrim { display: none; }
@media (max-width: 960px) {
  .library { position: absolute; inset: 0 auto 0 0; z-index: 3; width: min(260px, 90%); }
  .scrim { display: block; position: absolute; inset: 0; z-index: 2; background: #193e3438; }
  .split { grid-template: minmax(0, 2fr) minmax(0, 3fr) / minmax(0,1fr); }
  .split .editor { border-bottom: 1px solid var(--line); border-right: none; }
  .tools { padding: 10px; gap: 6px; flex-wrap: wrap; min-height: auto; }
  .modes button { padding: 5px 9px; }
  .fields { padding: 12px; }
  .editor, .reader, .split .reader { padding: 16px; }
}
@media (max-width: 640px) {
  .notebook { margin: -5px; height: calc(var(--work-height) + 10px); }
  .modes .el-icon, .status { display: none; }
  .fields { flex-direction: column; align-items: stretch; }
  .fields .el-select { width: 100%; max-width: none; }
  .library { padding: 0 10px; }
  .library-head h2 { font-size: 15px; }
}
</style>
