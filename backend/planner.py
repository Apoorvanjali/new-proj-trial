"""
Task Planner - Breaks down complex tasks into executable steps
"""

from typing import Dict, Any, List
from loguru import logger
import json


class TaskPlanner:
    """
    Creates execution plans for complex engineering tasks
    """
    
    def __init__(self):
        self._initialized = False
        self.plan_templates = self._load_plan_templates()
    
    async def initialize(self):
        """Initialize planner"""
        logger.info("Initializing Task Planner...")
        self._initialized = True
    
    async def create_plan(
        self,
        task: str,
        reasoning: str = ""
    ) -> Dict[str, Any]:
        """Create a simple execution plan"""
        
        # Analyze task type
        task_type = self._classify_task(task)
        
        # Get template or create custom plan
        if task_type in self.plan_templates:
            plan = self._apply_template(task_type, task)
        else:
            plan = self._create_custom_plan(task, reasoning)
        
        return plan
    
    async def create_detailed_plan(
        self,
        task: str,
        context: Dict[str, Any] = None,
        similar_tasks: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Create a detailed execution plan with context"""
        
        logger.info(f"Creating detailed plan for: {task}")
        
        # Classify task
        task_type = self._classify_task(task)
        
        # Build plan steps
        steps = []
        
        if "debug" in task.lower() or "error" in task.lower():
            steps = self._create_debug_plan(task, context)
        
        elif "deploy" in task.lower():
            steps = self._create_deployment_plan(task, context)
        
        elif "install" in task.lower() or "dependency" in task.lower():
            steps = self._create_install_plan(task, context)
        
        elif "log" in task.lower() or "analyze" in task.lower():
            steps = self._create_log_analysis_plan(task, context)
        
        elif "git" in task.lower() or "commit" in task.lower() or "push" in task.lower():
            steps = self._create_git_plan(task, context)
        
        elif "docker" in task.lower() or "container" in task.lower():
            steps = self._create_docker_plan(task, context)
        
        elif "kubernetes" in task.lower() or "k8s" in task.lower() or "pod" in task.lower():
            steps = self._create_kubernetes_plan(task, context)
        
        else:
            steps = self._create_generic_plan(task, context)
        
        plan = {
            "task": task,
            "type": task_type,
            "steps": steps,
            "estimated_duration": self._estimate_duration(steps),
            "prerequisites": self._identify_prerequisites(task),
            "similar_solutions": similar_tasks or []
        }
        
        return plan
    
    def _classify_task(self, task: str) -> str:
        """Classify task type"""
        task_lower = task.lower()
        
        if "debug" in task_lower or "error" in task_lower or "fix" in task_lower:
            return "debugging"
        elif "deploy" in task_lower:
            return "deployment"
        elif "install" in task_lower:
            return "installation"
        elif "analyze" in task_lower or "log" in task_lower:
            return "analysis"
        elif "git" in task_lower:
            return "git_operation"
        elif "docker" in task_lower:
            return "docker_operation"
        elif "kubernetes" in task_lower or "k8s" in task_lower:
            return "kubernetes_operation"
        elif "monitor" in task_lower:
            return "monitoring"
        else:
            return "general"
    
    def _create_debug_plan(self, task: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create debugging plan"""
        return [
            {
                "description": "Analyze error message and stack trace",
                "tool": "log_analyzer",
                "parameters": {"task": "analyze_error", "context": context}
            },
            {
                "description": "Check system logs for related errors",
                "tool": "shell",
                "parameters": {"command": "check logs"}
            },
            {
                "description": "Identify root cause",
                "tool": "log_analyzer",
                "parameters": {"task": "identify_root_cause"}
            },
            {
                "description": "Suggest fix based on error pattern",
                "tool": "log_analyzer",
                "parameters": {"task": "suggest_fix"}
            }
        ]
    
    def _create_deployment_plan(self, task: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create deployment plan"""
        return [
            {
                "description": "Check current deployment status",
                "tool": "kubernetes",
                "parameters": {"action": "get_pods"}
            },
            {
                "description": "Build Docker image",
                "tool": "docker",
                "parameters": {"action": "build", "context": context}
            },
            {
                "description": "Push image to registry",
                "tool": "docker",
                "parameters": {"action": "push"}
            },
            {
                "description": "Apply Kubernetes manifests",
                "tool": "kubernetes",
                "parameters": {"action": "apply", "manifest": "deployment.yaml"}
            },
            {
                "description": "Verify deployment",
                "tool": "kubernetes",
                "parameters": {"action": "get_pods"}
            }
        ]
    
    def _create_install_plan(self, task: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create installation plan"""
        return [
            {
                "description": "Check if dependencies are already installed",
                "tool": "shell",
                "parameters": {"command": "check_installed"}
            },
            {
                "description": "Install missing dependencies",
                "tool": "shell",
                "parameters": {"command": "install_dependencies", "context": context}
            },
            {
                "description": "Verify installation",
                "tool": "shell",
                "parameters": {"command": "verify_install"}
            }
        ]
    
    def _create_log_analysis_plan(self, task: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create log analysis plan"""
        return [
            {
                "description": "Read application logs",
                "tool": "shell",
                "parameters": {"command": "read_logs", "context": context}
            },
            {
                "description": "Analyze log patterns",
                "tool": "log_analyzer",
                "parameters": {"task": "analyze_patterns"}
            },
            {
                "description": "Detect anomalies and errors",
                "tool": "log_analyzer",
                "parameters": {"task": "detect_anomalies"}
            },
            {
                "description": "Generate analysis report",
                "tool": "log_analyzer",
                "parameters": {"task": "generate_report"}
            }
        ]
    
    def _create_git_plan(self, task: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create Git operation plan"""
        steps = []
        
        if "commit" in task.lower():
            steps.extend([
                {
                    "description": "Check git status",
                    "tool": "git",
                    "parameters": {"action": "status"}
                },
                {
                    "description": "Add changes",
                    "tool": "git",
                    "parameters": {"action": "add", "files": context.get("files", ".")}
                },
                {
                    "description": "Commit changes",
                    "tool": "git",
                    "parameters": {"action": "commit", "message": context.get("message", "Auto commit")}
                }
            ])
        
        if "push" in task.lower():
            steps.append({
                "description": "Push to remote",
                "tool": "git",
                "parameters": {"action": "push"}
            })
        
        if "pull" in task.lower():
            steps.append({
                "description": "Pull from remote",
                "tool": "git",
                "parameters": {"action": "pull"}
            })
        
        return steps
    
    def _create_docker_plan(self, task: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create Docker operation plan"""
        return [
            {
                "description": "Check Docker status",
                "tool": "docker",
                "parameters": {"action": "ps"}
            },
            {
                "description": "Execute Docker command",
                "tool": "docker",
                "parameters": {"action": context.get("action", "ps"), "context": context}
            }
        ]
    
    def _create_kubernetes_plan(self, task: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create Kubernetes operation plan"""
        return [
            {
                "description": "Get cluster info",
                "tool": "kubernetes",
                "parameters": {"action": "cluster_info"}
            },
            {
                "description": "List pods",
                "tool": "kubernetes",
                "parameters": {"action": "get_pods", "namespace": context.get("namespace", "default")}
            },
            {
                "description": "Analyze pod status",
                "tool": "kubernetes",
                "parameters": {"action": "describe_pod", "context": context}
            }
        ]
    
    def _create_generic_plan(self, task: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create generic plan"""
        return [
            {
                "description": f"Execute task: {task}",
                "tool": "shell",
                "parameters": {"command": task, "context": context}
            }
        ]
    
    def _create_custom_plan(self, task: str, reasoning: str) -> Dict[str, Any]:
        """Create custom plan based on reasoning"""
        return {
            "task": task,
            "type": "custom",
            "steps": [
                {
                    "description": f"Execute: {task}",
                    "tool": "shell",
                    "parameters": {"command": task}
                }
            ]
        }
    
    def _apply_template(self, task_type: str, task: str) -> Dict[str, Any]:
        """Apply plan template"""
        template = self.plan_templates.get(task_type, {})
        
        return {
            "task": task,
            "type": task_type,
            "steps": template.get("steps", [])
        }
    
    def _load_plan_templates(self) -> Dict[str, Any]:
        """Load pre-defined plan templates"""
        return {
            "debugging": {
                "steps": [
                    {"description": "Analyze error", "tool": "log_analyzer"},
                    {"description": "Identify cause", "tool": "log_analyzer"},
                    {"description": "Suggest fix", "tool": "log_analyzer"}
                ]
            },
            "deployment": {
                "steps": [
                    {"description": "Build", "tool": "docker"},
                    {"description": "Test", "tool": "shell"},
                    {"description": "Deploy", "tool": "kubernetes"}
                ]
            }
        }
    
    def _estimate_duration(self, steps: List[Dict[str, Any]]) -> str:
        """Estimate plan duration"""
        num_steps = len(steps)
        
        if num_steps <= 2:
            return "1-2 minutes"
        elif num_steps <= 5:
            return "3-5 minutes"
        else:
            return "5-10 minutes"
    
    def _identify_prerequisites(self, task: str) -> List[str]:
        """Identify task prerequisites"""
        prerequisites = []
        
        if "docker" in task.lower():
            prerequisites.append("Docker daemon running")
        
        if "kubernetes" in task.lower() or "k8s" in task.lower():
            prerequisites.append("Kubernetes cluster access")
            prerequisites.append("kubectl configured")
        
        if "git" in task.lower():
            prerequisites.append("Git repository initialized")
        
        return prerequisites
