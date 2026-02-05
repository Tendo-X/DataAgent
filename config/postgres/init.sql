-- 创建Airflow数据库
CREATE DATABASE airflow;

-- 创建数据代理数据库（如果不存在）
-- 这个数据库已经在docker-compose.yml中通过POSTGRES_DB环境变量创建了
