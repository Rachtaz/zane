import axios from 'axios'
import { accessToken } from './tokens'

const http = axios.create({ baseURL: '/api' })

http.interceptors.request.use(config => {
  const token = accessToken()
  if (token && !config.headers.has('Authorization')) {
    config.headers.set('Authorization', `Bearer ${token}`)
  }
  return config
})

export function errorMessage(error: unknown): string {
  if (axios.isAxiosError<{ detail?: unknown }>(error)) {
    const detail = error.response?.data?.detail
    if (typeof detail === 'string' && detail.trim()) return detail

    if (Array.isArray(detail)) {
      const messages = detail.flatMap(issue => {
        const message = issue?.msg
        return typeof message === 'string' && message.trim() ? [message] : []
      })
      if (messages.length) return messages.join('；')
    }
  }

  return error instanceof Error && error.message ? error.message : '请求失败，请稍后重试'
}

export default http
