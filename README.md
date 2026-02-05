# DataAgent - 自动数仓搭建Agent

## 项目简介

DataAgent是一个智能化的数据仓库自动搭建系统，能够自动完成从业务数据库到数据仓库的完整ETL流程，包括ODS、DWD、DWS、ADS各层的自动设计和生成。

## 核心功能

### 1. 数据库注册与元数据管理
- 支持多种数据库类型（MySQL、PostgreSQL、Oracle等）
- 自动获取数据库表结构、字段类型、约束等元数据
- 提供数据库连接管理和监控

### 2. ODS层自动同步
- 基于Spark引擎进行数据同步
- 支持全量和增量同步策略
- 自动处理数据类型转换和清洗
- 定时任务调度管理

### 3. 智能数仓设计
- 基于ODS层数据自动分析业务属性
- 智能设计DWD、DWS、ADS层表结构
- 自动生成ETL任务和调度配置
- 支持维度建模和事实表设计

### 4. 容器化部署
- 使用Docker Compose统一管理所有组件
- 支持一键部署和扩展
- 包含完整的监控和日志系统

## 技术架构

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web UI        │    │   Agent Core    │    │  Metadata       │
│   (React)       │◄──►│   Service       │◄──►│  Manager        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   Scheduler     │
                       │   (Airflow)     │
                       └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │   Spark         │◄──►│   Doris         │
                       │   Engine        │    │   Database      │
                       └─────────────────┘    └─────────────────┘
```

## 快速开始

### 环境要求
- Docker & Docker Compose
- Python 3.8+
- Node.js 16+

### 启动服务
```bash
# 克隆项目
git clone <repository-url>
cd DataAgent

# 启动所有服务
./start.sh

# 或者使用docker-compose
docker-compose up -d
```

### 访问服务
- Web UI: http://localhost:3000
- Agent API: http://localhost:8000
- Airflow UI: http://localhost:8081
- Doris FE: http://localhost:8030

## 项目结构

```
DataAgent/
├── docker-compose.yml          # Docker编排配置
├── start.sh                   # 启动脚本
├── stop.sh                    # 停止脚本
├── agent/                      # Agent核心服务
│   ├── app/
│   │   ├── api/               # API接口
│   │   ├── core/              # 核心业务逻辑
│   │   ├── models/            # 数据模型
│   │   └── services/          # 服务层
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # 前端界面
│   ├── src/
│   ├── package.json
│   └── Dockerfile
├── spark/                      # Spark作业
│   ├── jobs/                  # ETL作业
│   └── Dockerfile
├── airflow/                    # 调度配置
│   ├── dags/
│   └── docker-compose.yml
└── config/                     # 配置文件
    ├── doris/
    └── postgres/
```

## 使用指南

### 1. 注册数据库连接
1. 访问Web界面：http://localhost:3000
2. 进入"数据库管理"页面
3. 点击"添加数据库连接"
4. 填写数据库连接信息
5. 测试连接并保存

### 2. 扫描元数据
1. 在数据库管理页面选择已注册的数据库
2. 点击"扫描元数据"按钮
3. 系统自动获取表结构和字段信息

### 3. 配置同步任务
1. 进入"同步管理"页面
2. 选择源表和目标表
3. 配置同步策略（全量/增量）
4. 设置调度时间

### 4. 设计数仓分层
1. 进入"数仓管理"页面
2. 点击"自动设计数仓分层"
3. 系统基于ODS数据自动设计DWD、DWS、ADS层
4. 查看和调整生成的表结构

### 5. 生成数仓表
1. 在数仓管理页面选择要生成的表
2. 点击"生成表"按钮
3. 系统自动执行ETL作业生成物理表

## API文档

### 数据库管理API
- `POST /api/databases/` - 创建数据库连接
- `GET /api/databases/` - 获取数据库列表
- `GET /api/databases/{id}` - 获取特定数据库连接
- `DELETE /api/databases/{id}` - 删除数据库连接
- `POST /api/databases/{id}/test` - 测试数据库连接

### 元数据管理API
- `POST /api/metadata/{connection_id}/scan` - 扫描数据库元数据
- `GET /api/metadata/{connection_id}/tables` - 获取数据库表列表
- `GET /api/metadata/{connection_id}/tables/{table_id}/columns` - 获取表字段信息
- `GET /api/metadata/{connection_id}/tables/{table_id}/preview` - 预览表数据

### 同步管理API
- `POST /api/sync/tasks` - 创建同步任务
- `GET /api/sync/tasks` - 获取同步任务列表
- `POST /api/sync/tasks/{task_id}/start` - 启动同步任务
- `GET /api/sync/tasks/{task_id}/jobs` - 获取同步作业历史

### 数仓管理API
- `POST /api/warehouse/tables` - 创建数仓表
- `GET /api/warehouse/tables` - 获取数仓表列表
- `POST /api/warehouse/design` - 自动设计数仓分层
- `POST /api/warehouse/tables/{table_id}/generate` - 生成数仓表

## 开发指南

### 添加新的数据源
1. 在`agent/app/core/connectors.py`中添加新的连接器
2. 实现`DatabaseConnector`接口
3. 在`DatabaseConnectorFactory`中注册新连接器

### 自定义ETL逻辑
1. 在`spark/jobs/`目录下创建新的ETL作业
2. 在`airflow/dags/`中注册DAG
3. 配置调度策略

### 扩展数仓设计规则
1. 修改`agent/app/core/warehouse_designer.py`
2. 添加新的设计规则和转换逻辑
3. 更新ETL配置模板

## 监控和日志

### 查看服务状态
```bash
docker-compose ps
```

### 查看日志
```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f agent
docker-compose logs -f spark-master
docker-compose logs -f doris-fe
```

### 监控指标
- 系统资源使用情况
- 数据同步进度
- ETL作业执行状态
- 数据库连接状态

## 故障排除

### 常见问题

1. **服务启动失败**
   - 检查Docker和Docker Compose版本
   - 确保端口没有被占用
   - 查看服务日志定位问题

2. **数据库连接失败**
   - 检查网络连接
   - 验证数据库连接参数
   - 确认数据库服务正常运行

3. **Spark作业执行失败**
   - 检查Spark集群状态
   - 验证作业配置
   - 查看Spark作业日志

4. **Doris连接问题**
   - 检查Doris FE和BE服务状态
   - 验证连接参数
   - 查看Doris日志

## 贡献指南

1. Fork项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建Pull Request

## 许可证

MIT License

## 联系方式

如有问题或建议，请通过以下方式联系：
- 提交Issue
- 发送邮件
- 参与讨论
