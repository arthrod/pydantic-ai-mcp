"""MCP Server with basic tools for the chatbot"""
import os
import datetime
import json
from typing import Any, Dict
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastmcp import FastMCP
import httpx
import math

# Initialize FastAPI app
app = FastAPI(title="Chatbot MCP Server")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize MCP server
mcp = FastMCP(name="chatbot-tools", version="1.0.0")

# Tool 1: Calculator
@mcp.tool()
async def calculator(expression: str) -> Dict[str, Any]:
    """
    Evaluate mathematical expressions safely.
    
    Args:
        expression: Mathematical expression to evaluate (e.g., "2 + 2", "sqrt(16)")
    
    Returns:
        Result of the calculation
    """
    try:
        # Define safe functions
        safe_dict = {
            'abs': abs, 'round': round, 'min': min, 'max': max,
            'sum': sum, 'pow': pow, 'sqrt': math.sqrt,
            'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
            'pi': math.pi, 'e': math.e
        }
        
        # Evaluate expression safely
        result = eval(expression, {"__builtins__": {}}, safe_dict)
        
        return {
            "success": True,
            "expression": expression,
            "result": result
        }
    except Exception as e:
        return {
            "success": False,
            "expression": expression,
            "error": str(e)
        }

# Tool 2: Current datetime
@mcp.tool()
async def get_current_time(timezone: str = "UTC") -> Dict[str, str]:
    """
    Get the current date and time.
    
    Args:
        timezone: Timezone name (currently only supports UTC)
    
    Returns:
        Current date and time information
    """
    now = datetime.datetime.utcnow()
    
    return {
        "timezone": timezone,
        "datetime": now.isoformat(),
        "date": now.date().isoformat(),
        "time": now.time().isoformat(),
        "timestamp": now.timestamp()
    }

# Tool 3: Weather (mock implementation)
@mcp.tool()
async def get_weather(location: str) -> Dict[str, Any]:
    """
    Get weather information for a location (mock data for demo).
    
    Args:
        location: City name or location
    
    Returns:
        Weather information
    """
    # In a real implementation, this would call a weather API
    # For demo purposes, we'll return mock data
    mock_weather = {
        "location": location,
        "temperature": 22,
        "unit": "celsius",
        "condition": "partly cloudy",
        "humidity": 65,
        "wind_speed": 10,
        "wind_unit": "km/h"
    }
    
    return mock_weather

# Tool 4: Simple web search (using DuckDuckGo)
@mcp.tool()
async def web_search(query: str, max_results: int = 3) -> Dict[str, Any]:
    """
    Search the web for information.
    
    Args:
        query: Search query
        max_results: Maximum number of results to return
    
    Returns:
        Search results with titles and snippets
    """
    try:
        # Using DuckDuckGo HTML version for simplicity
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://html.duckduckgo.com/html/",
                params={"q": query},
                headers={"User-Agent": "Mozilla/5.0"}
            )
            
        # In a real implementation, parse the HTML properly
        # For demo, return mock results
        return {
            "success": True,
            "query": query,
            "results": [
                {
                    "title": f"Result 1 for {query}",
                    "snippet": f"This is a sample result about {query}...",
                    "url": "https://example.com/1"
                },
                {
                    "title": f"Result 2 for {query}",
                    "snippet": f"Another relevant result about {query}...",
                    "url": "https://example.com/2"
                }
            ][:max_results]
        }
    except Exception as e:
        return {
            "success": False,
            "query": query,
            "error": str(e)
        }

# Tool 5: Note taking
notes_storage = {}

@mcp.tool()
async def save_note(title: str, content: str) -> Dict[str, Any]:
    """
    Save a note for later retrieval.
    
    Args:
        title: Note title
        content: Note content
    
    Returns:
        Confirmation of saved note
    """
    note_id = f"note_{len(notes_storage) + 1}"
    notes_storage[note_id] = {
        "id": note_id,
        "title": title,
        "content": content,
        "created_at": datetime.datetime.utcnow().isoformat()
    }
    
    return {
        "success": True,
        "note_id": note_id,
        "message": f"Note '{title}' saved successfully"
    }

@mcp.tool()
async def get_notes() -> Dict[str, Any]:
    """
    Retrieve all saved notes.
    
    Returns:
        List of all notes
    """
    return {
        "success": True,
        "notes": list(notes_storage.values()),
        "count": len(notes_storage)
    }

# Mount MCP endpoints to FastAPI
# Use SSE for Pydantic AI compatibility
app.mount("/sse", mcp.sse_app())
app.mount("/mcp", mcp.http_app())

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "mcp-server"}

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("MCP_SERVER_PORT", 8001))
    host = os.getenv("MCP_SERVER_HOST", "0.0.0.0")
    
    print(f"Starting MCP server on {host}:{port}")
    print(f"MCP endpoint: http://{host}:{port}/mcp")
    
    uvicorn.run(app, host=host, port=port)