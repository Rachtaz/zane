<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { Delete, EditPen, Plus, Reading, Search } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { courseApi } from '../src/services/api'
import { errorMessage } from '../src/services/http'
import { confirmDelete } from '../src/utils/confirm'
import type { Course } from '../src/types'

const courses = ref<Course[]>([])
const editing = ref('')
const busy = ref(false)
const loading = ref(true)
const showForm = ref(false)
const keyword = ref('')
const form = reactive({ title: '', description: '' })
const filtered = computed(() => courses.value.filter(item =>
  [item.title, item.description].join(' ').toLowerCase().includes(keyword.value.trim().toLowerCase())
))

async function load() { courses.value = (await courseApi.list()).data }
function edit(course?: Course) {
  editing.value = course?.id || ''
  form.title = course?.title || ''
  form.description = course?.description || ''
  showForm.value = true
}
async function save() {
  if (busy.value || !form.title.trim()) return
  busy.value = true
  try {
    if (editing.value) await courseApi.update(editing.value, form)
    else await courseApi.create(form)
    showForm.value = false
    keyword.value = ''
    await load()
    ElMessage.success('课程已保存')
  } catch (error) { ElMessage.error(errorMessage(error)) }
  finally { busy.value = false }
}
async function remove(course: Course) {
  if (!await confirmDelete(`删除课程“${course.title}”？资料和笔记会保留并解除课程关联。`)) return
  try { await courseApi.remove(course.id); await load() }
  catch (error) { ElMessage.error(errorMessage(error)) }
}
onMounted(async () => {
  try { await load() }
  catch (error) { ElMessage.error(errorMessage(error)) }
  finally { loading.value = false }
})
</script>

<template>
  <section class="page-wrap">
    <header class="page-head">
      <div><h2>我的课程</h2><p>共 {{ courses.length }} 门课程</p></div>
      <el-button type="primary" :icon="Plus" @click="edit()">新建课程</el-button>
    </header>
    <el-input class="find-course" placeholder="搜索课程名称或说明" aria-label="搜索课程" :prefix-icon="Search" v-model="keyword" clearable />
    <div class="shelf" v-loading="loading">
      <article class="course panel" v-for="course in filtered" :key="course.id">
        <div class="cover">
          <svg viewBox="0 0 360 100" preserveAspectRatio="none" aria-hidden="true">
            <path fill="currentColor" opacity=".12" d="M0 48 Q65 18 134 56T270 49T380 18V110H0Z"/>
            <path fill="currentColor" opacity=".22" d="M0 66 Q70 24 160 70T306 56T390 62V100H0Z"/>
            <path fill="currentColor" opacity=".24" d="M0 94Q47 50 140 82T305 77T380 85V105H0Z"/>
          </svg>
          <span class="sun" />
          <el-icon><Reading /></el-icon>
        </div>
        <div class="summary">
          <h3>{{ course.title }}</h3>
          <p class="subtle">{{ course.description || '暂无课程说明' }}</p>
        </div>
        <footer class="row-between">
          <RouterLink :to="{ path: '/documents', query: { course: course.id } }">查看资料 →</RouterLink>
          <div class="flex gap-1">
            <button class="tool" title="编辑课程" @click="edit(course)"><el-icon><EditPen /></el-icon>编辑</button>
            <button class="tool danger" title="删除课程" :aria-label="'删除课程 '+course.title" @click="remove(course)"><el-icon><Delete /></el-icon></button>
          </div>
        </footer>
      </article>
      <div v-if="!loading && !filtered.length" class="blank panel">
        <el-icon><Reading /></el-icon>
        <strong>{{ keyword ? '没有匹配的课程' : '还没有课程' }}</strong>
        <span>{{ keyword ? '试试其他关键词' : '新建课程后，就可以按课程整理资料和笔记。' }}</span>
      </div>
    </div>
    <el-dialog v-model="showForm" :title="editing ? '编辑课程' : '新建课程'" width="490px" :close-on-click-modal="false" :show-close="!busy" :close-on-press-escape="!busy">
      <el-form label-position="top" @submit.prevent="save" :disabled="busy">
        <el-form-item label="课程名称"><el-input v-model="form.title" placeholder="例如 Python 程序设计" maxlength="120" show-word-limit /></el-form-item>
        <el-form-item label="课程说明"><el-input v-model="form.description" type="textarea" placeholder="记录课程内容或学习目标（可选）" :rows="4" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showForm = false" :disabled="busy">取消</el-button>
        <el-button type="primary" :loading="busy" :disabled="!form.title.trim()" @click="save">{{ editing ? '保存修改' : '创建课程' }}</el-button>
      </template>
    </el-dialog>
  </section>
</template>

<style scoped>
.find-course { max-width: 370px; margin-bottom: 22px; }
.shelf { display: grid; grid-template-columns: repeat(auto-fill,minmax(min(100%,290px),1fr)); gap: 20px; min-height: 220px; }
.course { display: flex; flex-direction: column; min-width: 0; overflow: hidden; transition: box-shadow .2s; }
.course:hover { box-shadow: 0 8px 26px #193e3510; }
.cover { color: #196c56; height: 94px; background: #dfeee4; position: relative; display: flex; align-items: center; padding: 22px; }
.course:nth-child(4n+2) .cover { color: #985a32; background: #faeddb; }
.course:nth-child(4n+3) .cover { color: #436984; background: #e2edf5; }
.course:nth-child(4n) .cover { color: #70618d; background: #eee9f4; }
.cover > svg { position: absolute; inset: 0; width: 100%; height: 100%; z-index: 1; }
.sun { position: absolute; right: 16%; top: 19px; width: 35px; height: 35px; background: #fffadb; border-radius: 50%; }
.cover .el-icon { width: 46px; height: 46px; border-radius: 14px; font-size: 25px; background: #ffffffcf; z-index: 1; }
.summary { padding: 20px; flex: 1; overflow-wrap: anywhere; }
h3 { font-size: 18px; font-weight: 650; margin-bottom: 8px; }
.summary p { white-space: pre-wrap; max-height: 7em; overflow-y: auto; }
footer { border-top: 1px solid var(--line); padding: 10px 14px 10px 20px; }
footer a { color: var(--pine); font-size: 14px; font-weight: 600; }
footer a:hover { text-decoration: underline; }
.blank { grid-column: 1/-1; }
</style>
