"""
AI Virtual Engineer - Main API Server
FastAPI backend that orchestrates the AI agent system
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import asyncio
import json
from datetime import datetime
from loguru import logger

from agent_engine import AgentEngine
from memory_manager import MemoryManager
from tool_manager import ToolManager

# Initialize FastAPI app
app = FastAPI(
    title="AI Virtual Engineer",
    description="Autonomous AI agent for software engineering and DevOps tasks",
    version="1.0.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
agent_engine = AgentEngine()
memory_manager = MemoryManager()
tool_manager = ToolManager()

# Active WebSocket connections
active_connections: List[WebSocket] = []

# Request/Response Models
class TaskRequest(BaseModel):
    task: str
    context: Optional[Dict[str, Any]] = {}
    priority: Optional[str] = "medium"

class TaskResponse(BaseModel):
    task_id: str
    status: str
    result: Optional[str] = None
    steps: List[Dict[str, Any]] = []
    timestamp: str

class ChatMessage(BaseModel):
    message: str
    session_id: Optional[str] = None

class MemoryQuery(BaseModel):
    query: str
    limit: int = 5


# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"New WebSocket connection. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Total: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting message: {e}")

manager = ConnectionManager()


# API Endpoints
@app.get("/")
async def root():
    return {
        "message": "AI Virtual Engineer API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "chat": "/api/chat",
            "task": "/api/task",
            "memory": "/api/memory",
            "tools": "/api/tools",
            "websocket": "/ws"
        }
    }


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "agent_engine": agent_engine.is_ready(),
            "memory_manager": memory_manager.is_ready(),
            "tool_manager": tool_manager.is_ready()
        }
    }


@app.post("/api/chat")
async def chat(message: ChatMessage):
    """
    Main chat endpoint for conversational interactions
    """
    try:
        logger.info(f"Received chat message: {message.message}")
        
        # Process message through agent engine
        response = await agent_engine.process_message(
            message=message.message,
            session_id=message.session_id or "default"
        )
        
        return {
            "success": True,
            "response": response["response"],
            "reasoning": response.get("reasoning", []),
            "actions_taken": response.get("actions", []),
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/task")
async def execute_task(task_request: TaskRequest):
    """
    Execute a complex engineering task
    """
    try:
        logger.info(f"Executing task: {task_request.task}")
        
        # Execute task through agent engine
        result = await agent_engine.execute_task(
            task=task_request.task,
            context=task_request.context,
            priority=task_request.priority
        )
        
        # Broadcast progress to WebSocket clients
        await manager.broadcast({
            "type": "task_update",
            "task_id": result["task_id"],
            "status": result["status"]
        })
        
        return TaskResponse(**result)
    
    except Exception as e:
        logger.error(f"Error executing task: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/task/{task_id}")
async def get_task_status(task_id: str):
    """Get status of a specific task"""
    try:
        status = await agent_engine.get_task_status(task_id)
        return status
    except Exception as e:
        logger.error(f"Error getting task status: {e}")
        raise HTTPException(status_code=404, detail="Task not found")


@app.post("/api/memory/search")
async def search_memory(query: MemoryQuery):
    """
    Search the agent's long-term memory
    """
    try:
        results = await memory_manager.search(
            query=query.query,
            limit=query.limit
        )
        
        return {
            "success": True,
            "query": query.query,
            "results": results,
            "count": len(results)
        }
    
    except Exception as e:
        logger.error(f"Error searching memory: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/memory/recent")
async def get_recent_memories(limit: int = 10):
    """Get recent memories"""
    try:
        memories = await memory_manager.get_recent(limit=limit)
        return {
            "success": True,
            "memories": memories,
            "count": len(memories)
        }
    except Exception as e:
        logger.error(f"Error retrieving recent memories: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tools")
async def list_tools():
    """List all available tools"""
    return {
        "success": True,
        "tools": tool_manager.list_tools()
    }


@app.post("/api/tools/execute")
async def execute_tool(tool_name: str, parameters: Dict[str, Any]):
    """Execute a specific tool"""
    try:
        result = await tool_manager.execute(tool_name, parameters)
        return {
            "success": True,
            "tool": tool_name,
            "result": result
        }
    except Exception as e:
        logger.error(f"Error executing tool: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analytics")
async def get_analytics():
    """Get system analytics and statistics"""
    try:
        stats = await agent_engine.get_analytics()
        return stats
    except Exception as e:
        logger.error(f"Error retrieving analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time communication
    """
    await manager.connect(websocket)
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            logger.info(f"WebSocket message received: {message_data}")
            
            # Process based on message type
            if message_data.get("type") == "chat":
                response = await agent_engine.process_message(
                    message=message_data.get("message", ""),
                    session_id=message_data.get("session_id", "default")
                )
                
                await websocket.send_json({
                    "type": "response",
                    "data": response
                })
            
            elif message_data.get("type") == "task":
                # Start task execution
                task_id = message_data.get("task_id")
                await websocket.send_json({
                    "type": "task_started",
                    "task_id": task_id
                })
                
                # Execute task with streaming updates
                async for update in agent_engine.execute_task_stream(
                    task=message_data.get("task"),
                    context=message_data.get("context", {})
                ):
                    await websocket.send_json({
                        "type": "task_update",
                        "task_id": task_id,
                        "update": update
                    })
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("WebSocket client disconnected")
    
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize components on startup"""
    logger.info("Starting AI Virtual Engineer...")
    
    try:
        await agent_engine.initialize()
        await memory_manager.initialize()
        await tool_manager.initialize()
        
        logger.info("AI Virtual Engineer started successfully!")
    
    except Exception as e:
        logger.error(f"Failed to start: {e}")
        raise


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down AI Virtual Engineer...")
    
    await agent_engine.shutdown()
    await memory_manager.shutdown()
    await tool_manager.shutdown()


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
