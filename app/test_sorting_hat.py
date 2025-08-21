#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
測試分類帽功能
"""

import sys
import os
sys.path.append('/opt/app')

from utils.sorting_hat import SortingHat, SortingHatSession

def test_sorting_hat_basic():
    """測試分類帽基本功能"""
    print("=== 分類帽基本功能測試 ===\n")
    
    sorting_hat = SortingHat()
    
    # 測試開始分類
    print("1. 開始分類:")
    start_message = sorting_hat.start_sorting()
    print(start_message)
    print()
    
    # 測試問題
    print("2. 測試問題:")
    for i in range(3):  # 只測試前3個問題
        question = sorting_hat.get_question(i)
        if question:
            print(f"問題 {i+1}:")
            print(question)
            print()
    
    # 測試分類結果
    print("3. 測試分類結果:")
    test_scores = {"葛來分多": 8, "雷文克勞": 6, "赫夫帕夫": 4, "史萊哲林": 7}
    house = sorting_hat.determine_house(test_scores)
    result = sorting_hat.get_sorting_result(house)
    print(f"測試分數: {test_scores}")
    print(f"分類結果: {house}")
    print(result)
    print()

def test_sorting_hat_session():
    """測試分類帽會話管理"""
    print("=== 分類帽會話管理測試 ===\n")
    
    session = SortingHatSession()
    user_id = "test_user"
    
    # 開始會話
    session.start_session(user_id)
    print(f"會話已開始，活躍狀態: {session.is_active(user_id)}")
    
    # 獲取第一個問題
    question = session.get_current_question(user_id)
    print("第一個問題:")
    print(question)
    print()
    
    # 模擬回答問題
    answers = ["A", "B", "C", "A", "D"]  # 模擬5個答案
    
    for i, answer in enumerate(answers):
        print(f"回答問題 {i+1}: {answer}")
        is_completed, response = session.process_answer(user_id, answer)
        
        if is_completed:
            print("分類完成！")
            print(response)
            break
        else:
            print("下一個問題:")
            print(response)
            print()
    
    print(f"會話結束，活躍狀態: {session.is_active(user_id)}")

def test_harry_sorting_integration():
    """測試哈利波特與分類帽完整整合"""
    print("=== 哈利波特分類帽完整整合測試 ===\n")
    
    try:
        from main import _get_ha_answer
        
        user_id = "integration_test_user"
        
        # 測試觸發分類帽
        print("1. 觸發分類帽:")
        message1 = "我想知道我屬於哪個學院"
        response1 = _get_ha_answer(user_id, message1)
        print(f"用戶: {message1}")
        print(f"哈利回應:")
        print(response1[0]['content'])
        print("\n" + "="*60 + "\n")
        
        # 測試開始分類
        print("2. 開始分類:")
        message2 = "開始分類"
        response2 = _get_ha_answer(user_id, message2)
        print(f"用戶: {message2}")
        print(f"分類帽回應:")
        print(response2[0]['content'])
        print("\n" + "="*60 + "\n")
        
        # 測試回答所有問題
        print("3. 完整問答流程:")
        answers = ["A", "B", "C", "A", "D"]  # 預設答案，傾向葛來分多
        question_count = 0
        
        for i, answer in enumerate(answers):
            question_count += 1
            print(f"第 {question_count} 個問題 - 用戶回答: {answer}")
            response = _get_ha_answer(user_id, answer)
            print(f"分類帽回應:")
            print(response[0]['content'])
            print("\n" + "-"*40 + "\n")
            
            # 如果包含"恭喜"，說明分類完成
            if "恭喜" in response[0]['content']:
                print("🎉 分類完成！")
                break
        
        print(f"總共回答了 {question_count} 個問題")
        
    except Exception as e:
        print(f"整合測試錯誤: {e}")
        import traceback
        traceback.print_exc()

def test_complete_sorting_flow():
    """測試完整的分類流程（多個用戶）"""
    print("=== 完整分類流程測試（多個用戶） ===\n")
    
    try:
        from main import _get_ha_answer
        
        # 測試不同的答案組合
        test_cases = [
            {
                "user_id": "gryffindor_user",
                "answers": ["A", "A", "A", "A", "A"],  # 全選A，傾向葛來分多
                "description": "葛來分多傾向用戶"
            },
            {
                "user_id": "ravenclaw_user", 
                "answers": ["B", "B", "B", "B", "B"],  # 全選B，傾向雷文克勞
                "description": "雷文克勞傾向用戶"
            },
            {
                "user_id": "hufflepuff_user",
                "answers": ["C", "C", "C", "C", "C"],  # 全選C，傾向赫夫帕夫
                "description": "赫夫帕夫傾向用戶"
            },
            {
                "user_id": "slytherin_user",
                "answers": ["D", "D", "D", "D", "D"],  # 全選D，傾向史萊哲林
                "description": "史萊哲林傾向用戶"
            }
        ]
        
        for test_case in test_cases:
            user_id = test_case["user_id"]
            answers = test_case["answers"]
            description = test_case["description"]
            
            print(f"測試案例: {description}")
            print(f"用戶ID: {user_id}")
            print(f"答案序列: {answers}")
            print()
            
            # 觸發分類帽
            _get_ha_answer(user_id, "分類帽")
            
            # 開始分類
            _get_ha_answer(user_id, "開始分類")
            
            # 回答所有問題
            final_response = None
            for i, answer in enumerate(answers):
                response = _get_ha_answer(user_id, answer)
                final_response = response[0]['content']
                
                # 如果分類完成，跳出
                if "恭喜" in final_response:
                    break
            
            # 提取分類結果
            if final_response and "恭喜你加入" in final_response:
                # 尋找學院名稱
                for house in ["葛來分多", "雷文克勞", "赫夫帕夫", "史萊哲林"]:
                    if house in final_response:
                        print(f"✅ 分類結果: {house}")
                        break
                else:
                    print("❌ 無法識別分類結果")
            else:
                print("❌ 分類未完成")
            
            print("\n" + "="*50 + "\n")
        
    except Exception as e:
        print(f"完整流程測試錯誤: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_sorting_hat_basic()
    print("\n" + "="*50 + "\n")
    test_sorting_hat_session()
    print("\n" + "="*50 + "\n")
    test_harry_sorting_integration()
    print("\n" + "="*50 + "\n")
    test_complete_sorting_flow() 