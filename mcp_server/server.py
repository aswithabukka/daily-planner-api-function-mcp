"""
Track C: MCP Server Implementation
Exposes tasks and weather tools via Model Context Protocol
"""
import sys
import os
import json
import asyncio
from typing import Any, Sequence

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'api'))

from mcp.server import Server
from mcp.types import Tool, TextContent, ImageContent, EmbeddedResource
from mcp.server.stdio import stdio_server

from models import Task, init_db, get_db, close_db
from weather_provider import WeatherProvider

# Initialize database
init_db()

# Create MCP server instance
app = Server("daily-planner")

# ============ TOOL DEFINITIONS ============

@app.list_tools()
async def list_tools() -> list[Tool]:
    """List all available tools"""
    return [
        Tool(
            name="add_task",
            description="Add a new task to the daily planner with optional due date",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The task description or text"
                    },
                    "due_date": {
                        "type": "string",
                        "description": "Optional due date in YYYY-MM-DD format or natural language"
                    }
                },
                "required": ["text"]
            }
        ),
        Tool(
            name="list_tasks",
            description="List all tasks in the daily planner, optionally filtered by completion status",
            inputSchema={
                "type": "object",
                "properties": {
                    "completed": {
                        "type": "boolean",
                        "description": "Filter by completion status. If not provided, returns all tasks"
                    }
                },
                "required": []
            }
        ),
        Tool(
            name="complete_task",
            description="Mark a task as completed by its ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "id": {
                        "type": "integer",
                        "description": "The ID of the task to complete"
                    }
                },
                "required": ["id"]
            }
        ),
        Tool(
            name="get_weather",
            description="Get current weather information for a city or location",
            inputSchema={
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name (e.g., 'Boston', 'New York') or coordinates in 'lat,lon' format"
                    }
                },
                "required": ["city"]
            }
        )
    ]

# ============ TOOL IMPLEMENTATIONS ============

@app.call_tool()
async def call_tool(name: str, arguments: Any) -> Sequence[TextContent | ImageContent | EmbeddedResource]:
    """Handle tool calls"""
    
    if name == "add_task":
        return await handle_add_task(arguments)
    elif name == "list_tasks":
        return await handle_list_tasks(arguments)
    elif name == "complete_task":
        return await handle_complete_task(arguments)
    elif name == "get_weather":
        return await handle_get_weather(arguments)
    else:
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": False,
                "error": f"Unknown tool: {name}"
            })
        )]

async def handle_add_task(arguments: dict) -> Sequence[TextContent]:
    """Add a new task"""
    try:
        text = arguments.get("text")
        due_date = arguments.get("due_date")
        
        if not text:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "success": False,
                    "error": "Missing required parameter: text"
                })
            )]
        
        db = get_db()
        try:
            new_task = Task(text=text, due_date=due_date)
            db.add(new_task)
            db.commit()
            db.refresh(new_task)
            
            result = {
                "success": True,
                "task": new_task.to_dict(),
                "message": f"Task '{text}' added successfully with ID {new_task.id}"
            }
            return [TextContent(type="text", text=json.dumps(result, indent=2))]
        finally:
            close_db(db)
            
    except Exception as e:
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": False,
                "error": str(e)
            })
        )]

async def handle_list_tasks(arguments: dict) -> Sequence[TextContent]:
    """List all tasks"""
    try:
        completed = arguments.get("completed")
        
        db = get_db()
        try:
            query = db.query(Task)
            if completed is not None:
                query = query.filter(Task.completed == completed)
            tasks = query.order_by(Task.created_at.desc()).all()
            
            task_list = [task.to_dict() for task in tasks]
            result = {
                "success": True,
                "tasks": task_list,
                "count": len(task_list),
                "message": f"Found {len(task_list)} task(s)"
            }
            return [TextContent(type="text", text=json.dumps(result, indent=2))]
        finally:
            close_db(db)
            
    except Exception as e:
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": False,
                "error": str(e)
            })
        )]

async def handle_complete_task(arguments: dict) -> Sequence[TextContent]:
    """Mark a task as completed"""
    try:
        task_id = arguments.get("id")
        
        if task_id is None:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "success": False,
                    "error": "Missing required parameter: id"
                })
            )]
        
        db = get_db()
        try:
            task = db.query(Task).filter(Task.id == task_id).first()
            if not task:
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": False,
                        "error": f"Task with ID {task_id} not found"
                    })
                )]
            
            task.completed = True
            db.commit()
            db.refresh(task)
            
            result = {
                "success": True,
                "task": task.to_dict(),
                "message": f"Task '{task.text}' marked as completed"
            }
            return [TextContent(type="text", text=json.dumps(result, indent=2))]
        finally:
            close_db(db)
            
    except Exception as e:
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": False,
                "error": str(e)
            })
        )]

async def handle_get_weather(arguments: dict) -> Sequence[TextContent]:
    """Get weather for a city"""
    try:
        city = arguments.get("city")
        
        if not city:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "success": False,
                    "error": "Missing required parameter: city"
                })
            )]
        
        weather_data = WeatherProvider.get_weather(city)
        
        if 'error' in weather_data:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "success": False,
                    "error": weather_data['error']
                })
            )]
        
        result = {
            "success": True,
            "weather": weather_data,
            "message": f"Weather for {city}: {weather_data.get('temperature')}, {weather_data.get('condition')}"
        }
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
        
    except Exception as e:
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": False,
                "error": str(e)
            })
        )]

# ============ SERVER ENTRY POINT ============

async def main():
    """Run the MCP server"""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())
