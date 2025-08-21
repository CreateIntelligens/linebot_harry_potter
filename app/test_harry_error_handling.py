#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
測試哈利波特錯誤處理功能
"""

import sys
import os
sys.path.append('/opt/app')

from utils.harry_potter_responses import (
    get_harry_busy_response, 
    get_harry_api_error_response, 
    get_harry_rate_limit_response
)

def test_harry_error_responses():
    """測試哈利波特各種錯誤回應"""
    
    print("=== 哈利波特錯誤回應測試 ===\n")
    
    print("1. 忙碌回應測試:")
    for i in range(3):
        response = get_harry_busy_response()
        print(f"   回應 {i+1}: {response}")
    print()
    
    print("2. API錯誤回應測試:")
    for i in range(3):
        response = get_harry_api_error_response()
        print(f"   回應 {i+1}: {response}")
    print()
    
    print("3. 用量限制回應測試:")
    for i in range(3):
        response = get_harry_rate_limit_response()
        print(f"   回應 {i+1}: {response}")
    print()
    
    print("=== 測試完成 ===")

def test_groq_error_handling():
    """測試GROQ錯誤處理"""
    print("=== GROQ錯誤處理測試 ===\n")
    
    try:
        from utils.groq_tool import GroqChat
        
        # 使用無效的API金鑰測試
        original_key = os.environ.get('GROQ_API_KEY')
        os.environ['GROQ_API_KEY'] = 'invalid_key_test'
        
        groq_chat = GroqChat()
        response = groq_chat.gpt_chat("測試訊息")
        print(f"無效API金鑰回應: {response}")
        
        # 恢復原始金鑰
        if original_key:
            os.environ['GROQ_API_KEY'] = original_key
        
    except Exception as e:
        print(f"錯誤處理測試異常: {e}")
    
    print("\n=== 測試完成 ===")

if __name__ == "__main__":
    test_harry_error_responses()
    test_groq_error_handling() 