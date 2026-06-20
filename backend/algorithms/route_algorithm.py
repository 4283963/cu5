import math
import numpy as np
from typing import List, Dict, Tuple, Any
from itertools import combinations


class Haversine:
    @staticmethod
    def distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        R = 6371.0
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        a = math.sin(dlat / 2) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c

    @staticmethod
    def duration(distance_km: float, speed_kmh: float = 30.0) -> float:
        if speed_kmh <= 0:
            return 0.0
        return (distance_km / speed_kmh) * 60


class NearestNeighborTSP:
    def __init__(self, speed_kmh: float = 30.0):
        self.speed_kmh = speed_kmh

    def _build_distance_matrix(self, points: List[Dict]) -> np.ndarray:
        n = len(points)
        matrix = np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                if i != j:
                    matrix[i][j] = Haversine.distance(
                        points[i]["latitude"], points[i]["longitude"],
                        points[j]["latitude"], points[j]["longitude"]
                    )
        return matrix

    def optimize(self, points: List[Dict], start_idx: int = 0, return_to_start: bool = False) -> Tuple[List[int], float]:
        if not points:
            return [], 0.0
        if len(points) == 1:
            return [0], 0.0
        n = len(points)
        dist_matrix = self._build_distance_matrix(points)
        visited = [False] * n
        path = [start_idx]
        visited[start_idx] = True
        total_distance = 0.0
        current = start_idx
        for _ in range(n - 1):
            min_dist = float("inf")
            next_idx = -1
            for j in range(n):
                if not visited[j] and dist_matrix[current][j] < min_dist:
                    min_dist = dist_matrix[current][j]
                    next_idx = j
            if next_idx == -1:
                break
            path.append(next_idx)
            visited[next_idx] = True
            total_distance += min_dist
            current = next_idx
        if return_to_start:
            total_distance += dist_matrix[current][start_idx]
            path.append(start_idx)
        return path, round(total_distance, 3)


class DuplicateCoverageDetector:
    def __init__(self, threshold_km: float = 0.5):
        self.threshold_km = threshold_km

    def detect(self, points: List[Dict]) -> Dict[str, Any]:
        if len(points) < 2:
            return {"has_duplicate": False, "duplicate_groups": [], "duplicate_count": 0, "coverage_ratio": 0.0}
        n = len(points)
        visited = [False] * n
        groups = []
        for i in range(n):
            if visited[i]:
                continue
            group = [i]
            visited[i] = True
            for j in range(i + 1, n):
                if visited[j]:
                    continue
                dist = Haversine.distance(
                    points[i]["latitude"], points[i]["longitude"],
                    points[j]["latitude"], points[j]["longitude"]
                )
                if dist <= self.threshold_km:
                    group.append(j)
                    visited[j] = True
            if len(group) > 1:
                groups.append(group)
        duplicate_count = sum(len(g) for g in groups) - len(groups)
        coverage_ratio = round(duplicate_count / n, 4) if n > 0 else 0.0
        duplicate_groups = []
        for g in groups:
            duplicate_groups.append({
                "point_indices": g,
                "point_names": [points[i]["name"] for i in g]
            })
        return {
            "has_duplicate": len(groups) > 0,
            "duplicate_groups": duplicate_groups,
            "duplicate_count": duplicate_count,
            "coverage_ratio": coverage_ratio
        }


class DetourDetector:
    def __init__(self, detour_threshold_ratio: float = 1.5):
        self.detour_threshold_ratio = detour_threshold_ratio

    def _direct_distance(self, point_a: Dict, point_b: Dict) -> float:
        return Haversine.distance(
            point_a["latitude"], point_a["longitude"],
            point_b["latitude"], point_b["longitude"]
        )

    def _path_distance(self, ordered_points: List[Dict]) -> float:
        total = 0.0
        for i in range(len(ordered_points) - 1):
            total += self._direct_distance(ordered_points[i], ordered_points[i + 1])
        return total

    def detect(self, ordered_points: List[Dict]) -> Dict[str, Any]:
        if len(ordered_points) < 3:
            return {
                "has_detour": False,
                "detour_legs": [],
                "detour_ratio": 1.0,
                "optimal_distance": 0.0,
                "actual_distance": 0.0
            }
        warnings = []
        detour_legs = []
        for i in range(len(ordered_points) - 2):
            a = ordered_points[i]
            b = ordered_points[i + 1]
            c = ordered_points[i + 2]
            direct_ac = self._direct_distance(a, c)
            path_abc = self._direct_distance(a, b) + self._direct_distance(b, c)
            if direct_ac > 0:
                ratio = path_abc / direct_ac
                if ratio > self.detour_threshold_ratio:
                    detour_legs.append({
                        "segment": f"{a['name']} -> {b['name']} -> {c['name']}",
                        "direct_distance_km": round(direct_ac, 3),
                        "actual_distance_km": round(path_abc, 3),
                        "detour_ratio": round(ratio, 3)
                    })
                    warnings.append(f"路线可能存在绕行: {a['name']} -> {b['name']} -> {c['name']}, 绕行比: {round(ratio, 3)}")
        if len(ordered_points) >= 2:
            actual_distance = self._path_distance(ordered_points)
            start = ordered_points[0]
            end = ordered_points[-1]
            optimal_distance = self._direct_distance(start, end)
            detour_ratio = round(actual_distance / optimal_distance, 4) if optimal_distance > 0 else 1.0
        else:
            actual_distance = 0.0
            optimal_distance = 0.0
            detour_ratio = 1.0
        return {
            "has_detour": len(detour_legs) > 0,
            "detour_legs": detour_legs,
            "detour_ratio": detour_ratio,
            "optimal_distance": round(optimal_distance, 3),
            "actual_distance": round(actual_distance, 3),
            "warnings": warnings
        }


class RouteOptimizerFacade:
    def __init__(self, speed_kmh: float = 30.0, duplicate_threshold_km: float = 0.5, detour_ratio_threshold: float = 1.5):
        self.speed_kmh = speed_kmh
        self.tsp = NearestNeighborTSP(speed_kmh=speed_kmh)
        self.dup_detector = DuplicateCoverageDetector(threshold_km=duplicate_threshold_km)
        self.detour_detector = DetourDetector(detour_threshold_ratio=detour_ratio_threshold)

    def optimize_route(self, points: List[Dict], start_point: Dict = None, end_point: Dict = None, return_to_start: bool = False) -> Dict[str, Any]:
        all_points = []
        fixed_prefix = []
        fixed_suffix = []
        if start_point is not None:
            fixed_prefix.append(start_point)
        all_points.extend(points)
        if end_point is not None and (start_point is None or start_point.get("name") != end_point.get("name")):
            fixed_suffix.append(end_point)
        original_ordered = fixed_prefix + all_points + fixed_suffix
        original_points_with_seq = []
        for idx, p in enumerate(original_ordered):
            original_points_with_seq.append({
                "point_id": p.get("point_id"),
                "name": p["name"],
                "latitude": p["latitude"],
                "longitude": p["longitude"],
                "sequence": idx,
                "distance_from_previous": None,
            })
        if not all_points:
            ordered_points = fixed_prefix + fixed_suffix
        else:
            start_idx = 0
            path_idx, total_dist = self.tsp.optimize(all_points, start_idx=start_idx, return_to_start=False)
            optimized_middle = [all_points[i] for i in path_idx]
            ordered_points = fixed_prefix + optimized_middle + fixed_suffix
        total_distance = 0.0
        legs = []
        ordered_with_seq = []
        for seq_idx, p in enumerate(ordered_points):
            dist_prev = None
            if seq_idx > 0:
                prev = ordered_points[seq_idx - 1]
                dist = Haversine.distance(prev["latitude"], prev["longitude"], p["latitude"], p["longitude"])
                total_distance += dist
                dist_prev = round(dist, 3)
                legs.append({
                    "from_name": prev["name"],
                    "to_name": p["name"],
                    "distance": round(dist, 3),
                    "duration": round(Haversine.duration(dist, self.speed_kmh), 2)
                })
            ordered_with_seq.append({
                "point_id": p.get("point_id"),
                "name": p["name"],
                "latitude": p["latitude"],
                "longitude": p["longitude"],
                "sequence": seq_idx,
                "distance_from_previous": dist_prev
            })
        total_duration = round(Haversine.duration(total_distance, self.speed_kmh), 2)
        dup_info = self.dup_detector.detect(ordered_points)
        detour_info = self.detour_detector.detect(ordered_points)
        return {
            "total_distance": round(total_distance, 3),
            "total_duration": total_duration,
            "point_count": len(ordered_points),
            "ordered_points": ordered_with_seq,
            "original_points": original_points_with_seq,
            "legs": legs,
            "duplicate_coverage": dup_info["coverage_ratio"],
            "detour_ratio": detour_info["detour_ratio"],
            "warnings": detour_info.get("warnings", []) + (["检测到重复覆盖点"] if dup_info["has_duplicate"] else [])
        }
