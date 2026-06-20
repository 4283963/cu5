import os
import uuid
from typing import Optional, Tuple
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from data.models import UploadFile
from data.file_storage import file_storage


class UploadService:
    def __init__(self, storage=None):
        self.storage = storage or file_storage

    async def init_upload(self, db: AsyncSession, filename: str, total_chunks: int, file_size: int) -> UploadFile:
        upload_id = uuid.uuid4().hex
        ext = os.path.splitext(filename)[1].lower()
        file_type = ext.lstrip(".")
        upload_record = UploadFile(
            filename="",
            original_name=filename,
            file_type=file_type,
            file_size=file_size,
            chunk_count=0,
            total_chunks=total_chunks,
            status="uploading",
            upload_id=upload_id
        )
        db.add(upload_record)
        await db.commit()
        await db.refresh(upload_record)
        return upload_record

    async def save_chunk(self, upload_id: str, chunk_index: int, data: bytes) -> Tuple[bool, Optional[str]]:
        try:
            self.storage.save_chunk(upload_id, chunk_index, data)
            return True, None
        except Exception as e:
            return False, str(e)

    async def update_chunk_count(self, db: AsyncSession, upload_id: str) -> Optional[UploadFile]:
        result = await db.execute(select(UploadFile).where(UploadFile.upload_id == upload_id))
        record = result.scalar_one_or_none()
        if not record:
            return None
        record.chunk_count += 1
        record.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(record)
        return record

    async def get_upload_status(self, db: AsyncSession, upload_id: str) -> Optional[dict]:
        result = await db.execute(select(UploadFile).where(UploadFile.upload_id == upload_id))
        record = result.scalar_one_or_none()
        if not record:
            return None
        progress = (record.chunk_count / record.total_chunks * 100) if record.total_chunks > 0 else 0.0
        return {
            "upload_id": record.upload_id,
            "status": record.status,
            "chunk_count": record.chunk_count,
            "total_chunks": record.total_chunks,
            "progress": round(progress, 2)
        }

    async def merge_upload(self, db: AsyncSession, upload_id: str) -> Tuple[Optional[UploadFile], Optional[str]]:
        result = await db.execute(select(UploadFile).where(UploadFile.upload_id == upload_id))
        record = result.scalar_one_or_none()
        if not record:
            return None, "上传记录不存在"
        if record.status == "completed":
            return record, None
        if record.chunk_count < record.total_chunks:
            return None, f"分片上传未完成: {record.chunk_count}/{record.total_chunks}"
        try:
            final_path, final_filename = self.storage.merge_chunks(
                upload_id, record.total_chunks, record.original_name
            )
            record.filename = final_filename
            record.status = "completed"
            record.updated_at = datetime.utcnow()
            await db.commit()
            await db.refresh(record)
            return record, None
        except Exception as e:
            record.status = "error"
            record.updated_at = datetime.utcnow()
            await db.commit()
            return None, str(e)

    async def get_upload_by_id(self, db: AsyncSession, upload_id: str) -> Optional[UploadFile]:
        result = await db.execute(select(UploadFile).where(UploadFile.upload_id == upload_id))
        return result.scalar_one_or_none()

    async def get_all_uploads(self, db: AsyncSession, limit: int = 100) -> list:
        result = await db.execute(
            select(UploadFile).order_by(UploadFile.created_at.desc()).limit(limit)
        )
        return list(result.scalars().all())


upload_service = UploadService()
