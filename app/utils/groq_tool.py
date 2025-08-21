#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GROQ API 工具類 - 包含哈利波特風格錯誤處理
"""

import os
import sys
import time
import functools
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))
from groq import Groq
from dotenv import load_dotenv
import datetime
# from utils.al_sales_utils import retry
from utils.harry_potter_responses import get_harry_rate_limit_response, get_harry_api_error_response
from logger import get_logger

logger = get_logger()
logger.info("groq_tool init...")

def retry(exception_to_check, tries=3, delay=1, backoff=2):
    """
    Retry decorator with exponential backoff.
    """
    def deco_retry(f):
        @functools.wraps(f)
        def f_retry(*args, **kwargs):
            mtries, mdelay = tries, delay
            while mtries > 1:
                try:
                    return f(*args, **kwargs)
                except exception_to_check as e:
                    msg = f"API call failed with {str(e)}, Retrying in {mdelay} seconds..."
                    logger.warning(msg)
                    time.sleep(mdelay)
                    mtries -= 1
                    mdelay *= backoff
            return f(*args, **kwargs)
        return f_retry
    return deco_retry

# 載入環境變數
load_dotenv_file = os.path.join(os.path.dirname(__file__), '../.env')
load_dotenv(load_dotenv_file)

class GroqChat:
    def __init__(self, default_response_message=None):
        self.groq_api_key = os.environ.get('GROQ_API_KEY')
        self.default_response_message = default_response_message
        
        if not self.groq_api_key:
            logger.error("GROQ_API_KEY 環境變數未設定")
            raise ValueError("GROQ_API_KEY 環境變數未設定")
        
        # 初始化GROQ客戶端
        self.client = Groq(api_key=self.groq_api_key)
        logger.info("GROQ客戶端初始化完成")

    def _handle_groq_error(self, e):
        """
        統一處理GROQ API錯誤，返回哈利波特風格的錯誤回應
        """
        logger.error(f"GROQ API調用失敗: {e}")
        error_message = str(e).lower()
        
        # 檢查是否為用量限制錯誤
        if any(keyword in error_message for keyword in ['rate limit', 'quota', 'usage limit', 'too many requests', '429']):
            logger.warning("GROQ API用量限制，返回哈利波特風格的限制回應")
            return get_harry_rate_limit_response()
        
        # 檢查是否為服務不可用錯誤
        if any(keyword in error_message for keyword in ['service unavailable', '503', 'server error', '500']):
            logger.warning("GROQ API服務不可用，返回哈利波特忙碌回應")
            from utils.harry_potter_responses import get_harry_busy_response
            return get_harry_busy_response()
        
        # 其他API錯誤
        if self.default_response_message:
            return self.default_response_message
        else:
            return get_harry_api_error_response()

    @retry(Exception, tries=3, delay=1, backoff=2)
    def gpt_chat(self, message, max_tokens=4000, model_name="llama-3.3-70b-versatile"):
        """
        使用GROQ API進行對話
        """
        try:
            logger.info(f"使用GROQ模型: {model_name}")
            logger.info(f"訊息長度: {len(message)}")
            
            # 限制訊息長度
            if len(message) > max_tokens:
                message = message[:max_tokens]
                logger.warning(f"訊息被截斷至 {max_tokens} 字符")
            
            # 調用GROQ API
            response = self.client.chat.completions.create(
                model=model_name,
                messages=[
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                max_tokens=max_tokens,
                temperature=0.7
            )
            
            # 獲取回覆
            reply = response.choices[0].message.content
            logger.info(f"GROQ回覆長度: {len(reply)}")
            
            return reply
            
        except Exception as e:
            return self._handle_groq_error(e)

    @retry(Exception, tries=3, delay=1, backoff=2)
    def gpt_chat_with_system(self, system_prompt, user_message, max_tokens=4000, model_name="llama-3.3-70b-versatile"):
        """
        使用GROQ API進行對話（包含系統提示）
        """
        try:
            logger.info(f"使用GROQ模型: {model_name}")
            logger.info(f"系統提示長度: {len(system_prompt)}")
            logger.info(f"用戶訊息長度: {len(user_message)}")
            
            # 調用GROQ API
            response = self.client.chat.completions.create(
                model=model_name,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": user_message
                    }
                ],
                max_tokens=max_tokens,
                temperature=0.7
            )
            
            # 獲取回覆
            reply = response.choices[0].message.content
            logger.info(f"GROQ回覆長度: {len(reply)}")
            
            return reply
            
        except Exception as e:
            return self._handle_groq_error(e)

    @retry(Exception, tries=3, delay=1, backoff=2)
    def gpt_chat_with_history(self, messages, max_tokens=4000, model_name="llama-3.3-70b-versatile"):
        """
        使用GROQ API進行對話（支援多訊息歷史記錄）
        """
        try:
            logger.info(f"使用GROQ模型: {model_name}")
            logger.info(f"對話訊息數量: {len(messages)}")
            
            # 調用GROQ API
            response = self.client.chat.completions.create(
                model=model_name,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.7
            )
            
            # 獲取回覆
            reply = response.choices[0].message.content
            logger.info(f"GROQ回覆長度: {len(reply)}")
            
            return reply
            
        except Exception as e:
            return self._handle_groq_error(e)

    def get_available_models(self):
        """
        獲取可用的GROQ模型列表
        """
        try:
            models = self.client.models.list()
            model_names = [model.id for model in models.data]
            logger.info(f"可用的GROQ模型: {model_names}")
            return model_names
        except Exception as e:
            logger.error(f"獲取GROQ模型列表失敗: {e}")
            return [] 