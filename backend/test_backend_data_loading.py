#!/usr/bin/env python3
"""
后端数据加载完整测试程序
测试从JSON文件和CSV总览表两个数据源加载数据的功能
"""

import sys
import os
import json
import pandas as pd
from pathlib import Path
import time
from typing import Dict, Any, List
import logging

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入后端模块
from main import (
    load_csv_file,
    load_json_file,
    load_json_overview_data,
    load_json_case_data,
    standardize_case_data,
    standardize_dataframe_types,
    get_overview_data,
    DATA_SOURCE,
    CASES_DIR,
    OVERVIEW_PATH,
    DATA_CATEGORIES,
)

# 配置日志
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class BackendDataTester:
    """后端数据加载测试类"""

    def __init__(self):
        self.test_results = {
            "csv_loading": {},
            "json_loading": {},
            "data_standardization": {},
            "api_endpoints": {},
            "performance": {},
        }

    def test_csv_loading(self) -> Dict[str, Any]:
        """测试CSV数据加载"""
        logger.info("🔍 测试CSV数据加载...")

        try:
            start_time = time.time()
            df = load_csv_file(OVERVIEW_PATH)
            load_time = time.time() - start_time

            # 基础信息检查
            basic_info = {
                "success": True,
                "load_time": round(load_time, 3),
                "total_records": len(df),
                "total_columns": len(df.columns),
                "columns": list(df.columns),
                "memory_usage": f"{df.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB",
            }

            # 数据类型检查
            dtypes_info = {}
            for col in df.columns:
                dtypes_info[col] = {
                    "dtype": str(df[col].dtype),
                    "null_count": int(df[col].isnull().sum()),
                    "null_ratio": round(df[col].isnull().sum() / len(df), 3),
                    "unique_count": int(df[col].nunique()),
                }

            basic_info["dtypes"] = dtypes_info

            # 关键字段检查
            key_fields = [
                "gid",
                "province",
                "city",
                "penalty_amount",
                "enforcement_level",
            ]
            key_fields_info = {}
            for field in key_fields:
                if field in df.columns:
                    series = df[field].dropna()
                    key_fields_info[field] = {
                        "count": len(series),
                        "sample_values": (
                            series.head(3).tolist() if len(series) > 0 else []
                        ),
                        "dtype": str(df[field].dtype),
                    }

            basic_info["key_fields"] = key_fields_info

            logger.info(f"✅ CSV加载成功: {len(df)} 条记录, {len(df.columns)} 个字段")
            return basic_info

        except Exception as e:
            logger.error(f"❌ CSV加载失败: {e}")
            return {"success": False, "error": str(e)}

    def test_json_loading(self) -> Dict[str, Any]:
        """测试JSON数据加载"""
        logger.info("🔍 测试JSON数据加载...")

        try:
            # 测试单个JSON文件加载
            json_files = list(CASES_DIR.glob("*.json"))
            if not json_files:
                return {"success": False, "error": "No JSON files found"}

            # 测试前5个文件
            test_files = json_files[:5]
            single_file_results = []

            for json_file in test_files:
                try:
                    start_time = time.time()
                    case_data = load_json_file(json_file)
                    load_time = time.time() - start_time

                    single_file_results.append(
                        {
                            "file": json_file.name,
                            "success": True,
                            "load_time": round(load_time, 3),
                            "keys": list(case_data.keys()),
                            "gid": case_data.get("basic_info", {}).get("gid", "N/A"),
                        }
                    )
                except Exception as e:
                    single_file_results.append(
                        {"file": json_file.name, "success": False, "error": str(e)}
                    )

            # 测试JSON概览数据构建
            start_time = time.time()
            df = load_json_overview_data()
            overview_load_time = time.time() - start_time

            overview_info = {
                "success": True,
                "load_time": round(overview_load_time, 3),
                "total_records": len(df),
                "total_columns": len(df.columns),
                "columns": list(df.columns),
                "memory_usage": f"{df.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB",
            }

            # 数据类型检查
            dtypes_info = {}
            for col in df.columns:
                dtypes_info[col] = {
                    "dtype": str(df[col].dtype),
                    "null_count": int(df[col].isnull().sum()),
                    "null_ratio": round(df[col].isnull().sum() / len(df), 3),
                    "unique_count": int(df[col].nunique()),
                }

            overview_info["dtypes"] = dtypes_info

            logger.info(f"✅ JSON加载成功: {len(df)} 条记录, {len(df.columns)} 个字段")
            return {"single_files": single_file_results, "overview": overview_info}

        except Exception as e:
            logger.error(f"❌ JSON加载失败: {e}")
            return {"success": False, "error": str(e)}

    def test_data_standardization(self) -> Dict[str, Any]:
        """测试数据标准化"""
        logger.info("🔍 测试数据标准化...")

        try:
            # 测试单个案例数据标准化
            json_files = list(CASES_DIR.glob("*.json"))
            if not json_files:
                return {"success": False, "error": "No JSON files found"}

            test_file = json_files[0]
            case_data = load_json_file(test_file)
            standardized_data = standardize_case_data(case_data)

            # 检查标准化结果
            standardization_info = {
                "original_keys": list(case_data.keys()),
                "standardized_keys": list(standardized_data.keys()),
                "field_types": {},
            }

            # 检查字段类型
            for key, value in standardized_data.items():
                standardization_info["field_types"][key] = {
                    "type": type(value).__name__,
                    "value": (
                        str(value)[:100] + "..."
                        if len(str(value)) > 100
                        else str(value)
                    ),
                }

            # 测试DataFrame标准化
            df = load_json_overview_data()
            original_dtypes = df.dtypes.to_dict()

            # 检查数值字段
            numeric_fields = ["gid", "penalty_amount"]
            numeric_info = {}
            for field in numeric_fields:
                if field in df.columns:
                    series = df[field].dropna()
                    numeric_info[field] = {
                        "dtype": str(df[field].dtype),
                        "min": float(series.min()) if len(series) > 0 else None,
                        "max": float(series.max()) if len(series) > 0 else None,
                        "mean": float(series.mean()) if len(series) > 0 else None,
                        "null_count": int(df[field].isnull().sum()),
                    }

            # 检查日期字段
            date_fields = ["punishment_date"]
            date_info = {}
            for field in date_fields:
                if field in df.columns:
                    series = df[field].dropna()
                    date_info[field] = {
                        "dtype": str(df[field].dtype),
                        "count": len(series),
                        "sample_values": (
                            series.head(3).dt.strftime("%Y-%m-%d").tolist()
                            if len(series) > 0
                            else []
                        ),
                    }

            logger.info("✅ 数据标准化测试成功")
            return {
                "case_standardization": standardization_info,
                "dataframe_numeric": numeric_info,
                "dataframe_dates": date_info,
            }

        except Exception as e:
            logger.error(f"❌ 数据标准化测试失败: {e}")
            return {"success": False, "error": str(e)}

    def test_api_data_loading(self) -> Dict[str, Any]:
        """测试API数据加载功能"""
        logger.info("🔍 测试API数据加载功能...")

        try:
            # 测试概览数据获取
            start_time = time.time()
            overview_df = get_overview_data()
            load_time = time.time() - start_time

            api_info = {
                "overview_loading": {
                    "success": True,
                    "load_time": round(load_time, 3),
                    "records": len(overview_df),
                    "columns": len(overview_df.columns),
                }
            }

            # 测试数据分类
            category_info = {}
            for category, config in DATA_CATEGORIES.items():
                category_fields = []
                for field in config["fields"]:
                    if field in overview_df.columns:
                        series = overview_df[field].dropna()
                        category_fields.append(
                            {
                                "field": field,
                                "count": len(series),
                                "unique_count": int(series.nunique()),
                                "dtype": str(overview_df[field].dtype),
                            }
                        )

                category_info[category] = {
                    "name": config["name"],
                    "fields": category_fields,
                }

            api_info["categories"] = category_info

            # 测试单个案例加载
            json_files = list(CASES_DIR.glob("*.json"))
            if json_files:
                test_case_id = json_files[0].stem
                try:
                    start_time = time.time()
                    case_data = load_json_case_data(test_case_id)
                    case_load_time = time.time() - start_time

                    api_info["case_loading"] = {
                        "success": True,
                        "case_id": test_case_id,
                        "load_time": round(case_load_time, 3),
                        "fields": list(case_data.keys()),
                    }
                except Exception as e:
                    api_info["case_loading"] = {"success": False, "error": str(e)}

            logger.info("✅ API数据加载测试成功")
            return api_info

        except Exception as e:
            logger.error(f"❌ API数据加载测试失败: {e}")
            return {"success": False, "error": str(e)}

    def test_performance(self) -> Dict[str, Any]:
        """测试性能"""
        logger.info("🔍 测试性能...")

        try:
            performance_info = {}

            # CSV加载性能
            start_time = time.time()
            csv_df = load_csv_file(OVERVIEW_PATH)
            csv_time = time.time() - start_time

            performance_info["csv_loading"] = {
                "time": round(csv_time, 3),
                "records_per_second": (
                    round(len(csv_df) / csv_time, 2) if csv_time > 0 else 0
                ),
            }

            # JSON加载性能
            start_time = time.time()
            json_df = load_json_overview_data()
            json_time = time.time() - start_time

            performance_info["json_loading"] = {
                "time": round(json_time, 3),
                "records_per_second": (
                    round(len(json_df) / json_time, 2) if json_time > 0 else 0
                ),
            }

            # 内存使用
            performance_info["memory_usage"] = {
                "csv_mb": round(csv_df.memory_usage(deep=True).sum() / 1024 / 1024, 2),
                "json_mb": round(
                    json_df.memory_usage(deep=True).sum() / 1024 / 1024, 2
                ),
            }

            logger.info("✅ 性能测试完成")
            return performance_info

        except Exception as e:
            logger.error(f"❌ 性能测试失败: {e}")
            return {"success": False, "error": str(e)}

    def run_all_tests(self) -> Dict[str, Any]:
        """运行所有测试"""
        logger.info("🚀 开始后端数据加载完整测试...")

        # 运行各项测试
        self.test_results["csv_loading"] = self.test_csv_loading()
        self.test_results["json_loading"] = self.test_json_loading()
        self.test_results["data_standardization"] = self.test_data_standardization()
        self.test_results["api_endpoints"] = self.test_api_data_loading()
        self.test_results["performance"] = self.test_performance()

        # 生成测试报告
        self.generate_test_report()

        return self.test_results

    def generate_test_report(self):
        """生成测试报告"""
        logger.info("📊 生成测试报告...")

        report = {
            "test_summary": {
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "data_source": DATA_SOURCE,
                "total_tests": len(self.test_results),
                "passed_tests": 0,
                "failed_tests": 0,
            },
            "detailed_results": self.test_results,
        }

        # 统计测试结果
        for test_name, result in self.test_results.items():
            if isinstance(result, dict) and result.get("success", True):
                report["test_summary"]["passed_tests"] += 1
            else:
                report["test_summary"]["failed_tests"] += 1

        # 保存报告
        report_path = Path(__file__).parent / "test_report.json"
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        # 打印摘要
        logger.info("=" * 60)
        logger.info("📋 测试报告摘要")
        logger.info("=" * 60)
        logger.info(f"数据源: {DATA_SOURCE}")
        logger.info(f"总测试数: {report['test_summary']['total_tests']}")
        logger.info(f"通过测试: {report['test_summary']['passed_tests']}")
        logger.info(f"失败测试: {report['test_summary']['failed_tests']}")
        logger.info(f"测试报告已保存到: {report_path}")
        logger.info("=" * 60)

        # 打印详细结果
        for test_name, result in self.test_results.items():
            logger.info(f"\n🔍 {test_name.upper()}:")
            if isinstance(result, dict) and result.get("success", True):
                logger.info("✅ 测试通过")
                if "load_time" in result:
                    logger.info(f"   加载时间: {result['load_time']}s")
                if "total_records" in result:
                    logger.info(f"   记录数: {result['total_records']}")
                if "total_columns" in result:
                    logger.info(f"   字段数: {result['total_columns']}")
            else:
                logger.info("❌ 测试失败")
                if "error" in result:
                    logger.info(f"   错误: {result['error']}")


def main():
    """主函数"""
    print("🚀 后端数据加载完整测试程序")
    print("=" * 60)

    # 检查数据文件是否存在
    if not OVERVIEW_PATH.exists():
        print(f"❌ CSV文件不存在: {OVERVIEW_PATH}")
        return

    if not CASES_DIR.exists():
        print(f"❌ JSON目录不存在: {CASES_DIR}")
        return

    json_files = list(CASES_DIR.glob("*.json"))
    if not json_files:
        print(f"❌ JSON目录中没有文件: {CASES_DIR}")
        return

    print(f"📁 CSV文件: {OVERVIEW_PATH}")
    print(f"📁 JSON文件: {len(json_files)} 个文件")
    print(f"🔧 当前数据源配置: {DATA_SOURCE}")
    print("=" * 60)

    # 运行测试
    tester = BackendDataTester()
    results = tester.run_all_tests()

    # 检查是否有失败的测试
    failed_tests = []
    for test_name, result in results.items():
        if isinstance(result, dict) and not result.get("success", True):
            failed_tests.append(test_name)

    if failed_tests:
        print(f"\n⚠️  有 {len(failed_tests)} 个测试失败: {', '.join(failed_tests)}")
    else:
        print("\n🎉 所有测试都通过了！")


if __name__ == "__main__":
    main()
