from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.database_connection import DatabaseConnection
from app.core.connectors import DatabaseConnectorFactory
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


class DatabaseService:
    def __init__(self, db: Session):
        self.db = db

    async def create_connection(self, db_conn_data):
        """创建数据库连接"""
        try:
            # 构建连接字符串
            connection_string = self._build_connection_string(db_conn_data)
            
            db_conn = DatabaseConnection(
                name=db_conn_data.name,
                db_type=db_conn_data.db_type,
                host=db_conn_data.host,
                port=db_conn_data.port,
                database=db_conn_data.database,
                username=db_conn_data.username,
                password=db_conn_data.password,
                connection_string=connection_string
            )
            
            self.db.add(db_conn)
            self.db.commit()
            self.db.refresh(db_conn)
            
            return db_conn
        except IntegrityError:
            self.db.rollback()
            raise ValueError("Database connection with this name already exists")
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating database connection: {e}")
            raise

    async def list_connections(self):
        """获取所有数据库连接"""
        return self.db.query(DatabaseConnection).filter(
            DatabaseConnection.is_active == True
        ).all()

    async def get_connection(self, connection_id: int):
        """获取特定数据库连接"""
        return self.db.query(DatabaseConnection).filter(
            DatabaseConnection.id == connection_id
        ).first()

    async def delete_connection(self, connection_id: int):
        """删除数据库连接"""
        db_conn = await self.get_connection(connection_id)
        if not db_conn:
            raise ValueError("Database connection not found")
        
        db_conn.is_active = False
        self.db.commit()

    async def test_connection(self, connection_id: int):
        """测试数据库连接"""
        db_conn = await self.get_connection(connection_id)
        if not db_conn:
            raise ValueError("Database connection not found")
        
        try:
            connector = DatabaseConnectorFactory.create_connector(db_conn.db_type)
            result = await connector.test_connection(db_conn.connection_string)
            return {"status": "success", "message": "Connection test successful"}
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return {"status": "error", "message": str(e)}

    def _build_connection_string(self, db_conn_data):
        """构建数据库连接字符串"""
        if db_conn_data.db_type == "mysql":
            return f"mysql+pymysql://{db_conn_data.username}:{db_conn_data.password}@{db_conn_data.host}:{db_conn_data.port}/{db_conn_data.database}"
        elif db_conn_data.db_type == "postgresql":
            return f"postgresql://{db_conn_data.username}:{db_conn_data.password}@{db_conn_data.host}:{db_conn_data.port}/{db_conn_data.database}"
        elif db_conn_data.db_type == "oracle":
            return f"oracle+cx_oracle://{db_conn_data.username}:{db_conn_data.password}@{db_conn_data.host}:{db_conn_data.port}/{db_conn_data.database}"
        else:
            raise ValueError(f"Unsupported database type: {db_conn_data.db_type}")
