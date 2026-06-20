import os
import pandas as pd
import numpy as np
from typing import Tuple, List, Dict, Any
from datetime import datetime
from io import BytesIO
from data.file_storage import file_storage


class DataProcessor:
    REQUIRED_COLUMNS = [
        "cat_id", "name", "location", "latitude", "longitude",
        "health_status", "age", "gender", "breed", "rescue_status"
    ]

    COLUMN_ALIASES = {
        "cat_id": ["cat_id", "猫咪编号", "编号", "id"],
        "name": ["name", "猫咪名称", "名字", "姓名"],
        "location": ["location", "地点", "位置", "发现地点"],
        "latitude": ["latitude", "纬度", "lat"],
        "longitude": ["longitude", "经度", "lon", "lng"],
        "health_status": ["health_status", "健康状况", "健康状态", "健康"],
        "age": ["age", "年龄"],
        "gender": ["gender", "性别"],
        "breed": ["breed", "品种"],
        "rescue_status": ["rescue_status", "救助状态", "状态"],
        "description": ["description", "描述", "备注"],
        "discovered_date": ["discovered_date", "发现日期", "发现时间", "日期"]
    }

    def __init__(self, storage=None):
        self.storage = storage or file_storage

    def _read_file(self, file_path: str) -> pd.DataFrame:
        ext = os.path.splitext(file_path)[1].lower()
        if ext in [".csv"]:
            encodings = ["utf-8", "gbk", "utf-8-sig", "latin-1"]
            for enc in encodings:
                try:
                    return pd.read_csv(file_path, encoding=enc)
                except UnicodeDecodeError:
                    continue
            raise ValueError("无法解码CSV文件")
        elif ext in [".xlsx", ".xls"]:
            return pd.read_excel(file_path, engine="openpyxl")
        else:
            raise ValueError(f"不支持的文件格式: {ext}")

    def _normalize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        rename_map = {}
        for standard_name, aliases in self.COLUMN_ALIASES.items():
            for col in df.columns:
                col_lower = str(col).strip().lower()
                for alias in aliases:
                    if col_lower == alias.lower():
                        rename_map[col] = standard_name
                        break
        df = df.rename(columns=rename_map)
        return df

    def _clean_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[Dict]]:
        cleaned = df.copy()
        errors = []
        if "cat_id" in cleaned.columns:
            cleaned = cleaned.dropna(subset=["cat_id"])
            cleaned["cat_id"] = cleaned["cat_id"].astype(str).str.strip()
            cleaned = cleaned[cleaned["cat_id"] != ""]
            dup_mask = cleaned["cat_id"].duplicated(keep=False)
            if dup_mask.any():
                for _, row in cleaned[dup_mask].iterrows():
                    errors.append({"row": int(row.name), "cat_id": row.get("cat_id"), "error": "重复的cat_id"})
                cleaned = cleaned.drop_duplicates(subset=["cat_id"], keep="first")
        for col in ["latitude", "longitude"]:
            if col in cleaned.columns:
                cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")
                nan_mask = cleaned[col].isna()
                if nan_mask.any():
                    for _, row in cleaned[nan_mask].iterrows():
                        errors.append({"row": int(row.name), "cat_id": row.get("cat_id"), "error": f"无效的{col}"})
        if "discovered_date" in cleaned.columns:
            cleaned["discovered_date"] = pd.to_datetime(cleaned["discovered_date"], errors="coerce")
        for col in ["name", "location", "health_status", "age", "gender", "breed", "rescue_status", "description"]:
            if col in cleaned.columns:
                cleaned[col] = cleaned[col].astype(str).str.strip()
                cleaned.loc[cleaned[col] == "nan", col] = None
        cleaned = cleaned.replace({np.nan: None})
        return cleaned, errors

    def parse_file(self, filename: str) -> Tuple[List[Dict], List[Dict], Dict]:
        file_path = self.storage.get_file_path(filename)
        if not file_path:
            raise FileNotFoundError(f"文件不存在: {filename}")
        df = self._read_file(file_path)
        df = self._normalize_columns(df)
        total_records = len(df)
        cleaned_df, errors = self._clean_data(df)
        records = []
        for _, row in cleaned_df.iterrows():
            record = {}
            for col in self.REQUIRED_COLUMNS + ["description", "discovered_date"]:
                if col in row.index:
                    val = row[col]
                    if pd.isna(val) if not isinstance(val, (datetime,)) else False:
                        record[col] = None
                    else:
                        record[col] = val
                else:
                    record[col] = None
            records.append(record)
        stats = {
            "total_records": total_records,
            "success_count": len(records),
            "failed_count": len(errors)
        }
        return records, errors, stats

    def parse_bytes(self, data: bytes, filename: str) -> Tuple[List[Dict], List[Dict], Dict]:
        ext = os.path.splitext(filename)[1].lower()
        buf = BytesIO(data)
        if ext in [".csv"]:
            df = pd.read_csv(buf)
        elif ext in [".xlsx", ".xls"]:
            df = pd.read_excel(buf, engine="openpyxl")
        else:
            raise ValueError(f"不支持的文件格式: {ext}")
        df = self._normalize_columns(df)
        total_records = len(df)
        cleaned_df, errors = self._clean_data(df)
        records = []
        for _, row in cleaned_df.iterrows():
            record = {}
            for col in self.REQUIRED_COLUMNS + ["description", "discovered_date"]:
                if col in row.index:
                    val = row[col]
                    record[col] = None if (val is None or (isinstance(val, float) and pd.isna(val))) else val
                else:
                    record[col] = None
            records.append(record)
        stats = {
            "total_records": total_records,
            "success_count": len(records),
            "failed_count": len(errors)
        }
        return records, errors, stats

    def to_dataframe(self, records: List[Dict]) -> pd.DataFrame:
        return pd.DataFrame(records)


data_processor = DataProcessor()
