import request from './index'
import type { DashboardResponse, CatListResponse, PredictionRequest, PredictionResponse } from '@/types'

export const dashboardApi = {
  overview() {
    return request.get<any, DashboardResponse>('/dashboard/overview')
  },

  cats(params: {
    page?: number
    page_size?: number
    rescue_status?: string
    health_status?: string
    location?: string
  }) {
    return request.get<any, CatListResponse>('/dashboard/cats', { params })
  },

  predict(data: PredictionRequest) {
    return request.post<any, PredictionResponse>('/dashboard/predict', data)
  },
}
