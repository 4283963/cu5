from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class RescuePointRequest(BaseModel):
    name: str
    location: Optional[str] = None
    latitude: float
    longitude: float
    point_type: Optional[str] = None
    capacity: int = 0
    priority: float = 1.0
    is_hospital: bool = False


class RescuePointResponse(BaseModel):
    id: int
    name: str
    location: Optional[str] = None
    latitude: float
    longitude: float
    point_type: Optional[str] = None
    capacity: int
    priority: float
    is_hospital: bool
    created_at: datetime

    class Config:
        from_attributes = True


class RoutePoint(BaseModel):
    point_id: Optional[int] = None
    name: str
    latitude: float
    longitude: float
    sequence: int
    distance_from_previous: Optional[float] = None


class RouteLeg(BaseModel):
    from_name: str
    to_name: str
    distance: float
    duration: Optional[float] = None


class RouteOptimizeRequest(BaseModel):
    start_point: Optional[RoutePoint] = None
    points: List[RoutePoint]
    end_point: Optional[RoutePoint] = None
    return_to_start: bool = False
    speed_kmh: float = 30.0


class OptimizedRouteResponse(BaseModel):
    route_name: Optional[str] = None
    total_distance: float
    total_duration: float
    point_count: int
    optimized: bool = True
    duplicate_coverage: float
    detour_ratio: float
    original_points: List[RoutePoint] = Field(default_factory=list)
    ordered_points: List[RoutePoint]
    legs: List[RouteLeg]
    warnings: List[str] = Field(default_factory=list)


class RouteSaveRequest(BaseModel):
    route_name: str
    total_distance: float
    total_duration: float
    point_count: int
    optimized: bool = True
    duplicate_coverage: float = 0.0
    detour_ratio: float = 0.0
    route_data: str


class RouteResponse(BaseModel):
    id: int
    route_name: Optional[str] = None
    total_distance: float
    total_duration: float
    point_count: int
    optimized: bool
    duplicate_coverage: float
    detour_ratio: float
    route_data: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class RouteListResponse(BaseModel):
    total: int
    routes: List[RouteResponse]


class RouteComparison(BaseModel):
    id: int
    route_id: int
    route_name: Optional[str] = None
    total_distance: float
    total_duration: float
    point_count: int
    optimized: bool
    duplicate_coverage: float
    detour_ratio: float
    efficiency_score: float
    route_data: Optional[str] = None
    created_at: datetime


class RouteCompareResponse(BaseModel):
    route_a: RouteComparison
    route_b: RouteComparison
    metrics: List[dict]
