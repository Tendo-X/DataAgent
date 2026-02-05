#!/usr/bin/env python3
"""
数仓表生成作业
根据配置自动生成DWD、DWS、ADS层表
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
        .appName("Warehouse_Generator") \
        .config("spark.sql.adaptive.enabled", "true") \
        .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
        .getOrCreate()

def generate_dwd_table(spark, source_table, target_table, etl_config):
    """生成DWD层表"""
    try:
        # 读取ODS数据
        source_df = spark.read \
            .format("doris") \
            .option("doris.fenodes", "doris-fe:8030") \
            .option("doris.table.identifier", f"ods.{source_table}") \
            .option("doris.user", "root") \
            .option("doris.password", "") \
            .load()
        
        # 应用ETL转换
        if "data_cleaning" in etl_config.get("transformations", []):
            # 数据清洗
            source_df = source_df.na.drop(subset=["id"])  # 删除ID为空的行
        
        if "data_validation" in etl_config.get("transformations", []):
            # 数据验证
            source_df = source_df.filter(col("id").isNotNull())
        
        # 添加DWD层特有字段
        dwd_df = source_df \
            .withColumn("dwd_created_at", current_timestamp()) \
            .withColumn("dwd_updated_at", current_timestamp()) \
            .withColumn("data_quality_score", lit(100))  # 数据质量评分
        
        # 写入DWD层
        dwd_df.write \
            .format("doris") \
            .option("doris.fenodes", "doris-fe:8030") \
            .option("doris.table.identifier", f"dwd.{target_table}") \
            .option("doris.user", "root") \
            .option("doris.password", "") \
            .mode("overwrite") \
            .save()
        
        logger.info(f"Successfully generated DWD table: dwd.{target_table}")
        return True
        
    except Exception as e:
        logger.error(f"Error generating DWD table {target_table}: {str(e)}")
        return False

def generate_dws_table(spark, source_tables, target_table, etl_config):
    """生成DWS层表"""
    try:
        # 读取DWD数据
        dfs = []
        for source_table in source_tables:
            df = spark.read \
                .format("doris") \
                .option("doris.fenodes", "doris-fe:8030") \
                .option("doris.table.identifier", f"dwd.{source_table}") \
                .option("doris.user", "root") \
                .option("doris.password", "") \
                .load()
            dfs.append(df)
        
        # 合并数据
        if len(dfs) == 1:
            combined_df = dfs[0]
        else:
            combined_df = dfs[0]
            for df in dfs[1:]:
                combined_df = combined_df.union(df)
        
        # 应用聚合操作
        if "daily_summary" in etl_config.get("aggregations", []):
            # 按日期聚合
            dws_df = combined_df \
                .groupBy("etl_date") \
                .agg(
                    count("*").alias("record_count"),
                    max("dwd_created_at").alias("last_updated")
                ) \
                .withColumn("dws_created_at", current_timestamp())
        
        # 写入DWS层
        dws_df.write \
            .format("doris") \
            .option("doris.fenodes", "doris-fe:8030") \
            .option("doris.table.identifier", f"dws.{target_table}") \
            .option("doris.user", "root") \
            .option("doris.password", "") \
            .mode("overwrite") \
            .save()
        
        logger.info(f"Successfully generated DWS table: dws.{target_table}")
        return True
        
    except Exception as e:
        logger.error(f"Error generating DWS table {target_table}: {str(e)}")
        return False

def generate_ads_table(spark, source_tables, target_table, etl_config):
    """生成ADS层表"""
    try:
        # 读取DWS数据
        source_df = spark.read \
            .format("doris") \
            .option("doris.fenodes", "doris-fe:8030") \
            .option("doris.table.identifier", f"dws.{source_tables[0]}") \
            .option("doris.user", "root") \
            .option("doris.password", "") \
            .load()
        
        # 应用业务规则
        if "kpi_calculation" in etl_config.get("business_rules", []):
            # KPI计算
            ads_df = source_df \
                .withColumn("metric_name", lit("daily_records")) \
                .withColumn("metric_value", col("record_count")) \
                .withColumn("report_date", col("etl_date")) \
                .withColumn("ads_created_at", current_timestamp()) \
                .select("metric_name", "metric_value", "report_date", "ads_created_at")
        
        # 写入ADS层
        ads_df.write \
            .format("doris") \
            .option("doris.fenodes", "doris-fe:8030") \
            .option("doris.table.identifier", f"ads.{target_table}") \
            .option("doris.user", "root") \
            .option("doris.password", "") \
            .mode("overwrite") \
            .save()
        
        logger.info(f"Successfully generated ADS table: ads.{target_table}")
        return True
        
    except Exception as e:
        logger.error(f"Error generating ADS table {target_table}: {str(e)}")
        return False

def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("Usage: python warehouse_generator.py <table_config_json>")
        sys.exit(1)
    
    # 解析表配置
    import json
    table_config = json.loads(sys.argv[1])
    
    spark = create_spark_session()
    
    try:
        layer_name = table_config["layer_name"]
        target_table = table_config["target_table"]
        source_tables = table_config["source_tables"]
        etl_config = table_config["etl_config"]
        
        success = False
        
        if layer_name == "DWD":
            success = generate_dwd_table(spark, source_tables[0], target_table, etl_config)
        elif layer_name == "DWS":
            success = generate_dws_table(spark, source_tables, target_table, etl_config)
        elif layer_name == "ADS":
            success = generate_ads_table(spark, source_tables, target_table, etl_config)
        else:
            logger.error(f"Unsupported layer: {layer_name}")
            sys.exit(1)
        
        if success:
            logger.info(f"Warehouse table generation completed successfully for {layer_name}.{target_table}")
            sys.exit(0)
        else:
            logger.error(f"Warehouse table generation failed for {layer_name}.{target_table}")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"Warehouse table generation failed with error: {str(e)}")
        sys.exit(1)
    finally:
        spark.stop()

if __name__ == "__main__":
    main()
