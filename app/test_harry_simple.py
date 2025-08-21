#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
簡單的哈利波特人設測試腳本
"""

import sys
import os
sys.path.append('/opt/app')

def test_harry_potter_persona():
    """
    測試哈利波特人設生成
    """
    try:
        # 導入哈利波特人設模組
        from utils.harry_potter_persona import get_harry_potter_prompt
        
        print("🏰 哈利波特人設測試開始")
        print("=" * 50)
        
        # 測試問題
        test_message = "你好，哈利波特"
        
        print(f"📝 測試問題: {test_message}")
        print("-" * 30)
        
        # 生成提示文本
        prompt = get_harry_potter_prompt(test_message)
        
        print("✅ 生成的哈利波特提示文本:")
        print(prompt)
        print("\n" + "=" * 50)
        print("🎉 人設測試完成！")
        
    except Exception as e:
        print(f"❌ 測試失敗: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_harry_potter_persona() 