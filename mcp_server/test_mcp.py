"""
Test script for MCP server (Track C)
This demonstrates how an MCP client would interact with the server
"""
import asyncio
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_mcp_server():
    """Test the MCP server by connecting as a client"""
    print("=" * 60)
    print("MCP Server Test (Track C)")
    print("=" * 60)
    print("\nConnecting to MCP server...\n")
    
    # Server parameters
    server_params = StdioServerParameters(
        command="python3",
        args=["server.py"],
        env=None
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the session
            await session.initialize()
            
            print("✅ Connected to MCP server\n")
            
            # 1. List available tools
            print("-" * 60)
            print("1. Discovering available tools...")
            print("-" * 60)
            tools = await session.list_tools()
            
            print(f"\nFound {len(tools.tools)} tools:")
            for tool in tools.tools:
                print(f"\n📦 {tool.name}")
                print(f"   {tool.description}")
                print(f"   Schema: {json.dumps(tool.inputSchema, indent=6)}")
            
            # 2. Add a task
            print("\n" + "-" * 60)
            print("2. Calling tool: add_task")
            print("-" * 60)
            result = await session.call_tool(
                "add_task",
                arguments={"text": "Buy groceries", "due_date": "2025-10-10"}
            )
            print(f"Result: {result.content[0].text}")
            
            # 3. Get weather
            print("\n" + "-" * 60)
            print("3. Calling tool: get_weather")
            print("-" * 60)
            result = await session.call_tool(
                "get_weather",
                arguments={"city": "Boston"}
            )
            print(f"Result: {result.content[0].text}")
            
            # 4. List tasks
            print("\n" + "-" * 60)
            print("4. Calling tool: list_tasks")
            print("-" * 60)
            result = await session.call_tool(
                "list_tasks",
                arguments={}
            )
            print(f"Result: {result.content[0].text}")
            
            # 5. Complete task
            print("\n" + "-" * 60)
            print("5. Calling tool: complete_task")
            print("-" * 60)
            result = await session.call_tool(
                "complete_task",
                arguments={"id": 1}
            )
            print(f"Result: {result.content[0].text}")
            
            print("\n" + "=" * 60)
            print("MCP Server Test Complete!")
            print("=" * 60)

async def demo_mcp_concepts():
    """Demonstrate MCP concepts without running server"""
    print("\n" + "=" * 60)
    print("MCP Concepts Demo")
    print("=" * 60)
    
    print("""
MCP (Model Context Protocol) Key Concepts:

1. **Server Discovery**
   - Client connects to server via stdio, HTTP, or other transports
   - Server advertises available tools, resources, and prompts
   - Client can dynamically discover what's available

2. **Standardized Protocol**
   - All MCP servers use the same protocol
   - Any MCP client can connect to any MCP server
   - No need to write custom integration code per model

3. **Tool Calling Flow**
   a) Client: "What tools do you have?"
   b) Server: "Here are my tools: [add_task, list_tasks, ...]"
   c) Client: "Call add_task with {text: 'Buy milk'}"
   d) Server: Executes tool and returns structured result
   e) Client: Uses result to continue conversation

4. **Separation of Concerns**
   - Server: Implements business logic (tasks, weather, etc.)
   - Client: Handles user interaction and model orchestration
   - Protocol: Standardized communication layer

5. **Multi-Model Support**
   - Same server works with OpenAI, Anthropic, local models, etc.
   - No need to rewrite tools for each model provider
   - Tools are provider-agnostic

Example MCP Architecture:

    ┌─────────────┐
    │   User      │
    └──────┬──────┘
           │
    ┌──────▼──────────────┐
    │  MCP Client         │
    │  (Claude Desktop,   │
    │   Custom App, etc.) │
    └──────┬──────────────┘
           │ MCP Protocol
    ┌──────▼──────────────┐
    │  MCP Server         │
    │  (daily-planner)    │
    │  - add_task         │
    │  - list_tasks       │
    │  - get_weather      │
    └─────────────────────┘
    """)

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        # Run actual server test
        asyncio.run(test_mcp_server())
    else:
        # Just show concepts
        asyncio.run(demo_mcp_concepts())
        print("\nTo test the actual MCP server, run:")
        print("  python3 test_mcp.py --test")
