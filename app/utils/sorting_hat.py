#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
霍格華茲分類帽系統
"""

import random
import json
from typing import Dict, List, Tuple

class SortingHat:
    def __init__(self):
        # 四個學院的特質
        self.houses = {
            "葛來分多": {
                "traits": ["勇敢", "勇氣", "膽量", "騎士精神", "正義感", "冒險", "保護他人"],
                "description": "葛來分多重視勇敢、膽量、正義感和騎士精神。這裡的學生勇於面對挑戰，保護弱者。",
                "founder": "高錐客·葛來分多",
                "colors": "紅色和金色",
                "animal": "獅子"
            },
            "雷文克勞": {
                "traits": ["智慧", "學習", "創造力", "機智", "好奇心", "知識", "思考"],
                "description": "雷文克勞重視智慧、學習、創造力和機智。這裡的學生熱愛知識，善於思考。",
                "founder": "羅威娜·雷文克勞",
                "colors": "藍色和青銅色",
                "animal": "老鷹"
            },
            "赫夫帕夫": {
                "traits": ["忠誠", "耐心", "勤奮", "公平", "善良", "友誼", "包容"],
                "description": "赫夫帕夫重視忠誠、耐心、勤奮和公平。這裡的學生善良友好，樂於助人。",
                "founder": "赫爾卡·赫夫帕夫",
                "colors": "黃色和黑色",
                "animal": "獾"
            },
            "史萊哲林": {
                "traits": ["野心", "狡猾", "領導力", "決心", "機智", "目標", "成功"],
                "description": "史萊哲林重視野心、狡猾、領導力和決心。這裡的學生有強烈的目標導向。",
                "founder": "薩拉札·史萊哲林",
                "colors": "綠色和銀色",
                "animal": "蛇"
            }
        }
        
        # 分類問題
        self.questions = [
            {
                "question": "如果你在森林中迷路了，你會選擇哪條路？",
                "options": {
                    "A": ("走向有光亮的路徑", "葛來分多", 2),
                    "B": ("仔細觀察地形，選擇最合理的路線", "雷文克勞", 2),
                    "C": ("跟隨動物的足跡，它們通常知道出路", "赫夫帕夫", 2),
                    "D": ("選擇看起來最隱秘但可能有寶藏的路徑", "史萊哲林", 2)
                }
            },
            {
                "question": "你最希望被人們記住的是什麼？",
                "options": {
                    "A": ("你的英勇事蹟", "葛來分多", 3),
                    "B": ("你的智慧和發明", "雷文克勞", 3),
                    "C": ("你的善良和幫助過的人", "赫夫帕夫", 3),
                    "D": ("你的成就和影響力", "史萊哲林", 3)
                }
            },
            {
                "question": "面對困難的魔藥學作業，你會怎麼做？",
                "options": {
                    "A": ("直接嘗試，即使可能失敗", "葛來分多", 2),
                    "B": ("先研究所有相關理論", "雷文克勞", 2),
                    "C": ("找同學一起合作完成", "赫夫帕夫", 2),
                    "D": ("找到最有效率的方法完成", "史萊哲林", 2)
                }
            },
            {
                "question": "你最害怕什麼？",
                "options": {
                    "A": ("被認為是懦夫", "葛來分多", 2),
                    "B": ("無知和愚昧", "雷文克勞", 2),
                    "C": ("孤獨和被拋棄", "赫夫帕夫", 2),
                    "D": ("失敗和平庸", "史萊哲林", 2)
                }
            },
            {
                "question": "在魁地奇比賽中，你最想擔任什麼位置？",
                "options": {
                    "A": ("搜捕手，追逐金探子", "葛來分多", 2),
                    "B": ("不參加，我更喜歡研究飛行理論", "雷文克勞", 2),
                    "C": ("守門員，保護隊友", "赫夫帕夫", 2),
                    "D": ("隊長，指揮整個團隊", "史萊哲林", 2)
                }
            }
        ]
    
    def start_sorting(self) -> str:
        """開始分類儀式"""
        return """
🎩 **分類帽出現了！**

*分類帽慢慢地戴在你的頭上，你感受到一股古老的魔法力量...*

「嗯嗯...又來了一個新學生...讓我看看你的內心...」

「我需要問你幾個問題來了解你的性格，然後決定你屬於哪個學院。」

「準備好了嗎？讓我們開始第一個問題...」

請回答：**開始分類** 來進行分類儀式！
        """.strip()
    
    def get_question(self, question_index: int) -> str:
        """獲取指定的問題"""
        if question_index >= len(self.questions):
            return None
            
        q = self.questions[question_index]
        question_text = f"""
🎩 **分類帽問題 {question_index + 1}/{len(self.questions)}**

「{q['question']}」

請選擇：
A. {q['options']['A'][0]}
B. {q['options']['B'][0]}
C. {q['options']['C'][0]}
D. {q['options']['D'][0]}

*請回答 A、B、C 或 D*
        """.strip()
        
        return question_text
    
    def process_answer(self, question_index: int, answer: str, scores: Dict[str, int]) -> Dict[str, int]:
        """處理用戶答案並更新分數"""
        if question_index >= len(self.questions):
            return scores
            
        answer = answer.upper().strip()
        if answer not in ['A', 'B', 'C', 'D']:
            return scores
            
        q = self.questions[question_index]
        house, points = q['options'][answer][1], q['options'][answer][2]
        
        if house not in scores:
            scores[house] = 0
        scores[house] += points
        
        return scores
    
    def determine_house(self, scores: Dict[str, int]) -> str:
        """根據分數決定學院"""
        if not scores:
            return random.choice(list(self.houses.keys()))
            
        max_score = max(scores.values())
        top_houses = [house for house, score in scores.items() if score == max_score]
        
        # 如果有平分，隨機選擇
        return random.choice(top_houses)
    
    def get_sorting_result(self, house: str) -> str:
        """獲取分類結果"""
        house_info = self.houses[house]
        
        result = f"""
🎩✨ **分類帽的決定** ✨🎩

*分類帽沉思了一會兒，然後大聲宣布...*

「我決定了！你屬於...」

# **{house}！**

🏰 **學院資訊：**
- **創辦人：** {house_info['founder']}
- **代表色：** {house_info['colors']}
- **象徵動物：** {house_info['animal']}
- **學院特質：** {', '.join(house_info['traits'])}

📜 **學院描述：**
{house_info['description']}

🎉 **恭喜你加入{house}！**

*分類帽被取下，全校為你鼓掌歡呼！*

「歡迎來到霍格華茲，{house}的新成員！」
        """.strip()
        
        return result
    
    def get_house_info(self, house: str) -> Dict:
        """獲取學院詳細資訊"""
        return self.houses.get(house, {})

# 分類帽對話狀態管理
class SortingHatSession:
    def __init__(self):
        self.sorting_hat = SortingHat()
        self.sessions = {}  # user_id -> session_data
    
    def start_session(self, user_id: str):
        """開始新的分類會話"""
        self.sessions[user_id] = {
            "active": True,
            "scores": {},
            "completed": False,
            "confusion_count": 0,  # 混亂回答計數
            "last_answers": []     # 記錄所有回答
        }
    
    def is_active(self, user_id: str) -> bool:
        """檢查用戶是否有活躍的分類會話"""
        if user_id not in self.sessions:
            print(f"調試：用戶 {user_id} 沒有會話記錄")
            return False
        
        session = self.sessions[user_id]
        
        # 檢查基本活躍狀態
        if not session.get("active", False):
            print(f"調試：用戶 {user_id} 會話不活躍")
            return False
        
        # 檢查是否已經回答了5題（分類完成）
        answered_count = len(session.get("last_answers", []))
        if answered_count >= 5:
            print(f"調試：用戶 {user_id} 已回答 {answered_count} 題，分類應該已完成")
            return False
        
        # 檢查混亂計數是否超過限制
        confusion_count = session.get("confusion_count", 0)
        if confusion_count > 2:
            print(f"調試：用戶 {user_id} 混亂計數 {confusion_count} 超過限制")
            return False
        
        print(f"調試：用戶 {user_id} 會話活躍 - 已回答: {answered_count}/5, 混亂計數: {confusion_count}")
        return True
    
    def get_current_question(self, user_id: str) -> str:
        """獲取當前問題"""
        if not self.is_active(user_id):
            return None
            
        session = self.sessions[user_id]
        
        # 使用已回答問題的數量來確定當前問題索引
        answered_count = len(session.get("last_answers", []))
        current_q_index = answered_count
        
        print(f"調試：用戶 {user_id} 已回答 {answered_count} 題，當前問題索引: {current_q_index}")
        
        # 檢查問題索引是否超出範圍
        if current_q_index >= len(self.sorting_hat.questions):
            print(f"調試：用戶 {user_id} 問題索引 {current_q_index} 超出範圍（總共 {len(self.sorting_hat.questions)} 題）")
            return None
            
        return self.sorting_hat.get_question(current_q_index)
    
    def _is_confused_answer(self, answer: str) -> bool:
        """檢測是否為混亂的回答"""
        answer_lower = answer.lower().strip()
        
        # 檢測混亂的關鍵詞
        confusion_keywords = [
            "不知道", "不清楚", "什麼", "哪裡", "怎麼", "為什麼", 
            "我在哪", "第幾題", "進度", "狀態", "重新", "重來",
            "不懂", "搞不懂", "混亂", "亂了", "忘記", "不記得"
        ]
        
        # 檢測是否包含混亂關鍵詞
        for keyword in confusion_keywords:
            if keyword in answer_lower:
                return True
        
        # 檢測是否為非相關的長句子（可能是偏離主題）
        if len(answer) > 10 and answer.upper().strip() not in ['A', 'B', 'C', 'D']:
            # 如果不包含分類相關詞彙，可能是偏離主題
            sorting_keywords = ["分類", "學院", "選擇", "問題", "答案", "葛來分多", "雷文克勞", "赫夫帕夫", "史萊哲林"]
            has_sorting_keyword = any(keyword in answer_lower for keyword in sorting_keywords)
            if not has_sorting_keyword:
                return True
        
        return False
    
    def _reset_session(self, user_id: str):
        """重置分類會話"""
        if user_id in self.sessions:
            del self.sessions[user_id]
    
    def _get_progress_info(self, user_id: str) -> str:
        """獲取進度資訊"""
        if not self.is_active(user_id):
            return "目前沒有進行中的分類。"
        
        session = self.sessions[user_id]
        answered_count = len(session.get("last_answers", []))
        current_q = answered_count + 1  # 下一題的編號
        total_q = len(self.sorting_hat.questions)
        
        progress_info = f"""
📊 **分類進度**
- 目前問題：第 {current_q} 題 / 共 {total_q} 題
- 已回答：{answered_count} 題
- 當前分數：{session["scores"]}

💡 **提示**：
- 回答 A、B、C 或 D 來選擇答案
- 輸入「狀態」查看進度
- 輸入「重新分類」重新開始
        """.strip()
        
        return progress_info

    def process_answer(self, user_id: str, answer: str) -> Tuple[bool, str]:
        """
        處理用戶答案
        返回 (是否完成, 回應文本)
        """
        print(f"調試：process_answer 被調用 - 用戶: {user_id}, 答案: {answer}")
        
        if not self.is_active(user_id):
            print(f"調試：用戶 {user_id} 沒有活躍的分類會話")
            return False, "沒有活躍的分類會話"
            
        session = self.sessions[user_id]
        answered_count = len(session.get("last_answers", []))
        print(f"調試：用戶 {user_id} 會話狀態 - 活躍: {session.get('active')}, 已回答: {answered_count} 題")
        
        # 特殊指令處理
        answer_lower = answer.lower().strip()
        
        # 狀態查詢
        if any(keyword in answer_lower for keyword in ["狀態", "進度", "第幾題", "到哪了"]):
            progress_info = self._get_progress_info(user_id)
            current_question = self.get_current_question(user_id)
            return False, f"{progress_info}\n\n{current_question}"
        
        # 重新開始
        if any(keyword in answer_lower for keyword in ["重新分類", "重新開始", "重來", "重置"]):
            self._reset_session(user_id)
            self.start_session(user_id)
            restart_message = "🎩 「好的，讓我們重新開始分類儀式！」\n\n"
            first_question = self.get_current_question(user_id)
            return False, restart_message + first_question
        
        # 幫助功能
        if any(keyword in answer_lower for keyword in ["幫助", "說明", "規則", "怎麼玩"]):
            help_message = """
🎩 **分類帽使用說明**

📋 **規則：**
- 我會問你5個問題來了解你的性格
- 每個問題有A、B、C、D四個選項
- 根據你的回答，我會將你分配到最適合的學院

🏰 **四個學院：**
- **葛來分多**：勇敢、正義、騎士精神
- **雷文克勞**：智慧、學習、創造力
- **赫夫帕夫**：忠誠、勤奮、友善
- **史萊哲林**：野心、領導力、決心

💡 **指令：**
- 回答「A」、「B」、「C」或「D」選擇答案
- 輸入「狀態」查看當前進度
- 輸入「重新分類」重新開始
- 輸入「幫助」查看此說明

準備好開始了嗎？請說「開始分類」！
            """.strip()
            return False, help_message
        
        # 特殊處理：如果是"開始分類"，直接返回第一個問題
        if "開始分類" in answer:
            current_question = self.get_current_question(user_id)
            if current_question is None:
                # 如果無法獲取問題，可能是會話狀態異常，重新開始
                print(f"警告：用戶 {user_id} 開始分類時無法獲取問題，重新初始化會話")
                self._reset_session(user_id)
                self.start_session(user_id)
                current_question = self.get_current_question(user_id)
                if current_question is None:
                    return False, "🎩 「抱歉，分類帽出現了問題...請稍後再試。」"
            return False, current_question
        
        # 檢測混亂回答
        if self._is_confused_answer(answer):
            session["confusion_count"] += 1
            print(f"調試：用戶 {user_id} 混亂計數增加到 {session['confusion_count']}")
            
            if session["confusion_count"] > 2:
                # 超過2次混亂，清空會話
                print(f"調試：用戶 {user_id} 混亂計數超過限制，清空會話")
                self._reset_session(user_id)
                confusion_reset_message = """
🎩 「我感覺到你有些困惑...讓我們重新開始吧！」

*分類帽重新整理思緒...*

「有時候重新開始是最好的選擇。準備好了嗎？」

如果你想重新進行分類，請說：**重新分類**
如果你想了解分類帽的規則，請說：**幫助**
                """.strip()
                return False, confusion_reset_message
            else:
                # 第一次混亂，給予提示
                progress_info = self._get_progress_info(user_id)
                current_question = self.get_current_question(user_id)
                confusion_help = f"""
🎩 「我感覺到你有些困惑...讓我幫助你！」

{progress_info}

**當前問題：**
{current_question}
                """.strip()
                return False, confusion_help
        
        # 檢查答案是否有效
        answer = answer.upper().strip()
        if answer not in ['A', 'B', 'C', 'D']:
            # 無效答案，增加混亂計數
            session["confusion_count"] += 1
            
            if session["confusion_count"] >= 2:
                # 超過2次無效回答，重置會話
                self._reset_session(user_id)
                return False, "🎩 「看起來你需要重新開始...」\n\n請說「重新分類」來重新開始分類儀式。"
            else:
                # 第一次無效回答，給予幫助
                current_question = self.get_current_question(user_id)
                progress_info = self._get_progress_info(user_id)
                invalid_response = f"""
🎩 「我沒有聽清楚你的回答...」

{progress_info}

**請選擇 A、B、C 或 D 中的一個：**
{current_question}
                """.strip()
                return False, invalid_response
        
        # 處理有效答案 - 重置混亂計數
        session["confusion_count"] = 0
        
        # 使用已回答問題數量來確定當前問題索引
        answered_count = len(session["last_answers"])
        current_q_index = answered_count
        
        print(f"調試：用戶 {user_id} 正在回答第 {current_q_index + 1} 題，答案：{answer}")
        
        # 記錄答案
        session["last_answers"].append(answer)
        answered_count = len(session["last_answers"])
        
        print(f"調試：用戶 {user_id} 記錄答案 '{answer}'，已回答 {answered_count} 題")
        
        # 處理分數
        old_scores = session["scores"].copy()
        session["scores"] = self.sorting_hat.process_answer(
            current_q_index, 
            answer, 
            session["scores"]
        )
        
        print(f"調試：分數更新 - 舊分數：{old_scores}，新分數：{session['scores']}")
        
        # 檢查是否完成所有問題（回答了5題）
        if answered_count >= 5:
            # 分類完成
            print(f"調試：用戶 {user_id} 完成所有問題，開始分配學院")
            house = self.sorting_hat.determine_house(session["scores"])
            result = self.sorting_hat.get_sorting_result(house)
            
            # 完全清理會話
            print(f"調試：用戶 {user_id} 被分配到 {house}，完全清理會話")
            self._reset_session(user_id)
            
            return True, result
        else:
            # 繼續下一個問題，顯示進度
            next_question = self.get_current_question(user_id)
            
            # 檢查是否成功獲取下一個問題
            if next_question is None:
                print(f"錯誤：無法獲取用戶 {user_id} 的下一個問題")
                # 強制完成分類
                house = self.sorting_hat.determine_house(session["scores"])
                result = self.sorting_hat.get_sorting_result(house)
                print(f"調試：強制完成分類，用戶 {user_id} 被分配到 {house}，完全清理會話")
                self._reset_session(user_id)
                return True, result
            
            # 使用已回答問題數量來顯示進度
            current_q = answered_count + 1  # 下一題的編號
            total_q = len(self.sorting_hat.questions)
            
            print(f"調試：準備下一個問題 - 第 {current_q} 題 / 共 {total_q} 題")
            
            thinking_responses = [
                f"🎩 「嗯...很有趣的選擇...讓我繼續了解你...」",
                f"🎩 「我看到了你內心的特質...」",
                f"🎩 「很好的回答...讓我們繼續...」",
                f"🎩 「你的性格正在顯現...」"
            ]
            
            thinking_response = random.choice(thinking_responses)
            progress_indicator = f"\n\n📍 **進度：第 {current_q} 題 / 共 {total_q} 題**\n\n{next_question}"
            
            return False, thinking_response + progress_indicator
    
    def end_session(self, user_id: str):
        """結束分類會話"""
        if user_id in self.sessions:
            self.sessions[user_id]["active"] = False

# 全局分類帽會話管理器
sorting_hat_sessions = SortingHatSession() 