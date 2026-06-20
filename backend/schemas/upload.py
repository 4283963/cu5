from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class UploadInitRequest(BaseModel):
    filename: str
    total_chunks: int
    file_size: int


class UploadInitResponse(BaseModel):
    upload_id: str
    message: str


class ChunkUploadRequest(BaseModel):
    upload_id: str
    chunk_index: int


class ChunkUploadResponse(BaseModel):
    upload_id: str
    chunk_index: int
    received: bool


class MergeUploadRequest(BaseModel):
    upload_id: str


class UploadFileResponse(BaseModel):
    id: int
    filename: str
    original_name: str
    file_type: Optional[str] = None
    file_size: Optional[int] = None
    total_chunks: int
    status: str
    upload_id: str
    created_at: datetime

    class Config:
        from_attributes = True


class UploadStatusResponse(BaseModel):
    upload_id: str
    status: str
    chunk_count: int
    total_chunks: int
    progress: float


class ParsedRecordResponse(BaseModel):
    total_records: int
    success_count: int
    failed_count: int
    sample_data: List[dict] = Field(default_factory=list)


class DataImportResponse(BaseModel):
    file_id: int
    original_name: str
    parsed_records: int
    imported_records: int
    message: str
