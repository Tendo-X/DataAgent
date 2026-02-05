from abc import ABC, abstractmethod
from typing import Dict, List, Any
import asyncio
import logging

logger = logging.getLogger(__name__)


class DatabaseConnector(ABC):
    """数据库连接器基类"""
    
    @abstractmethod
    async def test_connection(self, connection_string: str) -> bool:
        """测试数据库连接"""
        pass
    
    @abstractmethod
    async def scan_metadata(self, connection_string: str) -> Dict[str, Any]:
        """扫描数据库元数据"""
        pass
    
    @abstractmethod
    async def preview_data(self, connection_string: str, table_name: str, limit: int = 10) -> List[Dict]:
        """预览表数据"""
        pass


class MySQLConnector(DatabaseConnector):
    """MySQL连接器"""
    
    async def test_connection(self, connection_string: str) -> bool:
        try:
            import pymysql
            # 解析连接字符串
            conn = pymysql.connect(
                host=self._parse_host(connection_string),
                port=self._parse_port(connection_string),
                user=self._parse_user(connection_string),
                password=self._parse_password(connection_string),
                database=self._parse_database(connection_string)
            )
            conn.close()
            return True
        except Exception as e:
            logger.error(f"MySQL connection test failed: {e}")
            return False
    
    async def scan_metadata(self, connection_string: str) -> Dict[str, Any]:
        import pymysql
        
        conn = pymysql.connect(
            host=self._parse_host(connection_string),
            port=self._parse_port(connection_string),
            user=self._parse_user(connection_string),
            password=self._parse_password(connection_string),
            database=self._parse_database(connection_string)
        )
        
        try:
            cursor = conn.cursor()
            
            # 获取表信息
            cursor.execute("""
                SELECT TABLE_NAME, TABLE_SCHEMA, TABLE_TYPE, TABLE_COMMENT,
                       (SELECT COUNT(*) FROM information_schema.tables t2 
                        WHERE t2.table_name = t1.table_name) as row_count
                FROM information_schema.tables t1
                WHERE table_schema = %s
            """, (self._parse_database(connection_string),))
            
            tables = []
            for row in cursor.fetchall():
                table_name, table_schema, table_type, table_comment, row_count = row
                
                # 获取字段信息
                cursor.execute("""
                    SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE, COLUMN_DEFAULT,
                           COLUMN_COMMENT, ORDINAL_POSITION, CHARACTER_MAXIMUM_LENGTH,
                           NUMERIC_PRECISION, NUMERIC_SCALE, COLUMN_KEY
                    FROM information_schema.columns
                    WHERE table_schema = %s AND table_name = %s
                    ORDER BY ordinal_position
                """, (self._parse_database(connection_string), table_name))
                
                columns = []
                for col_row in cursor.fetchall():
                    col_name, data_type, is_nullable, col_default, col_comment, \
                    ordinal_pos, max_length, numeric_precision, numeric_scale, col_key = col_row
                    
                    columns.append({
                        'column_name': col_name,
                        'data_type': data_type,
                        'is_nullable': is_nullable,
                        'column_default': col_default,
                        'column_comment': col_comment,
                        'ordinal_position': ordinal_pos,
                        'max_length': max_length,
                        'numeric_precision': numeric_precision,
                        'numeric_scale': numeric_scale,
                        'is_primary_key': 'PRI' if 'PRI' in col_key else 'NO',
                        'is_foreign_key': 'MUL' if 'MUL' in col_key else 'NO'
                    })
                
                tables.append({
                    'table_name': table_name,
                    'table_schema': table_schema,
                    'table_type': table_type,
                    'table_comment': table_comment,
                    'row_count': row_count,
                    'columns': columns
                })
            
            return {'tables': tables}
            
        finally:
            conn.close()
    
    async def preview_data(self, connection_string: str, table_name: str, limit: int = 10) -> List[Dict]:
        import pymysql
        
        conn = pymysql.connect(
            host=self._parse_host(connection_string),
            port=self._parse_port(connection_string),
            user=self._parse_user(connection_string),
            password=self._parse_password(connection_string),
            database=self._parse_database(connection_string)
        )
        
        try:
            cursor = conn.cursor(pymysql.cursors.DictCursor)
            cursor.execute(f"SELECT * FROM {table_name} LIMIT %s", (limit,))
            return cursor.fetchall()
        finally:
            conn.close()
    
    def _parse_host(self, connection_string: str) -> str:
        # 简单解析，实际应该使用更robust的方法
        return connection_string.split('@')[1].split(':')[0]
    
    def _parse_port(self, connection_string: str) -> int:
        return int(connection_string.split(':')[3].split('/')[0])
    
    def _parse_user(self, connection_string: str) -> str:
        return connection_string.split('://')[1].split(':')[0]
    
    def _parse_password(self, connection_string: str) -> str:
        return connection_string.split(':')[2].split('@')[0]
    
    def _parse_database(self, connection_string: str) -> str:
        return connection_string.split('/')[-1]


class PostgreSQLConnector(DatabaseConnector):
    """PostgreSQL连接器"""
    
    async def test_connection(self, connection_string: str) -> bool:
        try:
            import psycopg2
            conn = psycopg2.connect(connection_string)
            conn.close()
            return True
        except Exception as e:
            logger.error(f"PostgreSQL connection test failed: {e}")
            return False
    
    async def scan_metadata(self, connection_string: str) -> Dict[str, Any]:
        import psycopg2
        
        conn = psycopg2.connect(connection_string)
        try:
            cursor = conn.cursor()
            
            # 获取表信息
            cursor.execute("""
                SELECT schemaname, tablename, 'TABLE' as table_type, 
                       obj_description(c.oid) as table_comment,
                       n_tup_ins + n_tup_upd + n_tup_del as row_count
                FROM pg_tables t
                LEFT JOIN pg_class c ON c.relname = t.tablename
                LEFT JOIN pg_stat_user_tables s ON s.relname = t.tablename
                WHERE schemaname = 'public'
            """)
            
            tables = []
            for row in cursor.fetchall():
                schema_name, table_name, table_type, table_comment, row_count = row
                
                # 获取字段信息
                cursor.execute("""
                    SELECT column_name, data_type, is_nullable, column_default,
                           col_description(c.oid, ordinal_position) as column_comment,
                           ordinal_position, character_maximum_length,
                           numeric_precision, numeric_scale
                    FROM information_schema.columns
                    LEFT JOIN pg_class c ON c.relname = table_name
                    WHERE table_schema = %s AND table_name = %s
                    ORDER BY ordinal_position
                """, (schema_name, table_name))
                
                columns = []
                for col_row in cursor.fetchall():
                    col_name, data_type, is_nullable, col_default, col_comment, \
                    ordinal_pos, max_length, numeric_precision, numeric_scale = col_row
                    
                    columns.append({
                        'column_name': col_name,
                        'data_type': data_type,
                        'is_nullable': is_nullable,
                        'column_default': col_default,
                        'column_comment': col_comment,
                        'ordinal_position': ordinal_pos,
                        'max_length': max_length,
                        'numeric_precision': numeric_precision,
                        'numeric_scale': numeric_scale,
                        'is_primary_key': 'NO',  # 需要额外查询
                        'is_foreign_key': 'NO'   # 需要额外查询
                    })
                
                tables.append({
                    'table_name': table_name,
                    'table_schema': schema_name,
                    'table_type': table_type,
                    'table_comment': table_comment,
                    'row_count': row_count or 0,
                    'columns': columns
                })
            
            return {'tables': tables}
            
        finally:
            conn.close()
    
    async def preview_data(self, connection_string: str, table_name: str, limit: int = 10) -> List[Dict]:
        import psycopg2
        
        conn = psycopg2.connect(connection_string)
        try:
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {table_name} LIMIT %s", (limit,))
            
            # 获取列名
            columns = [desc[0] for desc in cursor.description]
            
            # 获取数据
            rows = cursor.fetchall()
            return [dict(zip(columns, row)) for row in rows]
        finally:
            conn.close()


class DatabaseConnectorFactory:
    """数据库连接器工厂"""
    
    _connectors = {
        'mysql': MySQLConnector,
        'postgresql': PostgreSQLConnector,
    }
    
    @classmethod
    def create_connector(cls, db_type: str) -> DatabaseConnector:
        if db_type not in cls._connectors:
            raise ValueError(f"Unsupported database type: {db_type}")
        
        return cls._connectors[db_type]()
