"""
Tool Manager - Orchestrates and executes various engineering tools
"""

from typing import Dict, Any, List
from loguru import logger
import importlib
import os


class ToolManager:
    """
    Manages and executes various DevOps and engineering tools
    """
    
    def __init__(self):
        self.tools = {}
        self._initialized = False
    
    async def initialize(self):
        """Initialize all available tools"""
        logger.info("Initializing Tool Manager...")
        
        # Import and register tools
        await self._register_tools()
        
        self._initialized = True
        logger.info(f"Tool Manager initialized with {len(self.tools)} tools")
    
    def is_ready(self) -> bool:
        """Check if tool manager is ready"""
        return self._initialized
    
    async def _register_tools(self):
        """Register all available tools"""
        
        # Import tool modules
        try:
            from tools.git_tool import GitTool
            self.tools["git"] = GitTool()
        except Exception as e:
            logger.error(f"Failed to load Git tool: {e}")
        
        try:
            from tools.docker_tool import DockerTool
            self.tools["docker"] = DockerTool()
        except Exception as e:
            logger.error(f"Failed to load Docker tool: {e}")
        
        try:
            from tools.kubernetes_tool import KubernetesTool
            self.tools["kubernetes"] = KubernetesTool()
        except Exception as e:
            logger.error(f"Failed to load Kubernetes tool: {e}")
        
        try:
            from tools.shell_tool import ShellTool
            self.tools["shell"] = ShellTool()
        except Exception as e:
            logger.error(f"Failed to load Shell tool: {e}")
        
        try:
            from log_analyzer import LogAnalyzer
            self.tools["log_analyzer"] = LogAnalyzer()
        except Exception as e:
            logger.error(f"Failed to load Log Analyzer: {e}")
        
        # Initialize each tool
        for tool_name, tool in self.tools.items():
            try:
                if hasattr(tool, 'initialize'):
                    await tool.initialize()
                logger.debug(f"Initialized tool: {tool_name}")
            except Exception as e:
                logger.error(f"Failed to initialize {tool_name}: {e}")
    
    async def execute(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specific tool"""
        
        if tool_name not in self.tools:
            logger.error(f"Tool not found: {tool_name}")
            return {
                "success": False,
                "error": f"Tool '{tool_name}' not available"
            }
        
        tool = self.tools[tool_name]
        
        try:
            logger.info(f"Executing tool: {tool_name} with parameters: {parameters}")
            result = await tool.execute(parameters)
            return result
        
        except Exception as e:
            logger.error(f"Error executing {tool_name}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """List all available tools"""
        
        tool_list = []
        
        for tool_name, tool in self.tools.items():
            tool_info = {
                "name": tool_name,
                "description": getattr(tool, "description", "No description"),
                "available": True
            }
            
            if hasattr(tool, "get_capabilities"):
                tool_info["capabilities"] = tool.get_capabilities()
            
            tool_list.append(tool_info)
        
        return tool_list
    
    def get_tool(self, tool_name: str):
        """Get a specific tool"""
        return self.tools.get(tool_name)
    
    async def shutdown(self):
        """Shutdown all tools"""
        logger.info("Shutting down Tool Manager...")
        
        for tool_name, tool in self.tools.items():
            try:
                if hasattr(tool, 'shutdown'):
                    await tool.shutdown()
            except Exception as e:
                logger.error(f"Error shutting down {tool_name}: {e}")
