<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Close, Fold, SwitchButton } from '@element-plus/icons-vue'
import { useAuthStore } from '../src/stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const drawer = ref(false)
const name = computed(() => auth.user?.display_name || auth.user?.username || '学习者')
const pages = [
  { to: '/', label: '概览', icon: 'overview' },
  { to: '/DashboardView', label: '学习空间', icon: 'space' },
  { to: '/courses', label: '课程', icon: 'course' },
  { to: '/documents', label: '资料', icon: 'document' },
  { to: '/notes', label: '笔记', icon: 'note' },
  { to: '/Ai', label: 'AI 助手', icon: 'assistant' },
  { to: '/profile', label: '个人资料', icon: 'profile' },
]
watch(() => route.path, () => { drawer.value = false })
async function logout() {
  try { await auth.logout() }
  finally { await router.replace('/login') }
}
</script>

<template>
  <div class="shell study-background">
    <svg width="0" height="0" aria-hidden="true" class="absolute">
      <symbol id="nav-overview" viewBox="0 0 24 24"><rect x="3" y="3" width="7" height="7" rx="1.5" /> <rect x="14" y="3" width="7" height="7" rx="1.5" /> <rect x="3" y="14" width="7" height="7" rx="1.5" /> <rect x="14" y="14" width="7" height="7" rx="1.5" /></symbol>
      <symbol id="nav-course" viewBox="0 0 24 24"><path d="m2 9 10-5 10 5-10 5zM6 11v6q6 5 12 0v-6m4-2v7" /></symbol>
      <symbol id="nav-document" viewBox="0 0 24 24"><path d="M3 7a2 2 0 0 1 2-2h5l2 3h7a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2ZM3 11h18" /></symbol>
      <symbol id="nav-note" viewBox="0 0 24 24"><path d="M14 4H6a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8M9 15l1-4 8-8 3 3-8 8z" /></symbol>
      <symbol id="nav-profile" viewBox="0 0 24 24"><circle cx="12" cy="8" r="4" /> <path d="M4 21a8 6 0 0 1 16 0" /></symbol>
      <symbol id="nav-space" viewBox="0 0 24 24"><path d="M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14" /></symbol>
      <symbol id="nav-assistant" viewBox="0 0 24 24"><path d="M10 5q1 7 8 8-7 1-8 8-1-7-8-8 7-1 8-8Zm9-3v6m-3-3h6" /></symbol>
    </svg>
    <header class="mobile-bar">
      <button class="tool" aria-label="打开导航" @click="drawer = true"><el-icon><Fold /></el-icon></button>
      <RouterLink class="brand" to="/"><img src="/book.svg" alt="">学习助手</RouterLink>
      <RouterLink to="/profile" aria-label="个人资料" class="portrait">{{ name.slice(0, 1) }}</RouterLink>
    </header>
    <button v-if="drawer" class="veil" aria-label="关闭导航" @click="drawer = false" />
    <aside class="rail" :class="{ open: drawer }" @keydown.esc="drawer = false">
      <div class="rail-head">
        <RouterLink class="brand" to="/" @click="drawer = false"><img src="/book.svg" alt="">学习助手</RouterLink>
        <button aria-label="收起导航" class="tool close" @click="drawer = false"><el-icon><Close /></el-icon></button>
      </div>
      <nav aria-label="主导航">
        <template v-for="(page, index) in pages" :key="page.to">
          <p v-if="index === 2">学习管理</p>
          <p v-if="index === 6">账户</p>
          <RouterLink :to="page.to" @click="drawer = false">
            <svg viewBox="0 0 24 24" aria-hidden="true"><use :href="'#nav-' + page.icon" /></svg>
            {{ page.label }}
          </RouterLink>
        </template>
      </nav>
      <div class="hills" aria-hidden="true" />
      <footer>
        <RouterLink to="/profile" class="account" @click="drawer = false">
          <span class="portrait">{{ name.slice(0, 1) }}</span>
          <span class="truncate">{{ name }}</span>
        </RouterLink>
        <button class="tool" aria-label="退出登录" title="退出登录" @click="logout"><el-icon><SwitchButton /></el-icon></button>
      </footer>
    </aside>
    <main class="workspace"><RouterView /></main>
  </div>
</template>

<style scoped>
.shell { display: grid; grid-template-columns: clamp(196px, 16vw, 236px) minmax(0, 1fr); min-height: 100dvh; }
.workspace { padding: var(--space); min-width: 0; }
.mobile-bar, .veil, .close { display: none; }
.rail {
  display: flex;
  flex-direction: column;
  position: sticky;
  top: 0;
  height: 100dvh;
  background: linear-gradient(#f1f8f3, #e7f2eb 74%, #f3f7ed);
  border-right: 1px solid #d4e3d9;
  overflow-y: auto;
}
.rail-head, .brand, nav a, footer, .account, .mobile-bar { align-items: center; }
.rail-head, .brand, nav a, footer, .account { display: flex; }
.rail-head { padding: 30px 22px 28px; justify-content: space-between; }
.brand { color: #123e34; font-size: 20px; font-weight: 700; letter-spacing: .05em; gap: 11px; }
.brand img { width: 35px; }
nav { padding: 0 15px 16px; }
nav p { margin: 25px 16px 9px; color: #627e70; font-size: 12px; letter-spacing: .12em; }
nav a {
  height: 45px;
  padding: 0 16px;
  margin-bottom: 4px;
  border-radius: 11px;
  gap: 14px;
  font-size: 15px;
  color: #345b50;
  transition: background .18s, color .18s;
}
nav a:hover { background: #dceee3; }
nav a.router-link-exact-active {
  background: var(--pine);
  box-shadow: 0 5px 12px #13645122;
  color: white;
  font-weight: 600;
}
nav svg { height: 20px; width: 20px; fill: none; stroke: currentColor; stroke-width: 1.75; stroke-linecap: round; stroke-linejoin: round; }
.hills {
  flex: 1;
  margin-top: auto;
  max-height: 300px;
  mask-image: linear-gradient(transparent, black 48%);
  background: url('../src/assets/login-landscape.svg') center 80% / cover no-repeat;
  opacity: .67;
}
footer { margin-top: auto; background: #f7faf6; border-top: 1px solid #d9e7df; padding: 16px; gap: 6px; justify-content: space-between; }
.account { gap: 10px; font-size: 14px; font-weight: 600; min-width: 0; }
.portrait { background: #d9eae0; color: var(--pine); display: grid; place-items: center; width: 36px; height: 36px; border-radius: 50%; font-size: 16px; font-weight: 650; flex: none; }
@media (max-width: 840px) {
  .shell { display: block; }
  .mobile-bar { display: flex; height: var(--mobile-bar); justify-content: space-between; padding: 0 14px; background: #f3f8f2; border-bottom: 1px solid var(--line); }
  .mobile-bar .brand { font-size: 17px; }
  .mobile-bar .brand img { width: 29px; }
  .veil { display: block; position: fixed; inset: 0; background: #16372f55; z-index: 50; }
  .rail { position: fixed; width: min(264px, 86vw); left: 0; z-index: 51; visibility: hidden; }
  .rail.open { visibility: visible; }
  .close { display: inline-flex; }
}
</style>
