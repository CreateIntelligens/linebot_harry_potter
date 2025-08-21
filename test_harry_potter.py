#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
哈利波特回答功能測試腳本
"""

import requests
import json
import os
from dotenv import load_dotenv

# 載入環境變數
load_dotenv()

# 設定
BASE_URL = "http://localhost:4999"
AUTH_TOKEN = os.getenv("AUTH_TOKEN")

def test_harry_potter_answer(message):
    """
    測試哈利波特回答功能
    """
    url = f"{BASE_URL}/test/harry_potter"
    headers = {
        "Authorization": f"Bearer {AUTH_TOKEN}",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    data = {
        "message": message
    }
    
    try:
        print(f"\n🧙‍♂️ 測試問題: {message}")
        print("=" * 50)
        
        response = requests.post(url, headers=headers, data=data)
        
        if response.status_code == 200:
            result = response.json()
            if result["status"] == "success":
                print(f"✅ 哈利波特的回答:")
                print(f"{result['message']}")
            else:
                print(f"❌ 錯誤: {result['message']}")
        else:
            print(f"❌ HTTP錯誤: {response.status_code}")
            print(f"回應內容: {response.text}")
            
    except Exception as e:
        print(f"❌ 請求失敗: {e}")

def main():
    """
    主測試函數
    """
    print("🏰 哈利波特回答功能測試開始")
    print("=" * 60)
    
    # 檢查認證令牌
    if not AUTH_TOKEN:
        print("❌ 錯誤: 找不到 AUTH_TOKEN 環境變數")
        print("請在 .env 檔案中設定 AUTH_TOKEN")
        return
    
    # 測試問題列表
    test_questions = [
        "你好，哈利波特",
        "你能告訴我一些關於霍格華茲的事嗎？",
        "你最近在忙什麼？",
        "你覺得黑魔法防禦術重要嗎？",
        "告訴我關於你的朋友們",
        "你對佛地魔有什麼看法？",
        "你最喜歡的魔法咒語是什麼？",
        "你覺得鄧不利多教授怎麼樣？",
        "你在格蘭芬多學院的生活如何？",
        "你能教我一些魔法嗎？"
    ]
    
    # 逐一測試
    for question in test_questions:
        test_harry_potter_answer(question)
        print("\n" + "-" * 60)
    
    print("\n🎉 測試完成！")

if __name__ == "__main__":
    main() 