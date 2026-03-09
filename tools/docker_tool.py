"""
Docker Tool - Docker container and image management
"""

from typing import Dict, Any, List
from loguru import logger

try:
    import docker
    DOCKER_AVAILABLE = True
except ImportError:
    DOCKER_AVAILABLE = False


class DockerTool:
    """
    Handles Docker operations
    """
    
    description = "Docker container and image management (build, run, stop, logs)"
    
    def __init__(self):
        self.client = None
    
    async def initialize(self):
        """Initialize Docker client"""
        if DOCKER_AVAILABLE:
            try:
                self.client = docker.from_env()
                logger.info("Docker Tool initialized")
            except Exception as e:
                logger.warning(f"Docker daemon not available: {e}")
                self.client = None
        else:
            logger.warning("Docker library not available")
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Docker command"""
        
        action = parameters.get("action", "ps")
        
        try:
            if action == "ps":
                return await self.list_containers(parameters)
            elif action == "images":
                return await self.list_images(parameters)
            elif action == "build":
                return await self.build_image(parameters)
            elif action == "run":
                return await self.run_container(parameters)
            elif action == "stop":
                return await self.stop_container(parameters)
            elif action == "logs":
                return await self.get_logs(parameters)
            elif action == "push":
                return await self.push_image(parameters)
            elif action == "pull":
                return await self.pull_image(parameters)
            elif action == "rm":
                return await self.remove_container(parameters)
            else:
                return {
                    "success": False,
                    "error": f"Unknown action: {action}"
                }
        
        except Exception as e:
            logger.error(f"Docker error: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def list_containers(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """List Docker containers"""
        
        if not self.client:
            return self._fallback_docker("ps")
        
        try:
            all_containers = parameters.get("all", False)
            containers = self.client.containers.list(all=all_containers)
            
            container_list = []
            for container in containers:
                container_list.append({
                    "id": container.short_id,
                    "name": container.name,
                    "image": container.image.tags[0] if container.image.tags else "unknown",
                    "status": container.status,
                    "ports": container.ports
                })
            
            return {
                "success": True,
                "containers": container_list,
                "count": len(container_list)
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def list_images(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """List Docker images"""
        
        if not self.client:
            return self._fallback_docker("images")
        
        try:
            images = self.client.images.list()
            
            image_list = []
            for image in images:
                image_list.append({
                    "id": image.short_id,
                    "tags": image.tags,
                    "size": f"{image.attrs['Size'] / 1024 / 1024:.1f} MB"
                })
            
            return {
                "success": True,
                "images": image_list,
                "count": len(image_list)
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def build_image(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Build Docker image"""
        
        if not self.client:
            return self._fallback_docker("build")
        
        path = parameters.get("path", ".")
        tag = parameters.get("tag", "myapp:latest")
        dockerfile = parameters.get("dockerfile", "Dockerfile")
        
        try:
            image, build_logs = self.client.images.build(
                path=path,
                tag=tag,
                dockerfile=dockerfile,
                rm=True
            )
            
            # Collect build output
            logs = []
            for log in build_logs:
                if 'stream' in log:
                    logs.append(log['stream'].strip())
            
            return {
                "success": True,
                "message": f"Built image: {tag}",
                "image_id": image.short_id,
                "logs": logs[-10:]  # Last 10 lines
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def run_container(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Run Docker container"""
        
        if not self.client:
            return self._fallback_docker("run")
        
        image = parameters.get("image")
        name = parameters.get("name")
        ports = parameters.get("ports", {})
        environment = parameters.get("environment", {})
        detach = parameters.get("detach", True)
        
        if not image:
            return {"success": False, "error": "Image name required"}
        
        try:
            container = self.client.containers.run(
                image=image,
                name=name,
                ports=ports,
                environment=environment,
                detach=detach
            )
            
            return {
                "success": True,
                "message": f"Started container: {name or container.short_id}",
                "container_id": container.short_id,
                "status": container.status
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def stop_container(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Stop Docker container"""
        
        if not self.client:
            return self._fallback_docker("stop")
        
        container_id = parameters.get("container_id")
        
        if not container_id:
            return {"success": False, "error": "Container ID required"}
        
        try:
            container = self.client.containers.get(container_id)
            container.stop()
            
            return {
                "success": True,
                "message": f"Stopped container: {container_id}"
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_logs(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Get container logs"""
        
        if not self.client:
            return self._fallback_docker("logs")
        
        container_id = parameters.get("container_id")
        tail = parameters.get("tail", 100)
        
        if not container_id:
            return {"success": False, "error": "Container ID required"}
        
        try:
            container = self.client.containers.get(container_id)
            logs = container.logs(tail=tail).decode('utf-8')
            
            return {
                "success": True,
                "logs": logs,
                "container_id": container_id
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def push_image(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Push image to registry"""
        
        if not self.client:
            return self._fallback_docker("push")
        
        repository = parameters.get("repository")
        tag = parameters.get("tag", "latest")
        
        if not repository:
            return {"success": False, "error": "Repository name required"}
        
        try:
            for line in self.client.images.push(repository, tag=tag, stream=True, decode=True):
                logger.debug(line)
            
            return {
                "success": True,
                "message": f"Pushed {repository}:{tag}"
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def pull_image(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Pull image from registry"""
        
        if not self.client:
            return self._fallback_docker("pull")
        
        repository = parameters.get("repository")
        tag = parameters.get("tag", "latest")
        
        if not repository:
            return {"success": False, "error": "Repository name required"}
        
        try:
            image = self.client.images.pull(repository, tag=tag)
            
            return {
                "success": True,
                "message": f"Pulled {repository}:{tag}",
                "image_id": image.short_id
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def remove_container(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Remove container"""
        
        if not self.client:
            return self._fallback_docker("rm")
        
        container_id = parameters.get("container_id")
        force = parameters.get("force", False)
        
        if not container_id:
            return {"success": False, "error": "Container ID required"}
        
        try:
            container = self.client.containers.get(container_id)
            container.remove(force=force)
            
            return {
                "success": True,
                "message": f"Removed container: {container_id}"
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _fallback_docker(self, command: str) -> Dict[str, Any]:
        """Fallback when Docker is not available"""
        return {
            "success": False,
            "error": "Docker not available. Ensure Docker daemon is running",
            "suggestion": f"To execute 'docker {command}', use the Shell tool instead"
        }
    
    def get_capabilities(self) -> List[str]:
        """Get tool capabilities"""
        return [
            "ps", "images", "build", "run",
            "stop", "logs", "push", "pull", "rm"
        ]
