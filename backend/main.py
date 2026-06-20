import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from data.database import init_db, AsyncSessionLocal
from sample_data.generate_mock import seed_database
from api.upload_router import router as upload_router
from api.dashboard_router import router as dashboard_router
from api.routes_router import router as routes_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    print("数据库初始化完成")
    async with AsyncSessionLocal() as db:
        await seed_database(db)
    yield


app = FastAPI(
    title="流浪猫救助分析系统",
    description="流浪猫救助数据分析与路线优化系统后端API",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload_router)
app.include_router(dashboard_router)
app.include_router(routes_router)


@app.get("/", tags=["根路径"])
async def root():
    return {
        "message": "流浪猫救助分析系统 API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running"
    }


@app.get("/health", tags=["健康检查"])
async def health_check():
    from datetime import datetime
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
