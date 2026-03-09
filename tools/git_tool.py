"""
Git Tool - Git operations and repository management
"""

import os
from typing import Dict, Any
from loguru import logger

try:
    import git
    GIT_AVAILABLE = True
except ImportError:
    GIT_AVAILABLE = False


class GitTool:
    """
    Handles Git operations
    """
    
    description = "Git version control operations (clone, commit, push, pull, status)"
    
    def __init__(self):
        self.repo = None
        self.repo_path = None
    
    async def initialize(self):
        """Initialize Git tool"""
        logger.info("Git Tool initialized")
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Git command"""
        
        action = parameters.get("action", "status")
        
        try:
            if action == "status":
                return await self.get_status(parameters)
            elif action == "clone":
                return await self.clone_repo(parameters)
            elif action == "add":
                return await self.add_files(parameters)
            elif action == "commit":
                return await self.commit_changes(parameters)
            elif action == "push":
                return await self.push_changes(parameters)
            elif action == "pull":
                return await self.pull_changes(parameters)
            elif action == "branch":
                return await self.manage_branch(parameters)
            elif action == "log":
                return await self.get_log(parameters)
            else:
                return {
                    "success": False,
                    "error": f"Unknown action: {action}"
                }
        
        except Exception as e:
            logger.error(f"Git error: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_status(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Get repository status"""
        
        if not GIT_AVAILABLE:
            return self._fallback_git("status")
        
        try:
            repo_path = parameters.get("repo_path", ".")
            repo = git.Repo(repo_path)
            
            status = {
                "branch": repo.active_branch.name,
                "is_dirty": repo.is_dirty(),
                "untracked_files": repo.untracked_files,
                "modified_files": [item.a_path for item in repo.index.diff(None)],
                "staged_files": [item.a_path for item in repo.index.diff("HEAD")]
            }
            
            return {
                "success": True,
                "status": status
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def clone_repo(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Clone a repository"""
        
        if not GIT_AVAILABLE:
            return self._fallback_git("clone")
        
        url = parameters.get("url")
        path = parameters.get("path", ".")
        
        if not url:
            return {"success": False, "error": "Repository URL required"}
        
        try:
            repo = git.Repo.clone_from(url, path)
            
            return {
                "success": True,
                "message": f"Repository cloned to {path}",
                "branch": repo.active_branch.name
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def add_files(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Add files to staging"""
        
        if not GIT_AVAILABLE:
            return self._fallback_git("add")
        
        repo_path = parameters.get("repo_path", ".")
        files = parameters.get("files", ".")
        
        try:
            repo = git.Repo(repo_path)
            
            if files == ".":
                repo.git.add(A=True)
            else:
                repo.git.add(files)
            
            return {
                "success": True,
                "message": f"Added files: {files}"
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def commit_changes(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Commit staged changes"""
        
        if not GIT_AVAILABLE:
            return self._fallback_git("commit")
        
        repo_path = parameters.get("repo_path", ".")
        message = parameters.get("message", "Auto-commit by AI Virtual Engineer")
        
        try:
            repo = git.Repo(repo_path)
            
            # Check if there are changes to commit
            if not repo.is_dirty() and not repo.untracked_files:
                return {
                    "success": True,
                    "message": "No changes to commit"
                }
            
            # Add all changes if not already staged
            repo.git.add(A=True)
            
            # Commit
            commit = repo.index.commit(message)
            
            return {
                "success": True,
                "message": f"Committed changes: {message}",
                "commit_hash": commit.hexsha[:7]
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def push_changes(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Push changes to remote"""
        
        if not GIT_AVAILABLE:
            return self._fallback_git("push")
        
        repo_path = parameters.get("repo_path", ".")
        remote = parameters.get("remote", "origin")
        branch = parameters.get("branch", None)
        
        try:
            repo = git.Repo(repo_path)
            
            if branch is None:
                branch = repo.active_branch.name
            
            origin = repo.remote(remote)
            origin.push(branch)
            
            return {
                "success": True,
                "message": f"Pushed to {remote}/{branch}"
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def pull_changes(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Pull changes from remote"""
        
        if not GIT_AVAILABLE:
            return self._fallback_git("pull")
        
        repo_path = parameters.get("repo_path", ".")
        remote = parameters.get("remote", "origin")
        
        try:
            repo = git.Repo(repo_path)
            origin = repo.remote(remote)
            origin.pull()
            
            return {
                "success": True,
                "message": f"Pulled from {remote}"
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def manage_branch(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Create or switch branches"""
        
        if not GIT_AVAILABLE:
            return self._fallback_git("branch")
        
        repo_path = parameters.get("repo_path", ".")
        branch_action = parameters.get("branch_action", "list")
        branch_name = parameters.get("branch_name")
        
        try:
            repo = git.Repo(repo_path)
            
            if branch_action == "list":
                branches = [branch.name for branch in repo.branches]
                return {
                    "success": True,
                    "branches": branches,
                    "current": repo.active_branch.name
                }
            
            elif branch_action == "create":
                new_branch = repo.create_head(branch_name)
                return {
                    "success": True,
                    "message": f"Created branch: {branch_name}"
                }
            
            elif branch_action == "switch":
                repo.git.checkout(branch_name)
                return {
                    "success": True,
                    "message": f"Switched to branch: {branch_name}"
                }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_log(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Get commit log"""
        
        if not GIT_AVAILABLE:
            return self._fallback_git("log")
        
        repo_path = parameters.get("repo_path", ".")
        limit = parameters.get("limit", 10)
        
        try:
            repo = git.Repo(repo_path)
            
            commits = []
            for commit in repo.iter_commits(max_count=limit):
                commits.append({
                    "hash": commit.hexsha[:7],
                    "author": commit.author.name,
                    "message": commit.message.strip(),
                    "date": commit.committed_datetime.isoformat()
                })
            
            return {
                "success": True,
                "commits": commits
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _fallback_git(self, command: str) -> Dict[str, Any]:
        """Fallback when GitPython is not available"""
        return {
            "success": False,
            "error": "GitPython not available. Install with: pip install GitPython",
            "suggestion": f"To execute 'git {command}', use the Shell tool instead"
        }
    
    def get_capabilities(self) -> List[str]:
        """Get tool capabilities"""
        return [
            "status", "clone", "add", "commit",
            "push", "pull", "branch", "log"
        ]
