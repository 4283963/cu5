import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
from collections import Counter


class MetricsCalculator:
    HEALTH_MAPPING = {
        "健康": "healthy",
        "healthy": "healthy",
        "轻微受伤": "minor_injury",
        "minor_injury": "minor_injury",
        "轻伤": "minor_injury",
        "重伤": "serious_injury",
        "serious_injury": "serious_injury",
        "serious": "serious_injury",
        "生病": "sick",
        "sick": "sick",
        "患病": "sick",
    }

    AGE_MAPPING = {
        "幼猫": "kitten",
        "kitten": "kitten",
        "幼年": "kitten",
        "青年": "young",
        "young": "young",
        "成年": "adult",
        "adult": "adult",
        "老年": "senior",
        "senior": "senior",
    }

    RESCUE_STATUS_MAPPING = {
        "待救助": "pending",
        "pending": "pending",
        "救助中": "in_treatment",
        "in_treatment": "in_treatment",
        "已救助": "rescued",
        "rescued": "rescued",
        "已领养": "adopted",
        "adopted": "adopted",
    }

    @classmethod
    def calculate_overview(cls, df: pd.DataFrame) -> Dict:
        if df.empty:
            return {
                "total_cats": 0,
                "rescued_cats": 0,
                "pending_cats": 0,
                "in_treatment": 0,
                "rescue_rate": 0.0
            }
        total = len(df)
        rescue_status_series = df["rescue_status"].fillna("未知").map(
            lambda x: cls.RESCUE_STATUS_MAPPING.get(x.lower() if isinstance(x, str) else str(x), "pending")
        )
        rescued = (rescue_status_series.isin(["rescued", "adopted"])).sum()
        pending = (rescue_status_series == "pending").sum()
        in_treatment = (rescue_status_series == "in_treatment").sum()
        rescue_rate = round((rescued / total * 100), 2) if total > 0 else 0.0
        return {
            "total_cats": int(total),
            "rescued_cats": int(rescued),
            "pending_cats": int(pending),
            "in_treatment": int(in_treatment),
            "rescue_rate": float(rescue_rate)
        }

    @classmethod
    def calculate_health_distribution(cls, df: pd.DataFrame) -> Dict:
        if df.empty:
            return {"healthy": 0, "minor_injury": 0, "serious_injury": 0, "sick": 0, "unknown": 0}
        health_series = df["health_status"].fillna("未知").map(
            lambda x: cls.HEALTH_MAPPING.get(x.lower() if isinstance(x, str) else str(x), "unknown")
        )
        counts = health_series.value_counts().to_dict()
        return {
            "healthy": int(counts.get("healthy", 0)),
            "minor_injury": int(counts.get("minor_injury", 0)),
            "serious_injury": int(counts.get("serious_injury", 0)),
            "sick": int(counts.get("sick", 0)),
            "unknown": int(counts.get("unknown", 0))
        }

    @classmethod
    def calculate_age_distribution(cls, df: pd.DataFrame) -> Dict:
        if df.empty:
            return {"kitten": 0, "young": 0, "adult": 0, "senior": 0, "unknown": 0}
        age_series = df["age"].fillna("未知").map(
            lambda x: cls.AGE_MAPPING.get(x.lower() if isinstance(x, str) else str(x), "unknown")
        )
        counts = age_series.value_counts().to_dict()
        return {
            "kitten": int(counts.get("kitten", 0)),
            "young": int(counts.get("young", 0)),
            "adult": int(counts.get("adult", 0)),
            "senior": int(counts.get("senior", 0)),
            "unknown": int(counts.get("unknown", 0))
        }

    @classmethod
    def calculate_gender_distribution(cls, df: pd.DataFrame) -> Dict[str, int]:
        if df.empty:
            return {}
        gender_series = df["gender"].fillna("未知")
        return {str(k): int(v) for k, v in gender_series.value_counts().to_dict().items()}

    @classmethod
    def calculate_breed_distribution(cls, df: pd.DataFrame) -> Dict[str, int]:
        if df.empty:
            return {}
        breed_series = df["breed"].fillna("未知")
        return {str(k): int(v) for k, v in breed_series.value_counts().head(10).to_dict().items()}

    @classmethod
    def calculate_rescue_status_distribution(cls, df: pd.DataFrame) -> Dict[str, int]:
        if df.empty:
            return {}
        status_series = df["rescue_status"].fillna("未知")
        return {str(k): int(v) for k, v in status_series.value_counts().to_dict().items()}

    @classmethod
    def calculate_top_locations(cls, df: pd.DataFrame, top_n: int = 10) -> List[Dict]:
        if df.empty:
            return []
        if "location" not in df.columns:
            return []
        loc_group = df.groupby("location").agg({
            "cat_id": "count",
            "latitude": "mean",
            "longitude": "mean"
        }).reset_index()
        loc_group = loc_group.rename(columns={"cat_id": "count"})
        loc_group = loc_group.sort_values("count", ascending=False).head(top_n)
        result = []
        for _, row in loc_group.iterrows():
            result.append({
                "location": str(row["location"]),
                "count": int(row["count"]),
                "latitude": float(row["latitude"]) if pd.notna(row["latitude"]) else None,
                "longitude": float(row["longitude"]) if pd.notna(row["longitude"]) else None
            })
        return result

    @classmethod
    def calculate_trend(cls, df: pd.DataFrame, date_col: str, days: int = 30) -> List[Dict]:
        if df.empty or date_col not in df.columns:
            return []
        df_copy = df.copy()
        df_copy[date_col] = pd.to_datetime(df_copy[date_col], errors="coerce")
        df_copy = df_copy.dropna(subset=[date_col])
        if df_copy.empty:
            return []
        end_date = df_copy[date_col].max()
        start_date = end_date - pd.Timedelta(days=days)
        mask = (df_copy[date_col] >= start_date) & (df_copy[date_col] <= end_date)
        df_filtered = df_copy.loc[mask]
        if df_filtered.empty:
            return []
        daily = df_filtered.groupby(df_filtered[date_col].dt.date).size().reset_index(name="count")
        daily.columns = ["date", "count"]
        daily = daily.sort_values("date")
        all_dates = pd.date_range(start=start_date.date(), end=end_date.date(), freq="D")
        daily["date"] = pd.to_datetime(daily["date"])
        daily = daily.set_index("date").reindex(all_dates, fill_value=0).reset_index()
        daily.columns = ["date", "count"]
        result = []
        for _, row in daily.iterrows():
            result.append({
                "date": row["date"].strftime("%Y-%m-%d"),
                "count": int(row["count"])
            })
        return result
