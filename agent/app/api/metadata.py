from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.models.database_standalone import get_db
from app.services.metadata_service import MetadataService

router = APIRouter()


@router.post("/{connection_id}/scan")
async def scan_database_metadata(
    connection_id: int,
    db: Session = Depends(get_db)
):
    """扫描数据库元数据"""
    service = MetadataService(db)
    result = await service.scan_database_metadata(connection_id)
    return result


@router.get("/{connection_id}/tables")
async def get_database_tables(
    connection_id: int,
    db: Session = Depends(get_db)
):
    """获取数据库表列表"""
    service = MetadataService(db)
    tables = await service.get_database_tables(connection_id)
    return tables


@router.get("/{connection_id}/tables/{table_id}/columns")
async def get_table_columns(
    connection_id: int,
    table_id: int,
    db: Session = Depends(get_db)
):
    """获取表字段信息"""
    service = MetadataService(db)
    columns = await service.get_table_columns(table_id)
    return columns


@router.get("/{connection_id}/tables/{table_id}/preview")
async def preview_table_data(
    connection_id: int,
    table_id: int,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """预览表数据"""
    service = MetadataService(db)
    data = await service.preview_table_data(connection_id, table_id, limit)
    return data
