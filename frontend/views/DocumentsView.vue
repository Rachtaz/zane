<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { Delete, Download, FolderOpened, Search, Upload, UploadFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { courseApi, documentApi } from '../src/services/api'
import { errorMessage } from '../src/services/http'
import { confirmDelete } from '../src/utils/confirm'
import type { Course, Document } from '../src/types'
import FileMark from './FileMark.vue'

const route = useRoute()
const courses = ref<Course[]>([])
const documents = ref<Document[]>([])
const courseId = ref('')
const filter = ref(typeof route.query.course === 'string' ? route.query.course : '')
const keyword = ref(typeof route.query.file === 'string' ? route.query.file : '')
const selected = ref<File | null>(null)
const input = ref<HTMLInputElement | null>(null)
const busy = ref(false)
const loading = ref(true)
const showUpload = ref(false)
const dragging = ref(false)
const visible = computed(() => documents.value.filter(doc =>
  (!filter.value || doc.course_id === filter.value) &&
  doc.filename.toLowerCase().includes(keyword.value.trim().toLowerCase())
))
function courseName(id: string | null) {
  return courses.value.find(item => item.id === id)?.title || '未分类'
}
function fileSize(size: number) {
  if (size < 1024) return size + ' B'
  if (size < 1024 * 1024) return Math.ceil(size / 1024) + ' KB'
  return (size / 1024 / 1024).toFixed(1) + ' MB'
}
async function load() { documents.value = (await documentApi.list()).data }
function startUpload() {
  courseId.value = filter.value
  selected.value = null
  dragging.value = false
  showUpload.value = true
}
function choose(files?: FileList | null) {
  dragging.value = false
  if (!files?.length || busy.value) return
  if (files.length > 1) return ElMessage.warning('请一次上传一个文件')
  if (!/\.(txt|md|pdf|docx|pptx)$/i.test(files[0]!.name)) return ElMessage.warning('该文件格式暂不支持')
  selected.value = files[0]!
}
function selectFile(event: Event) {
  const element = event.target as HTMLInputElement
  choose(element.files)
  element.value = ''
}
async function upload() {
  if (!selected.value || busy.value) return
  busy.value = true
  try {
    await documentApi.upload(selected.value, courseId.value)
    showUpload.value = false
    filter.value = courseId.value
    keyword.value = ''
    await load()
    ElMessage.success('资料已保存')
  } catch (error) { ElMessage.error(errorMessage(error)) }
  finally { busy.value = false }
}
async function download(doc: Document) {
  try {
    const response = await documentApi.download(doc.id)
    const url = URL.createObjectURL(response.data)
    const anchor = document.createElement('a'); anchor.href = url; anchor.download = doc.filename; anchor.click()
    setTimeout(() => URL.revokeObjectURL(url), 1000)
  } catch (error) { ElMessage.error(errorMessage(error)) }
}
async function remove(doc: Document) {
  if (!await confirmDelete(`删除资料“${doc.filename}”？`)) return
  try { await documentApi.remove(doc.id); await load() } catch (error) { ElMessage.error(errorMessage(error)) }
}

onMounted(async () => {
  try {
    courses.value = (await courseApi.list()).data
    await load()
  } catch (error) { ElMessage.error(errorMessage(error)) }
  finally { loading.value = false }
})
</script>
<template>
  <section class="page-wrap">
    <header class="page-head">
      <div><h2>我的资料</h2><p>共 {{ documents.length }} 份资料</p></div>
      <el-button type="primary" :icon="Upload" @click="startUpload">上传资料</el-button>
    </header>

    <div class="panel files" v-loading="loading">
      <div class="filters">
        <el-input v-model="keyword" :prefix-icon="Search" aria-label="搜索文件名" placeholder="搜索文件名" clearable />
        <el-select v-model="filter" clearable filterable :value-on-clear="''" placeholder="全部课程" aria-label="按课程筛选">
          <el-option v-for="course in courses" :key="course.id" :label="course.title" :value="course.id" />
        </el-select>
      </div>
      <div class="line heading"><span>文件名</span><span>所属课程</span><span>大小</span><span>上传日期</span><span>操作</span></div>
      <div class="line item" v-for="doc in visible" :key="doc.id">
        <div class="name">
          <FileMark :name="doc.filename" />
          <div class="min-w-0">
            <p class="truncate" :title="doc.filename">{{ doc.filename }}</p>
            <small class="truncate">{{ courseName(doc.course_id) }} · {{ fileSize(doc.file_size) }}</small>
          </div>
        </div>
        <span class="truncate">{{ courseName(doc.course_id) }}</span>
        <span>{{ fileSize(doc.file_size) }}</span>
        <time>{{ new Date(doc.created_at).toLocaleDateString('zh-CN') }}</time>
        <div class="actions">
          <!-- <button class="tool" title="下载资料" :aria-label="'下载 '+doc.filename" @click="download(doc)"><el-icon><Download /></el-icon></button> -->
          <button class="tool danger" title="删除资料" :aria-label="'删除 '+doc.filename" @click="remove(doc)"><el-icon><Delete /></el-icon></button>
        </div>
      </div>
      <div v-if="!loading && !visible.length" class="blank">
        <el-icon><FolderOpened /></el-icon>
        <strong>{{ keyword || filter ? '没有匹配的资料' : '还没有资料' }}</strong>
        <button v-if="keyword || filter" class="tool" @click="keyword = ''; filter = ''">清除筛选</button>
        <p v-else>上传课程资料后，你可以在这里查找和下载文件。</p>
      </div>
    </div>

    <el-dialog v-model="showUpload" title="上传资料" width="480px" :close-on-click-modal="false" :close-on-press-escape="!busy" :show-close="!busy">
      <input type="file" ref="input" hidden accept=".txt,.md,.pdf,.docx,.pptx" @change="selectFile" />
      <button class="drop" :class="{ dragging }" :disabled="busy" @click="input?.click()"
        @dragover.prevent="dragging = true" @dragleave="dragging = false" @drop.prevent="choose($event.dataTransfer?.files)">
        <template v-if="selected">
          <FileMark :name="selected.name" />
          <strong>{{ selected.name }}</strong><span>{{ fileSize(selected.size) }} · 点击重新选择</span>
        </template>
        <template v-else>
          <el-icon><UploadFilled /></el-icon>
          <strong>点击选择文件，或拖到这里</strong><span>TXT、MD、PDF、DOCX、PPTX</span>
        </template>
      </button>
      <el-form label-position="top">
        <el-form-item label="所属课程">
          <el-select v-model="courseId" :disabled="busy" clearable filterable :value-on-clear="''" placeholder="不归入课程">
            <el-option v-for="course in courses" :key="course.id" :label="course.title" :value="course.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button :disabled="busy" @click="showUpload = false">取消</el-button>
        <el-button type="primary" :loading="busy" :disabled="!selected" @click="upload">确认上传</el-button>
      </template>
    </el-dialog>
  </section>
</template>

<style scoped>
.files { overflow: hidden; min-height: 285px; }
.filters { display: flex; gap: 12px; padding: 20px 24px; }
.filters .el-input { max-width: 350px; }
.filters .el-select { width: 192px; flex-shrink: 0; }
.line { display: grid; grid-template-columns: minmax(0, 2.4fr) minmax(0, 1.2fr) 95px 112px 80px; gap: 14px; align-items: center; padding: 15px 24px; }
.heading { color: var(--muted); background: #f6f9f7; font-size: 13px; padding-block: 12px; }
.heading span:last-child { text-align: center; }
.item { color: #5b7066; font-size: 14px; border-top: 1px solid #ebf0ed; }
.item:hover { background: #fbfdfb; }
.name, .actions { display: flex; align-items: center; gap: 12px; }
.name p { color: var(--ink); font-weight: 550; font-size: 15px; }
.name small { display: none; }
.actions { justify-content: center; gap: 6px; }
.drop { width: 100%; min-height: 168px; display: flex; flex-direction: column; gap: 8px; align-items: center; justify-content: center;
  border-radius: 13px; border: 1px dashed #9cbeb1; background: #f7fbf8; color: var(--muted); padding: 20px; margin-bottom: 18px; font-size: 13px; }
.drop strong { font-size: 15px; color: var(--pine); overflow-wrap: anywhere; max-width: 100%; }
.drop .el-icon { font-size: 36px; color: #468973; }
.drop:hover, .dragging { background: #eaf5ef; border-color: var(--pine); }
@media (max-width: 1020px) {
  .line { grid-template-columns: minmax(0, 1fr) 74px; gap: 4px; padding: 14px; }
  .heading, .item > span, time { display: none; }
  .name small { display: block; margin-top: 4px; }
  .filters { padding: 14px; }
}
@media (max-width: 560px) {
  .filters { flex-direction: column; }
  .filters .el-select, .filters .el-input { max-width: none; width: 100%; }
  .name { gap: 7px; }
}
</style>
