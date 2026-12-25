import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from './stores/auth'
import { accessToken } from './services/tokens'
// import Layout from '../views/Layout.vue'
import LoginView from '../views/loginview.vue'
import RegisterView from '../views/registerview.vue'
import Layout from '../views/Layout.vue'
import OverviewView from '../views/OverviewView.vue'
import DashboardView from '../views/DashboardView.vue'
import CoursesView from '../views/CoursesView.vue'
import DocumentsView from '../views/DocumentsView.vue'
import NotesView from '../views/NotesView.vue'
import ProfileView from '../views/ProfileView.vue'
import AiView from '../views/AiView.vue'

const router = createRouter({ history: createWebHistory(), routes: [
  { path: '/login', component: LoginView, meta: { guest: true } },
  { path: '/register', component: RegisterView, meta: { guest: true } },
  { path: '/', component: Layout, meta: { auth: true } , 
  children:[
    { path: '', component: OverviewView },
    { path: '/DashboardView', component: DashboardView },
    { path: 'courses', component: CoursesView },
    { path: 'documents', component: DocumentsView },
    { path: 'notes', component: NotesView },
    { path: 'profile', component: ProfileView },
    { path: 'Ai', component: AiView },
  ]}
  // { path: '/', component: Layout, meta: { auth: true }, children: [
     
  //  ,
  //   { path: 'documents', component: DocumentsView }, { path: 'notes', component: NotesView },
  //   { path: 'profile', component: ProfileView },
  // ] },
  // { path: '/:pathMatch(.*)*', redirect: '/' },
] })
router.beforeEach(async to => {
  const auth = useAuthStore()
  if (accessToken() && !auth.user) { try { await auth.loadMe() } catch { auth.reset() } }
  if (to.meta.auth && !auth.user) return '/login'
  if (to.meta.guest && auth.user) return '/'
  return true
})
export default router
