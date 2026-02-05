from sqlalchemy.orm import Session
from app.models.warehouse_layer import WarehouseLayer, WarehouseTable
from app.core.warehouse_designer import WarehouseDesigner
from app.core.spark_client import SparkClient
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


class WarehouseService:
    def __init__(self, db: Session):
        self.db = db
        self.designer = WarehouseDesigner(db)
        self.spark_client = SparkClient()

    async def create_warehouse_table(self, table_data):
        """创建数仓表"""
        try:
            # 获取或创建分层
            layer = self.db.query(WarehouseLayer).filter(
                WarehouseLayer.layer_name == table_data.layer_name
            ).first()
            
            if not layer:
                layer = WarehouseLayer(
                    layer_name=table_data.layer_name,
                    layer_description=f"{table_data.layer_name} layer tables"
                )
                self.db.add(layer)
                self.db.flush()
            
            # 创建表
            warehouse_table = WarehouseTable(
                layer_id=layer.id,
                table_name=table_data.table_name,
                table_comment=table_data.table_comment,
                table_schema=table_data.table_schema,
                etl_config=table_data.etl_config,
                schedule_config=table_data.schedule_config
            )
            
            self.db.add(warehouse_table)
            self.db.commit()
            self.db.refresh(warehouse_table)
            
            return warehouse_table
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating warehouse table: {e}")
            raise

    async def list_warehouse_tables(self, layer_name: str = None):
        """获取数仓表列表"""
        query = self.db.query(WarehouseTable).join(WarehouseLayer)
        
        if layer_name:
            query = query.filter(WarehouseLayer.layer_name == layer_name)
        
        tables = query.filter(WarehouseTable.is_active == True).all()
        
        result = []
        for table in tables:
            result.append({
                "id": table.id,
                "table_name": table.table_name,
                "table_comment": table.table_comment,
                "layer_name": table.layer.layer_name,
                "is_active": table.is_active,
                "created_at": table.created_at.isoformat()
            })
        
        return result

    async def design_warehouse_layers(self):
        """自动设计数仓分层"""
        try:
            result = await self.designer.design_layers()
            return result
        except Exception as e:
            logger.error(f"Error designing warehouse layers: {e}")
            raise

    async def generate_warehouse_table(self, table_id: int):
        """生成数仓表"""
        table = self.db.query(WarehouseTable).filter(
            WarehouseTable.id == table_id
        ).first()
        
        if not table:
            raise ValueError("Warehouse table not found")
        
        try:
            # 使用Spark生成表
            result = await self.spark_client.generate_warehouse_table(table)
            return result
        except Exception as e:
            logger.error(f"Error generating warehouse table: {e}")
            raise

    async def get_warehouse_layers(self):
        """获取数仓分层信息"""
        layers = self.db.query(WarehouseLayer).filter(
            WarehouseLayer.is_active == True
        ).all()
        
        result = []
        for layer in layers:
            tables = self.db.query(WarehouseTable).filter(
                WarehouseTable.layer_id == layer.id,
                WarehouseTable.is_active == True
            ).count()
            
            result.append({
                "id": layer.id,
                "layer_name": layer.layer_name,
                "layer_description": layer.layer_description,
                "table_count": tables,
                "created_at": layer.created_at.isoformat()
            })
        
        return result
