from sqlalchemy.orm import Session
from app.models.table_metadata import TableMetadata, ColumnMetadata
from app.models.warehouse_layer import WarehouseLayer, WarehouseTable
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)


class WarehouseDesigner:
    """数仓设计器"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def design_layers(self) -> Dict[str, Any]:
        """自动设计数仓分层"""
        try:
            # 获取所有ODS层表
            ods_tables = self.db.query(TableMetadata).all()
            
            # 设计DWD层
            dwd_tables = await self._design_dwd_layer(ods_tables)
            
            # 设计DWS层
            dws_tables = await self._design_dws_layer(dwd_tables)
            
            # 设计ADS层
            ads_tables = await self._design_ads_layer(dws_tables)
            
            return {
                "status": "success",
                "message": "Warehouse layers designed successfully",
                "layers": {
                    "dwd": len(dwd_tables),
                    "dws": len(dws_tables),
                    "ads": len(ads_tables)
                }
            }
            
        except Exception as e:
            logger.error(f"Error designing warehouse layers: {e}")
            raise
    
    async def _design_dwd_layer(self, ods_tables: List[TableMetadata]) -> List[Dict]:
        """设计DWD层（数据明细层）"""
        dwd_tables = []
        
        for table in ods_tables:
            # 分析表结构，设计DWD表
            dwd_table = {
                "source_table": table.table_name,
                "dwd_table": f"dwd_{table.table_name}",
                "description": f"DWD layer for {table.table_name}",
                "columns": await self._design_dwd_columns(table),
                "etl_config": {
                    "source_table": table.table_name,
                    "target_table": f"dwd_{table.table_name}",
                    "transformations": [
                        "data_cleaning",
                        "data_validation",
                        "data_type_conversion"
                    ]
                }
            }
            dwd_tables.append(dwd_table)
        
        return dwd_tables
    
    async def _design_dws_layer(self, dwd_tables: List[Dict]) -> List[Dict]:
        """设计DWS层（数据服务层）"""
        dws_tables = []
        
        # 基于业务逻辑设计DWS表
        # 这里可以根据实际业务需求进行设计
        for dwd_table in dwd_tables:
            dws_table = {
                "source_tables": [dwd_table["dwd_table"]],
                "dws_table": f"dws_{dwd_table['dwd_table'].replace('dwd_', '')}",
                "description": f"DWS layer for {dwd_table['dwd_table']}",
                "columns": await self._design_dws_columns(dwd_table),
                "etl_config": {
                    "source_tables": [dwd_table["dwd_table"]],
                    "target_table": f"dws_{dwd_table['dwd_table'].replace('dwd_', '')}",
                    "aggregations": [
                        "daily_summary",
                        "monthly_summary"
                    ]
                }
            }
            dws_tables.append(dws_table)
        
        return dws_tables
    
    async def _design_ads_layer(self, dws_tables: List[Dict]) -> List[Dict]:
        """设计ADS层（应用数据层）"""
        ads_tables = []
        
        # 基于业务需求设计ADS表
        for dws_table in dws_tables:
            ads_table = {
                "source_tables": [dws_table["dws_table"]],
                "ads_table": f"ads_{dws_table['dws_table'].replace('dws_', '')}",
                "description": f"ADS layer for {dws_table['dws_table']}",
                "columns": await self._design_ads_columns(dws_table),
                "etl_config": {
                    "source_tables": [dws_table["dws_table"]],
                    "target_table": f"ads_{dws_table['dws_table'].replace('dws_', '')}",
                    "business_rules": [
                        "kpi_calculation",
                        "business_metrics"
                    ]
                }
            }
            ads_tables.append(ads_table)
        
        return ads_tables
    
    async def _design_dwd_columns(self, table: TableMetadata) -> List[Dict]:
        """设计DWD层字段"""
        columns = []
        
        for column in table.columns:
            dwd_column = {
                "column_name": column.column_name,
                "data_type": self._convert_data_type(column.data_type),
                "is_nullable": column.is_nullable == "YES",
                "column_comment": column.column_comment or "",
                "transformations": [
                    "trim_whitespace",
                    "validate_format"
                ]
            }
            columns.append(dwd_column)
        
        # 添加通用字段
        columns.extend([
            {
                "column_name": "etl_date",
                "data_type": "date",
                "is_nullable": False,
                "column_comment": "ETL处理日期",
                "transformations": ["current_date"]
            },
            {
                "column_name": "etl_timestamp",
                "data_type": "timestamp",
                "is_nullable": False,
                "column_comment": "ETL处理时间戳",
                "transformations": ["current_timestamp"]
            }
        ])
        
        return columns
    
    async def _design_dws_columns(self, dwd_table: Dict) -> List[Dict]:
        """设计DWS层字段"""
        columns = [
            {
                "column_name": "date_key",
                "data_type": "date",
                "is_nullable": False,
                "column_comment": "日期维度键"
            },
            {
                "column_name": "record_count",
                "data_type": "bigint",
                "is_nullable": False,
                "column_comment": "记录数"
            },
            {
                "column_name": "created_at",
                "data_type": "timestamp",
                "is_nullable": False,
                "column_comment": "创建时间"
            }
        ]
        
        return columns
    
    async def _design_ads_columns(self, dws_table: Dict) -> List[Dict]:
        """设计ADS层字段"""
        columns = [
            {
                "column_name": "metric_name",
                "data_type": "varchar(100)",
                "is_nullable": False,
                "column_comment": "指标名称"
            },
            {
                "column_name": "metric_value",
                "data_type": "decimal(20,4)",
                "is_nullable": True,
                "column_comment": "指标值"
            },
            {
                "column_name": "report_date",
                "data_type": "date",
                "is_nullable": False,
                "column_comment": "报表日期"
            }
        ]
        
        return columns
    
    def _convert_data_type(self, original_type: str) -> str:
        """转换数据类型"""
        type_mapping = {
            "varchar": "string",
            "char": "string",
            "text": "string",
            "int": "int",
            "bigint": "bigint",
            "decimal": "decimal",
            "float": "float",
            "double": "double",
            "date": "date",
            "datetime": "timestamp",
            "timestamp": "timestamp",
            "boolean": "boolean"
        }
        
        for mysql_type, spark_type in type_mapping.items():
            if mysql_type in original_type.lower():
                return spark_type
        
        return "string"  # 默认类型
