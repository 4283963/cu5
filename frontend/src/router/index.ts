import { createRouter, createWebHistory } from 'vue-router'
import UploadView from '@/views/UploadView.vue'
import DashboardView from '@/views/DashboardView.vue'
import OptimizationView from '@/views/OptimizationView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/dashboard' },
    { path: '/upload', name: 'upload', component: UploadView, meta: { title: '数据上传与解析' } },
    { path: '/dashboard', name: 'dashboard', component: DashboardView, meta: { title: '救助指标看板' } },
    { path: '/optimization', name: 'optimization', component: OptimizationView, meta: { title: '路线诊断优化' } },
  ],
})

export default router
