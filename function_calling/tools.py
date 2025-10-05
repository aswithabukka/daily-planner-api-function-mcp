"""
Track B: Tool definitions and implementations for LLM function calling
These tools can be registered with any LLM SDK (OpenAI, Anthropic, etc.)
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'api'))

from models import Task, init_db, get_db, close_db
from weather_provider import WeatherProvider
from typing import Optional, List, Dict, Any

# Initialize database
init_db()

# ============ TOOL SCHEMAS ============
# These schemas follow OpenAI's function calling format
# but can be adapted for other providers

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Add a new task to the daily planner with optional due date",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The task description or text"
                    },
                    "due_date": {
                        "type": "string",
                        "description": "Optional due date in YYYY-MM-DD format or natural language like 'Oct 10'"
                    }
                },
                "required": ["text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_tasks",
            "description": "List all tasks in the daily planner, optionally filtered by completion status",
            "parameters": {
                "type": "object",
                "properties": {
                    "completed": {
                        "type": "boolean",
                        "description": "Filter by completion status. If not provided, returns all tasks"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "complete_task",
            "description": "Mark a task as completed by its ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "id": {
                        "type": "integer",
                        "description": "The ID of the task to complete"
                    }
                },
                "required": ["id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather information for a city or location",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name (e.g., 'Boston', 'New York') or coordinates in 'lat,lon' format"
                    }
                },
                "required": ["city"]
            }
        }
    }
]

# ============ TOOL IMPLEMENTATIONS ============

def add_task(text: str, due_date: Optional[str] = None) -> Dict[str, Any]:
    """Add a new task"""
    db = get_db()
    try:
        new_task = Task(text=text, due_date=due_date)
        db.add(new_task)
        db.commit()
        db.refresh(new_task)
        return {
            "success": True,
            "task": new_task.to_dict(),
            "message": f"Task '{text}' added successfully"
        }
    except Exception as e:
        db.rollback()
        return {
            "success": False,
            "error": str(e),
            "message": f"Failed to add task: {str(e)}"
        }
    finally:
        close_db(db)

def list_tasks(completed: Optional[bool] = None) -> Dict[str, Any]:
    """List all tasks"""
    db = get_db()
    try:
        query = db.query(Task)
        if completed is not None:
            query = query.filter(Task.completed == completed)
        tasks = query.order_by(Task.created_at.desc()).all()
        
        task_list = [task.to_dict() for task in tasks]
        return {
            "success": True,
            "tasks": task_list,
            "count": len(task_list),
            "message": f"Found {len(task_list)} task(s)"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Failed to list tasks: {str(e)}"
        }
    finally:
        close_db(db)

def complete_task(id: int) -> Dict[str, Any]:
    """Mark a task as completed"""
    db = get_db()
    try:
        task = db.query(Task).filter(Task.id == id).first()
        if not task:
            return {
                "success": False,
                "message": f"Task with ID {id} not found"
            }
        
        if task.completed:
            return {
                "success": True,
                "task": task.to_dict(),
                "message": f"Task '{task.text}' was already completed"
            }
        
        task.completed = True
        db.commit()
        db.refresh(task)
        return {
            "success": True,
            "task": task.to_dict(),
            "message": f"Task '{task.text}' marked as completed"
        }
    except Exception as e:
        db.rollback()
        return {
            "success": False,
            "error": str(e),
            "message": f"Failed to complete task: {str(e)}"
        }
    finally:
        close_db(db)

def get_weather(city: str) -> Dict[str, Any]:
    """Get weather for a city"""
    try:
        weather_data = WeatherProvider.get_weather(city)
        if 'error' in weather_data:
            return {
                "success": False,
                "error": weather_data['error'],
                "message": weather_data['error']
            }
        return {
            "success": True,
            "weather": weather_data,
            "message": f"Weather for {city}: {weather_data.get('temperature')}, {weather_data.get('condition')}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Failed to get weather: {str(e)}"
        }

# ============ TOOL DISPATCHER ============

AVAILABLE_TOOLS = {
    "add_task": add_task,
    "list_tasks": list_tasks,
    "complete_task": complete_task,
    "get_weather": get_weather
}

def execute_tool(tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    """Execute a tool by name with given arguments"""
    if tool_name not in AVAILABLE_TOOLS:
        return {
            "success": False,
            "error": f"Unknown tool: {tool_name}",
            "message": f"Tool '{tool_name}' is not available"
        }
    
    tool_func = AVAILABLE_TOOLS[tool_name]
    try:
        return tool_func(**arguments)
    except TypeError as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Invalid arguments for {tool_name}: {str(e)}"
        }
