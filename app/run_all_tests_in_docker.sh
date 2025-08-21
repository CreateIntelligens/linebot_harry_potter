#!/bin/bash

# 完整測試套件 Docker 執行腳本
# 包含名片資料除錯、流程測試、修正驗證等所有測試

set -e

echo "🧪 完整測試套件 Docker 執行腳本"
echo "================================"

# 檢查 .env 檔案
if [ -f ".env" ]; then
    echo "📄 讀取 .env 檔案..."
    export $(cat .env | grep -v '^#' | xargs | sed 's/\r//g')
    echo "✅ .env 檔案已載入"
else
    echo "⚠️ 未找到 .env 檔案，使用預設設定"
fi

# 設定預設值
API_URL=${API_URL:-"https://devocr.aitago.tw"}
AUTH_TOKEN=${AUTH_TOKEN:-""}

echo "🌐 API URL: $API_URL"
echo "🔑 Auth Token: ${AUTH_TOKEN:0:10}..."

# 建立 Docker 容器
echo "🐳 建立 Docker 容器..."

# 建立臨時目錄
mkdir -p /tmp/all_tests

# 複製所有測試工具到臨時目錄
cp app/debug_card_data.py /tmp/all_tests/
cp app/test_card_fix.py /tmp/all_tests/
cp app/test_cosmetics_flow.py /tmp/all_tests/
cp app/requirements.txt /tmp/all_tests/ 2>/dev/null || echo "requests" > /tmp/all_tests/requirements.txt

# 建立 Dockerfile
cat > /tmp/all_tests/Dockerfile << 'EOF'
FROM python:3.9-slim

WORKDIR /app

# 安裝依賴
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 複製測試工具
COPY *.py .

# 設定環境變數
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

CMD ["python", "test_all.py"]
EOF

# 建立綜合測試腳本
cat > /tmp/all_tests/test_all.py << 'EOF'
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
綜合測試腳本 - 執行所有測試
"""

import os
import sys
import time
import json
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

class AllTestsRunner:
    """綜合測試執行器"""
    
    def __init__(self):
        self.api_url = os.getenv("API_URL", "https://devocr.aitago.tw")
        self.auth_token = os.getenv("AUTH_TOKEN")
        self.headers = {
            "Content-Type": "application/json"
        }
        if self.auth_token:
            self.headers["Authorization"] = f"Bearer {self.auth_token}"
        
        self.test_results = {
            "test_time": datetime.now().isoformat(),
            "api_url": self.api_url,
            "tests": []
        }
    
    def log_test(self, test_name: str, success: bool, details: str = ""):
        """記錄測試結果"""
        result = {
            "test_name": test_name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results["tests"].append(result)
        
        status = "✅" if success else "❌"
        print(f"{status} {test_name}: {details}")
    
    def test_card_data_processing(self):
        """測試名片資料處理修正"""
        print("\n🔍 測試 1: 名片資料處理修正")
        
        card_data = {
            "name": "Sarah Johnson",
            "email": "sarah.johnson@beautycorp.com",
            "company": "BeautyCorp International",
            "phone": "+1-555-9876"
        }
        
        payload = {
            "type": "message",
            "message": {
                "type": "text",
                "id": f"msg_{int(time.time())}",
                "quoteToken": "test_token",
                "text": "",
                "card_data": card_data
            },
            "webhookEventId": f"webhook_{int(time.time())}",
            "deliveryContext": {"isRedelivery": False},
            "timestamp": int(time.time() * 1000),
            "source": {"type": "user", "userId": "test_user_all_001"},
            "replyToken": f"reply_{int(time.time())}",
            "mode": "active"
        }
        
        try:
            response = requests.post(
                f"{self.api_url}/custom_service",
                headers=self.headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                
                if result.get("status") == "ok" and result.get("message"):
                    message_data = result["message"][0]
                    status = message_data.get("status", {})
                    
                    # 檢查關鍵指標
                    current_step = status.get('current_step')
                    step_description = status.get('step_description')
                    business_card_scanned = status.get('card_scan_status', {}).get('business_card_scanned')
                    client_name = status.get('client_info', {}).get('name')
                    
                    if (current_step == 1 and 
                        step_description == "服務介紹" and
                        business_card_scanned == True and
                        client_name == "Sarah Johnson"):
                        self.log_test("名片資料處理", True, f"Step {current_step}, 客戶: {client_name}")
                        return True
                    else:
                        details = f"Step {current_step}, 描述: {step_description}, 掃描: {business_card_scanned}, 客戶: {client_name}"
                        self.log_test("名片資料處理", False, details)
                        return False
                else:
                    self.log_test("名片資料處理", False, "回應格式不正確")
                    return False
            else:
                self.log_test("名片資料處理", False, f"HTTP {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("名片資料處理", False, f"錯誤: {str(e)}")
            return False
    
    def test_step_progression_after_card_scan(self):
        """測試名片掃描後的步驟進展"""
        print("\n🔍 測試 1.5: 名片掃描後的步驟進展")
        
        user_id = f"test_user_step_{int(time.time())}"
        
        # 步驟1: 發送名片資料
        card_data = {
            "name": "Step Test User",
            "email": "step.test@example.com",
            "company": "Step Test Corp",
            "phone": "+1-555-1234"
        }
        
        payload1 = {
            "type": "message",
            "message": {
                "type": "text",
                "id": f"msg_{int(time.time())}",
                "quoteToken": "test_token",
                "text": "",
                "card_data": card_data
            },
            "webhookEventId": f"webhook_{int(time.time())}",
            "deliveryContext": {"isRedelivery": False},
            "timestamp": int(time.time() * 1000),
            "source": {"type": "user", "userId": user_id},
            "replyToken": f"reply_{int(time.time())}",
            "mode": "active"
        }
        
        try:
            # 發送名片資料
            response1 = requests.post(
                f"{self.api_url}/custom_service",
                headers=self.headers,
                json=payload1,
                timeout=30
            )
            
            if response1.status_code != 200:
                self.log_test("步驟進展測試", False, f"名片資料發送失敗: HTTP {response1.status_code}")
                return False
            
            result1 = response1.json()
            if not result1.get("status") == "ok":
                self.log_test("步驟進展測試", False, "名片資料處理失敗")
                return False
            
            # 檢查名片處理後的步驟
            message_data1 = result1["message"][0]
            status1 = message_data1.get("status", {})
            step_after_card = status1.get('current_step')
            
            if step_after_card != 1:
                self.log_test("步驟進展測試", False, f"名片處理後步驟錯誤: {step_after_card}")
                return False
            
            # 步驟2: 繼續對話 - 表達對化妝品代工的興趣
            payload2 = {
                "type": "message",
                "message": {
                    "type": "text",
                    "id": f"msg_{int(time.time())}",
                    "quoteToken": "test_token",
                    "text": "我想了解化妝品代工"
                },
                "webhookEventId": f"webhook_{int(time.time())}",
                "deliveryContext": {"isRedelivery": False},
                "timestamp": int(time.time() * 1000),
                "source": {"type": "user", "userId": user_id},
                "replyToken": f"reply_{int(time.time())}",
                "mode": "active"
            }
            
            response2 = requests.post(
                f"{self.api_url}/custom_service",
                headers=self.headers,
                json=payload2,
                timeout=30
            )
            
            if response2.status_code != 200:
                self.log_test("步驟進展測試", False, f"對話發送失敗: HTTP {response2.status_code}")
                return False
            
            result2 = response2.json()
            if not result2.get("status") == "ok":
                self.log_test("步驟進展測試", False, "對話處理失敗")
                return False
            
            # 檢查對話後的步驟
            message_data2 = result2["message"][0]
            status2 = message_data2.get("status", {})
            step_after_conversation = status2.get('current_step')
            
            if step_after_conversation != 2:
                self.log_test("步驟進展測試", False, f"對話後步驟錯誤: {step_after_conversation}")
                return False
            
            self.log_test("步驟進展測試", True, f"名片處理後: Step {step_after_card}, 對話後: Step {step_after_conversation}")
            return True
            
        except Exception as e:
            self.log_test("步驟進展測試", False, f"錯誤: {str(e)}")
            return False
    
    def test_normal_conversation(self):
        """測試正常對話流程"""
        print("\n🔍 測試 2: 正常對話流程")
        
        payload = {
            "type": "message",
            "message": {
                "type": "text",
                "id": f"msg_{int(time.time())}",
                "quoteToken": "test_token",
                "text": "你好"
            },
            "webhookEventId": f"webhook_{int(time.time())}",
            "deliveryContext": {"isRedelivery": False},
            "timestamp": int(time.time() * 1000),
            "source": {"type": "user", "userId": "test_user_all_002"},
            "replyToken": f"reply_{int(time.time())}",
            "mode": "active"
        }
        
        try:
            response = requests.post(
                f"{self.api_url}/custom_service",
                headers=self.headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                
                if result.get("status") == "ok" and result.get("message"):
                    message_data = result["message"][0]
                    status = message_data.get("status", {})
                    
                    current_step = status.get('current_step')
                    step_description = status.get('step_description')
                    
                    if current_step == 0 and "名片掃描" in step_description:
                        self.log_test("正常對話流程", True, f"Step {current_step}: {step_description}")
                        return True
                    else:
                        details = f"Step {current_step}: {step_description}"
                        self.log_test("正常對話流程", False, details)
                        return False
                else:
                    self.log_test("正常對話流程", False, "回應格式不正確")
                    return False
            else:
                self.log_test("正常對話流程", False, f"HTTP {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("正常對話流程", False, f"錯誤: {str(e)}")
            return False
    
    def test_api_endpoints(self):
        """測試 API 端點可用性"""
        print("\n🔍 測試 3: API 端點可用性")
        
        endpoints = ["/custom_service", "/status", "/check-status"]
        success_count = 0
        
        for endpoint in endpoints:
            try:
                if endpoint in ["/custom_service"]:
                    # POST 端點
                    response = requests.post(
                        f"{self.api_url}{endpoint}",
                        headers=self.headers,
                        json={"test": "data"},
                        timeout=10
                    )
                else:
                    # GET 端點
                    response = requests.get(
                        f"{self.api_url}{endpoint}",
                        headers=self.headers,
                        timeout=10
                    )
                
                if response.status_code in [200, 405, 422]:  # 405 是方法不允許，422 是驗證錯誤，都表示端點存在
                    success_count += 1
                    self.log_test(f"API 端點 {endpoint}", True, f"狀態碼: {response.status_code}")
                else:
                    self.log_test(f"API 端點 {endpoint}", False, f"狀態碼: {response.status_code}")
                    
            except Exception as e:
                self.log_test(f"API 端點 {endpoint}", False, f"錯誤: {str(e)}")
        
        return success_count >= 2  # 至少 2 個端點可用
    
    def run_all_tests(self):
        """執行所有測試"""
        print("🚀 開始執行所有測試")
        print(f"API URL: {self.api_url}")
        print(f"測試時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # 執行測試
        test1_success = self.test_card_data_processing()
        test1_5_success = self.test_step_progression_after_card_scan()
        test2_success = self.test_normal_conversation()
        test3_success = self.test_api_endpoints()
        
        # 總結
        total_tests = 4
        passed_tests = sum([test1_success, test1_5_success, test2_success, test3_success])
        
        print(f"\n📊 測試總結:")
        print(f"  總測試數: {total_tests}")
        print(f"  通過測試: {passed_tests}")
        print(f"  失敗測試: {total_tests - passed_tests}")
        print(f"  成功率: {(passed_tests / total_tests * 100):.1f}%")
        
        # 保存結果
        self.test_results["summary"] = {
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": total_tests - passed_tests,
            "success_rate": (passed_tests / total_tests * 100)
        }
        
        # 保存到檔案
        results_file = f"/app/test_results_all_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(self.test_results, f, ensure_ascii=False, indent=2)
        
        print(f"📄 測試結果已保存到: {results_file}")
        
        return passed_tests == total_tests

if __name__ == "__main__":
    runner = AllTestsRunner()
    success = runner.run_all_tests()
    sys.exit(0 if success else 1)
EOF

# 建立結果目錄
mkdir -p /tmp/all_tests/test_results

echo "🔨 建構 Docker 映像..."
cd /tmp/all_tests
docker build -t all-tests .

echo "🚀 執行所有測試..."
docker run --rm \
  -e API_URL="$API_URL" \
  -e AUTH_TOKEN="$AUTH_TOKEN" \
  -v "$(pwd)/test_results:/app/test_results" \
  all-tests

# 複製結果到主機
echo "📋 複製測試結果..."
if [ -d "/tmp/all_tests/test_results" ]; then
    cp -r /tmp/all_tests/test_results/* app/test_results/ 2>/dev/null || mkdir -p app/test_results && cp -r /tmp/all_tests/test_results/* app/test_results/
    echo "✅ 測試結果已複製到 app/test_results/"
fi

# 清理
echo "🧹 清理臨時檔案..."
rm -rf /tmp/all_tests

echo "✅ 所有測試完成！"
echo "📊 結果已保存到 app/test_results/"

# 顯示結果檔案
if [ -d "app/test_results" ]; then
    echo "📁 測試結果檔案："
    ls -la app/test_results/
fi 