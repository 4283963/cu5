from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from data.database import get_db
from schemas.dashboard import DashboardResponse, CatListResponse, PredictionRequest, PredictionResponse
from services.dashboard_service import dashboard_service

router = APIRouter(prefix="/api/dashboard", tags=["仪表盘"])


@router.get("/overview", response_model=DashboardResponse)
async def get_dashboard_overview(
    db: AsyncSession = Depends(get_db)
):
    return await dashboard_service.get_dashboard_data(db)


@router.post("/predict", response_model=PredictionResponse)
async def predict_population(
    req: PredictionRequest,
    db: AsyncSession = Depends(get_db),
):
    return await dashboard_service.predict_population(
        db,
        sterilization_rate=req.sterilization_rate,
        food_amount_kg=req.food_amount_kg,
    )


@router.get("/cats", response_model=CatListResponse)
async def get_cat_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    rescue_status: Optional[str] = Query(None, description="救助状态过滤"),
    health_status: Optional[str] = Query(None, description="健康状态过滤"),
    location: Optional[str] = Query(None, description="位置关键词搜索"),
    db: AsyncSession = Depends(get_db)
):
    result = await dashboard_service.get_cat_list(
        db, page=page, page_size=page_size,
        rescue_status=rescue_status,
        health_status=health_status,
        location=location
    )
    return result
