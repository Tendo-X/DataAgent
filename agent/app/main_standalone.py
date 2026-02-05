from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn
import os

# 设置环境变量，使用SQLite数据库
os.environ["DATABASE_URL"] = "sqlite:///./dataagent.db"

from app.api import database, metadata, sync, warehouse
from app.models.database_standalone import engine
from app.models import Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时创建数据库表
    Base.metadata.create_all(bind=engine)
    yield
    # 关闭时清理资源
    pass


app = FastAPI(
    title="DataAgent API",
    description="自动数仓搭建Agent API",
    version="1.0.0",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(database.router, prefix="/api/databases", tags=["databases"])
app.include_router(metadata.router, prefix="/api/metadata", tags=["metadata"])
app.include_router(sync.router, prefix="/api/sync", tags=["sync"])
app.include_router(warehouse.router, prefix="/api/warehouse", tags=["warehouse"])


@app.get("/")
async def root():
    return {"message": "DataAgent API is running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
