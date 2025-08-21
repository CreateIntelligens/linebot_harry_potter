#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
化妝品代工智能客服測試結果除錯工具
專門用於分析測試結果中的錯誤並提供除錯建議
"""

import os
import json
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

class TestResultDebugger:
    """測試結果除錯器"""
    
    def __init__(self, results_dir: str = "test_results"):
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(exist_ok=True)
    
    def find_latest_test_result(self) -> Optional[Dict]:
        """找到最新的測試結果"""
        results = []
        for file_path in self.results_dir.glob("cosmetics_flow_results_*.json"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    results.append((file_path, data))
            except Exception as e:
                print(f"❌ 讀取檔案 {file_path.name} 時發生錯誤: {e}")
        
        if not results:
            return None
        
        # 按時間排序，返回最新的
        results.sort(key=lambda x: x[1].get("start_time", ""), reverse=True)
        return results[0][1]
    
    def analyze_errors(self, test_data: Dict) -> Dict:
        """分析測試結果中的錯誤"""
        analysis = {
            "total_errors": 0,
            "error_types": {},
            "step_errors": {},
            "common_issues": [],
            "priority_fixes": []
        }
        
        errors = test_data.get("summary", {}).get("errors", [])
        analysis["total_errors"] = len(errors)
        
        for error in errors:
            # 統計錯誤類型
            error_type = error.get("error_details", {}).get("error_type", "Unknown")
            analysis["error_types"][error_type] = analysis["error_types"].get(error_type, 0) + 1
            
            # 按步驟統計錯誤
            step = error.get("step", 0)
            if step not in analysis["step_errors"]:
                analysis["step_errors"][step] = []
            analysis["step_errors"][step].append(error)
        
        # 識別常見問題
        if analysis["error_types"].get("AUTHENTICATION_ERROR", 0) > 0:
            analysis["common_issues"].append("認證問題")
            analysis["priority_fixes"].append("檢查 AUTH_TOKEN 設定")
        
        if analysis["error_types"].get("CONNECTION_ERROR", 0) > 0:
            analysis["common_issues"].append("連接問題")
            analysis["priority_fixes"].append("檢查 API_URL 和網路連接")
        
        if analysis["error_types"].get("SERVER_ERROR", 0) > 0:
            analysis["common_issues"].append("伺服器問題")
            analysis["priority_fixes"].append("檢查 API 服務狀態")
        
        return analysis
    
    def generate_debug_report(self, test_data: Dict, analysis: Dict):
        """生成除錯報告"""
        print("=" * 100)
        print("🔍 化妝品代工智能客服測試除錯報告")
        print("=" * 100)
        
        # 基本資訊
        print(f"測試ID: {test_data.get('test_id')}")
        print(f"執行時間: {test_data.get('start_time')}")
        print(f"API 端點: {test_data.get('api_base_url')}")
        print(f"用戶ID: {test_data.get('user_id')}")
        
        summary = test_data.get("summary", {})
        total_steps = summary.get("total_steps", 0)
        successful_steps = summary.get("successful_steps", 0)
        failed_steps = summary.get("failed_steps", 0)
        success_rate = (successful_steps / max(1, total_steps) * 100)
        
        print(f"\n📊 測試統計:")
        print(f"  總步驟: {total_steps}")
        print(f"  成功: {successful_steps}")
        print(f"  失敗: {failed_steps}")
        print(f"  成功率: {success_rate:.1f}%")
        
        if analysis["total_errors"] == 0:
            print(f"\n🎉 沒有發現錯誤！測試完全成功。")
            return
        
        print(f"\n❌ 錯誤分析:")
        print(f"  總錯誤數: {analysis['total_errors']}")
        
        # 錯誤類型統計
        print(f"\n📈 錯誤類型統計:")
        for error_type, count in analysis["error_types"].items():
            print(f"  {error_type}: {count} 次")
        
        # 步驟錯誤分析
        if analysis["step_errors"]:
            print(f"\n📋 步驟錯誤分析:")
            for step, errors in analysis["step_errors"].items():
                print(f"  Step {step}: {len(errors)} 個錯誤")
                for error in errors:
                    print(f"    - {error.get('description')}: {error.get('error')}")
        
        # 常見問題
        if analysis["common_issues"]:
            print(f"\n⚠️ 識別到的常見問題:")
            for issue in analysis["common_issues"]:
                print(f"  - {issue}")
        
        # 優先修正建議
        if analysis["priority_fixes"]:
            print(f"\n🔧 優先修正建議:")
            for i, fix in enumerate(analysis["priority_fixes"], 1):
                print(f"  {i}. {fix}")
        
        # 詳細錯誤資訊
        print(f"\n" + "=" * 100)
        print("🔍 詳細錯誤資訊")
        print("=" * 100)
        
        errors = test_data.get("summary", {}).get("errors", [])
        for i, error in enumerate(errors, 1):
            print(f"\n錯誤 {i}:")
            print(f"  步驟: {error.get('step')}")
            print(f"  描述: {error.get('description')}")
            print(f"  錯誤: {error.get('error')}")
            
            if error.get("error_details"):
                details = error["error_details"]
                print(f"  錯誤類型: {details.get('error_type')}")
                if details.get("error_code"):
                    print(f"  錯誤代碼: {details['error_code']}")
                if details.get("suggested_fix"):
                    print(f"  建議修正: {details['suggested_fix']}")
            
            if error.get("debug_info"):
                debug = error["debug_info"]
                print(f"  除錯資訊:")
                print(f"    API URL: {debug.get('api_url')}")
                print(f"    回應狀態: {debug.get('response_status')}")
                if debug.get("response_code"):
                    print(f"    HTTP狀態碼: {debug['response_code']}")
    
    def compare_with_previous(self, current_test_id: str, previous_count: int = 3):
        """與之前的測試結果比較"""
        results = []
        for file_path in self.results_dir.glob("cosmetics_flow_results_*.json"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    results.append(data)
            except Exception:
                continue
        
        # 按時間排序
        results.sort(key=lambda x: x.get("start_time", ""), reverse=True)
        
        # 找到當前測試的位置
        current_index = None
        for i, result in enumerate(results):
            if result.get("test_id") == current_test_id:
                current_index = i
                break
        
        if current_index is None:
            print("❌ 找不到當前測試結果")
            return
        
        print(f"\n📊 與前 {previous_count} 次測試比較:")
        print("-" * 80)
        
        # 顯示比較表格
        print(f"{'測試ID':<20} {'時間':<20} {'成功率':<10} {'錯誤數':<10}")
        print("-" * 80)
        
        start_idx = max(0, current_index)
        end_idx = min(len(results), current_index + previous_count + 1)
        
        for i in range(start_idx, end_idx):
            result = results[i]
            test_id = result.get("test_id", "Unknown")
            start_time = datetime.fromisoformat(result.get("start_time", "")).strftime("%m-%d %H:%M:%S")
            
            summary = result.get("summary", {})
            total_steps = summary.get("total_steps", 0)
            successful_steps = summary.get("successful_steps", 0)
            success_rate = f"{(successful_steps / max(1, total_steps) * 100):.1f}%"
            error_count = summary.get("failed_steps", 0)
            
            marker = "👉 " if i == current_index else "   "
            print(f"{marker}{test_id:<20} {start_time:<20} {success_rate:<10} {error_count:<10}")
    
    def suggest_fixes(self, analysis: Dict) -> List[str]:
        """根據錯誤分析提供修正建議"""
        suggestions = []
        
        # 根據錯誤類型提供建議
        if analysis["error_types"].get("AUTHENTICATION_ERROR"):
            suggestions.extend([
                "1. 檢查 .env 檔案中的 AUTH_TOKEN 設定",
                "2. 確認 Token 是否已過期",
                "3. 驗證 Token 格式是否正確",
                "4. 檢查 API 服務的認證設定"
            ])
        
        if analysis["error_types"].get("CONNECTION_ERROR"):
            suggestions.extend([
                "1. 檢查 API_URL 是否正確",
                "2. 確認網路連接是否正常",
                "3. 檢查防火牆設定",
                "4. 測試 API 端點是否可達"
            ])
        
        if analysis["error_types"].get("SERVER_ERROR"):
            suggestions.extend([
                "1. 檢查 API 服務是否正常運行",
                "2. 查看伺服器端錯誤日誌",
                "3. 確認 API 端點是否存在",
                "4. 檢查伺服器資源使用情況"
            ])
        
        if analysis["error_types"].get("INVALID_RESPONSE"):
            suggestions.extend([
                "1. 檢查 API 回應格式",
                "2. 確認 API 版本是否相容",
                "3. 查看 API 文檔",
                "4. 檢查請求格式是否正確"
            ])
        
        return suggestions

def main():
    """主函數"""
    parser = argparse.ArgumentParser(description="化妝品代工智能客服測試結果除錯工具")
    parser.add_argument("--results-dir", default="test_results", 
                       help="測試結果目錄 (預設: test_results)")
    parser.add_argument("--test-id", help="指定測試ID進行分析")
    parser.add_argument("--compare", type=int, default=3, 
                       help="與前N次測試比較 (預設: 3)")
    
    args = parser.parse_args()
    
    debugger = TestResultDebugger(args.results_dir)
    
    # 找到要分析的測試結果
    if args.test_id:
        # 尋找指定的測試ID
        test_data = None
        for file_path in debugger.results_dir.glob("cosmetics_flow_results_*.json"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if data.get("test_id") == args.test_id:
                        test_data = data
                        break
            except:
                continue
        
        if not test_data:
            print(f"❌ 找不到測試ID為 {args.test_id} 的結果檔案")
            return
    else:
        # 使用最新的測試結果
        test_data = debugger.find_latest_test_result()
        if not test_data:
            print("❌ 沒有找到測試結果檔案")
            return
    
    # 分析錯誤
    analysis = debugger.analyze_errors(test_data)
    
    # 生成除錯報告
    debugger.generate_debug_report(test_data, analysis)
    
    # 與之前測試比較
    debugger.compare_with_previous(test_data.get("test_id"), args.compare)
    
    # 提供修正建議
    suggestions = debugger.suggest_fixes(analysis)
    if suggestions:
        print(f"\n💡 修正建議:")
        for suggestion in suggestions:
            print(f"  {suggestion}")

if __name__ == "__main__":
    main() 