from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from data.database import get_db
from schemas.upload import (
    UploadInitRequest, UploadInitResponse, ChunkUploadResponse,
    MergeUploadRequest, UploadFileResponse, UploadStatusResponse,
    ParsedRecordResponse, DataImportResponse
)
from services.upload_service import upload_service
from services.data_processor import data_processor
from services.dashboard_service import dashboard_service

router = APIRouter(prefix="/api/upload", tags=["上传管理"])


@router.post("/init", response_model=UploadInitResponse)
async def init_upload(
    req: UploadInitRequest,
    db: AsyncSession = Depends(get_db)
):
    record = await upload_service.init_upload(db, req.filename, req.total_chunks, req.file_size)
    return {"upload_id": record.upload_id, "message": "上传初始化成功"}


@router.post("/chunk", response_model=ChunkUploadResponse)
async def upload_chunk(
    upload_id: str = Form(...),
    chunk_index: int = Form(...),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    data = await file.read()
    success, error = await upload_service.save_chunk(upload_id, chunk_index, data)
    if not success:
        raise HTTPException(status_code=500, detail=f"分片保存失败: {error}")
    await upload_service.update_chunk_count(db, upload_id)
    return {"upload_id": upload_id, "chunk_index": chunk_index, "received": True}


@router.post("/merge")
async def merge_upload(
    req: MergeUploadRequest,
    db: AsyncSession = Depends(get_db)
):
    record, error = await upload_service.merge_upload(db, req.upload_id)
    if error:
        raise HTTPException(status_code=400, detail=error)
    return {
        "success": True,
        "upload_id": record.upload_id,
        "filename": record.filename,
        "original_name": record.original_name,
        "message": "文件合并成功"
    }


@router.get("/status/{upload_id}", response_model=UploadStatusResponse)
async def get_upload_status(
    upload_id: str,
    db: AsyncSession = Depends(get_db)
):
    status = await upload_service.get_upload_status(db, upload_id)
    if not status:
        raise HTTPException(status_code=404, detail="上传记录不存在")
    return status


@router.get("/files", response_model=List[UploadFileResponse])
async def list_uploads(
    db: AsyncSession = Depends(get_db)
):
    return await upload_service.get_all_uploads(db)


@router.post("/parse/{upload_id}", response_model=ParsedRecordResponse)
async def parse_uploaded_file(
    upload_id: str,
    db: AsyncSession = Depends(get_db)
):
    record = await upload_service.get_upload_by_id(db, upload_id)
    if not record:
        raise HTTPException(status_code=404, detail="上传记录不存在")
    if record.status != "completed":
        raise HTTPException(status_code=400, detail=f"文件上传未完成，当前状态: {record.status}")
    try:
        records, errors, stats = data_processor.parse_file(record.filename)
        sample = records[:5] if records else []
        sample_dicts = []
        for r in sample:
            d = {}
            for k, v in r.items():
                d[k] = v.isoformat() if hasattr(v, "isoformat") else v
            sample_dicts.append(d)
        return {
            "total_records": stats["total_records"],
            "success_count": stats["success_count"],
            "failed_count": stats["failed_count"],
            "sample_data": sample_dicts
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/import/{upload_id}", response_model=DataImportResponse)
async def import_data(
    upload_id: str,
    db: AsyncSession = Depends(get_db)
):
    record = await upload_service.get_upload_by_id(db, upload_id)
    if not record:
        raise HTTPException(status_code=404, detail="上传记录不存在")
    try:
        records, errors, stats = data_processor.parse_file(record.filename)
        imported = await dashboard_service.import_records(db, records, record.id)
        return {
            "file_id": record.id,
            "original_name": record.original_name,
            "parsed_records": stats["success_count"],
            "imported_records": imported,
            "message": f"成功导入 {imported} 条记录"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导入失败: {str(e)}")


@router.post("/direct-import", response_model=DataImportResponse)
async def direct_import(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    data = await file.read()
    try:
        records, errors, stats = data_processor.parse_bytes(data, file.filename)
        imported = await dashboard_service.import_records(db, records, None)
        return {
            "file_id": 0,
            "original_name": file.filename,
            "parsed_records": stats["success_count"],
            "imported_records": imported,
            "message": f"成功导入 {imported} 条记录"
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导入失败: {str(e)}")
