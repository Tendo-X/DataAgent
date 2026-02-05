from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel

from app.models.database_standalone import get_db
from app.models.database_connection import DatabaseConnection
from app.services.database_service import DatabaseService

router = APIRouter()


class DatabaseConnectionCreate(BaseModel):
    name: str
    db_type: str
    host: str
    port: int
    database: str
    username: str
    password: str


class DatabaseConnectionResponse(BaseModel):
    id: int
    name: str
    db_type: str
    host: str
    port: int
    database: str
    username: str
    is_active: bool
    created_at: str

    class Config:
        from_attributes = True


@router.post("/", response_model=DatabaseConnectionResponse)
async def create_database_connection(
    db_conn: DatabaseConnectionCreate,
    db: Session = Depends(get_db)
):
    """创建数据库连接"""
    service = DatabaseService(db)
    return await service.create_connection(db_conn)


@router.get("/", response_model=List[DatabaseConnectionResponse])
async def list_database_connections(db: Session = Depends(get_db)):
    """获取所有数据库连接"""
    service = DatabaseService(db)
    return await service.list_connections()


@router.get("/{connection_id}", response_model=DatabaseConnectionResponse)
async def get_database_connection(
    connection_id: int,
    db: Session = Depends(get_db)
):
    """获取特定数据库连接"""
    service = DatabaseService(db)
    connection = await service.get_connection(connection_id)
    if not connection:
        raise HTTPException(status_code=404, detail="Database connection not found")
    return connection


@router.delete("/{connection_id}")
async def delete_database_connection(
    connection_id: int,
    db: Session = Depends(get_db)
):
    """删除数据库连接"""
    service = DatabaseService(db)
    await service.delete_connection(connection_id)
    return {"message": "Database connection deleted successfully"}


@router.post("/{connection_id}/test")
async def test_database_connection(
    connection_id: int,
    db: Session = Depends(get_db)
):
    """测试数据库连接"""
    service = DatabaseService(db)
    result = await service.test_connection(connection_id)
    return result
