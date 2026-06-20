from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class UploadFile(Base):
    __tablename__ = "upload_files"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_name = Column(String(255), nullable=False)
    file_type = Column(String(50))
    file_size = Column(Integer)
    chunk_count = Column(Integer, default=0)
    total_chunks = Column(Integer, default=0)
    status = Column(String(50), default="uploading")
    upload_id = Column(String(100), unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class CatRecord(Base):
    __tablename__ = "cat_records"

    id = Column(Integer, primary_key=True, index=True)
    cat_id = Column(String(100), unique=True, index=True)
    name = Column(String(100))
    location = Column(String(255))
    latitude = Column(Float)
    longitude = Column(Float)
    health_status = Column(String(100))
    age = Column(String(50))
    gender = Column(String(20))
    breed = Column(String(100))
    rescue_status = Column(String(50), default="待救助")
    description = Column(Text)
    discovered_date = Column(DateTime)
    upload_file_id = Column(Integer, ForeignKey("upload_files.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    upload_file = relationship("UploadFile")


class RescuePoint(Base):
    __tablename__ = "rescue_points"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    location = Column(String(255))
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    point_type = Column(String(50))
    capacity = Column(Integer, default=0)
    priority = Column(Float, default=1.0)
    is_hospital = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class RescueRoute(Base):
    __tablename__ = "rescue_routes"

    id = Column(Integer, primary_key=True, index=True)
    route_name = Column(String(255))
    total_distance = Column(Float)
    total_duration = Column(Float)
    point_count = Column(Integer, default=0)
    optimized = Column(Boolean, default=False)
    duplicate_coverage = Column(Float, default=0.0)
    detour_ratio = Column(Float, default=0.0)
    route_data = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
