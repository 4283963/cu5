// ============ 上传相关类型 ============
export interface UploadInitRequest {
  filename: string
  total_chunks: number
  file_size: number
}

export interface UploadInitResponse {
  upload_id: string
  message: string
}

export interface ChunkUploadResponse {
  upload_id: string
  chunk_index: number
  received: boolean
}

export interface MergeResponse {
  success: boolean
  upload_id: string
  filename: string
  original_name: string
  message: string
}

export interface UploadStatus {
  upload_id: string
  status: string
  chunk_count: number
  total_chunks: number
  progress: number
}

export interface UploadFileItem {
  id: number
  filename: string
  original_name: string
  file_type: string | null
  file_size: number | null
  total_chunks: number
  status: string
  upload_id: string
  created_at: string
}

export interface ParsedRecord {
  total_records: number
  success_count: number
  failed_count: number
  sample_data: Record<string, unknown>[]
}

export interface DataImportResponse {
  file_id: number
  original_name: string
  parsed_records: number
  imported_records: number
  message: string
}

// ============ 仪表盘相关类型 ============
export interface RescueOverview {
  total_cats: number
  rescued_cats: number
  pending_cats: number
  in_treatment: number
  rescue_rate: number
}

export interface HealthDistribution {
  healthy: number
  minor_injury: number
  serious_injury: number
  sick: number
  unknown: number
}

export interface AgeDistribution {
  kitten: number
  young: number
  adult: number
  senior: number
  unknown: number
}

export interface LocationStats {
  location: string
  count: number
  latitude: number | null
  longitude: number | null
}

export interface TrendData {
  date: string
  count: number
}

export interface DashboardResponse {
  overview: RescueOverview
  health_distribution: HealthDistribution
  age_distribution: AgeDistribution
  gender_distribution: Record<string, number>
  top_locations: LocationStats[]
  rescue_trend: TrendData[]
  discovery_trend: TrendData[]
  breed_distribution: Record<string, number>
  rescue_status_distribution: Record<string, number>
}

export interface CatRecord {
  id: number
  cat_id: string
  name: string | null
  location: string | null
  latitude: number | null
  longitude: number | null
  health_status: string | null
  age: string | null
  gender: string | null
  breed: string | null
  rescue_status: string | null
  description: string | null
  discovered_date: string | null
}

export interface CatListResponse {
  total: number
  page: number
  page_size: number
  data: CatRecord[]
}

// ============ 繁衍趋势预测相关类型 ============
export interface PredictionRequest {
  sterilization_rate: number
  food_amount_kg: number
}

export interface AgeStructure {
  kitten: number
  young: number
  adult: number
  senior: number
  unknown: number
}

export interface HistoricalCoefficients {
  total_cats: number
  stray_base: number
  historical_sterilization_rate: number
  breeding_age_ratio: number
  health_ratio: number
  rescue_rate: number
  age_structure: AgeStructure
}

export interface PredictionInputs {
  sterilization_rate: number
  food_amount_kg: number
}

export interface PredictionResult {
  current_stray_base: number
  predicted_count: number
  annual_births: number
  annual_deaths: number
  death_rate: number
  carrying_factor: number
  food_demand_kg: number
  food_supply_ratio: number
  growth_rate: number
  net_change: number
}

export interface PredictionResponse {
  historical_coefficients: HistoricalCoefficients
  inputs: PredictionInputs
  prediction: PredictionResult
}

// ============ 路线优化相关类型 ============
export interface RescuePoint {
  id: number
  name: string
  location: string | null
  latitude: number
  longitude: number
  point_type: string | null
  capacity: number
  priority: number
  is_hospital: boolean
  created_at: string
}

export interface RescuePointRequest {
  name: string
  location?: string | null
  latitude: number
  longitude: number
  point_type?: string | null
  capacity: number
  priority: number
  is_hospital: boolean
}

export interface RoutePoint {
  point_id?: number | null
  name: string
  latitude: number
  longitude: number
  sequence: number
  distance_from_previous?: number | null
}

export interface RouteLeg {
  from_name: string
  to_name: string
  distance: number
  duration: number | null
}

export interface RouteOptimizeRequest {
  start_point?: RoutePoint | null
  points: RoutePoint[]
  end_point?: RoutePoint | null
  return_to_start: boolean
  speed_kmh: number
}

export interface OptimizedRoute {
  route_name: string | null
  total_distance: number
  total_duration: number
  point_count: number
  optimized: boolean
  duplicate_coverage: number
  detour_ratio: number
  original_points: RoutePoint[]
  ordered_points: RoutePoint[]
  legs: RouteLeg[]
  warnings: string[]
}

export interface RouteItem {
  id: number
  route_name: string | null
  total_distance: number
  total_duration: number
  point_count: number
  optimized: boolean
  duplicate_coverage: number
  detour_ratio: number
  route_data: string | null
  created_at: string
}

export interface RouteListResponse {
  total: number
  routes: RouteItem[]
}

export interface CompareMetric {
  key: string
  label: string
  value_a: number
  value_b: number
  unit: string
  lower_better: boolean
}

export interface RouteCompareResponse {
  route_a: RouteItem & { efficiency_score: number }
  route_b: RouteItem & { efficiency_score: number }
  metrics: CompareMetric[]
}
