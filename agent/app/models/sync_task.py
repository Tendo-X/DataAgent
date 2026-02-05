from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database_standalone import Base


class SyncTask(Base):
    __tablename__ = "sync_tasks"

    id = Column(Integer, primary_key=True, index=True)
    connection_id = Column(Integer, ForeignKey("database_connections.id"))
    table_id = Column(Integer, ForeignKey("table_metadata.id"))
    task_name = Column(String(255), nullable=False)
    sync_type = Column(String(50), nullable=False)  # full, incremental
    sync_schedule = Column(String(100))  # cron expression
    is_active = Column(Boolean, default=True)
    last_sync_time = Column(DateTime(timezone=True))
    next_sync_time = Column(DateTime(timezone=True))
    sync_config = Column(JSON)  # 同步配置参数
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系
    connection = relationship("DatabaseConnection")
    table = relationship("TableMetadata")
    jobs = relationship("SyncJob", back_populates="task", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<SyncTask(name='{self.task_name}', type='{self.sync_type}')>"


class SyncJob(Base):
    __tablename__ = "sync_jobs"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("sync_tasks.id"))
    job_name = Column(String(255), nullable=False)
    status = Column(String(50), nullable=False)  # pending, running, success, failed
    start_time = Column(DateTime(timezone=True))
    end_time = Column(DateTime(timezone=True))
    records_processed = Column(Integer, default=0)
    error_message = Column(Text)
    job_config = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    task = relationship("SyncTask", back_populates="jobs")

    def __repr__(self):
        return f"<SyncJob(name='{self.job_name}', status='{self.status}')>"
