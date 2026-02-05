from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
import json

# 默认参数
default_args = {
    'owner': 'dataagent',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# 创建DAG
dag = DAG(
    'ods_sync_dag',
    default_args=default_args,
    description='ODS层数据同步DAG',
    schedule_interval='0 2 * * *',  # 每天凌晨2点执行
    catchup=False,
    tags=['ods', 'sync', 'etl'],
)

def get_sync_tasks():
    """获取同步任务配置"""
    # 这里应该从数据库或配置文件读取任务配置
    return [
        {
            "task_id": "sync_users",
            "source_config": {
                "url": "jdbc:mysql://mysql:3306/production",
                "table": "users",
                "user": "admin",
                "password": "password",
                "driver": "com.mysql.cj.jdbc.Driver"
            },
            "target_table": "users"
        },
        {
            "task_id": "sync_orders",
            "source_config": {
                "url": "jdbc:postgresql://postgres:5432/production",
                "table": "orders",
                "user": "admin",
                "password": "password",
                "driver": "org.postgresql.Driver"
            },
            "target_table": "orders"
        }
    ]

def create_sync_task(task_config):
    """创建同步任务"""
    def sync_task():
        import subprocess
        import sys
        
        # 构建Spark作业命令
        cmd = [
            "spark-submit",
            "--master", "spark://spark-master:7077",
            "--packages", "mysql:mysql-connector-java:8.0.33,org.postgresql:postgresql:42.6.0",
            "/opt/spark/jobs/ods_sync.py",
            json.dumps(task_config)
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            print(f"Sync task {task_config['task_id']} completed successfully")
            print(result.stdout)
        except subprocess.CalledProcessError as e:
            print(f"Sync task {task_config['task_id']} failed")
            print(e.stderr)
            raise
    
    return sync_task

# 创建同步任务
sync_tasks = get_sync_tasks()
for task_config in sync_tasks:
    task = PythonOperator(
        task_id=task_config['task_id'],
        python_callable=create_sync_task(task_config),
        dag=dag,
    )

# 设置任务依赖关系（这里所有任务并行执行）
# 如果需要串行执行，可以设置依赖关系
