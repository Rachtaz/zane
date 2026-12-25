<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Lock, Message, User } from '@element-plus/icons-vue'
import { authApi } from '../src/services/api'
import { errorMessage } from '../src/services/http'

const form = reactive({ username: '', email: '', password: '', confirm_password: '' })
const busy = ref(false)
const router = useRouter()

async function submit() {
  if (form.password !== form.confirm_password) return ElMessage.error('两次输入的密码不一致')
  busy.value = true
  try {
    await authApi.register(form)
    ElMessage.success('注册成功，请登录')
    await router.push('/login')
  } catch (error) { ElMessage.error(errorMessage(error)) }
  finally { busy.value = false }
}
</script>

<template>
  <main class="login-page study-background signup">
    <section class="login-panel" aria-labelledby="signup-title">
      <div class="landscape">
        <div class="brand">
          <img src="/book.svg" alt="">
          学习助手
        </div>
        <blockquote class="quote">
          <p>学而时习之，<br />不亦说乎？</p>
          <cite>《论语·学而》</cite>
        </blockquote>
      </div>

      <div class="login-content">
        <h1 id="signup-title">创建账号</h1>
        <p class="intro">在学习助手里整理课程、资料和笔记。</p>
        <el-form class="login-form" label-position="top" @submit.prevent="submit">
          <el-form-item label="用户名">
            <el-input v-model="form.username" :prefix-icon="User" autocomplete="username" placeholder="设置用户名" required />
          </el-form-item>
          <el-form-item label="邮箱">
            <el-input v-model="form.email" type="email" :prefix-icon="Message" autocomplete="email" placeholder="请输入邮箱" required />
          </el-form-item>
          <el-form-item label="密码">
            <el-input v-model="form.password" type="password" :prefix-icon="Lock" show-password autocomplete="new-password" placeholder="设置登录密码" required />
          </el-form-item>
          <el-form-item label="确认密码">
            <el-input v-model="form.confirm_password" type="password" :prefix-icon="Lock" show-password autocomplete="new-password" placeholder="再次输入密码" required />
          </el-form-item>
          <el-button class="submit" native-type="submit" type="primary" :loading="busy">注册账号</el-button>
        </el-form>
        <p class="register">已有账号？<RouterLink to="/login">返回登录</RouterLink></p>
      </div>
    </section>
  </main>
</template>
<style scoped src="../src/auth.css"></style>
