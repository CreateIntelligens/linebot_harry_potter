#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
測試哈利波特對話記憶功能
"""

import sys
import os
sys.path.append('/opt/app')

from main import _get_ha_answer

def test_harry_memory():
    """測試哈利波特對話記憶功能"""
    user_id = "memory_test_user"
    
    print("=== 哈利波特對話記憶測試 ===\n")
    
    # 第一輪對話
    print("第一輪對話:")
    message1 = "你好，哈利！我叫小明，很高興認識你。"
    print(f"用戶: {message1}")
    
    try:
        reply1 = _get_ha_answer(user_id, message1)
        response1 = reply1[0]['content'] if reply1 else "無回應"
        print(f"哈利: {response1}\n")
    except Exception as e:
        print(f"錯誤: {e}\n")
        return
    
    # 第二輪對話 - 測試是否記得用戶名字
    print("第二輪對話:")
    message2 = "你還記得我的名字嗎？"
    print(f"用戶: {message2}")
    
    try:
        reply2 = _get_ha_answer(user_id, message2)
        response2 = reply2[0]['content'] if reply2 else "無回應"
        print(f"哈利: {response2}\n")
    except Exception as e:
        print(f"錯誤: {e}\n")
        return
    
    # 第三輪對話 - 測試上下文連續性
    print("第三輪對話:")
    message3 = "我們剛才聊了什麼？"
    print(f"用戶: {message3}")
    
    try:
        reply3 = _get_ha_answer(user_id, message3)
        response3 = reply3[0]['content'] if reply3 else "無回應"
        print(f"哈利: {response3}\n")
    except Exception as e:
        print(f"錯誤: {e}\n")
        return
    
    print("=== 測試完成 ===")

if __name__ == "__main__":
    test_harry_memory() 