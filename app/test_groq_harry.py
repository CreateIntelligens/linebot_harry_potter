#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GROQ哈利波特功能測試腳本
"""

import sys
import os
sys.path.append('/opt/app')

def test_groq_harry_potter():
    """
    測試GROQ哈利波特功能
    """
    try:
        # 導入必要的模組
        from utils.groq_tool import GroqChat
        from utils.harry_potter_persona import get_harry_potter_prompt
        from logger import get_logger
        
        logger = get_logger()
        
        print("🏰 GROQ哈利波特功能測試開始")
        print("=" * 50)
        
        # 測試問題
        test_message = "你好，哈利波特，你能告訴我一些關於霍格華茲的事嗎？"
        
        print(f"📝 測試問題: {test_message}")
        print("-" * 30)
        
        # 生成哈利波特提示文本
        harry_potter_prompt = get_harry_potter_prompt(test_message)
        print("✅ 生成的哈利波特提示文本:")
        print(f"{harry_potter_prompt[:300]}...")
        print("-" * 30)
        
        # 初始化GROQ客戶端
        groq_chat = GroqChat(default_response_message="梅林的鬍子啊！抱歉，我現在無法回答這個問題。")
        
        # 使用GROQ API生成回答
        print("🤖 正在使用GROQ API生成哈利波特風格回答...")
        text_answer = groq_chat.gpt_chat(message=harry_potter_prompt, max_tokens=2000)
        
        print("✅ 哈利波特的回答:")
        print(f"{text_answer}")
        print("\n" + "=" * 50)
        print("🎉 GROQ測試完成！")
        
    except Exception as e:
        print(f"❌ 測試失敗: {e}")
        import traceback
        traceback.print_exc()

def test_groq_models():
    """
    測試GROQ可用模型
    """
    try:
        from utils.groq_tool import GroqChat
        
        print("\n🔍 測試GROQ可用模型")
        print("=" * 30)
        
        groq_chat = GroqChat()
        models = groq_chat.get_available_models()
        
        print("✅ 可用的GROQ模型:")
        for model in models:
            print(f"  - {model}")
            
    except Exception as e:
        print(f"❌ 獲取模型列表失敗: {e}")

if __name__ == "__main__":
    test_groq_models()
    test_groq_harry_potter() 