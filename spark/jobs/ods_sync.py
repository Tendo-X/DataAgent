#!/usr/bin/env python3
"""
ODS层数据同步作业
从业务数据库同步数据到Doris ODS层
"""

import sys
import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_spark_session():
    """创建Spark会话"""
    return SparkSession.builder \
        .appName("ODS_Sync_Job") \
        .config("spark.sql.adaptive.enabled", "true") \
        .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
        .getOrCreate()

def sync_table_to_ods(spark, source_config, target_table):
    """同步表数据到ODS层"""
    try:
        # 读取源数据
        source_df = spark.read \
            .format("jdbc") \
            .option("url", source_config["url"]) \
            .option("dbtable", source_config["table"]) \
            .option("user", source_config["user"]) \
            .option("password", source_config["password"]) \
            .option("driver", source_config["driver"]) \
            .load()
        
        # 数据清洗和转换
        processed_df = source_df \
            .withColumn("etl_date", current_date()) \
            .withColumn("etl_timestamp", current_timestamp()) \
            .withColumn("data_source", lit(source_config["table"]))
        
        # 写入Doris
        processed_df.write \
            .format("doris") \
            .option("doris.fenodes", "doris-fe:8030") \
            .option("doris.table.identifier", f"ods.{target_table}") \
            .option("doris.user", "root") \
            .option("doris.password", "") \
            .option("doris.request.retries", "3") \
            .option("doris.request.connect.timeout.ms", "30000") \
            .option("doris.request.read.timeout.ms", "30000") \
            .mode("overwrite") \
            .save()
        
        logger.info(f"Successfully synced {source_config['table']} to ods.{target_table}")
        return True
        
    except Exception as e:
        logger.error(f"Error syncing {source_config['table']}: {str(e)}")
        return False

def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("Usage: python ods_sync.py <job_config_json>")
        sys.exit(1)
    
    # 解析作业配置
    import json
    job_config = json.loads(sys.argv[1])
    
    spark = create_spark_session()
    
    try:
        # 执行同步任务
        success = sync_table_to_ods(
            spark, 
            job_config["source_config"], 
            job_config["target_table"]
        )
        
        if success:
            logger.info("ODS sync job completed successfully")
            sys.exit(0)
        else:
            logger.error("ODS sync job failed")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"ODS sync job failed with error: {str(e)}")
        sys.exit(1)
    finally:
        spark.stop()

if __name__ == "__main__":
    main()
