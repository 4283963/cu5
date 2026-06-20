import { defineStore } from 'pinia'
import { ref } from 'vue'
import { dashboardApi } from '@/api/dashboard'
import type { DashboardResponse, CatRecord } from '@/types'

export const useDashboardStore = defineStore('dashboard', () => {
  const loading = ref(false)
  const data = ref<DashboardResponse | null>(null)
  const cats = ref<CatRecord[]>([])
  const catsTotal = ref(0)
  const errorMessage = ref('')

  async function fetchOverview() {
    loading.value = true
    errorMessage.value = ''
    try {
      data.value = await dashboardApi.overview()
    } catch (e) {
      errorMessage.value = (e as Error).message
    } finally {
      loading.value = false
    }
  }

  async function fetchCats(params: {
    page?: number
    page_size?: number
    rescue_status?: string
    health_status?: string
    location?: string
  }) {
    try {
      const res = await dashboardApi.cats(params)
      cats.value = res.data
      catsTotal.value = res.total
    } catch (e) {
      errorMessage.value = (e as Error).message
    }
  }

  return { loading, data, cats, catsTotal, errorMessage, fetchOverview, fetchCats }
})
