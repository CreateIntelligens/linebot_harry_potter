#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
哈利波特回答功能直接測試腳本（在容器內部使用）
"""

import sys
import os
sys.path.append('/opt/app')

# 導入必要的模組
from main import _get_ha_answer
from logger import get_logger

logger = get_logger()

def test_harry_potter_direct(message):
    """
    直接測試哈利波特回答功能
    """
    try:
        print(f"\n🧙‍♂️ 測試問題: {message}")
        print("=" * 50)
        
        # 直接調用函數
        reply_messages = _get_ha_answer("test_user", message)
        
        if reply_messages and len(reply_messages) > 0:
            answer = reply_messages[0]['content']
            print(f"✅ 哈利波特的回答:")
            print(f"{answer}")
        else:
            print("❌ 沒有收到回答")
            
    except Exception as e:
        print(f"❌ 測試失敗: {e}")
        import traceback
        traceback.print_exc()

def main():
    """
    主測試函數
    """
    print("🏰 哈利波特回答功能直接測試開始")
    print("=" * 60)
    
    # 測試問題列表
    test_questions = [
        "你好，哈利波特",
        "你能告訴我一些關於霍格華茲的事嗎？",
        "你最近在忙什麼？",
        "你覺得黑魔法防禦術重要嗎？",
        "告訴我關於你的朋友們"
    ]
    
    # 逐一測試
    for question in test_questions:
        test_harry_potter_direct(question)
        print("\n" + "-" * 60)
    
    print("\n🎉 測試完成！")

if __name__ == "__main__":
    main() 