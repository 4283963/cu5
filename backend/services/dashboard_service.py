import pandas as pd
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from data.models import CatRecord
from algorithms.metrics_calculator import MetricsCalculator
from algorithms.prediction_algorithm import PopulationPredictor
from services.data_processor import data_processor

class DashboardService:
    def __init__(self, metrics: Optional[MetricsCalculator] = None):
        self.metrics = metrics or MetricsCalculator()
        self.predictor = PopulationPredictor()

    async def get_all_cats_df(self, db: AsyncSession) -> pd.DataFrame:
        result = await db.execute(select(CatRecord))
        records = list(result.scalars().all())
        if not records:
            return pd.DataFrame()
        data = []
        for r in records:
            data.append({
                "id": r.id,
                "cat_id": r.cat_id,
                "name": r.name,
                "location": r.location,
                "latitude": r.latitude,
                "longitude": r.longitude,
                "health_status": r.health_status,
                "age": r.age,
                "gender": r.gender,
                "breed": r.breed,
                "rescue_status": r.rescue_status,
                "description": r.description,
                "discovered_date": r.discovered_date
            })
        return pd.DataFrame(data)

    async def get_dashboard_data(self, db: AsyncSession) -> Dict[str, Any]:
        df = await self.get_all_cats_df(db)
        overview = self.metrics.calculate_overview(df)
        health_dist = self.metrics.calculate_health_distribution(df)
        age_dist = self.metrics.calculate_age_distribution(df)
        gender_dist = self.metrics.calculate_gender_distribution(df)
        top_locations = self.metrics.calculate_top_locations(df)
        rescue_trend = self.metrics.calculate_trend(df, "discovered_date", 30)
        discovery_trend = self.metrics.calculate_trend(df, "discovered_date", 30)
        breed_dist = self.metrics.calculate_breed_distribution(df)
        rescue_status_dist = self.metrics.calculate_rescue_status_distribution(df)
        return {
            "overview": overview,
            "health_distribution": health_dist,
            "age_distribution": age_dist,
            "gender_distribution": gender_dist,
            "top_locations": top_locations,
            "rescue_trend": rescue_trend,
            "discovery_trend": discovery_trend,
            "breed_distribution": breed_dist,
            "rescue_status_distribution": rescue_status_dist
        }

    async def get_cat_list(
        self,
        db: AsyncSession,
        page: int = 1,
        page_size: int = 20,
        rescue_status: Optional[str] = None,
        health_status: Optional[str] = None,
        location: Optional[str] = None
    ) -> Dict[str, Any]:
        query = select(CatRecord)
        if rescue_status:
            query = query.where(CatRecord.rescue_status == rescue_status)
        if health_status:
            query = query.where(CatRecord.health_status == health_status)
        if location:
            query = query.where(CatRecord.location.like(f"%{location}%"))
        count_result = await db.execute(select(func.count()).select_from(query.subquery()))
        total = count_result.scalar_one()
        offset = (page - 1) * page_size
        query = query.order_by(CatRecord.created_at.desc()).offset(offset).limit(page_size)
        result = await db.execute(query)
        records = list(result.scalars().all())
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "data": records
        }

    async def import_records(self, db: AsyncSession, records: List[Dict], upload_file_id: Optional[int] = None) -> int:
        imported = 0
        from data.models import CatRecord as CatRecordModel
        for rec in records:
            cat_id = rec.get("cat_id")
            if not cat_id:
                continue
            existing = await db.execute(select(CatRecordModel).where(CatRecordModel.cat_id == cat_id))
            if existing.scalar_one_or_none():
                continue
            discovered_date = rec.get("discovered_date")
            if discovered_date is not None and isinstance(discovered_date, str):
                import pandas as pd
                try:
                    discovered_date = pd.to_datetime(discovered_date).to_pydatetime()
                except Exception:
                    discovered_date = None
            cat = CatRecordModel(
                cat_id=cat_id,
                name=rec.get("name"),
                location=rec.get("location"),
                latitude=rec.get("latitude"),
                longitude=rec.get("longitude"),
                health_status=rec.get("health_status"),
                age=rec.get("age"),
                gender=rec.get("gender"),
                breed=rec.get("breed"),
                rescue_status=rec.get("rescue_status") or "待救助",
                description=rec.get("description"),
                discovered_date=discovered_date,
                upload_file_id=upload_file_id
            )
            db.add(cat)
            imported += 1
        await db.commit()
        return imported

    async def predict_population(
        self,
        db: AsyncSession,
        sterilization_rate: float,
        food_amount_kg: float,
    ) -> Dict[str, Any]:
        df = await self.get_all_cats_df(db)
        return self.predictor.predict(df, sterilization_rate, food_amount_kg)


dashboard_service = DashboardService()
