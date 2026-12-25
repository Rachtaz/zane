<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../src/stores/auth'
import { errorMessage } from '../src/services/http'

const form=reactive({username:'',password:''})
const busy=ref(false)
const router=useRouter()
const auth=useAuthStore()
async function submit(){
    busy.value=true
    try {
        await auth.login(form.username,form.password);
        await router.replace('/')
    } catch (error) {ElMessage.error(errorMessage(error));}
    finally{busy.value=false}
}
</script>
<template>
  <main class="login-page study-background">
    <section class="login-panel" aria-labelledby="login-title">
      <div class="landscape">
        <div class="brand">
          <img src="/book.svg" alt="">
          学习助手
        </div>
        <blockquote class="quote">
          <p>温故而知新，<br />可以为师矣。</p>
          <cite>《论语·为政》</cite>
        </blockquote>
      </div>

      <div class="login-content">
        <h1 id="login-title">欢迎回来</h1>
        <p class="intro">登录学习助手，继续你的学习。</p>
        <el-form class="login-form" @submit.prevent="submit" label-position="top">
          <el-form-item label="用户名">
            <el-input v-model="form.username" autocomplete="username" placeholder="请输入用户名">
              <template #prefix>
                <svg class="field-icon" viewBox="0 0 24 24" aria-hidden="true">
                  <circle cx="12" cy="8" r="4" />
                  <path d="M4.5 21v-1a7.5 6 0 0 1 15 0v1" />
                </svg>
              </template>
            </el-input>
          </el-form-item>
          <el-form-item label="密码">
            <el-input v-model="form.password" type="password" show-password
              autocomplete="current-password" placeholder="请输入密码">
              <template #prefix>
                <svg class="field-icon" viewBox="0 0 24 24" aria-hidden="true">
                  <rect x="4.5" y="10" width="15" height="11" rx="2.5" />
                  <path d="M7.5 10V7.5a4.5 4.5 0 0 1 9 0V10M12 14.5v2.2" />
                </svg>
              </template>
            </el-input>
          </el-form-item>
          <el-button class="submit" native-type="submit" type="primary" :loading="busy">
            登录
            <svg class="arrow" viewBox="0 0 24 24" aria-hidden="true">
              <path d="M4 12h16m-6-6 6 6-6 6" />
            </svg>
          </el-button>
        </el-form>
        <p class="register">还没有账号？<RouterLink to="/register">注册账号</RouterLink></p>
      </div>
    </section>
  </main>
</template>

<style scoped src="../src/auth.css"></style>
