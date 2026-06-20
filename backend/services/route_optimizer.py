import json
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from data.models import RescuePoint, RescueRoute
from algorithms.route_algorithm import RouteOptimizerFacade


class RouteOptimizerService:
    def __init__(self, optimizer: Optional[RouteOptimizerFacade] = None):
        self.optimizer = optimizer or RouteOptimizerFacade()

    async def create_rescue_point(self, db: AsyncSession, data: Dict[str, Any]) -> RescuePoint:
        point = RescuePoint(
            name=data["name"],
            location=data.get("location"),
            latitude=data["latitude"],
            longitude=data["longitude"],
            point_type=data.get("point_type"),
            capacity=data.get("capacity", 0),
            priority=data.get("priority", 1.0),
            is_hospital=data.get("is_hospital", False)
        )
        db.add(point)
        await db.commit()
        await db.refresh(point)
        return point

    async def get_all_points(self, db: AsyncSession) -> List[RescuePoint]:
        result = await db.execute(select(RescuePoint).order_by(RescuePoint.created_at.desc()))
        return list(result.scalars().all())

    async def get_point_by_id(self, db: AsyncSession, point_id: int) -> Optional[RescuePoint]:
        result = await db.execute(select(RescuePoint).where(RescuePoint.id == point_id))
        return result.scalar_one_or_none()

    async def delete_point(self, db: AsyncSession, point_id: int) -> bool:
        point = await self.get_point_by_id(db, point_id)
        if not point:
            return False
        await db.delete(point)
        await db.commit()
        return True

    def optimize_route(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        speed_kmh = request_data.get("speed_kmh", 30.0)
        return_to_start = request_data.get("return_to_start", False)
        start_point_data = request_data.get("start_point")
        end_point_data = request_data.get("end_point")
        points_data = request_data.get("points", [])
        self.optimizer = RouteOptimizerFacade(speed_kmh=speed_kmh)
        points = [{"name": p["name"], "latitude": p["latitude"], "longitude": p["longitude"], "point_id": p.get("point_id")} for p in points_data]
        start = None
        if start_point_data:
            start = {
                "name": start_point_data["name"],
                "latitude": start_point_data["latitude"],
                "longitude": start_point_data["longitude"],
                "point_id": start_point_data.get("point_id")
            }
        end = None
        if end_point_data:
            end = {
                "name": end_point_data["name"],
                "latitude": end_point_data["latitude"],
                "longitude": end_point_data["longitude"],
                "point_id": end_point_data.get("point_id")
            }
        return self.optimizer.optimize_route(
            points=points,
            start_point=start,
            end_point=end,
            return_to_start=return_to_start
        )

    async def save_route(self, db: AsyncSession, data: Dict[str, Any]) -> RescueRoute:
        route = RescueRoute(
            route_name=data.get("route_name"),
            total_distance=data.get("total_distance", 0.0),
            total_duration=data.get("total_duration", 0.0),
            point_count=data.get("point_count", 0),
            optimized=data.get("optimized", True),
            duplicate_coverage=data.get("duplicate_coverage", 0.0),
            detour_ratio=data.get("detour_ratio", 0.0),
            route_data=data.get("route_data")
        )
        db.add(route)
        await db.commit()
        await db.refresh(route)
        return route

    async def get_all_routes(self, db: AsyncSession, page: int = 1, page_size: int = 20) -> Dict[str, Any]:
        count_result = await db.execute(select(func.count(RescueRoute.id)))
        total = count_result.scalar_one()
        offset = (page - 1) * page_size
        result = await db.execute(
            select(RescueRoute).order_by(RescueRoute.created_at.desc()).offset(offset).limit(page_size)
        )
        routes = list(result.scalars().all())
        return {"total": total, "routes": routes}

    async def get_route_by_id(self, db: AsyncSession, route_id: int) -> Optional[RescueRoute]:
        result = await db.execute(select(RescueRoute).where(RescueRoute.id == route_id))
        return result.scalar_one_or_none()

    async def delete_route(self, db: AsyncSession, route_id: int) -> bool:
        route = await self.get_route_by_id(db, route_id)
        if not route:
            return False
        await db.delete(route)
        await db.commit()
        return True

    @staticmethod
    def _efficiency_score(route: "RescueRoute") -> float:
        dup = float(route.duplicate_coverage or 0.0)
        detour = float(route.detour_ratio or 1.0)
        score = max(0.0, 100.0 - dup * 100 - max(0.0, (detour - 1.0)) * 50)
        return round(score, 1)

    async def compare_routes(self, db: AsyncSession, route_id_a: int, route_id_b: int) -> Dict[str, Any]:
        route_a = await self.get_route_by_id(db, route_id_a)
        route_b = await self.get_route_by_id(db, route_id_b)
        if not route_a or not route_b:
            missing = [str(x) for x in [route_id_a, route_id_b] if not (route_a if x == route_id_a else route_b)]
            raise ValueError(f"路线不存在: {', '.join(missing)}")

        def build(route: "RescueRoute") -> Dict[str, Any]:
            return {
                "id": route.id,
                "route_id": route.id,
                "route_name": route.route_name,
                "total_distance": float(route.total_distance or 0.0),
                "total_duration": float(route.total_duration or 0.0),
                "point_count": int(route.point_count or 0),
                "optimized": bool(route.optimized),
                "duplicate_coverage": float(route.duplicate_coverage or 0.0),
                "detour_ratio": max(1.0, float(route.detour_ratio or 1.0)),
                "efficiency_score": self._efficiency_score(route),
                "route_data": None,
                "created_at": route.created_at,
            }

        ra = build(route_a)
        rb = build(route_b)
        metrics = [
            {
                "key": "total_distance",
                "label": "总距离(km)",
                "value_a": round(ra["total_distance"] / 1000, 3),
                "value_b": round(rb["total_distance"] / 1000, 3),
                "unit": "km",
                "lower_better": True,
            },
            {
                "key": "total_duration",
                "label": "总耗时(min)",
                "value_a": round(ra["total_duration"], 1),
                "value_b": round(rb["total_duration"], 1),
                "unit": "min",
                "lower_better": True,
            },
            {
                "key": "point_count",
                "label": "救助点数",
                "value_a": ra["point_count"],
                "value_b": rb["point_count"],
                "unit": "个",
                "lower_better": False,
            },
            {
                "key": "duplicate_coverage",
                "label": "重复覆盖率(%)",
                "value_a": round(ra["duplicate_coverage"] * 100, 2),
                "value_b": round(rb["duplicate_coverage"] * 100, 2),
                "unit": "%",
                "lower_better": True,
            },
            {
                "key": "detour_ratio",
                "label": "绕行系数",
                "value_a": round(ra["detour_ratio"], 3),
                "value_b": round(rb["detour_ratio"], 3),
                "unit": "",
                "lower_better": True,
            },
            {
                "key": "efficiency_score",
                "label": "效率评分",
                "value_a": ra["efficiency_score"],
                "value_b": rb["efficiency_score"],
                "unit": "分",
                "lower_better": False,
            },
        ]
        return {"route_a": ra, "route_b": rb, "metrics": metrics}


route_optimizer_service = RouteOptimizerService()
