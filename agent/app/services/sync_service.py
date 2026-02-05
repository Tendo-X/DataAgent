from sqlalchemy.orm import Session
from app.models.sync_task import SyncTask, SyncJob
from app.core.spark_client import SparkClient
from typing import List, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class SyncService:
    def __init__(self, db: Session):
        self.db = db
        self.spark_client = SparkClient()

    async def create_sync_task(self, task_data):
        """创建同步任务"""
        try:
            sync_task = SyncTask(
                connection_id=task_data.connection_id,
                table_id=task_data.table_id,
                task_name=task_data.task_name,
                sync_type=task_data.sync_type,
                sync_schedule=task_data.sync_schedule,
                sync_config=task_data.sync_config
            )
            
            self.db.add(sync_task)
            self.db.commit()
            self.db.refresh(sync_task)
            
            return sync_task
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating sync task: {e}")
            raise

    async def list_sync_tasks(self):
        """获取所有同步任务"""
        return self.db.query(SyncTask).filter(
            SyncTask.is_active == True
        ).all()

    async def start_sync_task(self, task_id: int):
        """启动同步任务"""
        task = self.db.query(SyncTask).filter(
            SyncTask.id == task_id
        ).first()
        
        if not task:
            raise ValueError("Sync task not found")
        
        try:
            # 创建同步作业
            job = SyncJob(
                task_id=task_id,
                job_name=f"{task.task_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                status="running",
                start_time=datetime.now(),
                job_config=task.sync_config
            )
            
            self.db.add(job)
            self.db.commit()
            self.db.refresh(job)
            
            # 启动Spark作业
            result = await self.spark_client.submit_sync_job(job.id, task)
            
            if result.get('success'):
                job.status = "success"
                job.end_time = datetime.now()
                job.records_processed = result.get('records_processed', 0)
            else:
                job.status = "failed"
                job.end_time = datetime.now()
                job.error_message = result.get('error_message', 'Unknown error')
            
            self.db.commit()
            
            return {
                "job_id": job.id,
                "status": job.status,
                "message": "Sync job started successfully"
            }
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error starting sync task: {e}")
            raise

    async def get_sync_jobs(self, task_id: int):
        """获取同步任务的历史作业"""
        jobs = self.db.query(SyncJob).filter(
            SyncJob.task_id == task_id
        ).order_by(SyncJob.created_at.desc()).all()
        
        result = []
        for job in jobs:
            result.append({
                "id": job.id,
                "job_name": job.job_name,
                "status": job.status,
                "start_time": job.start_time.isoformat() if job.start_time else None,
                "end_time": job.end_time.isoformat() if job.end_time else None,
                "records_processed": job.records_processed,
                "error_message": job.error_message,
                "created_at": job.created_at.isoformat()
            })
        
        return result

    async def stop_sync_task(self, task_id: int):
        """停止同步任务"""
        task = self.db.query(SyncTask).filter(
            SyncTask.id == task_id
        ).first()
        
        if not task:
            raise ValueError("Sync task not found")
        
        task.is_active = False
        self.db.commit()
        
        return {"message": "Sync task stopped successfully"}
