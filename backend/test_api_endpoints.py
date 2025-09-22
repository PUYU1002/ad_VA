#!/usr/bin/env python3
"""
API端点完整测试程序
测试后端API的所有端点功能
"""

import sys
import os
import json
import requests
import time
from typing import Dict, Any
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class APIEndpointTester:
    """API端点测试类"""

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.test_results = {}

    def test_health_check(self) -> Dict[str, Any]:
        """测试健康检查端点"""
        logger.info("🔍 测试健康检查端点...")

        try:
            response = requests.get(f"{self.base_url}/api/health", timeout=10)
            result = {
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "response": (
                    response.json() if response.status_code == 200 else response.text
                ),
            }

            if result["success"]:
                logger.info("✅ 健康检查通过")
            else:
                logger.error(f"❌ 健康检查失败: {result['response']}")

            return result

        except Exception as e:
            logger.error(f"❌ 健康检查异常: {e}")
            return {"success": False, "error": str(e)}

    def test_cases_overview(self) -> Dict[str, Any]:
        """测试案例概览端点"""
        logger.info("🔍 测试案例概览端点...")

        try:
            start_time = time.time()
            response = requests.get(f"{self.base_url}/api/cases", timeout=30)
            load_time = time.time() - start_time

            result = {
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "load_time": round(load_time, 3),
                "response_size": len(response.content),
            }

            if result["success"]:
                data = response.json()
                result.update(
                    {
                        "total_cases": data.get("total", 0),
                        "sample_case_keys": (
                            list(data.get("cases", [{}])[0].keys())
                            if data.get("cases")
                            else []
                        ),
                    }
                )
                logger.info(f"✅ 案例概览成功: {data.get('total', 0)} 个案例")
            else:
                result["error"] = response.text
                logger.error(f"❌ 案例概览失败: {result['error']}")

            return result

        except Exception as e:
            logger.error(f"❌ 案例概览异常: {e}")
            return {"success": False, "error": str(e)}

    def test_case_detail(self) -> Dict[str, Any]:
        """测试案例详情端点"""
        logger.info("🔍 测试案例详情端点...")

        try:
            # 先获取一个案例ID
            overview_response = requests.get(f"{self.base_url}/api/cases", timeout=10)
            if overview_response.status_code != 200:
                return {"success": False, "error": "无法获取案例列表"}

            cases = overview_response.json().get("cases", [])
            if not cases:
                return {"success": False, "error": "没有可用的案例"}

            # 测试第一个案例
            test_case_id = str(cases[0].get("gid", ""))
            if not test_case_id:
                return {"success": False, "error": "案例ID为空"}

            start_time = time.time()
            response = requests.get(
                f"{self.base_url}/api/case/{test_case_id}", timeout=10
            )
            load_time = time.time() - start_time

            result = {
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "case_id": test_case_id,
                "load_time": round(load_time, 3),
            }

            if result["success"]:
                data = response.json()
                result.update(
                    {
                        "case_data_keys": list(data.get("data", {}).keys()),
                        "has_basic_info": "gid" in data.get("data", {}),
                        "has_geographic_info": "province" in data.get("data", {}),
                    }
                )
                logger.info(f"✅ 案例详情成功: {test_case_id}")
            else:
                result["error"] = response.text
                logger.error(f"❌ 案例详情失败: {result['error']}")

            return result

        except Exception as e:
            logger.error(f"❌ 案例详情异常: {e}")
            return {"success": False, "error": str(e)}

    def test_statistics_overview(self) -> Dict[str, Any]:
        """测试统计概览端点"""
        logger.info("🔍 测试统计概览端点...")

        try:
            start_time = time.time()
            response = requests.get(
                f"{self.base_url}/api/statistics/overview", timeout=30
            )
            load_time = time.time() - start_time

            result = {
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "load_time": round(load_time, 3),
            }

            if result["success"]:
                data = response.json()
                result.update(
                    {
                        "total_cases": data.get("total_cases", 0),
                        "total_amount": data.get("total_amount", 0),
                        "avg_amount": data.get("avg_amount", 0),
                        "categories": list(data.get("categories", {}).keys()),
                    }
                )
                logger.info(f"✅ 统计概览成功: {data.get('total_cases', 0)} 个案例")
            else:
                result["error"] = response.text
                logger.error(f"❌ 统计概览失败: {result['error']}")

            return result

        except Exception as e:
            logger.error(f"❌ 统计概览异常: {e}")
            return {"success": False, "error": str(e)}

    def test_category_data(self) -> Dict[str, Any]:
        """测试分类数据端点"""
        logger.info("🔍 测试分类数据端点...")

        categories = ["basic_info", "penalty_info", "ad_content", "violation_info"]
        results = {}

        for category in categories:
            try:
                start_time = time.time()
                response = requests.get(
                    f"{self.base_url}/api/categories/{category}", timeout=10
                )
                load_time = time.time() - start_time

                result = {
                    "success": response.status_code == 200,
                    "status_code": response.status_code,
                    "load_time": round(load_time, 3),
                }

                if result["success"]:
                    data = response.json()
                    result.update(
                        {
                            "category_name": data.get("name", ""),
                            "fields_count": len(data.get("fields", {})),
                        }
                    )
                    logger.info(f"✅ 分类数据成功: {category}")
                else:
                    result["error"] = response.text
                    logger.error(f"❌ 分类数据失败: {category} - {result['error']}")

                results[category] = result

            except Exception as e:
                logger.error(f"❌ 分类数据异常: {category} - {e}")
                results[category] = {"success": False, "error": str(e)}

        return results

    def test_field_distribution(self) -> Dict[str, Any]:
        """测试字段分布端点"""
        logger.info("🔍 测试字段分布端点...")

        test_fields = ["province", "enforcement_level", "penalty_amount", "ad_platform"]
        results = {}

        for field in test_fields:
            try:
                start_time = time.time()
                response = requests.get(
                    f"{self.base_url}/api/field/{field}/distribution", timeout=10
                )
                load_time = time.time() - start_time

                result = {
                    "success": response.status_code == 200,
                    "status_code": response.status_code,
                    "load_time": round(load_time, 3),
                }

                if result["success"]:
                    data = response.json()
                    result.update(
                        {
                            "field": data.get("field", ""),
                            "total": data.get("total", 0),
                            "unique_count": data.get("unique_count", 0),
                            "distribution_keys": list(
                                data.get("distribution", {}).keys()
                            )[
                                :5
                            ],  # 前5个键
                        }
                    )
                    logger.info(f"✅ 字段分布成功: {field}")
                else:
                    result["error"] = response.text
                    logger.error(f"❌ 字段分布失败: {field} - {result['error']}")

                results[field] = result

            except Exception as e:
                logger.error(f"❌ 字段分布异常: {field} - {e}")
                results[field] = {"success": False, "error": str(e)}

        return results

    def test_cross_relationship(self) -> Dict[str, Any]:
        """测试交叉关系端点"""
        logger.info("🔍 测试交叉关系端点...")

        try:
            start_time = time.time()
            response = requests.get(
                f"{self.base_url}/api/analysis/cross-relationship?field1=province&field2=enforcement_level",
                timeout=10,
            )
            load_time = time.time() - start_time

            result = {
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "load_time": round(load_time, 3),
            }

            if result["success"]:
                data = response.json()
                result.update(
                    {
                        "field1": data.get("field1", ""),
                        "field2": data.get("field2", ""),
                        "crosstab_shape": data.get("shape", []),
                    }
                )
                logger.info("✅ 交叉关系成功")
            else:
                result["error"] = response.text
                logger.error(f"❌ 交叉关系失败: {result['error']}")

            return result

        except Exception as e:
            logger.error(f"❌ 交叉关系异常: {e}")
            return {"success": False, "error": str(e)}

    def test_search_cases(self) -> Dict[str, Any]:
        """测试搜索案例端点"""
        logger.info("🔍 测试搜索案例端点...")

        try:
            # 测试基本搜索
            start_time = time.time()
            response = requests.get(
                f"{self.base_url}/api/search/cases?province=浙江省", timeout=10
            )
            load_time = time.time() - start_time

            result = {
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "load_time": round(load_time, 3),
            }

            if result["success"]:
                data = response.json()
                result.update(
                    {
                        "total_results": data.get("total", 0),
                        "sample_results": len(data.get("cases", [])),
                    }
                )
                logger.info(f"✅ 搜索案例成功: {data.get('total', 0)} 个结果")
            else:
                result["error"] = response.text
                logger.error(f"❌ 搜索案例失败: {result['error']}")

            return result

        except Exception as e:
            logger.error(f"❌ 搜索案例异常: {e}")
            return {"success": False, "error": str(e)}

    def run_all_tests(self) -> Dict[str, Any]:
        """运行所有测试"""
        logger.info("🚀 开始API端点完整测试...")

        # 运行各项测试
        self.test_results["health_check"] = self.test_health_check()
        self.test_results["cases_overview"] = self.test_cases_overview()
        self.test_results["case_detail"] = self.test_case_detail()
        self.test_results["statistics_overview"] = self.test_statistics_overview()
        self.test_results["category_data"] = self.test_category_data()
        self.test_results["field_distribution"] = self.test_field_distribution()
        self.test_results["cross_relationship"] = self.test_cross_relationship()
        self.test_results["search_cases"] = self.test_search_cases()

        # 生成测试报告
        self.generate_test_report()

        return self.test_results

    def generate_test_report(self):
        """生成测试报告"""
        logger.info("📊 生成API测试报告...")

        report = {
            "test_summary": {
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "base_url": self.base_url,
                "total_tests": len(self.test_results),
                "passed_tests": 0,
                "failed_tests": 0,
            },
            "detailed_results": self.test_results,
        }

        # 统计测试结果
        for test_name, result in self.test_results.items():
            if isinstance(result, dict):
                if result.get("success", True):
                    report["test_summary"]["passed_tests"] += 1
                else:
                    report["test_summary"]["failed_tests"] += 1
            elif isinstance(result, dict):
                # 处理嵌套结果（如category_data）
                for sub_test, sub_result in result.items():
                    if isinstance(sub_result, dict) and sub_result.get("success", True):
                        report["test_summary"]["passed_tests"] += 1
                    else:
                        report["test_summary"]["failed_tests"] += 1

        # 保存报告
        report_path = "api_test_report.json"
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        # 打印摘要
        logger.info("=" * 60)
        logger.info("📋 API测试报告摘要")
        logger.info("=" * 60)
        logger.info(f"API地址: {self.base_url}")
        logger.info(f"总测试数: {report['test_summary']['total_tests']}")
        logger.info(f"通过测试: {report['test_summary']['passed_tests']}")
        logger.info(f"失败测试: {report['test_summary']['failed_tests']}")
        logger.info(f"测试报告已保存到: {report_path}")
        logger.info("=" * 60)


def main():
    """主函数"""
    print("🚀 API端点完整测试程序")
    print("=" * 60)

    # 检查后端是否运行
    base_url = "http://localhost:8000"
    print(f"🔗 测试API地址: {base_url}")
    print("⚠️  请确保后端服务已启动 (python run.py)")
    print("=" * 60)

    # 运行测试
    tester = APIEndpointTester(base_url)
    results = tester.run_all_tests()

    # 检查是否有失败的测试
    failed_tests = []
    for test_name, result in results.items():
        if isinstance(result, dict) and not result.get("success", True):
            failed_tests.append(test_name)
        elif isinstance(result, dict):
            # 检查嵌套结果
            for sub_test, sub_result in result.items():
                if isinstance(sub_result, dict) and not sub_result.get("success", True):
                    failed_tests.append(f"{test_name}.{sub_test}")

    if failed_tests:
        print(f"\n⚠️  有 {len(failed_tests)} 个测试失败: {', '.join(failed_tests)}")
        print("请检查后端服务是否正常运行")
    else:
        print("\n🎉 所有API测试都通过了！")


if __name__ == "__main__":
    main()
