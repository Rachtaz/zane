import { defineStore } from 'pinia'
import { ref } from 'vue'
import { authApi } from '../services/api'
import { clearTokens, saveTokens } from '../services/tokens'
import type { User } from '../types'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  async function loadMe() { user.value = (await authApi.me()).data }
  async function login(username: string, password: string) {
    saveTokens((await authApi.login(username, password)).data)
    await loadMe()
  }
  function reset() { clearTokens(); user.value = null }
  async function logout() { try { await authApi.logout() } finally { reset() } }
  return { user, login, loadMe, reset, logout }
})