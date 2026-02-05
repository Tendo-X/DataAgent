from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database_standalone import Base


class TableMetadata(Base):
    __tablename__ = "table_metadata"

    id = Column(Integer, primary_key=True, index=True)
    connection_id = Column(Integer, ForeignKey("database_connections.id"))
    table_name = Column(String(255), nullable=False)
    table_schema = Column(String(100))
    table_type = Column(String(50))  # TABLE, VIEW, etc.
    row_count = Column(Integer)
    table_comment = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系
    connection = relationship("DatabaseConnection", back_populates="tables")
    columns = relationship("ColumnMetadata", back_populates="table", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<TableMetadata(table='{self.table_name}')>"


class ColumnMetadata(Base):
    __tablename__ = "column_metadata"

    id = Column(Integer, primary_key=True, index=True)
    table_id = Column(Integer, ForeignKey("table_metadata.id"))
    column_name = Column(String(255), nullable=False)
    data_type = Column(String(100), nullable=False)
    is_nullable = Column(String(10))
    column_default = Column(Text)
    column_comment = Column(Text)
    ordinal_position = Column(Integer)
    max_length = Column(Integer)
    numeric_precision = Column(Integer)
    numeric_scale = Column(Integer)
    is_primary_key = Column(String(10))
    is_foreign_key = Column(String(10))
    foreign_table = Column(String(255))
    foreign_column = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    table = relationship("TableMetadata", back_populates="columns")

    def __repr__(self):
        return f"<ColumnMetadata(column='{self.column_name}', type='{self.data_type}')>"
