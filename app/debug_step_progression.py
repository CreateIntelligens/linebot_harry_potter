#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
調試步驟進展問題 - 符合 Docker 測試架構
"""

import sys
import os
import time
import json
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

class StepProgressionDebugger:
    """步驟進展調試器"""
    
    def __init__(self):
        self.api_url = os.getenv("API_URL", "https://devocr.aitago.tw")
        self.auth_token = os.getenv("AUTH_TOKEN")
        self.headers = {
            "Content-Type": "application/json"
        }
        if self.auth_token:
            self.headers["Authorization"] = f"Bearer {self.auth_token}"
        
        self.debug_results = {
            "debug_time": datetime.now().isoformat(),
            "api_url": self.api_url,
            "steps": []
        }
    
    def log_step(self, step_name: str, details: dict):
        """記錄調試步驟"""
        step_info = {
            "step_name": step_name,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.debug_results["steps"].append(step_info)
        
        print(f"🔍 {step_name}:")
        for key, value in details.items():
            print(f"   {key}: {value}")
        print()
    
    def debug_card_data_processing(self):
        """調試名片資料處理"""
        print("=" * 60)
        print("調試名片資料處理")
        print("=" * 60)
        
        user_id = f"debug_user_{int(time.time())}"
        
        # 步驟1: 發送名片資料
        card_data = {
            "name": "調試用戶",
            "email": "debug@example.com",
            "company": "調試公司",
            "phone": "+886-912-345-678"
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
            response1 = requests.post(
                f"{self.api_url}/custom_service",
                headers=self.headers,
                json=payload1,
                timeout=30
            )
            
            if response1.status_code == 200:
                result1 = response1.json()
                
                if result1.get("status") == "ok" and result1.get("message"):
                    message_data1 = result1["message"][0]
                    status1 = message_data1.get("status", {})
                    
                    step_after_card = status1.get('current_step')
                    step_description = status1.get('step_description')
                    business_card_scanned = status1.get('card_scan_status', {}).get('business_card_scanned')
                    client_name = status1.get('client_info', {}).get('name')
                    
                    self.log_step("名片資料處理", {
                        "http_status": response1.status_code,
                        "current_step": step_after_card,
                        "step_description": step_description,
                        "business_card_scanned": business_card_scanned,
                        "client_name": client_name,
                        "response_preview": message_data1.get('content', '')[:100] + "..."
                    })
                    
                    return user_id, step_after_card, status1
                else:
                    self.log_step("名片資料處理失敗", {
                        "http_status": response1.status_code,
                        "error": "回應格式不正確",
                        "response": result1
                    })
                    return None, None, None
            else:
                self.log_step("名片資料處理失敗", {
                    "http_status": response1.status_code,
                    "error": f"HTTP {response1.status_code}"
                })
                return None, None, None
                
        except Exception as e:
            self.log_step("名片資料處理異常", {
                "error": str(e),
                "exception_type": type(e).__name__
            })
            return None, None, None
    
    def debug_conversation_progression(self, user_id: str, expected_step: int):
        """調試對話進展"""
        print("=" * 60)
        print("調試對話進展")
        print("=" * 60)
        
        # 測試不同的訊息
        test_messages = [
            "我想了解化妝品代工",
            "我想了解化妝品製造",
            "我想了解面膜代工",
            "我想了解乳液製造"
        ]
        
        keywords = ['manufacturing', 'cosmetics', 'face mask', 'lotion', 'serum', 'cleanser']
        
        for i, test_message in enumerate(test_messages, 1):
            print(f"\n--- 測試訊息 {i}: '{test_message}' ---")
            
            # 檢查關鍵字匹配
            matched_keywords = [kw for kw in keywords if kw in test_message.lower()]
            print(f"匹配的關鍵字: {matched_keywords}")
            
            payload = {
                "type": "message",
                "message": {
                    "type": "text",
                    "id": f"msg_{int(time.time())}",
                    "quoteToken": "test_token",
                    "text": test_message
                },
                "webhookEventId": f"webhook_{int(time.time())}",
                "deliveryContext": {"isRedelivery": False},
                "timestamp": int(time.time() * 1000),
                "source": {"type": "user", "userId": user_id},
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
                        service_interest = status.get('conversation_data', {}).get('service_interest')
                        
                        self.log_step(f"對話測試 {i}", {
                            "test_message": test_message,
                            "matched_keywords": matched_keywords,
                            "http_status": response.status_code,
                            "current_step": current_step,
                            "step_description": step_description,
                            "service_interest": service_interest,
                            "expected_step": expected_step + 1,
                            "step_progression": f"{expected_step} -> {current_step}",
                            "response_preview": message_data.get('content', '')[:100] + "..."
                        })
                        
                        # 如果步驟正確推進，返回成功
                        if current_step == expected_step + 1:
                            print(f"✅ 步驟進展成功: {expected_step} -> {current_step}")
                            return True, current_step
                        else:
                            print(f"❌ 步驟進展失敗: 預期 {expected_step + 1}, 實際 {current_step}")
                    else:
                        self.log_step(f"對話測試 {i} 失敗", {
                            "test_message": test_message,
                            "http_status": response.status_code,
                            "error": "回應格式不正確",
                            "response": result
                        })
                else:
                    self.log_step(f"對話測試 {i} 失敗", {
                        "test_message": test_message,
                        "http_status": response.status_code,
                        "error": f"HTTP {response.status_code}"
                    })
                    
            except Exception as e:
                self.log_step(f"對話測試 {i} 異常", {
                    "test_message": test_message,
                    "error": str(e),
                    "exception_type": type(e).__name__
                })
        
        return False, expected_step
    
    def save_debug_results(self):
        """保存調試結果"""
        # 創建結果目錄
        os.makedirs("test_results", exist_ok=True)
        
        # 保存結果檔案
        results_file = f"test_results/step_progression_debug_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(self.debug_results, f, ensure_ascii=False, indent=2)
        
        print(f"📄 調試結果已保存到: {results_file}")
        return results_file
    
    def run_debug(self):
        """執行完整調試流程"""
        print("🚀 開始步驟進展調試")
        print(f"API URL: {self.api_url}")
        print(f"調試時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # 調試名片資料處理
        user_id, step_after_card, status1 = self.debug_card_data_processing()
        
        if user_id is None:
            print("❌ 名片資料處理失敗，無法繼續調試")
            return False
        
        # 調試對話進展
        success, final_step = self.debug_conversation_progression(user_id, step_after_card)
        
        # 總結
        print(f"\n📊 調試總結:")
        print(f"  名片處理後步驟: {step_after_card}")
        print(f"  對話後步驟: {final_step}")
        print(f"  步驟進展成功: {'是' if success else '否'}")
        
        # 保存結果
        self.debug_results["summary"] = {
            "step_after_card": step_after_card,
            "final_step": final_step,
            "progression_success": success,
            "expected_progression": f"{step_after_card} -> {step_after_card + 1}"
        }
        
        results_file = self.save_debug_results()
        
        if success:
            print(f"🎉 調試完成！步驟進展正常。")
        else:
            print(f"❌ 調試完成！發現步驟進展問題。")
        
        return success

def main():
    """主函數"""
    debugger = StepProgressionDebugger()
    success = debugger.run_debug()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main() 