from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.sql import func
from .database_standalone import Base


class WarehouseTable(Base):
    __tablename__ = "warehouse_tables"

    id = Column(Integer, primary_key=True, index=True)
    table_name = Column(String(255), nullable=False)
    layer_name = Column(String(50), nullable=False)  # ODS, DWD, DWS, ADS
    table_comment = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<WarehouseTable(name='{self.table_name}', layer='{self.layer_name}')>"
