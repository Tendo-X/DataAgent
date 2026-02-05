from sqlalchemy.orm import Session
from app.models.database_connection import DatabaseConnection
from app.models.table_metadata import TableMetadata, ColumnMetadata
from app.core.connectors import DatabaseConnectorFactory
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class MetadataService:
    def __init__(self, db: Session):
        self.db = db

    async def scan_database_metadata(self, connection_id: int):
        """扫描数据库元数据"""
        db_conn = self.db.query(DatabaseConnection).filter(
            DatabaseConnection.id == connection_id
        ).first()
        
        if not db_conn:
            raise ValueError("Database connection not found")
        
        try:
            connector = DatabaseConnectorFactory.create_connector(db_conn.db_type)
            metadata = await connector.scan_metadata(db_conn.connection_string)
            
            # 保存表元数据
            for table_info in metadata.get('tables', []):
                table = TableMetadata(
                    connection_id=connection_id,
                    table_name=table_info['table_name'],
                    table_schema=table_info.get('table_schema'),
                    table_type=table_info.get('table_type'),
                    row_count=table_info.get('row_count'),
                    table_comment=table_info.get('table_comment')
                )
                self.db.add(table)
                self.db.flush()
                
                # 保存字段元数据
                for column_info in table_info.get('columns', []):
                    column = ColumnMetadata(
                        table_id=table.id,
                        column_name=column_info['column_name'],
                        data_type=column_info['data_type'],
                        is_nullable=column_info.get('is_nullable'),
                        column_default=column_info.get('column_default'),
                        column_comment=column_info.get('column_comment'),
                        ordinal_position=column_info.get('ordinal_position'),
                        max_length=column_info.get('max_length'),
                        numeric_precision=column_info.get('numeric_precision'),
                        numeric_scale=column_info.get('numeric_scale'),
                        is_primary_key=column_info.get('is_primary_key'),
                        is_foreign_key=column_info.get('is_foreign_key'),
                        foreign_table=column_info.get('foreign_table'),
                        foreign_column=column_info.get('foreign_column')
                    )
                    self.db.add(column)
            
            self.db.commit()
            return {"status": "success", "message": f"Scanned {len(metadata.get('tables', []))} tables"}
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error scanning metadata: {e}")
            raise

    async def get_database_tables(self, connection_id: int):
        """获取数据库表列表"""
        tables = self.db.query(TableMetadata).filter(
            TableMetadata.connection_id == connection_id
        ).all()
        
        result = []
        for table in tables:
            result.append({
                "id": table.id,
                "table_name": table.table_name,
                "table_schema": table.table_schema,
                "table_type": table.table_type,
                "row_count": table.row_count,
                "table_comment": table.table_comment,
                "created_at": table.created_at.isoformat() if table.created_at else None
            })
        
        return result

    async def get_table_columns(self, table_id: int):
        """获取表字段信息"""
        columns = self.db.query(ColumnMetadata).filter(
            ColumnMetadata.table_id == table_id
        ).order_by(ColumnMetadata.ordinal_position).all()
        
        result = []
        for column in columns:
            result.append({
                "id": column.id,
                "column_name": column.column_name,
                "data_type": column.data_type,
                "is_nullable": column.is_nullable,
                "column_default": column.column_default,
                "column_comment": column.column_comment,
                "ordinal_position": column.ordinal_position,
                "max_length": column.max_length,
                "numeric_precision": column.numeric_precision,
                "numeric_scale": column.numeric_scale,
                "is_primary_key": column.is_primary_key,
                "is_foreign_key": column.is_foreign_key,
                "foreign_table": column.foreign_table,
                "foreign_column": column.foreign_column
            })
        
        return result

    async def preview_table_data(self, connection_id: int, table_id: int, limit: int = 10):
        """预览表数据"""
        db_conn = self.db.query(DatabaseConnection).filter(
            DatabaseConnection.id == connection_id
        ).first()
        
        table = self.db.query(TableMetadata).filter(
            TableMetadata.id == table_id
        ).first()
        
        if not db_conn or not table:
            raise ValueError("Database connection or table not found")
        
        try:
            connector = DatabaseConnectorFactory.create_connector(db_conn.db_type)
            data = await connector.preview_data(
                db_conn.connection_string,
                table.table_name,
                limit
            )
            return data
        except Exception as e:
            logger.error(f"Error previewing table data: {e}")
            raise
