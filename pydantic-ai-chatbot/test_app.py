"""Test script to verify the chatbot application is working"""
import asyncio
import httpx
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
MCP_SERVER_URL = "http://localhost:8001"
APP_URL = "http://localhost:8000"

async def test_mcp_server():
    """Test MCP server connectivity and tools"""
    print("\n=== Testing MCP Server (Optional) ===")
    
    async with httpx.AsyncClient() as client:
        try:
            # Test health endpoint
            response = await client.get(f"{MCP_SERVER_URL}/health")
            print(f"✓ MCP Server is running: {response.json()}")
            return True
            
        except Exception as e:
            print(f"ℹ MCP Server not running (not required for basic functionality)")
            return True  # Not a failure since we're using direct tools now

async def test_chat_api():
    """Test the chat API"""
    print("\n=== Testing Chat API ===")
    
    async with httpx.AsyncClient() as client:
        try:
            # Test health endpoint
            response = await client.get(f"{APP_URL}/health")
            print(f"✓ Health check: {response.json()}")
            
            # Test chat endpoint
            test_message = "Hello! Can you calculate 2 + 2 for me?"
            response = await client.post(
                f"{APP_URL}/api/chat",
                json={
                    "message": test_message,
                    "session_id": "test_session",
                    "user_id": "test_user"
                },
                timeout=30.0
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✓ Chat response received:")
                print(f"  User: {test_message}")
                print(f"  Assistant: {data['response'][:100]}...")
                print(f"  Session ID: {data['session_id']}")
                return True
            else:
                print(f"✗ Chat API error: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"✗ Chat API test failed: {e}")
            return False

async def test_frontend():
    """Test frontend availability"""
    print("\n=== Testing Frontend ===")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(APP_URL)
            if response.status_code == 200:
                print(f"✓ Frontend is accessible at {APP_URL}")
                return True
            else:
                print(f"✗ Frontend error: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"✗ Frontend test failed: {e}")
            return False

async def check_api_keys():
    """Check if API keys are configured"""
    print("\n=== Checking API Keys ===")
    
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    anthropic_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    
    if not openai_key and not anthropic_key:
        print("✗ No API keys found! Please set OPENAI_API_KEY or ANTHROPIC_API_KEY in .env file")
        return False
    
    if openai_key and not openai_key.startswith("your-"):
        print("✓ OpenAI API key configured")
    
    if anthropic_key and not anthropic_key.startswith("your-"):
        print("✓ Anthropic API key configured")
    
    return True

async def main():
    """Run all tests"""
    print("Pydantic AI MCP Chatbot Test Suite")
    print("==================================")
    
    # Check API keys first
    if not await check_api_keys():
        print("\nPlease configure your API keys before running the application.")
        sys.exit(1)
    
    # Run tests
    all_passed = True
    
    # Test MCP server
    if not await test_mcp_server():
        print("\nMCP Server is not running. Start it with: python server/mcp_server.py")
        all_passed = False
    
    # Test Chat API
    if not await test_chat_api():
        print("\nChat API is not running. Start it with: python -m uvicorn client.app:app")
        all_passed = False
    
    # Test Frontend
    if not await test_frontend():
        all_passed = False
    
    # Summary
    print("\n=== Test Summary ===")
    if all_passed:
        print("✓ All tests passed! The chatbot is ready to use.")
        print(f"\nOpen {APP_URL} in your browser to start chatting!")
    else:
        print("✗ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())