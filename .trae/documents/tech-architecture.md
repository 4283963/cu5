## 1. 架构设计

```mermaid
graph TD
    subgraph "前端层"
        F1["Vue 3 SPA"]
        F2["Vue Router 路由"]
        F3["Pinia 状态管理"]
        F4["ECharts 可视化"]
        F5["Axios HTTP 客户端"]
    end

    subgraph "后端层"
        B1["FastAPI 框架"]
        B2["API 路由层"]
        B3["业务服务层"]
        B4["Pandas 数据处理"]
        B5["算法计算层"]
    end

    subgraph "数据层"
        D1["SQLite 数据库"]
        D2["本地文件存储"]
        D3["内存缓存"]
    end

    F1 --> F2
    F1 --> F3
    F1 --> F4
    F5 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B3 --> B5
    B3 --> D1
    B3 --> D2
    B4 --> D3
```

## 2. 技术说明

- 前端：Vue 3.4 + TypeScript + Vite + ECharts 5 + Pinia + Vue Router 4
- 样式：TailwindCSS 3
- 后端：Python 3.11 + FastAPI 0.109 + Pandas 2.2 + NumPy 1.26
- 初始化工具：Vite（前端）、pip（后端）
- 数据库：SQLite（轻量级本地存储，便于部署）
- 数据处理：Pandas 用于数据清洗、聚合、统计计算
- 文件上传：支持分片上传，后端分片合并与解析

## 3. 路由定义

| 前端路由 | 页面用途 |
|----------|---------|
| /upload | 历史数据分片上传与解析页面 |
| /dashboard | 救助多维指标对比看板 |
| /optimization | 低效路线诊断优化模块 |
| / | 首页重定向到 /dashboard |

| 后端 API 路由 | 方法 | 用途 |
|--------------|------|------|
| /api/upload/chunk | POST | 上传单个文件分片 |
| /api/upload/merge | POST | 合并分片并触发解析 |
| /api/upload/status/{task_id} | GET | 查询上传解析任务状态 |
| /api/data/preview/{task_id} | GET | 获取解析后的数据预览 |
| /api/data/confirm | POST | 确认数据入库 |
| /api/dashboard/kpi | GET | 获取 KPI 概览数据 |
| /api/dashboard/trend | GET | 获取时间趋势数据 |
| /api/dashboard/region | GET | 获取区域对比数据 |
| /api/dashboard/heatmap | GET | 获取热力分布数据 |
| /api/dashboard/sterilization | GET | 获取绝育状态数据 |
| /api/routes/list | GET | 获取救助路线列表 |
| /api/routes/detail/{route_id} | GET | 获取路线详情 |
| /api/routes/optimize/{route_id} | POST | 执行路线优化 |
| /api/routes/compare/{route_id} | GET | 获取优化前后对比数据 |

## 4. API 类型定义

```typescript
// 上传相关
interface ChunkUploadRequest {
  fileId: string;
  chunkIndex: number;
  totalChunks: number;
  chunk: Blob;
  fileName: string;
}

interface UploadTaskResponse {
  taskId: string;
  status: 'uploading' | 'parsing' | 'completed' | 'error';
  progress: number;
  message?: string;
}

interface DataPreviewResponse {
  taskId: string;
  totalRows: number;
  columns: string[];
  sampleData: Record<string, any>[];
  anomalies: { row: number; reason: string }[];
  fieldMapping: Record<string, string>;
}

// 看板相关
interface KPIData {
  totalRescues: number;
  rescueTrend: number;
  sterilizationRate: number;
  sterilizationTrend: number;
  breedingDeclineRate: number;
  breedingTrend: number;
  activeRegions: number;
  regionTrend: number;
}

interface TrendPoint {
  period: string;
  rescueCount: number;
  breedingCount: number;
  sterilizationCount: number;
}

interface RegionData {
  regionId: string;
  regionName: string;
  rescueCount: number;
  sterilizationRate: number;
  breedingChange: number;
  efficiency: number;
}

interface HeatmapPoint {
  lng: number;
  lat: number;
  value: number;
}

interface SterilizationData {
  sterilized: number;
  unsterilized: number;
  monthlyRate: { month: string; rate: number }[];
}

// 路线相关
interface RouteItem {
  routeId: string;
  routeName: string;
  date: string;
  volunteer: string;
  totalDistance: number;
  totalTime: number;
  catCount: number;
  efficiencyScore: number;
  region: string;
}

interface RouteDetail {
  routeId: string;
  gpsTrajectory: { lng: number; lat: number; timestamp: string }[];
  checkpoints: { lng: number; lat: number; catId?: string; status: string }[];
  overlaps: { area: string; count: number }[];
  detours: { from: number; to: number; extraDistance: number }[];
}

interface OptimizeResult {
  routeId: string;
  originalDistance: number;
  optimizedDistance: number;
  savedDistance: number;
  savedDistancePercent: number;
  originalTime: number;
  optimizedTime: number;
  savedTime: number;
  originalCheckpoints: { lng: number; lat: number }[];
  optimizedCheckpoints: { lng: number; lat: number }[];
  suggestions: string[];
}
```

## 5. 服务端架构

```mermaid
graph LR
    subgraph "API 层"
        R1["upload_router.py"]
        R2["dashboard_router.py"]
        R3["routes_router.py"]
    end

    subgraph "服务层"
        S1["upload_service.py"]
        S2["data_processor.py"]
        S3["dashboard_service.py"]
        S4["route_optimizer.py"]
    end

    subgraph "数据层"
        D1["database.py"]
        D2["data_models.py"]
        D3["file_storage.py"]
    end

    subgraph "算法层"
        A1["metrics_calculator.py"]
        A2["route_algorithm.py"]
    end

    R1 --> S1
    R2 --> S3
    R3 --> S4
    S1 --> S2
    S2 --> D1
    S2 --> D3
    S2 --> A1
    S3 --> A1
    S3 --> D1
    S4 --> A2
    S4 --> D1
    A1 --> D2
    A2 --> D2
```

## 6. 数据模型

### 6.1 数据模型 ER 图

```mermaid
erDiagram
    REGION ||--o{ CAT : contains
    VOLUNTEER ||--o{ RESCUE_ROUTE : conducts
    RESCUE_ROUTE ||--o{ GPS_POINT : has
    RESCUE_ROUTE ||--o{ RESCUE_CHECKPOINT : has
    CAT ||--o{ RESCUE_CHECKPOINT : involved
    REGION ||--o{ BREEDING_STAT : tracks
    UPLOAD_TASK ||--o{ DATA_RECORD : produces

    REGION {
        string id PK
        string name
        float boundary_lng_min
        float boundary_lng_max
        float boundary_lat_min
        float boundary_lat_max
    }

    CAT {
        string id PK
        string region_id FK
        string status "sterilized/unsterilized"
        date first_seen
        date last_seen
    }

    VOLUNTEER {
        string id PK
        string name
        string phone
    }

    RESCUE_ROUTE {
        string id PK
        string volunteer_id FK
        string region_id FK
        string name
        date date
        float total_distance
        int total_minutes
        int cat_count
        float efficiency_score
    }

    GPS_POINT {
        string id PK
        string route_id FK
        float lng
        float lat
        datetime timestamp
    }

    RESCUE_CHECKPOINT {
        string id PK
        string route_id FK
        string cat_id FK
        float lng
        float lat
        string status
        datetime timestamp
    }

    BREEDING_STAT {
        string id PK
        string region_id FK
        string period "month/quarter"
        int breeding_count
        int rescue_count
    }

    UPLOAD_TASK {
        string id PK
        string file_name
        string status
        int total_chunks
        int uploaded_chunks
        datetime created_at
        string message
    }

    DATA_RECORD {
        string id PK
        string task_id FK
        string record_type "gps/rescue/breeding"
        json payload
        boolean is_valid
    }
```

### 6.2 项目目录结构

```
cu5/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── api/
│   │   ├── __init__.py
│   │   ├── upload_router.py
│   │   ├── dashboard_router.py
│   │   └── routes_router.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── upload_service.py
│   │   ├── data_processor.py
│   │   ├── dashboard_service.py
│   │   └── route_optimizer.py
│   ├── algorithms/
│   │   ├── __init__.py
│   │   ├── metrics_calculator.py
│   │   └── route_algorithm.py
│   ├── data/
│   │   ├── __init__.py
│   │   ├── database.py
│   │   ├── models.py
│   │   └── file_storage.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── upload.py
│   │   ├── dashboard.py
│   │   └── routes.py
│   └── sample_data/
│       └── generate_mock.py
└── frontend/
    ├── package.json
    ├── vite.config.ts
    ├── tsconfig.json
    ├── tailwind.config.js
    ├── index.html
    ├── src/
    │   ├── main.ts
    │   ├── App.vue
    │   ├── router/
    │   │   └── index.ts
    │   ├── stores/
    │   │   ├── upload.ts
    │   │   ├── dashboard.ts
    │   │   └── routes.ts
    │   ├── api/
    │   │   ├── index.ts
    │   │   ├── upload.ts
    │   │   ├── dashboard.ts
    │   │   └── routes.ts
    │   ├── views/
    │   │   ├── UploadView.vue
    │   │   ├── DashboardView.vue
    │   │   └── OptimizationView.vue
    │   ├── components/
    │   │   ├── upload/
    │   │   │   ├── UploadZone.vue
    │   │   │   ├── ProgressBar.vue
    │   │   │   └── DataPreview.vue
    │   │   ├── dashboard/
    │   │   │   ├── KPICard.vue
    │   │   │   ├── TrendChart.vue
    │   │   │   ├── RegionChart.vue
    │   │   │   ├── HeatMap.vue
    │   │   │   └── SterilizationChart.vue
    │   │   └── optimization/
    │   │       ├── RouteList.vue
    │   │       ├── RouteDetail.vue
    │   │       ├── OptimizeResult.vue
    │   │       └── RouteCompare.vue
    │   ├── types/
    │   │   └── index.ts
    │   └── assets/
    │       └── main.css
    └── public/
```
