from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel

from app.models.database_standalone import get_db
from app.services.sync_service import SyncService

router = APIRouter()


class SyncTaskCreate(BaseModel):
    connection_id: int
    table_id: int
    task_name: str
    sync_type: str  # full, incremental
    sync_schedule: str  # cron expression
    sync_config: dict = {}


class SyncTaskResponse(BaseModel):
    id: int
    task_name: str
    sync_type: str
    sync_schedule: str
    is_active: bool
    last_sync_time: str = None
    next_sync_time: str = None

    class Config:
        from_attributes = True


@router.post("/tasks", response_model=SyncTaskResponse)
async def create_sync_task(
    task: SyncTaskCreate,
    db: Session = Depends(get_db)
):
    """创建同步任务"""
    service = SyncService(db)
    return await service.create_sync_task(task)


@router.get("/tasks", response_model=List[SyncTaskResponse])
async def list_sync_tasks(db: Session = Depends(get_db)):
    """获取所有同步任务"""
    service = SyncService(db)
    return await service.list_sync_tasks()


@router.post("/tasks/{task_id}/start")
async def start_sync_task(
    task_id: int,
    db: Session = Depends(get_db)
):
    """启动同步任务"""
    service = SyncService(db)
    result = await service.start_sync_task(task_id)
    return result


@router.get("/tasks/{task_id}/jobs")
async def get_sync_jobs(
    task_id: int,
    db: Session = Depends(get_db)
):
    """获取同步任务的历史作业"""
    service = SyncService(db)
    jobs = await service.get_sync_jobs(task_id)
    return jobs


@router.post("/tasks/{task_id}/stop")
async def stop_sync_task(
    task_id: int,
    db: Session = Depends(get_db)
):
    """停止同步任务"""
    service = SyncService(db)
    result = await service.stop_sync_task(task_id)
    return result
