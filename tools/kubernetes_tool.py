"""
Kubernetes Tool - Kubernetes cluster and pod management
"""

from typing import Dict, Any, List
from loguru import logger

try:
    from kubernetes import client, config
    from kubernetes.client.rest import ApiException
    K8S_AVAILABLE = True
except ImportError:
    K8S_AVAILABLE = False


class KubernetesTool:
    """
    Handles Kubernetes operations
    """
    
    description = "Kubernetes cluster management (pods, deployments, services)"
    
    def __init__(self):
        self.v1 = None
        self.apps_v1 = None
    
    async def initialize(self):
        """Initialize Kubernetes client"""
        if K8S_AVAILABLE:
            try:
                # Try to load kubeconfig
                try:
                    config.load_kube_config()
                except:
                    # Try in-cluster config
                    config.load_incluster_config()
                
                self.v1 = client.CoreV1Api()
                self.apps_v1 = client.AppsV1Api()
                logger.info("Kubernetes Tool initialized")
            except Exception as e:
                logger.warning(f"Kubernetes not available: {e}")
                self.v1 = None
        else:
            logger.warning("Kubernetes library not available")
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Kubernetes command"""
        
        action = parameters.get("action", "get_pods")
        
        try:
            if action == "get_pods":
                return await self.get_pods(parameters)
            elif action == "describe_pod":
                return await self.describe_pod(parameters)
            elif action == "get_deployments":
                return await self.get_deployments(parameters)
            elif action == "get_services":
                return await self.get_services(parameters)
            elif action == "get_nodes":
                return await self.get_nodes(parameters)
            elif action == "apply":
                return await self.apply_manifest(parameters)
            elif action == "delete":
                return await self.delete_resource(parameters)
            elif action == "scale":
                return await self.scale_deployment(parameters)
            elif action == "cluster_info":
                return await self.get_cluster_info(parameters)
            elif action == "logs":
                return await self.get_pod_logs(parameters)
            else:
                return {
                    "success": False,
                    "error": f"Unknown action: {action}"
                }
        
        except Exception as e:
            logger.error(f"Kubernetes error: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_pods(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """List pods in namespace"""
        
        if not self.v1:
            return self._fallback_k8s("get pods")
        
        namespace = parameters.get("namespace", "default")
        
        try:
            pods = self.v1.list_namespaced_pod(namespace)
            
            pod_list = []
            for pod in pods.items:
                pod_list.append({
                    "name": pod.metadata.name,
                    "namespace": pod.metadata.namespace,
                    "status": pod.status.phase,
                    "ip": pod.status.pod_ip,
                    "node": pod.spec.node_name,
                    "containers": [c.name for c in pod.spec.containers],
                    "ready": self._check_pod_ready(pod)
                })
            
            return {
                "success": True,
                "pods": pod_list,
                "count": len(pod_list),
                "namespace": namespace
            }
        
        except ApiException as e:
            return {"success": False, "error": f"API error: {e.reason}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def describe_pod(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Get detailed pod information"""
        
        if not self.v1:
            return self._fallback_k8s("describe pod")
        
        pod_name = parameters.get("pod_name")
        namespace = parameters.get("namespace", "default")
        
        if not pod_name:
            return {"success": False, "error": "Pod name required"}
        
        try:
            pod = self.v1.read_namespaced_pod(pod_name, namespace)
            
            pod_info = {
                "name": pod.metadata.name,
                "namespace": pod.metadata.namespace,
                "status": pod.status.phase,
                "ip": pod.status.pod_ip,
                "node": pod.spec.node_name,
                "start_time": pod.status.start_time.isoformat() if pod.status.start_time else None,
                "containers": [],
                "conditions": []
            }
            
            # Container details
            for container in pod.spec.containers:
                container_info = {
                    "name": container.name,
                    "image": container.image,
                    "ports": [p.container_port for p in (container.ports or [])]
                }
                pod_info["containers"].append(container_info)
            
            # Pod conditions
            for condition in (pod.status.conditions or []):
                pod_info["conditions"].append({
                    "type": condition.type,
                    "status": condition.status,
                    "reason": condition.reason
                })
            
            return {
                "success": True,
                "pod": pod_info
            }
        
        except ApiException as e:
            return {"success": False, "error": f"API error: {e.reason}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_deployments(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """List deployments"""
        
        if not self.apps_v1:
            return self._fallback_k8s("get deployments")
        
        namespace = parameters.get("namespace", "default")
        
        try:
            deployments = self.apps_v1.list_namespaced_deployment(namespace)
            
            deployment_list = []
            for deploy in deployments.items:
                deployment_list.append({
                    "name": deploy.metadata.name,
                    "namespace": deploy.metadata.namespace,
                    "replicas": deploy.spec.replicas,
                    "ready_replicas": deploy.status.ready_replicas or 0,
                    "available_replicas": deploy.status.available_replicas or 0,
                    "image": deploy.spec.template.spec.containers[0].image if deploy.spec.template.spec.containers else "unknown"
                })
            
            return {
                "success": True,
                "deployments": deployment_list,
                "count": len(deployment_list),
                "namespace": namespace
            }
        
        except ApiException as e:
            return {"success": False, "error": f"API error: {e.reason}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_services(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """List services"""
        
        if not self.v1:
            return self._fallback_k8s("get services")
        
        namespace = parameters.get("namespace", "default")
        
        try:
            services = self.v1.list_namespaced_service(namespace)
            
            service_list = []
            for svc in services.items:
                service_list.append({
                    "name": svc.metadata.name,
                    "namespace": svc.metadata.namespace,
                    "type": svc.spec.type,
                    "cluster_ip": svc.spec.cluster_ip,
                    "ports": [f"{p.port}:{p.target_port}/{p.protocol}" for p in (svc.spec.ports or [])]
                })
            
            return {
                "success": True,
                "services": service_list,
                "count": len(service_list),
                "namespace": namespace
            }
        
        except ApiException as e:
            return {"success": False, "error": f"API error: {e.reason}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_nodes(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """List cluster nodes"""
        
        if not self.v1:
            return self._fallback_k8s("get nodes")
        
        try:
            nodes = self.v1.list_node()
            
            node_list = []
            for node in nodes.items:
                node_list.append({
                    "name": node.metadata.name,
                    "status": self._get_node_status(node),
                    "version": node.status.node_info.kubelet_version,
                    "os": f"{node.status.node_info.os_image}",
                    "cpu": node.status.capacity.get('cpu', 'unknown'),
                    "memory": node.status.capacity.get('memory', 'unknown')
                })
            
            return {
                "success": True,
                "nodes": node_list,
                "count": len(node_list)
            }
        
        except ApiException as e:
            return {"success": False, "error": f"API error: {e.reason}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def apply_manifest(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Apply Kubernetes manifest"""
        
        if not self.v1:
            return self._fallback_k8s("apply")
        
        manifest = parameters.get("manifest")
        
        if not manifest:
            return {"success": False, "error": "Manifest path or content required"}
        
        return {
            "success": False,
            "error": "Manifest application not implemented - use kubectl apply directly"
        }
    
    async def delete_resource(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Delete Kubernetes resource"""
        
        if not self.v1:
            return self._fallback_k8s("delete")
        
        resource_type = parameters.get("resource_type", "pod")
        resource_name = parameters.get("resource_name")
        namespace = parameters.get("namespace", "default")
        
        if not resource_name:
            return {"success": False, "error": "Resource name required"}
        
        try:
            if resource_type == "pod":
                self.v1.delete_namespaced_pod(resource_name, namespace)
            elif resource_type == "deployment":
                self.apps_v1.delete_namespaced_deployment(resource_name, namespace)
            elif resource_type == "service":
                self.v1.delete_namespaced_service(resource_name, namespace)
            else:
                return {"success": False, "error": f"Unsupported resource type: {resource_type}"}
            
            return {
                "success": True,
                "message": f"Deleted {resource_type}: {resource_name}"
            }
        
        except ApiException as e:
            return {"success": False, "error": f"API error: {e.reason}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def scale_deployment(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Scale deployment"""
        
        if not self.apps_v1:
            return self._fallback_k8s("scale")
        
        deployment_name = parameters.get("deployment_name")
        replicas = parameters.get("replicas", 1)
        namespace = parameters.get("namespace", "default")
        
        if not deployment_name:
            return {"success": False, "error": "Deployment name required"}
        
        try:
            # Get current deployment
            deployment = self.apps_v1.read_namespaced_deployment(deployment_name, namespace)
            
            # Update replicas
            deployment.spec.replicas = replicas
            
            # Apply update
            self.apps_v1.patch_namespaced_deployment(deployment_name, namespace, deployment)
            
            return {
                "success": True,
                "message": f"Scaled {deployment_name} to {replicas} replicas"
            }
        
        except ApiException as e:
            return {"success": False, "error": f"API error: {e.reason}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_cluster_info(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Get cluster information"""
        
        if not self.v1:
            return self._fallback_k8s("cluster-info")
        
        try:
            # Get version info
            version_api = client.VersionApi()
            version = version_api.get_code()
            
            # Get nodes
            nodes = self.v1.list_node()
            
            # Get namespaces
            namespaces = self.v1.list_namespace()
            
            return {
                "success": True,
                "cluster_info": {
                    "version": {
                        "major": version.major,
                        "minor": version.minor,
                        "platform": version.platform
                    },
                    "nodes": len(nodes.items),
                    "namespaces": len(namespaces.items)
                }
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_pod_logs(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Get pod logs"""
        
        if not self.v1:
            return self._fallback_k8s("logs")
        
        pod_name = parameters.get("pod_name")
        namespace = parameters.get("namespace", "default")
        container = parameters.get("container")
        tail_lines = parameters.get("tail_lines", 100)
        
        if not pod_name:
            return {"success": False, "error": "Pod name required"}
        
        try:
            logs = self.v1.read_namespaced_pod_log(
                pod_name,
                namespace,
                container=container,
                tail_lines=tail_lines
            )
            
            return {
                "success": True,
                "logs": logs,
                "pod": pod_name,
                "namespace": namespace
            }
        
        except ApiException as e:
            return {"success": False, "error": f"API error: {e.reason}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _check_pod_ready(self, pod) -> bool:
        """Check if pod is ready"""
        if not pod.status.conditions:
            return False
        
        for condition in pod.status.conditions:
            if condition.type == "Ready":
                return condition.status == "True"
        
        return False
    
    def _get_node_status(self, node) -> str:
        """Get node status"""
        if not node.status.conditions:
            return "Unknown"
        
        for condition in node.status.conditions:
            if condition.type == "Ready":
                return "Ready" if condition.status == "True" else "NotReady"
        
        return "Unknown"
    
    def _fallback_k8s(self, command: str) -> Dict[str, Any]:
        """Fallback when Kubernetes is not available"""
        return {
            "success": False,
            "error": "Kubernetes not available. Ensure kubeconfig is configured",
            "suggestion": f"To execute 'kubectl {command}', use the Shell tool instead"
        }
    
    def get_capabilities(self) -> List[str]:
        """Get tool capabilities"""
        return [
            "get_pods", "describe_pod", "get_deployments",
            "get_services", "get_nodes", "apply",
            "delete", "scale", "cluster_info", "logs"
        ]
