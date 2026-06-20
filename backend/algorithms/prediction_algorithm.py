import pandas as pd
import numpy as np
from typing import Dict, Any
from algorithms.metrics_calculator import MetricsCalculator


class PopulationPredictor:
    FEMALE_RATIO = 0.5
    LITTERS_PER_YEAR = 2.5
    FOOD_PER_CAT_YEAR_KG = 18.0
    BASE_DEATH_RATE = 0.35
    HEALTH_DEATH_REDUCTION = 0.20
    MIN_DEATH_RATE = 0.12
    MIN_CARRYING_FACTOR = 0.5
    MAX_CARRYING_FACTOR = 1.6

    @classmethod
    def extract_historical_coefficients(cls, df: pd.DataFrame) -> Dict[str, Any]:
        if df.empty:
            return {
                "total_cats": 0,
                "stray_base": 0,
                "historical_sterilization_rate": 0.0,
                "breeding_age_ratio": 0.0,
                "health_ratio": 0.0,
                "rescue_rate": 0.0,
                "age_structure": {"kitten": 0, "young": 0, "adult": 0, "senior": 0, "unknown": 0},
            }
        total = len(df)
        rescue_series = df["rescue_status"].fillna("未知").map(
            lambda x: MetricsCalculator.RESCUE_STATUS_MAPPING.get(
                x.lower() if isinstance(x, str) else str(x), "pending"
            )
        )
        rescued = int((rescue_series.isin(["rescued", "adopted"])).sum())
        pending = int((rescue_series == "pending").sum())
        in_treatment = int((rescue_series == "in_treatment").sum())
        stray_base = pending + in_treatment
        historical_sterilization_rate = round(rescued / total, 4) if total > 0 else 0.0

        age_series = df["age"].fillna("未知").map(
            lambda x: MetricsCalculator.AGE_MAPPING.get(
                x.lower() if isinstance(x, str) else str(x), "unknown"
            )
        )
        age_counts = age_series.value_counts().to_dict()
        kitten = int(age_counts.get("kitten", 0))
        young = int(age_counts.get("young", 0))
        adult = int(age_counts.get("adult", 0))
        senior = int(age_counts.get("senior", 0))
        unknown_age = int(age_counts.get("unknown", 0))
        breeding_age_count = young + adult
        known_age_total = kitten + young + adult + senior
        breeding_age_ratio = round(breeding_age_count / known_age_total, 4) if known_age_total > 0 else 0.0

        health_series = df["health_status"].fillna("未知").map(
            lambda x: MetricsCalculator.HEALTH_MAPPING.get(
                x.lower() if isinstance(x, str) else str(x), "unknown"
            )
        )
        health_counts = health_series.value_counts().to_dict()
        healthy = int(health_counts.get("healthy", 0))
        health_ratio = round(healthy / total, 4) if total > 0 else 0.0

        return {
            "total_cats": int(total),
            "stray_base": int(stray_base),
            "historical_sterilization_rate": float(historical_sterilization_rate),
            "breeding_age_ratio": float(breeding_age_ratio),
            "health_ratio": float(health_ratio),
            "rescue_rate": round(rescued / total * 100, 2) if total > 0 else 0.0,
            "age_structure": {
                "kitten": kitten,
                "young": young,
                "adult": adult,
                "senior": senior,
                "unknown": unknown_age,
            },
        }

    @classmethod
    def predict(
        cls,
        df: pd.DataFrame,
        sterilization_rate: float,
        food_amount_kg: float,
    ) -> Dict[str, Any]:
        coef = cls.extract_historical_coefficients(df)
        stray_base = coef["stray_base"]
        breeding_age_ratio = coef["breeding_age_ratio"]
        health_ratio = coef["health_ratio"]

        sr = max(0.0, min(1.0, float(sterilization_rate)))
        food_kg = max(0.0, float(food_amount_kg))

        breeding_cats = stray_base * breeding_age_ratio * (1.0 - sr)
        annual_births = breeding_cats * cls.FEMALE_RATIO * cls.LITTERS_PER_YEAR

        death_rate = max(cls.MIN_DEATH_RATE, cls.BASE_DEATH_RATE - cls.HEALTH_DEATH_REDUCTION * health_ratio)
        annual_deaths = stray_base * death_rate

        food_demand = stray_base * cls.FOOD_PER_CAT_YEAR_KG
        if food_demand > 0:
            food_ratio = food_kg / food_demand
        else:
            food_ratio = 1.0
        carrying_factor = max(cls.MIN_CARRYING_FACTOR, min(cls.MAX_CARRYING_FACTOR, food_ratio))

        intermediate = stray_base + annual_births - annual_deaths
        predicted_count = max(0.0, intermediate * carrying_factor)

        growth_rate = round((predicted_count - stray_base) / stray_base * 100, 2) if stray_base > 0 else 0.0
        net_change = round(predicted_count - stray_base, 0)

        return {
            "historical_coefficients": coef,
            "inputs": {
                "sterilization_rate": round(sr, 4),
                "food_amount_kg": round(food_kg, 2),
            },
            "prediction": {
                "current_stray_base": int(stray_base),
                "predicted_count": int(round(predicted_count, 0)),
                "annual_births": int(round(annual_births, 0)),
                "annual_deaths": int(round(annual_deaths, 0)),
                "death_rate": round(death_rate, 4),
                "carrying_factor": round(carrying_factor, 4),
                "food_demand_kg": round(food_demand, 2),
                "food_supply_ratio": round(food_ratio, 4),
                "growth_rate": float(growth_rate),
                "net_change": int(net_change),
            },
        }


population_predictor = PopulationPredictor()
