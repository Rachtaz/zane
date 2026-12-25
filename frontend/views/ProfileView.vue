<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Lock, User } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { authApi } from '../src/services/api'
import { useAuthStore } from '../src/stores/auth'
import { errorMessage } from '../src/services/http'

const auth = useAuthStore()
const router = useRouter()
const displayName = ref(auth.user?.display_name || '')
const password = reactive({ old: '', next: '', confirm: '' })
const saving = ref(false)
const changing = ref(false)
async function saveProfile() {
  if (saving.value) return
  saving.value = true
  try {
    await authApi.updateMe(displayName.value)
    await auth.loadMe()
    ElMessage.success('个人资料已更新')
  } catch (error) { ElMessage.error(errorMessage(error)) }
  finally { saving.value = false }
}
async function changePassword() {
  if (changing.value) return
  if (password.next !== password.confirm) return ElMessage.error('两次输入的密码不一致')
  changing.value = true
  try {
    await authApi.password(password.old, password.next)
    auth.reset()
    ElMessage.success('密码已修改，请重新登录')
    await router.replace('/login')
  } catch (error) { ElMessage.error(errorMessage(error)) }
  finally { changing.value = false }
}
</script>
<template>
  <section class="page-wrap">
    <header class="page-head"><h2>个人资料</h2></header>
    <div class="settings">
      <section class="panel">
        <div class="profile-cover">
          <span>{{ (auth.user?.display_name || auth.user?.username || '学习者').slice(0, 1) }}</span>
        </div>
        <div class="profile-content">
          <h3 class="section-title"><el-icon><User /></el-icon>基本信息</h3>
          <dl>
            <dt>用户名</dt><dd>{{ auth.user?.username }}</dd>
            <dt>邮箱</dt><dd>{{ auth.user?.email }}</dd>
          </dl>
          <el-form label-position="top" @submit.prevent="saveProfile">
            <el-form-item label="显示名称">
              <el-input v-model="displayName" maxlength="64" placeholder="设置显示名称" autocomplete="nickname" />
            </el-form-item>
            <el-button native-type="submit" type="primary" :loading="saving">保存资料</el-button>
          </el-form>
        </div>
      </section>
      <section class="panel profile-content">
        <h3 class="section-title"><el-icon><Lock /></el-icon>修改密码</h3>
        <p class="subtle">修改成功后，请使用新密码重新登录。</p>
        <el-form label-position="top" @submit.prevent="changePassword">
          <el-form-item label="原密码"><el-input v-model="password.old" type="password" show-password autocomplete="current-password" placeholder="输入当前密码" required /></el-form-item>
          <el-form-item label="新密码"><el-input v-model="password.next" type="password" show-password autocomplete="new-password" placeholder="输入新密码" required /></el-form-item>
          <el-form-item label="确认新密码"><el-input v-model="password.confirm" type="password" show-password autocomplete="new-password" placeholder="再次输入新密码" required /></el-form-item>
          <el-button native-type="submit" type="primary" :loading="changing">修改密码并重新登录</el-button>
        </el-form>
      </section>
    </div>
  </section>
</template>
<style scoped>
.page-wrap { max-width: 1060px; }
.settings { display: grid; grid-template-columns: repeat(2, minmax(0,1fr)); gap: 22px; }
.panel { overflow: hidden; }
.profile-cover {
  background: url('../src/assets/login-landscape.svg') center 62% / cover;
  height: 114px;
  position: relative;
}
.profile-cover span {
  display: grid; place-items: center; width: 76px; height: 76px; border-radius: 50%; border: 4px solid white;
  background: #d9ece2; color: var(--pine); font-size: 28px; font-weight: 650; position: absolute; bottom: -28px; left: 28px;
}
.profile-content { padding: clamp(20px, 2.6vw, 34px); }
.profile-cover + .profile-content { padding-top: 48px; }
.subtle { margin: 8px 0 24px; }
dl { display: grid; grid-template-columns: 72px 1fr; gap: 14px; margin: 22px 0; font-size: 14px; }
dt { color: var(--muted); }
dd { overflow-wrap: anywhere; }
.el-button { margin-top: 6px; }
@media (max-width: 940px) { .settings { grid-template-columns: minmax(0,1fr); } }
</style>
