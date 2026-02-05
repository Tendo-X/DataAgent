from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel

from app.models.database_standalone import get_db
from app.services.warehouse_service import WarehouseService

router = APIRouter()


class WarehouseTableCreate(BaseModel):
    layer_name: str  # ODS, DWD, DWS, ADS
    table_name: str
    table_comment: str = ""
    table_schema: dict
    etl_config: dict = {}
    schedule_config: dict = {}


class WarehouseTableResponse(BaseModel):
    id: int
    table_name: str
    table_comment: str
    layer_name: str
    is_active: bool
    created_at: str

    class Config:
        from_attributes = True


@router.post("/tables", response_model=WarehouseTableResponse)
async def create_warehouse_table(
    table: WarehouseTableCreate,
    db: Session = Depends(get_db)
):
    """创建数仓表"""
    service = WarehouseService(db)
    return await service.create_warehouse_table(table)


@router.get("/tables", response_model=List[WarehouseTableResponse])
async def list_warehouse_tables(
    layer_name: str = None,
    db: Session = Depends(get_db)
):
    """获取数仓表列表"""
    service = WarehouseService(db)
    return await service.list_warehouse_tables(layer_name)


@router.post("/design")
async def design_warehouse_layers(
    db: Session = Depends(get_db)
):
    """自动设计数仓分层"""
    service = WarehouseService(db)
    result = await service.design_warehouse_layers()
    return result


@router.post("/tables/{table_id}/generate")
async def generate_warehouse_table(
    table_id: int,
    db: Session = Depends(get_db)
):
    """生成数仓表"""
    service = WarehouseService(db)
    result = await service.generate_warehouse_table(table_id)
    return result


@router.get("/layers")
async def get_warehouse_layers(db: Session = Depends(get_db)):
    """获取数仓分层信息"""
    service = WarehouseService(db)
    layers = await service.get_warehouse_layers()
    return layers
