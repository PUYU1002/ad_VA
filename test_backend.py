#!/usr/bin/env python3
"""
简单的后端测试脚本
"""
import requests
import json


def test_backend():
    base_url = "http://localhost:8000"

    print("🔍 测试后端API...")

    try:
        # 测试健康检查
        print("\n1. 健康检查...")
        response = requests.get(f"{base_url}/api/health")
        if response.status_code == 200:
            print("✅ 后端服务正常运行")
        else:
            print("❌ 后端服务异常")
            return

        # 测试统计数据
        print("\n2. 获取统计数据...")
        response = requests.get(f"{base_url}/api/statistics/overview")
        if response.status_code == 200:
            stats = response.json()
            print("✅ 统计数据获取成功:")
            print(f"   - 总记录数: {stats.get('total_cases', 0)}")
            if "amount_statistics" in stats:
                amount_stats = stats["amount_statistics"]
                print(f"   - 实际广告案件数: {amount_stats.get('unique_cases', 0)}")
                print(f"   - 总处罚金额: ¥{amount_stats.get('total_amount', 0):,.2f}")
                print(f"   - 平均处罚金额: ¥{amount_stats.get('avg_amount', 0):,.2f}")
        else:
            print("❌ 统计数据获取失败")

        # 测试案例数据
        print("\n3. 获取案例概览...")
        response = requests.get(f"{base_url}/api/cases")
        if response.status_code == 200:
            cases_data = response.json()
            print(f"✅ 案例数据获取成功: {cases_data.get('total', 0)} 条记录")
        else:
            print("❌ 案例数据获取失败")

    except requests.exceptions.ConnectionError:
        print(
            "❌ 无法连接到后端服务，请确保后端已启动 (python my-va-framework/backend/main.py)"
        )
    except Exception as e:
        print(f"❌ 测试过程中出错: {e}")


if __name__ == "__main__":
    test_backend()
