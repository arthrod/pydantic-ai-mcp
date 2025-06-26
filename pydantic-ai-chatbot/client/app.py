"""FastAPI backend for the chatbot"""
import os
import uuid
from datetime import datetime
from typing import Optional, List
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .conversation_agent import get_conversation_agent as get_agent, ChatContext
from .database import ChatDatabase
from .config import config

# Initialize database
db = ChatDatabase()

# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await db.init_db()
    agent = await get_agent()
    async with agent:
        yield
    # Shutdown

# Initialize FastAPI app
app = FastAPI(
    title="Pydantic AI MCP Chatbot",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response models
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    user_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    session_id: str
    timestamp: str

class SessionInfo(BaseModel):
    session_id: str
    created_at: str
    updated_at: str
    message_count: int

# API Routes
@app.get("/")
async def root():
    """Serve the chat interface"""
    try:
        with open("frontend/index.html", "r") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        # Try alternative path
        with open("../frontend/index.html", "r") as f:
            return HTMLResponse(content=f.read())

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Process a chat message"""
    try:
        # Generate IDs if not provided
        session_id = request.session_id or str(uuid.uuid4())
        user_id = request.user_id or "anonymous"
        
        # Create session if new
        await db.create_session(session_id, user_id)
        
        # Save user message
        await db.add_message(session_id, "user", request.message)
        
        # Get chat history
        history = await db.get_session_messages(session_id)
        
        # Debug: Print history length
        print(f"Debug: Retrieved {len(history)} messages for session {session_id}")
        
        # Create context
        context = ChatContext(
            user_id=user_id,
            session_id=session_id,
            message_history=history
        )
        
        # Get response from agent
        agent = await get_agent()
        response = await agent.chat(request.message, context)
        
        # Save assistant response
        await db.add_message(session_id, "assistant", response)
        
        return ChatResponse(
            response=response,
            session_id=session_id,
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws/chat/{session_id}")
async def websocket_chat(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for streaming chat"""
    await websocket.accept()
    print(f"WebSocket connected for session: {session_id}")
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_json()
            message = data.get("message", "")
            user_id = data.get("user_id", "anonymous")
            
            print(f"WebSocket received message: {message[:50]}...")
            
            # Create session if new
            await db.create_session(session_id, user_id)
            
            # Save user message
            await db.add_message(session_id, "user", message)
            
            # Get chat history
            history = await db.get_session_messages(session_id)
            print(f"WebSocket: Retrieved {len(history)} messages for context")
            
            # Create context
            context = ChatContext(
                user_id=user_id,
                session_id=session_id,
                message_history=history
            )
            
            # Send typing indicator
            await websocket.send_json({
                "type": "typing",
                "content": ""
            })
            
            # Stream response
            agent = await get_agent()
            full_response = ""
            
            async for chunk in agent.stream_chat(message, context):
                full_response += chunk
                await websocket.send_json({
                    "type": "stream",
                    "content": chunk
                })
            
            # Save complete response
            await db.add_message(session_id, "assistant", full_response)
            
            # Send completion signal
            await websocket.send_json({
                "type": "complete",
                "content": full_response
            })
            
    except WebSocketDisconnect:
        print(f"WebSocket disconnected for session: {session_id}")
    except Exception as e:
        print(f"WebSocket error: {e}")
        try:
            await websocket.send_json({
                "type": "error",
                "content": str(e)
            })
        except:
            pass

@app.get("/api/sessions/{user_id}", response_model=List[SessionInfo])
async def get_user_sessions(user_id: str):
    """Get all chat sessions for a user"""
    try:
        sessions = await db.get_user_sessions(user_id)
        
        # Add message count for each session
        session_info = []
        for session in sessions:
            messages = await db.get_session_messages(session["session_id"])
            session_info.append(
                SessionInfo(
                    session_id=session["session_id"],
                    created_at=session["created_at"],
                    updated_at=session["updated_at"],
                    message_count=len(messages)
                )
            )
        
        return session_info
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/session/{session_id}/history")
async def get_session_history(session_id: str):
    """Get chat history for a session"""
    try:
        messages = await db.get_session_messages(session_id)
        return {"session_id": session_id, "messages": messages}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "chatbot-backend"}

if __name__ == "__main__":
    import uvicorn
    
    print(f"Starting chatbot backend on {config.APP_HOST}:{config.APP_PORT}")
    uvicorn.run(
        "client.app:app",
        host=config.APP_HOST,
        port=config.APP_PORT,
        reload=True
    )