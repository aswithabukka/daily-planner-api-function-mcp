"""
Track A: Plain REST API using FastAPI
Classic HTTP endpoints for tasks and weather
"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from models import Task, init_db, get_db, close_db
from weather_provider import WeatherProvider

# Initialize FastAPI app
app = FastAPI(
    title="Daily Planner API",
    description="A simple task management and weather API",
    version="1.0.0"
)

# Initialize database
init_db()

# Request/Response models
class TaskCreate(BaseModel):
    text: str
    due_date: Optional[str] = None

class TaskResponse(BaseModel):
    id: int
    text: str
    due_date: Optional[str]
    completed: bool
    created_at: str

class TaskComplete(BaseModel):
    id: int

# ============ TASK ENDPOINTS ============

@app.post("/tasks", response_model=TaskResponse, status_code=201)
def add_task(task_data: TaskCreate):
    """Add a new task"""
    db = get_db()
    try:
        new_task = Task(
            text=task_data.text,
            due_date=task_data.due_date
        )
        db.add(new_task)
        db.commit()
        db.refresh(new_task)
        return new_task.to_dict()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create task: {str(e)}")
    finally:
        close_db(db)

@app.get("/tasks", response_model=List[TaskResponse])
def list_tasks(completed: Optional[bool] = None):
    """List all tasks, optionally filtered by completion status"""
    db = get_db()
    try:
        query = db.query(Task)
        if completed is not None:
            query = query.filter(Task.completed == completed)
        tasks = query.order_by(Task.created_at.desc()).all()
        return [task.to_dict() for task in tasks]
    finally:
        close_db(db)

@app.post("/tasks/{task_id}/complete")
def complete_task(task_id: int):
    """Mark a task as completed"""
    db = get_db()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
        
        task.completed = True
        db.commit()
        db.refresh(task)
        return {"message": "Task completed", "task": task.to_dict()}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to complete task: {str(e)}")
    finally:
        close_db(db)

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    """Delete a task"""
    db = get_db()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
        
        db.delete(task)
        db.commit()
        return {"message": "Task deleted", "id": task_id}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete task: {str(e)}")
    finally:
        close_db(db)

# ============ WEATHER ENDPOINTS ============

@app.get("/weather")
def get_weather(city: str):
    """Get current weather for a city"""
    if not city:
        raise HTTPException(status_code=400, detail="City parameter is required")
    
    weather_data = WeatherProvider.get_weather(city)
    
    if 'error' in weather_data:
        raise HTTPException(status_code=400, detail=weather_data['error'])
    
    return weather_data

# ============ UTILITY ENDPOINTS ============

@app.get("/")
def root():
    """Root endpoint with API information"""
    return {
        "name": "Daily Planner API",
        "version": "1.0.0",
        "endpoints": {
            "tasks": {
                "POST /tasks": "Add a new task",
                "GET /tasks": "List all tasks",
                "POST /tasks/{id}/complete": "Complete a task",
                "DELETE /tasks/{id}": "Delete a task"
            },
            "weather": {
                "GET /weather?city={city}": "Get weather for a city"
            }
        },
        "docs": "/docs"
    }

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
