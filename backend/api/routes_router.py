from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from data.database import get_db
from schemas.routes import (
    RescuePointRequest, RescuePointResponse,
    RouteOptimizeRequest, OptimizedRouteResponse,
    RouteSaveRequest, RouteResponse, RouteListResponse, RouteCompareResponse
)
from services.route_optimizer import route_optimizer_service

router = APIRouter(prefix="/api/routes", tags=["路线优化"])


@router.post("/points", response_model=RescuePointResponse)
async def create_rescue_point(
    req: RescuePointRequest,
    db: AsyncSession = Depends(get_db)
):
    return await route_optimizer_service.create_rescue_point(db, req.model_dump())


@router.get("/points", response_model=List[RescuePointResponse])
async def list_rescue_points(
    db: AsyncSession = Depends(get_db)
):
    return await route_optimizer_service.get_all_points(db)


@router.get("/points/{point_id}", response_model=RescuePointResponse)
async def get_rescue_point(
    point_id: int,
    db: AsyncSession = Depends(get_db)
):
    point = await route_optimizer_service.get_point_by_id(db, point_id)
    if not point:
        raise HTTPException(status_code=404, detail="救助点不存在")
    return point


@router.delete("/points/{point_id}")
async def delete_rescue_point(
    point_id: int,
    db: AsyncSession = Depends(get_db)
):
    success = await route_optimizer_service.delete_point(db, point_id)
    if not success:
        raise HTTPException(status_code=404, detail="救助点不存在")
    return {"success": True, "message": "删除成功"}


@router.post("/optimize", response_model=OptimizedRouteResponse)
async def optimize_route(req: RouteOptimizeRequest):
    result = route_optimizer_service.optimize_route(req.model_dump())
    return result


@router.post("/save", response_model=RouteResponse)
async def save_route(
    req: RouteSaveRequest,
    db: AsyncSession = Depends(get_db)
):
    return await route_optimizer_service.save_route(db, req.model_dump())


@router.get("", response_model=RouteListResponse)
async def list_routes(
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db)
):
    return await route_optimizer_service.get_all_routes(db, page, page_size)


@router.get("/compare", response_model=RouteCompareResponse)
async def compare_routes(
    route_a: int = Query(..., description="第一条路线ID"),
    route_b: int = Query(..., description="第二条路线ID"),
    db: AsyncSession = Depends(get_db)
):
    try:
        return await route_optimizer_service.compare_routes(db, route_a, route_b)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{route_id}", response_model=RouteResponse)
async def get_route(
    route_id: int,
    db: AsyncSession = Depends(get_db)
):
    route = await route_optimizer_service.get_route_by_id(db, route_id)
    if not route:
        raise HTTPException(status_code=404, detail="路线不存在")
    return route


@router.delete("/{route_id}")
async def delete_route(
    route_id: int,
    db: AsyncSession = Depends(get_db)
):
    success = await route_optimizer_service.delete_route(db, route_id)
    if not success:
        raise HTTPException(status_code=404, detail="路线不存在")
    return {"success": True, "message": "删除成功"}
