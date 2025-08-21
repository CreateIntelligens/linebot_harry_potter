#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
化妝品代工智能客服測試結果查看工具
用於查看和分析歷史測試結果
"""

import os
import json
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

class TestResultViewer:
    """測試結果查看器"""
    
    def __init__(self, results_dir: str = "test_results"):
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(exist_ok=True)
    
    def list_test_results(self) -> List[Dict]:
        """列出所有測試結果檔案"""
        results = []
        for file_path in self.results_dir.glob("cosmetics_flow_results_*.json"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    results.append({
                        "file": file_path.name,
                        "test_id": data.get("test_id", "Unknown"),
                        "start_time": data.get("start_time", ""),
                        "duration": data.get("duration", 0),
                        "total_steps": data.get("summary", {}).get("total_steps", 0),
                        "successful_steps": data.get("summary", {}).get("successful_steps", 0),
                        "failed_steps": data.get("summary", {}).get("failed_steps", 0),
                        "api_url": data.get("api_base_url", ""),
                        "user_id": data.get("user_id", "")
                    })
            except Exception as e:
                print(f"❌ 讀取檔案 {file_path.name} 時發生錯誤: {e}")
        
        # 按時間排序（最新的在前）
        results.sort(key=lambda x: x["start_time"], reverse=True)
        return results
    
    def display_test_summary(self, results: List[Dict]):
        """顯示測試摘要"""
        print("=" * 100)
        print("📊 化妝品代工智能客服測試結果摘要")
        print("=" * 100)
        
        if not results:
            print("❌ 沒有找到測試結果檔案")
            return
        
        print(f"📁 測試結果目錄: {self.results_dir.absolute()}")
        print(f"📋 總測試次數: {len(results)}")
        print()
        
        # 統計資訊
        total_duration = sum(r["duration"] for r in results)
        total_steps = sum(r["total_steps"] for r in results)
        total_successful = sum(r["successful_steps"] for r in results)
        total_failed = sum(r["failed_steps"] for r in results)
        
        print("📈 整體統計:")
        print(f"  總執行時間: {total_duration:.2f} 秒")
        print(f"  總步驟數: {total_steps}")
        print(f"  成功步驟: {total_successful}")
        print(f"  失敗步驟: {total_failed}")
        print(f"  整體成功率: {(total_successful / max(1, total_steps) * 100):.1f}%")
        print()
        
        # 最近5次測試
        print("🕒 最近5次測試:")
        for i, result in enumerate(results[:5], 1):
            start_time = datetime.fromisoformat(result["start_time"]).strftime("%Y-%m-%d %H:%M:%S")
            success_rate = (result["successful_steps"] / max(1, result["total_steps"]) * 100)
            status = "✅" if result["failed_steps"] == 0 else "⚠️" if result["successful_steps"] > 0 else "❌"
            
            print(f"  {i}. {status} {result['test_id']} ({start_time})")
            print(f"     步驟: {result['successful_steps']}/{result['total_steps']} ({success_rate:.1f}%)")
            print(f"     時間: {result['duration']:.2f}秒")
            print(f"     API: {result['api_url']}")
            print()
    
    def view_test_detail(self, test_id: str):
        """查看特定測試的詳細結果"""
        # 尋找對應的測試結果檔案
        result_file = None
        for file_path in self.results_dir.glob("cosmetics_flow_results_*.json"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if data.get("test_id") == test_id:
                        result_file = file_path
                        break
            except:
                continue
        
        if not result_file:
            print(f"❌ 找不到測試ID為 {test_id} 的結果檔案")
            return
        
        # 讀取詳細結果
        with open(result_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print("=" * 100)
        print(f"📋 測試詳細結果: {test_id}")
        print("=" * 100)
        
        # 基本資訊
        print(f"測試ID: {data.get('test_id')}")
        print(f"開始時間: {data.get('start_time')}")
        print(f"結束時間: {data.get('end_time')}")
        print(f"執行時間: {data.get('duration', 0):.2f} 秒")
        print(f"API 端點: {data.get('api_base_url')}")
        print(f"用戶ID: {data.get('user_id')}")
        print()
        
        # 摘要資訊
        summary = data.get("summary", {})
        print("📊 測試摘要:")
        print(f"  總步驟數: {summary.get('total_steps', 0)}")
        print(f"  成功步驟: {summary.get('successful_steps', 0)}")
        print(f"  失敗步驟: {summary.get('failed_steps', 0)}")
        success_rate = (summary.get('successful_steps', 0) / max(1, summary.get('total_steps', 1)) * 100)
        print(f"  成功率: {success_rate:.1f}%")
        print()
        
        # 錯誤資訊
        errors = summary.get('errors', [])
        if errors:
            print("❌ 錯誤詳情:")
            for error in errors:
                print(f"  Step {error.get('step')}: {error.get('description')} - {error.get('error')}")
            print()
        
        # 步驟詳情
        steps = data.get("steps", [])
        if steps:
            print("📝 步驟詳情:")
            for step in steps:
                status = "✅" if step.get("success") else "❌"
                print(f"  {status} Step {step.get('step')}: {step.get('description')}")
                print(f"     用戶訊息: {step.get('user_message')}")
                print(f"     時間: {step.get('timestamp')}")
                
                if not step.get("success") and step.get("error_message"):
                    print(f"     錯誤: {step.get('error_message')}")
                print()
    
    def compare_tests(self, test_ids: List[str]):
        """比較多個測試結果"""
        if len(test_ids) < 2:
            print("❌ 需要至少2個測試ID進行比較")
            return
        
        test_data = []
        for test_id in test_ids:
            # 尋找對應的測試結果檔案
            result_file = None
            for file_path in self.results_dir.glob("cosmetics_flow_results_*.json"):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        if data.get("test_id") == test_id:
                            result_file = file_path
                            break
                except:
                    continue
            
            if result_file:
                with open(result_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    test_data.append(data)
            else:
                print(f"❌ 找不到測試ID為 {test_id} 的結果檔案")
                return
        
        print("=" * 100)
        print("📊 測試結果比較")
        print("=" * 100)
        
        # 比較表格
        print(f"{'測試ID':<20} {'開始時間':<20} {'執行時間':<10} {'成功率':<10} {'錯誤數':<10}")
        print("-" * 100)
        
        for data in test_data:
            test_id = data.get("test_id", "Unknown")
            start_time = datetime.fromisoformat(data.get("start_time", "")).strftime("%m-%d %H:%M:%S")
            duration = f"{data.get('duration', 0):.2f}s"
            
            summary = data.get("summary", {})
            total_steps = summary.get("total_steps", 0)
            successful_steps = summary.get("successful_steps", 0)
            success_rate = f"{(successful_steps / max(1, total_steps) * 100):.1f}%"
            error_count = summary.get("failed_steps", 0)
            
            print(f"{test_id:<20} {start_time:<20} {duration:<10} {success_rate:<10} {error_count:<10}")
        
        print()

def main():
    """主函數"""
    parser = argparse.ArgumentParser(description="化妝品代工智能客服測試結果查看工具")
    parser.add_argument("--results-dir", default="test_results", 
                       help="測試結果目錄 (預設: test_results)")
    parser.add_argument("--view", help="查看特定測試ID的詳細結果")
    parser.add_argument("--compare", nargs="+", help="比較多個測試結果")
    
    args = parser.parse_args()
    
    viewer = TestResultViewer(args.results_dir)
    
    if args.view:
        viewer.view_test_detail(args.view)
    elif args.compare:
        viewer.compare_tests(args.compare)
    else:
        results = viewer.list_test_results()
        viewer.display_test_summary(results)

if __name__ == "__main__":
    main() 