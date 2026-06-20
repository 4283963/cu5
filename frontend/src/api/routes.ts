import request from './index'
import type {
  RescuePoint,
  RescuePointRequest,
  RouteOptimizeRequest,
  OptimizedRoute,
  RouteItem,
  RouteListResponse,
} from '@/types'

export const routesApi = {
  listPoints() {
    return request.get<any, RescuePoint[]>('/routes/points')
  },

  createPoint(data: RescuePointRequest) {
    return request.post<any, RescuePoint>('/routes/points', data)
  },

  deletePoint(id: number) {
    return request.delete<any, { success: boolean; message: string }>(`/routes/points/${id}`)
  },

  optimize(data: RouteOptimizeRequest) {
    return request.post<any, OptimizedRoute>('/routes/optimize', data)
  },

  listRoutes(page = 1, page_size = 20) {
    return request.get<any, RouteListResponse>('/routes', { params: { page, page_size } })
  },

  compareRoutes(routeA: number, routeB: number) {
    return request.get<any, import('@/types').RouteCompareResponse>('/routes/compare', {
      params: { route_a: routeA, route_b: routeB },
    })
  },

  getRoute(id: number) {
    return request.get<any, RouteItem>(`/routes/${id}`)
  },

  deleteRoute(id: number) {
    return request.delete<any, { success: boolean; message: string }>(`/routes/${id}`)
  },
}
