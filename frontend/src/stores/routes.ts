import { defineStore } from 'pinia'
import { ref } from 'vue'
import { routesApi } from '@/api/routes'
import type {
  RescuePoint,
  RouteItem,
  OptimizedRoute,
  RouteOptimizeRequest,
  RouteCompareResponse,
} from '@/types'

export const useRoutesStore = defineStore('routes', () => {
  const points = ref<RescuePoint[]>([])
  const routes = ref<RouteItem[]>([])
  const routesTotal = ref(0)
  const optimized = ref<OptimizedRoute | null>(null)
  const compareResult = ref<RouteCompareResponse | null>(null)
  const compareLoading = ref(false)
  const loading = ref(false)
  const errorMessage = ref('')

  async function fetchPoints() {
    try {
      points.value = await routesApi.listPoints()
    } catch (e) {
      errorMessage.value = (e as Error).message
    }
  }

  async function createPoint(data: Parameters<typeof routesApi.createPoint>[0]) {
    await routesApi.createPoint(data)
    await fetchPoints()
  }

  async function deletePoint(id: number) {
    await routesApi.deletePoint(id)
    await fetchPoints()
  }

  async function fetchRoutes(page = 1, page_size = 20) {
    try {
      const res = await routesApi.listRoutes(page, page_size)
      routes.value = res.routes
      routesTotal.value = res.total
    } catch (e) {
      errorMessage.value = (e as Error).message
    }
  }

  async function optimizeRoute(req: RouteOptimizeRequest) {
    loading.value = true
    errorMessage.value = ''
    try {
      optimized.value = await routesApi.optimize(req)
      compareResult.value = null
    } catch (e) {
      errorMessage.value = (e as Error).message
      throw e
    } finally {
      loading.value = false
    }
  }

  async function compareRoutes(routeA: number, routeB: number) {
    compareLoading.value = true
    errorMessage.value = ''
    try {
      compareResult.value = await routesApi.compareRoutes(routeA, routeB)
    } catch (e) {
      errorMessage.value = (e as Error).message
      compareResult.value = null
      throw e
    } finally {
      compareLoading.value = false
    }
  }

  function clearCompare() {
    compareResult.value = null
  }

  async function deleteRoute(id: number) {
    await routesApi.deleteRoute(id)
    await fetchRoutes()
  }

  return {
    points,
    routes,
    routesTotal,
    optimized,
    compareResult,
    compareLoading,
    loading,
    errorMessage,
    fetchPoints,
    createPoint,
    deletePoint,
    fetchRoutes,
    optimizeRoute,
    compareRoutes,
    clearCompare,
    deleteRoute,
  }
})
