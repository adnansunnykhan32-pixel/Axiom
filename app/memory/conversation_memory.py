"""
Conversation Memory Module
==========================
SQLite persistent memory only.
Vector memory temporarily disabled to avoid download issues.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from app.database.db_manager import db_manager


@dataclass
class ConversationMemory:
    """
    A conversation store with SQLite persistence.
    Vector memory will be added later when internet is stable.
    """
    
    conversation_id: Optional[int] = None
    messages: List[Dict[str, str]] = field(default_factory=list)
    
    def __post_init__(self):
        """Initialize: create new conversation or load existing."""
        if self.conversation_id is None:
            self.conversation_id = db_manager.create_conversation()
            print(f"[Memory] New conversation created: ID {self.conversation_id}")
        else:
            self.messages = db_manager.get_conversation_history(self.conversation_id)
            print(f"[Memory] Loaded {len(self.messages)} messages from conversation {self.conversation_id}")
    
    def add_user_message(self, content: str) -> None:
        """Add user message to memory AND save to database."""
        self.messages.append({"role": "user", "content": content})
        db_manager.add_message(self.conversation_id, "user", content)
        print(f"[Memory] Added user message: {content[:40]}...")
    
    def add_model_message(self, content: str) -> None:
        """Add model message to memory AND save to database."""
        self.messages.append({"role": "model", "content": content})
        db_manager.add_message(self.conversation_id, "model", content)
        print(f"[Memory] Added model message: {content[:40]}...")
    
    def search_memory(self, query: str) -> List[Dict]:
        """
        Search memory (placeholder for vector search).
        Currently returns empty list — will implement later.
        """
        print(f"[Memory] Vector search temporarily disabled.")
        return []
    
    def get_history(self) -> List[Dict[str, str]]:
        """Return the full conversation history."""
        return self.messages.copy()
    
    def clear(self) -> None:
        """Clear in-memory history (database remains)."""
        self.messages.clear()
        print("[Memory] In-memory history cleared.")
    
    def __len__(self) -> int:
        """Return the number of messages in memory."""
        return len(self.messages)