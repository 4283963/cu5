from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime


class RescueOverview(BaseModel):
    total_cats: int
    rescued_cats: int
    pending_cats: int
    in_treatment: int
    rescue_rate: float


class HealthDistribution(BaseModel):
    healthy: int
    minor_injury: int
    serious_injury: int
    sick: int
    unknown: int


class AgeDistribution(BaseModel):
    kitten: int
    young: int
    adult: int
    senior: int
    unknown: int


class LocationStats(BaseModel):
    location: str
    count: int
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class TrendData(BaseModel):
    date: str
    count: int


class DashboardResponse(BaseModel):
    overview: RescueOverview
    health_distribution: HealthDistribution
    age_distribution: AgeDistribution
    gender_distribution: Dict[str, int]
    top_locations: List[LocationStats]
    rescue_trend: List[TrendData]
    discovery_trend: List[TrendData]
    breed_distribution: Dict[str, int]
    rescue_status_distribution: Dict[str, int]


class CatRecordResponse(BaseModel):
    id: int
    cat_id: str
    name: Optional[str] = None
    location: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    health_status: Optional[str] = None
    age: Optional[str] = None
    gender: Optional[str] = None
    breed: Optional[str] = None
    rescue_status: Optional[str] = None
    description: Optional[str] = None
    discovered_date: Optional[datetime] = None

    class Config:
        from_attributes = True


class CatListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    data: List[CatRecordResponse]


class PredictionRequest(BaseModel):
    sterilization_rate: float = Field(..., ge=0.0, le=1.0, description="预计绝育比例 (0-1)")
    food_amount_kg: float = Field(..., ge=0.0, description="区域投放猫粮总量 (kg)")


class AgeStructure(BaseModel):
    kitten: int
    young: int
    adult: int
    senior: int
    unknown: int


class HistoricalCoefficients(BaseModel):
    total_cats: int
    stray_base: int
    historical_sterilization_rate: float
    breeding_age_ratio: float
    health_ratio: float
    rescue_rate: float
    age_structure: AgeStructure


class PredictionInputs(BaseModel):
    sterilization_rate: float
    food_amount_kg: float


class PredictionResult(BaseModel):
    current_stray_base: int
    predicted_count: int
    annual_births: int
    annual_deaths: int
    death_rate: float
    carrying_factor: float
    food_demand_kg: float
    food_supply_ratio: float
    growth_rate: float
    net_change: int


class PredictionResponse(BaseModel):
    historical_coefficients: HistoricalCoefficients
    inputs: PredictionInputs
    prediction: PredictionResult
