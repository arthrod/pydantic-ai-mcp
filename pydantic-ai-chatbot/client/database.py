"""Database models and operations for chat history"""
import aiosqlite
import json
from datetime import datetime
from typing import List, Dict, Optional
from .config import config

class ChatDatabase:
    """Handle chat history storage"""
    
    def __init__(self, db_path: str = config.DATABASE_URL.replace("sqlite:///", "")):
        self.db_path = db_path
    
    async def init_db(self):
        """Initialize database tables"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS chat_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT UNIQUE NOT NULL,
                    user_id TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            await db.execute("""
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES chat_sessions(session_id)
                )
            """)
            
            await db.commit()
    
    async def create_session(self, session_id: str, user_id: str) -> None:
        """Create a new chat session"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT OR IGNORE INTO chat_sessions (session_id, user_id) VALUES (?, ?)",
                (session_id, user_id)
            )
            await db.commit()
    
    async def add_message(self, session_id: str, role: str, content: str) -> None:
        """Add a message to the chat history"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT INTO chat_messages (session_id, role, content) VALUES (?, ?, ?)",
                (session_id, role, content)
            )
            
            # Update session timestamp
            await db.execute(
                "UPDATE chat_sessions SET updated_at = CURRENT_TIMESTAMP WHERE session_id = ?",
                (session_id,)
            )
            
            await db.commit()
    
    async def get_session_messages(self, session_id: str, limit: int = 50) -> List[Dict[str, str]]:
        """Get messages for a session"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                SELECT role, content, timestamp 
                FROM chat_messages 
                WHERE session_id = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
                """,
                (session_id, limit)
            )
            
            rows = await cursor.fetchall()
            
            # Return in chronological order
            messages = [
                {
                    "role": row["role"],
                    "content": row["content"],
                    "timestamp": row["timestamp"]
                }
                for row in reversed(rows)
            ]
            
            return messages
    
    async def get_user_sessions(self, user_id: str) -> List[Dict[str, any]]:
        """Get all sessions for a user"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                SELECT session_id, created_at, updated_at
                FROM chat_sessions
                WHERE user_id = ?
                ORDER BY updated_at DESC
                """,
                (user_id,)
            )
            
            rows = await cursor.fetchall()
            
            sessions = [
                {
                    "session_id": row["session_id"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
                for row in rows
            ]
            
            return sessions