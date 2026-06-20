import pandas as pd
import numpy as np
import random
import os
import json
from datetime import datetime, timedelta


LOCATIONS = [
    ("朝阳区望京SOHO", 39.9948, 116.4780),
    ("海淀区中关村", 39.9836, 116.3164),
    ("西城区西单", 39.9087, 116.3729),
    ("东城区王府井", 39.9099, 116.4107),
    ("丰台区方庄", 39.8643, 116.4348),
    ("石景山区八角", 39.9066, 116.2228),
    ("通州区北苑", 39.9088, 116.6569),
    ("昌平区回龙观", 40.0708, 116.3395),
    ("大兴区亦庄", 39.7929, 116.5054),
    ("顺义区后沙峪", 40.1308, 116.5784),
]

CAT_NAMES = [
    "小黄", "橘子", "花花", "咪咪", "小白", "大黑", "阿橘",
    "小咪", "团子", "球球", "豆豆", "糖糖", "咖啡", "奶盖",
    "布丁", "芝麻", "墨墨", "雪球", "芒果", "板栗"
]

BREEDS = [
    "中华田园猫", "橘猫", "狸花猫", "三花猫", "奶牛猫",
    "黑猫", "白猫", "玳瑁猫", "英短", "美短"
]

HEALTH_STATUSES = ["健康", "轻微受伤", "重伤", "生病", "未知"]
AGES = ["幼猫", "青年", "成年", "老年", "未知"]
GENDERS = ["公", "母", "未知"]
RESCUE_STATUSES = ["待救助", "救助中", "已救助", "已领养"]


def generate_cat_records(count: int = 100) -> pd.DataFrame:
    random.seed(42)
    np.random.seed(42)
    records = []
    for i in range(count):
        loc_name, lat_base, lon_base = random.choice(LOCATIONS)
        lat = lat_base + random.uniform(-0.02, 0.02)
        lon = lon_base + random.uniform(-0.02, 0.02)
        days_ago = random.randint(0, 60)
        discovered = datetime.now() - timedelta(days=days_ago, hours=random.randint(0, 23))
        records.append({
            "cat_id": f"CAT{i+1:04d}",
            "name": random.choice(CAT_NAMES),
            "location": loc_name,
            "latitude": round(lat, 6),
            "longitude": round(lon, 6),
            "health_status": random.choices(HEALTH_STATUSES, weights=[0.4, 0.25, 0.1, 0.15, 0.1])[0],
            "age": random.choice(AGES),
            "gender": random.choice(GENDERS),
            "breed": random.choice(BREEDS),
            "rescue_status": random.choices(RESCUE_STATUSES, weights=[0.45, 0.2, 0.25, 0.1])[0],
            "description": f"在{loc_name}附近发现的流浪猫",
            "discovered_date": discovered.strftime("%Y-%m-%d %H:%M:%S")
        })
    return pd.DataFrame(records)


def generate_rescue_points() -> pd.DataFrame:
    points = [
        {"name": "救助中心总部", "location": "朝阳区望京", "latitude": 39.9948, "longitude": 116.4780,
         "point_type": "总部", "capacity": 50, "priority": 1.0, "is_hospital": False},
        {"name": "宠物医院A", "location": "海淀区中关村", "latitude": 39.9836, "longitude": 116.3164,
         "point_type": "医院", "capacity": 20, "priority": 1.2, "is_hospital": True},
        {"name": "宠物医院B", "location": "西城区西单", "latitude": 39.9087, "longitude": 116.3729,
         "point_type": "医院", "capacity": 15, "priority": 1.1, "is_hospital": True},
        {"name": "喂养点1", "location": "东城区王府井", "latitude": 39.9099, "longitude": 116.4107,
         "point_type": "喂养点", "capacity": 0, "priority": 0.8, "is_hospital": False},
        {"name": "喂养点2", "location": "丰台区方庄", "latitude": 39.8643, "longitude": 116.4348,
         "point_type": "喂养点", "capacity": 0, "priority": 0.7, "is_hospital": False},
        {"name": "临时收容所", "location": "通州区北苑", "latitude": 39.9088, "longitude": 116.6569,
         "point_type": "收容所", "capacity": 30, "priority": 1.0, "is_hospital": False},
    ]
    return pd.DataFrame(points)


def save_sample_data(output_dir: str = None):
    if output_dir is None:
        output_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(output_dir, exist_ok=True)
    cat_df = generate_cat_records(100)
    csv_path = os.path.join(output_dir, "sample_cats.csv")
    excel_path = os.path.join(output_dir, "sample_cats.xlsx")
    cat_df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    cat_df.to_excel(excel_path, index=False, engine="openpyxl")
    points_df = generate_rescue_points()
    points_csv_path = os.path.join(output_dir, "sample_points.csv")
    points_df.to_csv(points_csv_path, index=False, encoding="utf-8-sig")
    print(f"已生成: {csv_path}")
    print(f"已生成: {excel_path}")
    print(f"已生成: {points_csv_path}")
    print(f"猫咪记录: {len(cat_df)} 条")
    print(f"救助点记录: {len(points_df)} 条")


async def seed_database(db):
    from data.models import CatRecord, RescuePoint, RescueRoute
    from sqlalchemy import select, func

    count_result = await db.execute(select(func.count(CatRecord.id)))
    cat_count = count_result.scalar_one()
    if cat_count == 0:
        cat_df = generate_cat_records(100)
        for _, row in cat_df.iterrows():
            discovered = None
            if pd.notna(row["discovered_date"]):
                discovered = pd.to_datetime(row["discovered_date"]).to_pydatetime()
            cat = CatRecord(
                    cat_id=row["cat_id"],
                    name=row["name"],
                    location=row["location"],
                    latitude=float(row["latitude"]),
                    longitude=float(row["longitude"]),
                    health_status=row["health_status"],
                    age=row["age"],
                    gender=row["gender"],
                    breed=row["breed"],
                    rescue_status=row["rescue_status"],
                    description=row["description"],
                    discovered_date=discovered
                )
            db.add(cat)
        await db.commit()
        print(f"已初始化 {len(cat_df)} 条猫咪模拟数据")

    count_result2 = await db.execute(select(func.count(RescuePoint.id)))
    point_count = count_result2.scalar_one()
    if point_count == 0:
        points_df = generate_rescue_points()
        for _, row in points_df.iterrows():
            point = RescuePoint(
                name=row["name"],
                location=row["location"],
                latitude=float(row["latitude"]),
                longitude=float(row["longitude"]),
                point_type=row["point_type"],
                capacity=int(row["capacity"]),
                priority=float(row["priority"]),
                is_hospital=bool(row["is_hospital"])
            )
            db.add(point)
        await db.commit()
        print(f"已初始化 {len(points_df)} 条救助点模拟数据")

    count_result3 = await db.execute(select(func.count(RescueRoute.id)))
    route_count = count_result3.scalar_one()
    if route_count == 0:
        sample_routes = [
            RescueRoute(
                route_name="朝阳片区原始路线",
                total_distance=28700.0,
                total_duration=57.4,
                point_count=5,
                optimized=False,
                duplicate_coverage=0.35,
                detour_ratio=1.42,
                route_data=None,
            ),
            RescueRoute(
                route_name="朝阳片区优化路线",
                total_distance=18300.0,
                total_duration=36.6,
                point_count=5,
                optimized=True,
                duplicate_coverage=0.08,
                detour_ratio=1.12,
                route_data=None,
            ),
            RescueRoute(
                route_name="海淀-西城环线诊断路线",
                total_distance=42500.0,
                total_duration=85.0,
                point_count=6,
                optimized=True,
                duplicate_coverage=0.15,
                detour_ratio=1.28,
                route_data=None,
            ),
        ]
        for r in sample_routes:
            db.add(r)
        await db.commit()
        print(f"已初始化 {len(sample_routes)} 条救助路线模拟数据")


if __name__ == "__main__":
    save_sample_data()
