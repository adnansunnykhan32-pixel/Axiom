"""
Database Manager Module
=======================
Handles all SQLite database operations.
Stores conversations permanently so they survive app restarts.

Tables:
- conversations: Stores each conversation session
- messages: Stores individual messages within a conversation
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional


class DatabaseManager:
    """
    Manages the SQLite database for persistent conversation storage.
    
    This is a simple, production-ready database wrapper.
    In the future, we can swap SQLite for PostgreSQL without changing other code.
    """
    
    def __init__(self, db_path: str = "data/conversations.db"):
        """
        Initialize the database manager.
        
        Args:
            db_path: Path to the SQLite database file.
        """
        self.db_path = db_path
        
        # Ensure the data directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # Create tables if they don't exist
        self._init_db()
        
        print(f"[DBManager] Database ready at: {db_path}")
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection with row factory."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Allows dict-like access
        return conn
    
    def _init_db(self) -> None:
        """Create tables if they don't exist."""
        with self._get_connection() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id INTEGER,
                    role TEXT NOT NULL CHECK(role IN ('user', 'model')),
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (conversation_id) REFERENCES conversations(id)
                );
                
                CREATE INDEX IF NOT EXISTS idx_messages_conversation 
                ON messages(conversation_id);
            """)
    
    def create_conversation(self, title: Optional[str] = None) -> int:
        """
        Create a new conversation and return its ID.
        
        Args:
            title: Optional title for the conversation.
            
        Returns:
            The ID of the newly created conversation.
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO conversations (title) VALUES (?)",
                (title or "New Conversation",)
            )
            conn.commit()
            return cursor.lastrowid
    
    def add_message(self, conversation_id: int, role: str, content: str) -> None:
        """
        Add a message to a conversation.
        
        Args:
            conversation_id: The conversation ID.
            role: 'user' or 'model'.
            content: The message text.
        """
        with self._get_connection() as conn:
            conn.execute(
                "INSERT INTO messages (conversation_id, role, content) VALUES (?, ?, ?)",
                (conversation_id, role, content)
            )
            conn.execute(
                "UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (conversation_id,)
            )
            conn.commit()
    
    def get_conversation_history(self, conversation_id: int) -> List[Dict[str, str]]:
        """
        Get all messages from a conversation.
        
        Args:
            conversation_id: The conversation ID.
            
        Returns:
            List of messages as dicts: [{"role": "user", "content": "..."}, ...]
        """
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT role, content FROM messages WHERE conversation_id = ? ORDER BY created_at",
                (conversation_id,)
            ).fetchall()
            
            return [{"role": row["role"], "content": row["content"]} for row in rows]
    
    def list_conversations(self) -> List[Dict]:
        """List all conversations."""
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT id, title, created_at, updated_at FROM conversations ORDER BY updated_at DESC"
            ).fetchall()
            
            return [dict(row) for row in rows]


# Default instance
db_manager = DatabaseManager()