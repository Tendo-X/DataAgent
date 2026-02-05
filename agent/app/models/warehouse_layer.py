from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database_standalone import Base


class WarehouseLayer(Base):
    __tablename__ = "warehouse_layers"

    id = Column(Integer, primary_key=True, index=True)
    layer_name = Column(String(50), nullable=False)  # ODS, DWD, DWS, ADS
    layer_description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系
    tables = relationship("WarehouseTable", back_populates="layer", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<WarehouseLayer(name='{self.layer_name}')>"


class WarehouseTable(Base):
    __tablename__ = "warehouse_tables"

    id = Column(Integer, primary_key=True, index=True)
    layer_id = Column(Integer, ForeignKey("warehouse_layers.id"))
    table_name = Column(String(255), nullable=False)
    table_comment = Column(Text)
    table_schema = Column(JSON)  # 表结构定义
    etl_config = Column(JSON)  # ETL配置
    schedule_config = Column(JSON)  # 调度配置
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系
    layer = relationship("WarehouseLayer", back_populates="tables")

    def __repr__(self):
        return f"<WarehouseTable(name='{self.table_name}', layer='{self.layer.layer_name}')>"
