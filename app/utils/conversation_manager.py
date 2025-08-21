import time
from typing import List, Dict, Any

class ConversationManager:
    def __init__(self, max_history: int = 10, expiry_time: int = 3600):
        self.conversations: Dict[str, Dict[str, Any]] = {}
        self.max_history = max_history
        self.expiry_time = expiry_time

    def start_conversation(self, conversation_id: str) -> None:
        '''
        conversation id is a unique identifier for each conversation, it's could be user id
        '''
        self.conversations[conversation_id] = {
            "messages": [],
            "last_updated": time.time(),
            "context": {}
        }

    def add_message(self, conversation_id: str, role: str, content: str) -> None:
        if conversation_id not in self.conversations:
            self.start_conversation(conversation_id)
        
        self.conversations[conversation_id]["messages"].append({
            "role": role,
            "content": content
        })
        self.conversations[conversation_id]["last_updated"] = time.time()

        # 保持歷史記錄在最大長度以內
        if len(self.conversations[conversation_id]["messages"]) > self.max_history:
            self.conversations[conversation_id]["messages"].pop(0)

    def get_conversation_history(self, conversation_id: str) -> List[Dict[str, str]]:
        if conversation_id in self.conversations:
            return self.conversations[conversation_id]["messages"]
        return []

    def update_context(self, conversation_id: str, context: Dict[str, Any]) -> None:
        if conversation_id in self.conversations:
            self.conversations[conversation_id]["context"].update(context)
            self.conversations[conversation_id]["last_updated"] = time.time()

    def get_context(self, conversation_id: str) -> Dict[str, Any]:
        if conversation_id in self.conversations:
            return self.conversations[conversation_id]["context"]
        return {}

    def clean_expired_conversations(self) -> None:
        current_time = time.time()
        expired_conversations = [
            conv_id for conv_id, conv_data in self.conversations.items()
            if current_time - conv_data["last_updated"] > self.expiry_time
        ]
        for conv_id in expired_conversations:
            del self.conversations[conv_id]

    def get_full_context(self, conversation_id: str) -> Dict[str, Any]:
        if conversation_id in self.conversations:
            return {
                "messages": self.conversations[conversation_id]["messages"],
                "context": self.conversations[conversation_id]["context"]
            }
        return {"messages": [], "context": {}}