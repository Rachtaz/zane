<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ArrowRight, ChatDotRound, Document as NoteIcon, Folder, Reading } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { courseApi, documentApi, noteApi } from '../src/services/api'
import { errorMessage } from '../src/services/http'
import { useAuthStore } from '../src/stores/auth'
import type { Course, Document, Note } from '../src/types'
import FileMark from './FileMark.vue'

const auth = useAuthStore()
const courses = ref<Course[]>([])
const docs = ref<Document[]>([])
const notes = ref<Note[]>([])
const loading = ref(true)
const stats = computed(() => [
  { name: '课程', value: courses.value.length, icon: Reading, path: '/courses' },
  { name: '资料', value: docs.value.length, icon: Folder, path: '/documents' },
  { name: '笔记', value: notes.value.length, icon: NoteIcon, path: '/notes' },
])
const date = new Date().toLocaleDateString('zh-CN', { month: 'long', day: 'numeric', weekday: 'long' })
function shortDate(value: string) {
  return new Date(value).toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' })
}
function courseName(id: string | null) {
  return courses.value.find(course => course.id === id)?.title || '未分类'
}
onMounted(async () => {
  try {
    const [courseRes, docRes, noteRes] = await Promise.all([courseApi.list(), documentApi.list(), noteApi.list()])
    courses.value = courseRes.data
    docs.value = docRes.data.sort((a, b) => Date.parse(b.created_at) - Date.parse(a.created_at))
    notes.value = noteRes.data.sort((a, b) => Date.parse(b.updated_at) - Date.parse(a.updated_at))
  } catch (error) { ElMessage.error(errorMessage(error)) }
  finally { loading.value = false }
})
</script>

<template>
  <section class="page-wrap">
    <header class="banner">
      <p>{{ date }}</p>
      <h2>你好，{{ auth.user?.display_name || auth.user?.username }}</h2>
      <RouterLink class="ask" to="/Ai"><el-icon><ChatDotRound /></el-icon>向 AI 提问</RouterLink>
    </header>
    <div class="metrics">
      <RouterLink v-for="stat in stats" :key="stat.name" :to="stat.path" class="panel metric">
        <span class="symbol"><el-icon><component :is="stat.icon" /></el-icon></span>
        <span>{{ stat.name }}<strong>{{ loading ? '—' : stat.value }}</strong></span>
        <el-icon><ArrowRight /></el-icon>
      </RouterLink>
    </div>
    <div class="recent" v-loading="loading">
      <section class="panel">
        <div class="row-between">
          <h3 class="section-title">最近编辑的笔记</h3>
          <RouterLink to="/notes" class="tool">全部笔记 <el-icon><ArrowRight /></el-icon></RouterLink>
        </div>
        <RouterLink v-for="note in notes.slice(0, 5)" class="entry" :key="note.id" :to="{ path: '/notes', query: { note: note.id } }">
          <span class="symbol"><el-icon><NoteIcon /></el-icon></span>
          <span class="min-w-0"><strong class="truncate">{{ note.title }}</strong><small class="truncate">{{ courseName(note.course_id) }}</small></span>
          <time>{{ shortDate(note.updated_at) }}</time>
        </RouterLink>
        <div class="blank" v-if="!notes.length && !loading">
          <el-icon><NoteIcon /></el-icon>还没有笔记
          <RouterLink to="/notes" class="tool">写第一篇笔记 →</RouterLink>
        </div>
      </section>
      <section class="panel">
        <div class="row-between">
          <h3 class="section-title">最近上传的资料</h3>
          <RouterLink to="/documents" class="tool">全部资料 <el-icon><ArrowRight /></el-icon></RouterLink>
        </div>
        <RouterLink v-for="doc in docs.slice(0, 5)" class="entry" :key="doc.id" :to="{ path: '/documents', query: { file: doc.filename } }">
          <FileMark :name="doc.filename" />
          <span class="min-w-0"><strong class="truncate">{{ doc.filename }}</strong><small class="truncate">{{ courseName(doc.course_id) }}</small></span>
          <time>{{ shortDate(doc.created_at) }}</time>
        </RouterLink>
        <div class="blank" v-if="!docs.length && !loading">
          <el-icon><Folder /></el-icon>还没有资料
          <RouterLink to="/documents" class="tool">去上传资料 →</RouterLink>
        </div>
      </section>
    </div>
  </section>
</template>

<style scoped>
.banner {
  padding: clamp(26px, 3vw, 46px);
  background: linear-gradient(90deg, #e0efe5 0%, #e8f2e9 32%, transparent 78%),
    url('../src/assets/login-landscape.svg') right 85% / 70% auto no-repeat;
  border: 1px solid #d3e3d8;
  border-radius: 20px;
  color: #204e40;
}
.banner p { font-size: 14px; letter-spacing: .04em; }
.banner h2 { max-width: 75%; overflow-wrap: anywhere; margin: 10px 0 22px; font-size: clamp(25px, 2.5vw, 36px); font-weight: 650; }
.ask { display: inline-flex; align-items: center; gap: 8px; font-size: 14px; background: var(--pine); color: white; border-radius: 10px; padding: 10px 16px; }
.ask .el-icon { font-size: 18px; }
.ask:hover { background: #084d3b; }
.metrics, .recent { display: grid; grid-template-columns: repeat(3,minmax(0,1fr)); gap: 20px; margin-top: 20px; }
.metric, .entry { display: flex; align-items: center; gap: 16px; color: var(--muted); font-size: 14px; transition: background .18s; }
.metric { padding: 22px; }
.metric:hover, .entry:hover { background: #f9fcf9; }
.symbol { display: grid; place-items: center; flex: none; width: 50px; height: 50px; border-radius: 14px; background: #e5f2e8; color: var(--pine); font-size: 24px; }
.metric:nth-child(2) .symbol { background: #fdf1dc; color: #a06626; }
.metric:nth-child(3) .symbol, .entry .symbol { background: #e9f0f7; color: #486a8d; }
.metric > .el-icon, time { margin-left: auto; }
.metric strong { display: block; font-size: 26px; font-weight: 650; color: var(--ink); line-height: 1.25; }
.recent { grid-template-columns: repeat(2,minmax(0,1fr)); }
.recent section { padding: 18px 22px 10px; }
.row-between { margin-bottom: 9px; }
.row-between .el-icon { font-size: 13px; }
.entry { padding: 15px 0; border-top: 1px solid #eef2ee; gap: 12px; }
.entry .symbol { width: 42px; height: 44px; font-size: 20px; border-radius: 10px; }
.entry strong, .entry small { display: block; }
.entry strong { color: var(--ink); font-weight: 550; font-size: 15px; }
.entry small { margin-top: 3px; font-size: 12px; }
time { font-size: 13px; flex-shrink: 0; }
@media (max-width: 1030px) {
  .recent { grid-template-columns: 1fr; }
  .metric { padding: 16px; gap: 10px; }
}
@media (max-width: 650px) {
  .banner { background-size: cover, cover; background-position: center, center 77%; }
  .metrics, .recent { gap: 9px; margin-top: 12px; }
  .metric { padding: 12px 6px; flex-direction: column; gap: 7px; text-align: center; }
  .metric > .el-icon { display: none; }
  .metric strong { font-size: 22px; }
  .metric .symbol { width: 34px; height: 34px; font-size: 18px; border-radius: 10px; }
  .recent section { padding: 14px 14px 4px; }
  .section-title { font-size: 16px; }
}
</style>
