"""
Agent Engine - Core AI reasoning and orchestration
Implements the consciousness/reasoning layer of the AI Virtual Engineer
"""

import asyncio
import uuid
from typing import Dict, Any, List, Optional, AsyncIterator
from datetime import datetime
from loguru import logger

from llm_interface import LLMInterface
from planner import TaskPlanner
from memory_manager import MemoryManager
from tool_manager import ToolManager


class AgentEngine:
    """
    Main agent engine that orchestrates reasoning, planning, and execution
    """
    
    def __init__(self):
        self.llm = LLMInterface()
        self.planner = TaskPlanner()
        self.memory = MemoryManager()
        self.tools = ToolManager()
        
        self.active_tasks: Dict[str, Dict[str, Any]] = {}
        self.sessions: Dict[str, List[Dict[str, Any]]] = {}
        self._initialized = False
    
    async def initialize(self):
        """Initialize all components"""
        logger.info("Initializing Agent Engine...")
        
        await self.llm.initialize()
        await self.planner.initialize()
        await self.memory.initialize()
        await self.tools.initialize()
        
        self._initialized = True
        logger.info("Agent Engine initialized successfully")
    
    def is_ready(self) -> bool:
        """Check if agent is ready"""
        return self._initialized
    
    async def process_message(
        self, 
        message: str, 
        session_id: str = "default"
    ) -> Dict[str, Any]:
        """
        Process a message from the user
        
        Workflow:
        1. Retrieve session context
        2. Search long-term memory for relevant information
        3. Generate reasoning and plan
        4. Execute actions if needed
        5. Update memory
        6. Return response
        """
        logger.info(f"Processing message in session {session_id}: {message}")
        
        # Step 1: Get session context (short-term memory)
        session_context = self._get_session_context(session_id)
        
        # Step 2: Search long-term memory for relevant information
        memory_results = await self.memory.search(message, limit=5)
        
        # Step 3: Build context for LLM
        context = self._build_context(
            message=message,
            session_context=session_context,
            memory_results=memory_results
        )
        
        # Step 4: Get LLM reasoning and plan
        reasoning_result = await self.llm.reason(
            message=message,
            context=context
        )
        
        # Step 5: Determine if action is needed
        actions_taken = []
        if reasoning_result.get("requires_action"):
            # Execute plan
            plan = await self.planner.create_plan(
                task=message,
                reasoning=reasoning_result.get("reasoning", "")
            )
            
            execution_result = await self._execute_plan(plan)
            actions_taken = execution_result.get("actions", [])
        
        # Step 6: Generate final response
        response_text = await self.llm.generate_response(
            message=message,
            reasoning=reasoning_result.get("reasoning", ""),
            actions=actions_taken,
            context=context
        )
        
        # Step 7: Update memory
        await self._update_memory(
            message=message,
            response=response_text,
            actions=actions_taken,
            reasoning=reasoning_result.get("reasoning", "")
        )
        
        # Step 8: Update session context
        self._update_session(session_id, message, response_text)
        
        return {
            "response": response_text,
            "reasoning": reasoning_result.get("reasoning_steps", []),
            "actions": actions_taken,
            "session_id": session_id
        }
    
    async def execute_task(
        self,
        task: str,
        context: Dict[str, Any] = None,
        priority: str = "medium"
    ) -> Dict[str, Any]:
        """
        Execute a complex engineering task
        
        Workflow:
        1. Create task ID and initialize tracking
        2. Search memory for similar tasks
        3. Create execution plan
        4. Execute plan step by step
        5. Store results in memory
        6. Return comprehensive results
        """
        task_id = str(uuid.uuid4())
        logger.info(f"Executing task {task_id}: {task}")
        
        # Initialize task tracking
        self.active_tasks[task_id] = {
            "task": task,
            "status": "planning",
            "created_at": datetime.now().isoformat(),
            "priority": priority,
            "steps": [],
            "context": context or {}
        }
        
        try:
            # Step 1: Search memory for similar tasks
            similar_tasks = await self.memory.search(
                f"task: {task}",
                limit=3
            )
            
            # Step 2: Create detailed plan
            self.active_tasks[task_id]["status"] = "planning"
            plan = await self.planner.create_detailed_plan(
                task=task,
                context=context,
                similar_tasks=similar_tasks
            )
            
            self.active_tasks[task_id]["plan"] = plan
            self.active_tasks[task_id]["steps"] = plan.get("steps", [])
            
            # Step 3: Execute plan
            self.active_tasks[task_id]["status"] = "executing"
            execution_result = await self._execute_plan(plan, task_id)
            
            # Step 4: Analyze results
            self.active_tasks[task_id]["status"] = "analyzing"
            analysis = await self.llm.analyze_results(
                task=task,
                execution_result=execution_result
            )
            
            # Step 5: Store in long-term memory
            await self.memory.store({
                "type": "task_execution",
                "task": task,
                "plan": plan,
                "result": execution_result,
                "analysis": analysis,
                "timestamp": datetime.now().isoformat()
            })
            
            # Step 6: Mark as completed
            self.active_tasks[task_id]["status"] = "completed"
            self.active_tasks[task_id]["result"] = execution_result
            self.active_tasks[task_id]["analysis"] = analysis
            self.active_tasks[task_id]["completed_at"] = datetime.now().isoformat()
            
            return {
                "task_id": task_id,
                "status": "completed",
                "result": execution_result.get("summary", ""),
                "steps": self.active_tasks[task_id]["steps"],
                "timestamp": datetime.now().isoformat(),
                "analysis": analysis
            }
        
        except Exception as e:
            logger.error(f"Error executing task {task_id}: {e}")
            self.active_tasks[task_id]["status"] = "failed"
            self.active_tasks[task_id]["error"] = str(e)
            
            return {
                "task_id": task_id,
                "status": "failed",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def execute_task_stream(
        self,
        task: str,
        context: Dict[str, Any] = None
    ) -> AsyncIterator[Dict[str, Any]]:
        """
        Execute task with streaming updates
        """
        task_id = str(uuid.uuid4())
        
        yield {"status": "started", "task_id": task_id}
        
        # Create plan
        plan = await self.planner.create_detailed_plan(task, context)
        yield {"status": "planned", "plan": plan}
        
        # Execute each step
        for step in plan.get("steps", []):
            yield {"status": "executing_step", "step": step}
            
            result = await self.tools.execute(
                step["tool"],
                step["parameters"]
            )
            
            yield {"status": "step_completed", "step": step, "result": result}
        
        yield {"status": "completed"}
    
    async def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """Get current status of a task"""
        if task_id not in self.active_tasks:
            raise ValueError(f"Task {task_id} not found")
        
        return self.active_tasks[task_id]
    
    async def get_analytics(self) -> Dict[str, Any]:
        """Get system analytics"""
        return {
            "total_tasks": len(self.active_tasks),
            "active_sessions": len(self.sessions),
            "memory_size": await self.memory.get_size(),
            "tools_available": len(self.tools.list_tools()),
            "tasks_by_status": self._count_tasks_by_status()
        }
    
    def _get_session_context(self, session_id: str) -> List[Dict[str, Any]]:
        """Get session context (short-term memory)"""
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        
        # Return last 10 messages
        return self.sessions[session_id][-10:]
    
    def _update_session(self, session_id: str, message: str, response: str):
        """Update session with new message"""
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        
        self.sessions[session_id].append({
            "timestamp": datetime.now().isoformat(),
            "message": message,
            "response": response
        })
        
        # Keep only last 50 messages
        if len(self.sessions[session_id]) > 50:
            self.sessions[session_id] = self.sessions[session_id][-50:]
    
    def _build_context(
        self,
        message: str,
        session_context: List[Dict[str, Any]],
        memory_results: List[Dict[str, Any]]
    ) -> str:
        """Build context string for LLM"""
        context_parts = []
        
        # Add session history
        if session_context:
            context_parts.append("## Recent Conversation:")
            for msg in session_context[-5:]:
                context_parts.append(f"User: {msg.get('message', '')}")
                context_parts.append(f"Assistant: {msg.get('response', '')}")
        
        # Add relevant memories
        if memory_results:
            context_parts.append("\n## Relevant Past Knowledge:")
            for memory in memory_results:
                context_parts.append(f"- {memory.get('content', '')}")
        
        return "\n".join(context_parts)
    
    async def _execute_plan(
        self,
        plan: Dict[str, Any],
        task_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Execute a plan step by step"""
        results = []
        
        for step in plan.get("steps", []):
            logger.info(f"Executing step: {step.get('description', '')}")
            
            try:
                # Execute tool
                result = await self.tools.execute(
                    step.get("tool"),
                    step.get("parameters", {})
                )
                
                results.append({
                    "step": step.get("description"),
                    "tool": step.get("tool"),
                    "status": "success",
                    "result": result
                })
                
                # Update task if tracking
                if task_id and task_id in self.active_tasks:
                    self.active_tasks[task_id]["steps"].append({
                        "description": step.get("description"),
                        "status": "completed",
                        "timestamp": datetime.now().isoformat()
                    })
            
            except Exception as e:
                logger.error(f"Error executing step: {e}")
                results.append({
                    "step": step.get("description"),
                    "tool": step.get("tool"),
                    "status": "error",
                    "error": str(e)
                })
                
                if task_id and task_id in self.active_tasks:
                    self.active_tasks[task_id]["steps"].append({
                        "description": step.get("description"),
                        "status": "failed",
                        "error": str(e),
                        "timestamp": datetime.now().isoformat()
                    })
        
        return {
            "actions": results,
            "summary": self._summarize_results(results)
        }
    
    def _summarize_results(self, results: List[Dict[str, Any]]) -> str:
        """Summarize execution results"""
        total = len(results)
        successful = sum(1 for r in results if r.get("status") == "success")
        failed = total - successful
        
        summary = f"Executed {total} steps: {successful} successful, {failed} failed."
        return summary
    
    async def _update_memory(
        self,
        message: str,
        response: str,
        actions: List[Dict[str, Any]],
        reasoning: str
    ):
        """Update long-term memory"""
        await self.memory.store({
            "type": "conversation",
            "message": message,
            "response": response,
            "actions": actions,
            "reasoning": reasoning,
            "timestamp": datetime.now().isoformat()
        })
    
    def _count_tasks_by_status(self) -> Dict[str, int]:
        """Count tasks by status"""
        status_counts = {}
        for task in self.active_tasks.values():
            status = task.get("status", "unknown")
            status_counts[status] = status_counts.get(status, 0) + 1
        return status_counts
    
    async def shutdown(self):
        """Shutdown agent engine"""
        logger.info("Shutting down Agent Engine...")
        await self.memory.shutdown()
        await self.tools.shutdown()
