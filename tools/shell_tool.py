"""
Shell Tool - Execute shell commands and scripts
"""

import subprocess
import os
from typing import Dict, Any, List
from loguru import logger
import shlex


class ShellTool:
    """
    Executes shell commands safely
    """
    
    description = "Execute shell commands and scripts"
    
    def __init__(self):
        self.timeout = 60  # Default timeout in seconds
    
    async def initialize(self):
        """Initialize shell tool"""
        logger.info("Shell Tool initialized")
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute shell command"""
        
        command = parameters.get("command", "")
        context = parameters.get("context", {})
        
        if not command:
            return {
                "success": False,
                "error": "No command specified"
            }
        
        # Security check - prevent dangerous commands
        if self._is_dangerous_command(command):
            return {
                "success": False,
                "error": "Command blocked for security reasons",
                "command": command
            }
        
        try:
            # Handle specific command types
            if command == "check_installed":
                return await self._check_installed(context)
            elif command == "install_dependencies":
                return await self._install_dependencies(context)
            elif command == "verify_install":
                return await self._verify_install(context)
            elif command == "read_logs":
                return await self._read_logs(context)
            elif command == "check logs":
                return await self._check_logs(context)
            else:
                return await self._execute_command(command, context)
        
        except Exception as e:
            logger.error(f"Shell execution error: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _execute_command(self, command: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a shell command"""
        
        cwd = context.get("cwd", os.getcwd())
        timeout = context.get("timeout", self.timeout)
        shell = context.get("shell", True)
        
        try:
            logger.info(f"Executing command: {command}")
            
            result = subprocess.run(
                command,
                shell=shell,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode,
                "command": command
            }
        
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": f"Command timed out after {timeout} seconds",
                "command": command
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "command": command
            }
    
    async def _check_installed(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Check if tools/packages are installed"""
        
        tools = context.get("tools", ["python", "node", "docker", "kubectl"])
        
        installed = {}
        for tool in tools:
            result = await self._execute_command(f"which {tool}", {})
            installed[tool] = result.get("success", False)
        
        return {
            "success": True,
            "installed": installed
        }
    
    async def _install_dependencies(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Install dependencies"""
        
        package_manager = context.get("package_manager", "auto")
        packages = context.get("packages", [])
        
        if package_manager == "auto":
            # Detect package manager
            if os.path.exists("package.json"):
                package_manager = "npm"
            elif os.path.exists("requirements.txt"):
                package_manager = "pip"
            elif os.path.exists("pom.xml"):
                package_manager = "maven"
            else:
                package_manager = "pip"
        
        # Build install command
        if package_manager == "pip":
            command = "pip install -r requirements.txt" if not packages else f"pip install {' '.join(packages)}"
        elif package_manager == "npm":
            command = "npm install" if not packages else f"npm install {' '.join(packages)}"
        elif package_manager == "yarn":
            command = "yarn install" if not packages else f"yarn add {' '.join(packages)}"
        else:
            return {
                "success": False,
                "error": f"Unsupported package manager: {package_manager}"
            }
        
        return await self._execute_command(command, context)
    
    async def _verify_install(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Verify installation"""
        
        tool = context.get("tool", "python")
        
        # Try to run version command
        version_commands = {
            "python": "python --version",
            "node": "node --version",
            "docker": "docker --version",
            "kubectl": "kubectl version --client",
            "git": "git --version"
        }
        
        command = version_commands.get(tool, f"{tool} --version")
        
        result = await self._execute_command(command, {})
        
        if result.get("success"):
            return {
                "success": True,
                "message": f"{tool} is installed",
                "version": result.get("stdout", "").strip()
            }
        else:
            return {
                "success": False,
                "message": f"{tool} is not installed or not in PATH"
            }
    
    async def _read_logs(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Read log files"""
        
        log_file = context.get("log_file", "/var/log/application.log")
        tail_lines = context.get("tail_lines", 100)
        
        if not os.path.exists(log_file):
            return {
                "success": False,
                "error": f"Log file not found: {log_file}"
            }
        
        command = f"tail -n {tail_lines} {log_file}"
        return await self._execute_command(command, {})
    
    async def _check_logs(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Check system logs"""
        
        # Try common log locations
        log_locations = [
            "/var/log/syslog",
            "/var/log/messages",
            "/var/log/application.log",
            "logs/application.log"
        ]
        
        found_logs = []
        
        for log_file in log_locations:
            if os.path.exists(log_file):
                result = await self._read_logs({"log_file": log_file, "tail_lines": 50})
                if result.get("success"):
                    found_logs.append({
                        "file": log_file,
                        "content": result.get("stdout", "")
                    })
        
        if found_logs:
            return {
                "success": True,
                "logs": found_logs
            }
        else:
            return {
                "success": False,
                "error": "No log files found"
            }
    
    def _is_dangerous_command(self, command: str) -> bool:
        """Check if command is potentially dangerous"""
        
        dangerous_patterns = [
            "rm -rf /",
            "mkfs",
            "dd if=",
            "> /dev/sda",
            "fork bomb",
            ":(){ :|:& };:",
            "chmod -R 777 /",
            "chown -R"
        ]
        
        command_lower = command.lower()
        
        for pattern in dangerous_patterns:
            if pattern.lower() in command_lower:
                logger.warning(f"Blocked dangerous command: {command}")
                return True
        
        return False
    
    def get_capabilities(self) -> List[str]:
        """Get tool capabilities"""
        return [
            "execute_command",
            "check_installed",
            "install_dependencies",
            "verify_install",
            "read_logs",
            "check_logs"
        ]
