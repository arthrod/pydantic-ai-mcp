"""Test MCP integration"""
import asyncio
from client.mcp_client import MCPClient

async def main():
    print("Testing MCP Integration")
    print("======================")
    
    client = MCPClient("http://localhost:8001")
    
    async with client:
        # Test health check
        print("\n1. Health Check:")
        healthy = await client.health_check()
        print(f"   MCP Server healthy: {healthy}")
        
        # Test listing tools
        print("\n2. Available Tools:")
        tools = await client.list_tools()
        if tools:
            for tool in tools:
                print(f"   - {tool.name}: {tool.description}")
                print(f"     Schema: {tool.input_schema}")
        else:
            print("   No tools found")
        
        # Test calling a tool
        if tools:
            print("\n3. Testing tool calls:")
            
            # Test calculator
            print("\n   Testing calculator:")
            result = await client.call_tool("calculator", {"expression": "2 + 2"})
            print(f"   Result: {result}")
            
            # Test get_current_time
            print("\n   Testing get_current_time:")
            result = await client.call_tool("get_current_time", {"timezone": "UTC"})
            print(f"   Result: {result}")

if __name__ == "__main__":
    asyncio.run(main())