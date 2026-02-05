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
    'warehouse_generation_dag',
    default_args=default_args,
    description='数仓表生成DAG',
    schedule_interval='0 3 * * *',  # 每天凌晨3点执行
    catchup=False,
    tags=['warehouse', 'generation', 'etl'],
)

def get_warehouse_tables():
    """获取数仓表配置"""
    return [
        {
            "task_id": "generate_dwd_users",
            "layer_name": "DWD",
            "target_table": "users",
            "source_tables": ["users"],
            "etl_config": {
                "transformations": ["data_cleaning", "data_validation", "data_type_conversion"]
            }
        },
        {
            "task_id": "generate_dws_users",
            "layer_name": "DWS",
            "target_table": "users_summary",
            "source_tables": ["users"],
            "etl_config": {
                "aggregations": ["daily_summary", "monthly_summary"]
            }
        },
        {
            "task_id": "generate_ads_users",
            "layer_name": "ADS",
            "target_table": "users_kpi",
            "source_tables": ["users_summary"],
            "etl_config": {
                "business_rules": ["kpi_calculation", "business_metrics"]
            }
        }
    ]

def create_warehouse_task(table_config):
    """创建数仓表生成任务"""
    def warehouse_task():
        import subprocess
        import sys
        
        # 构建Spark作业命令
        cmd = [
            "spark-submit",
            "--master", "spark://spark-master:7077",
            "/opt/spark/jobs/warehouse_generator.py",
            json.dumps(table_config)
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            print(f"Warehouse task {table_config['task_id']} completed successfully")
            print(result.stdout)
        except subprocess.CalledProcessError as e:
            print(f"Warehouse task {table_config['task_id']} failed")
            print(e.stderr)
            raise
    
    return warehouse_task

# 创建数仓表生成任务
warehouse_tables = get_warehouse_tables()
for table_config in warehouse_tables:
    task = PythonOperator(
        task_id=table_config['task_id'],
        python_callable=create_warehouse_task(table_config),
        dag=dag,
    )

# 设置任务依赖关系
# DWD -> DWS -> ADS
if len(warehouse_tables) >= 3:
    warehouse_tables[0] >> warehouse_tables[1] >> warehouse_tables[2]
