<script setup lang="ts">
import { computed, nextTick, onMounted, reactive, ref } from 'vue'
import { ChatLineRound, Collection, DocumentAdd, EditPen, Folder, Plus, Promotion, Reading } from '@element-plus/icons-vue'
import MarkdownIt from 'markdown-it'
import { ElMessage } from 'element-plus'
import { chatApi, courseApi, documentApi, noteApi, type ChatTurn } from '../src/services/api'
import { errorMessage } from '../src/services/http'
import type { Course, Document, Note, NoteSave } from '../src/types'
const markdown = new MarkdownIt({ html: false, breaks: true }).disable('image')
const suggestions = [
  { icon: Reading, title: '解释概念', text: '举例说明 Python 中 await 的作用' },
  { icon: Collection, title: '梳理重点', text: '帮我整理这门课的核心知识点' },
  { icon: ChatLineRound, title: '练习自测', text: '出三道由浅入深的练习题，先不公布答案' },
]
const draft = ref('')
const turns = ref<ChatTurn[]>([])
const pending = ref('')
const busy = ref(false)
const panel = ref<HTMLDivElement | null>(null)
const courses = ref<Course[]>([])
const documents=ref<Document[]>([])
const courseId =ref('')
const selectedIds = ref<string[]>([])
const noteOpen = ref(false)
const saving = ref(false)
const note = reactive<NoteSave>({ title: '', content: '', course_id: null })
const saveMode = ref<'create' | 'append'>('create')
const notes = ref<Note[]>([])
const selectedNoteId = ref('')
const loadingNotes = ref(false)
const notesError = ref('')
const visibleNotes = computed(() =>
  notes.value.filter(item => !note.course_id || item.course_id === note.course_id)
)

async function loadNotes() {
  if (loadingNotes.value) return
  loadingNotes.value = true
  notesError.value = ''
  notes.value = []
  selectedNoteId.value = ''
  try {
    notes.value = (await noteApi.list()).data
  } catch (error) {
    notesError.value = errorMessage(error)
  } finally {
    loadingNotes.value = false
  }
}

function openNote(turn: ChatTurn, mode: 'create' | 'append' = 'create') {
  saveMode.value = mode
  selectedNoteId.value = ''
  note.title = turn.question.slice(0, 120)
  note.content = turn.answer
  note.course_id = courseId.value || null
  noteOpen.value = true
  if (mode === 'append') loadNotes()
}

async function saveNote() {
  if (saving.value) return
  const content = note.content.trim()
  if (!content) {
    ElMessage.warning('请填写正文')
    return
  }
  if (saveMode.value === 'create' && !note.title.trim()) {
    ElMessage.warning('请填写笔记标题')
    return
  }
  if (saveMode.value === 'append' && !selectedNoteId.value) {
    ElMessage.warning('请选择要追加的笔记')
    return
  }

  saving.value = true
  try {
    if (saveMode.value === 'append') {
      await noteApi.append(selectedNoteId.value, content)
      ElMessage.success('已追加到笔记末尾')
    } else {
      await noteApi.create({
        title: note.title.trim(),
        content,
        course_id: note.course_id || null,
      })
      ElMessage.success('笔记已保存，可去笔记页查看')
    }
    noteOpen.value = false
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  try {
    const courseRes=await courseApi.list()
    const docRes=await documentApi.list()
    courses.value = courseRes.data
    documents.value = docRes.data
  } catch (error) {
    ElMessage.error(errorMessage(error))
  }
})
const visibleDocs = computed(() =>
  documents.value.filter(doc =>
    (!courseId.value || doc.course_id === courseId.value) &&
    /\.(md|txt)$/i.test(doc.filename) &&
    doc.file_size > 0 && doc.file_size <= 256 * 1024
  )
)

async function showLatestTurn() {
  await nextTick()
  const log = panel.value
  const last = log?.lastElementChild
  if (!log || !last) return
  const target = last.clientHeight > log.clientHeight ? last.querySelector('.answer') : last
  if (target) log.scrollTop += target.getBoundingClientRect().top - log.getBoundingClientRect().top - 12
}

function onEnter(event: KeyboardEvent) {
  if (event.isComposing || event.shiftKey) return
  event.preventDefault()
  send()
}

async function send() {
  
  const question = draft.value.trim()
  if (!question || busy.value) return

  const history = turns.value.slice(-3)
  busy.value = true
  pending.value = question
  draft.value = ''
  await showLatestTurn()

  try {
    const response = await chatApi.ask(question, selectedIds.value, 'fast', history)
    turns.value.push({ question, answer: response.data.answer })
  } catch (error) {
    draft.value = question
    ElMessage.error(errorMessage(error))
  } finally {
    pending.value = ''
    busy.value = false
    await showLatestTurn()
  }
}

function startOver() {
  if (busy.value) return
  turns.value = []
  draft.value = ''
}
</script>

<template>
  <section class="chat page-wrap">
    <header class="row-between">
      <h2 class="page-title">AI 助手</h2>
      <el-button :icon="Plus" :disabled="busy" @click="startOver">新对话</el-button>
    </header>
    <div ref="panel" class="history" role="log" aria-label="聊天记录">
      <div v-if="!turns.length && !pending" class="welcome">
        <div class="crest"><img src="/book.svg" alt=""></div>
        <h3>今天想弄懂什么？</h3>
        <p class="subtle">直接提问，或选择自己的资料一起研读。</p>
        <div class="suggestions">
          <button v-for="sample in suggestions" :key="sample.title" @click="draft = sample.text">
            <el-icon><component :is="sample.icon" /></el-icon>
            <strong>{{ sample.title }}</strong>
            <span>{{ sample.text }}</span>
          </button>
        </div>
      </div>
      <article v-for="(turn, index) in turns" :key="index" class="turn">
        <p class="question">{{ turn.question }}</p>
        <div class="answer">
          <h4><img src="/book.svg" alt="">AI 助手</h4>
          <div class="markdown" v-html="markdown.render(turn.answer)" />
          <div class="answer-buttons">
            <button class="tool" @click="openNote(turn)"><el-icon><DocumentAdd /></el-icon>保存到笔记</button>
            <button class="tool" @click="openNote(turn, 'append')"><el-icon><EditPen /></el-icon>追加到已有笔记</button>
          </div>
        </div>
      </article>
      <div v-if="busy" class="turn">
        <p class="question">{{ pending }}</p>
        <div class="answer"><h4><img src="/book.svg" alt="">正在回答…</h4></div>
      </div>
    </div>
    <div class="composer">
      <div class="sources">
        <el-select v-model="courseId" placeholder="全部课程" aria-label="选择课程" clearable filterable
          :value-on-clear="''" :disabled="busy" @change="selectedIds = []">
          <template #prefix><el-icon><Reading /></el-icon></template>
          <el-option v-for="course in courses" :key="course.id" :label="course.title" :value="course.id" />
        </el-select>
        <el-select v-model="selectedIds" multiple collapse-tags collapse-tags-tooltip clearable filterable
          placeholder="选择参考资料" aria-label="选择参考资料" :disabled="busy" no-data-text="暂无可用资料（MD、TXT ≤ 256 KB）">
          <template #prefix><el-icon><Folder /></el-icon></template>
          <el-option v-for="doc in visibleDocs" :key="doc.id" :label="doc.filename" :value="doc.id" />
        </el-select>
      </div>
      <div class="compose-box">
        <textarea v-model="draft" :disabled="busy" maxlength="2000" rows="3" aria-label="输入问题"
          placeholder="输入问题，Enter 发送，Shift + Enter 换行" @keydown.enter="onEnter" />
        <div class="row-between">
          <small>{{ selectedIds.length ? '已选 ' + selectedIds.length + ' 份资料' : '普通对话' }} · {{ draft.length }} / 2000</small>
          <el-button type="primary" :icon="Promotion" :loading="busy" :disabled="!draft.trim()" @click="send">发送</el-button>
        </div>
      </div>
      <p class="notice">仅保留本页对话，追问时附带最近 3 轮。</p>
    </div>

    <el-dialog v-model="noteOpen" title="保存到笔记" width="min(92vw, 560px)" top="7vh"
      :close-on-click-modal="false" :close-on-press-escape="!saving" :show-close="!saving">
      <el-form label-position="top" :disabled="saving" @submit.prevent="saveNote">
        <el-form-item>
          <el-radio-group v-model="saveMode" aria-label="保存方式" @change="saveMode === 'append' && loadNotes()">
            <el-radio-button value="create">新建笔记</el-radio-button>
            <el-radio-button value="append">追加到已有笔记</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item :label="saveMode === 'append' ? '按课程筛选' : '所属课程'">
          <el-select v-model="note.course_id" clearable filterable
            :placeholder="saveMode === 'append' ? '全部课程' : '不归入课程'"
            :value-on-clear="null" @change="selectedNoteId = ''">
            <el-option v-for="c in courses" :key="c.id" :label="c.title" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="saveMode === 'create'" label="笔记标题">
          <el-input v-model="note.title" maxlength="120" show-word-limit />
        </el-form-item>
        <el-form-item v-else label="目标笔记">
          <div v-if="notesError" class="text-sm text-red-600" role="alert">
            加载笔记失败，{{ notesError }}
            <el-button link type="primary" @click="loadNotes">重试</el-button>
          </div>
          <p v-else-if="!loadingNotes && !visibleNotes.length" class="text-sm text-slate-500">
            {{ notes.length ? '该课程下没有笔记，请切换课程或清除筛选。' : '还没有笔记，请先选择「新建笔记」。' }}
          </p>
          <el-select v-else v-model="selectedNoteId" filterable :loading="loadingNotes"
            :disabled="loadingNotes" :placeholder="loadingNotes ? '正在加载笔记…' : '选择或搜索笔记标题'">
            <el-option v-for="item in visibleNotes" :key="item.id" :value="item.id"
              :label="item.title + ' · ' + (courses.find(c => c.id === item.course_id)?.title || '未分类')" />
          </el-select>
        </el-form-item>
        <el-form-item :label="saveMode === 'append' ? '追加到末尾的内容' : '笔记正文'">
          <el-input v-model="note.content" type="textarea" :rows="7" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button :disabled="saving" @click="noteOpen = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveNote"
          :disabled="saveMode === 'append' && !selectedNoteId">
          {{ saveMode === 'append' ? '确认追加' : '保存笔记' }}
        </el-button>
      </template>
    </el-dialog>
  </section>
</template>
<style scoped>
.chat { display: flex; flex-direction: column; height: var(--work-height); min-height: 540px; }
.history { flex: 1; min-height: 0; overflow-y: auto; padding: 18px 6px; margin: 8px -6px; }
.turn, .composer, .welcome { width: min(100%, 870px); margin-inline: auto; }
.welcome { min-height: 100%; display: flex; align-items: center; justify-content: center; flex-direction: column; text-align: center; }
.crest { display: grid; place-items: center; background: #ffffffd9; width: 74px; height: 74px; border: 1px solid white;
  border-radius: 24px; box-shadow: 0 10px 26px #1e614716; transform: rotate(-6deg); }
.crest img { width: 44px; transform: rotate(6deg); }
.welcome h3 { font-size: clamp(24px, 2.6vw, 35px); font-weight: 650; margin: 22px 0 8px; }
.suggestions { width: min(100%, 780px); display: grid; grid-template-columns: repeat(3,minmax(0, 1fr)); gap: 14px; margin: 32px 0 16px; }
.suggestions button { text-align: left; padding: 18px; border-radius: 15px; border: 1px solid #dce8df; background: #ffffffbf; transition: background .2s, border .2s; }
.suggestions button:hover { border-color: #7fae9d; background: white; }
.suggestions .el-icon { font-size: 20px; vertical-align: middle; color: var(--pine); margin-right: 8px; }
.suggestions button:nth-child(2) .el-icon { color: #af792e; }
.suggestions button:nth-child(3) .el-icon { color: #426e9a; }
.suggestions strong { font-size: 15px; vertical-align: middle; font-weight: 600; }
.suggestions span { display: block; color: var(--muted); font-size: 13px; line-height: 1.65; margin-top: 10px; }
.turn { padding-bottom: 26px; }
.question { margin: 0 0 24px auto; max-width: 84%; width: fit-content; border-radius: 17px 17px 4px 17px; background: #d9ede2; padding: 12px 18px; line-height: 1.7; white-space: pre-wrap; overflow-wrap: anywhere; }
.answer { background: #ffffffd6; border: 1px solid var(--line); border-radius: 4px 17px 17px; padding: 18px 22px 12px; }
.answer h4 { display: flex; align-items: center; gap: 8px; font-size: 14px; color: var(--pine); font-weight: 600; margin-bottom: 12px; }
.answer img { width: 23px; }
.answer-buttons { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 16px; padding-top: 8px; border-top: 1px solid var(--line); }
.answer-buttons .tool { font-size: 13px; }
.sources { display: grid; grid-template-columns: minmax(0, 210px) minmax(0, 340px); gap: 10px; margin-bottom: 10px; }
.sources .el-select { min-width: 0; }
.sources :deep(.el-select__wrapper) { background: #ffffffcf; border-radius: 11px; }
.compose-box { padding: 14px 16px 12px; background: white; border-radius: 19px; border: 1px solid #ccdfd4; box-shadow: 0 9px 28px #2448370d; }
.compose-box:focus-within { border-color: #72a593; box-shadow: 0 0 0 3px #36836212; }
.compose-box textarea { display: block; width: 100%; resize: none; background: none; line-height: 1.65; outline: none; margin-bottom: 6px; }
.compose-box textarea::placeholder { color: #74897f; font-size: 14px; }
small, .notice { color: var(--muted); font-size: 12px; }
.notice { text-align: center; margin-top: 12px; }
@media (max-width: 680px) {
  .suggestions { grid-template-columns: 1fr; gap: 8px; margin: 18px 0 0; }
  .suggestions button { padding: 10px 14px; }
  .suggestions span { display: none; }
  .sources { grid-template-columns: minmax(0, 2fr) minmax(0, 3fr); gap: 7px; }
  .answer { padding: 14px; }
  .crest { width: 55px; height: 55px; border-radius: 16px; }
  .crest img { width: 33px; }
  .answer-buttons { gap: 0; }
  .compose-box textarea { height: 60px; }
  .notice { margin: 8px 0 24px; }
}
</style>
