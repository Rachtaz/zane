import http from './http'
import type { Course, CourseSave, Document, Note, NoteSave, RegisterIn, TokenPair, User } from '../types'

export const authApi = {
  register: (data: RegisterIn) => http.post<User>('/auth/register', data),
  login: (username: string, password: string) => http.post<TokenPair>('/auth/login', new URLSearchParams({ username, password })),
  me: () => http.get<User>('/auth/me'),
  updateMe: (display_name: string) => http.put<User>('/auth/me', { display_name }),
  logout: () => http.post('/auth/logout'),
  password: (old_password: string, new_password: string) => http.post('/auth/password', { old_password, new_password }),
}
// courseApi, documentApi, noteApi
export const courseApi = {
  list: () => http.get<Course[]>('/courses'),
  create: (data: CourseSave) => http.post<Course>('/courses', data),
  update: (id: string, data: CourseSave) => http.put<Course>(`/courses/${id}`, data),
  remove: (id: string) => http.delete(`/courses/${id}`),
}
export const documentApi = {
  list: (course_id?: string) => http.get<Document[]>('/documents', { params: { course_id: course_id || undefined } }),
  upload: (file: File, courseId?: string) => {
    const form = new FormData(); form.append('file', file)
    if (courseId) form.append('course_id', courseId)
    return http.post<Document>('/documents/upload', form)
  },
  download: (id: string) => http.get<Blob>(`/documents/${id}/download`, { responseType: 'blob' }),
  remove: (id: string) => http.delete(`/documents/${id}`),
}
export const noteApi = {
  list: (course_id?: string) => http.get<Note[]>('/notes', { params: { course_id: course_id || undefined } }),
  create: (data: NoteSave) => http.post<Note>('/notes', data),
  update: (id: string, data: NoteSave) => http.patch<Note>(`/notes/${id}`, data),
  remove: (id: string) => http.delete(`/notes/${id}`),
  append: (id: string, content: string) => http.post<Note>('/notes/append', { id, content }),
}



// ai部分
export const chatApi = {
  ask: (
    question: string,
    document_ids: string[],
    mode: 'fast',
    history: ChatTurn[] = [],
  ) =>{
    const url = document_ids.length > 0 ? '/ai/rag' : '/ai'
    return http.post<{ answer: string }>(url, {
      question, document_ids, mode, history,
    })
  },
}

export interface ChatTurn {
  question: string
  answer: string
}
