"""
LLM Interface - Connects to language models for reasoning and generation
"""

import os
from typing import Dict, Any, List, Optional
from loguru import logger
import json

# Support for multiple LLM providers
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


class LLMInterface:
    """
    Interface to language models for reasoning and text generation
    """
    
    def __init__(self, provider: str = "openai"):
        self.provider = provider
        self.model = None
        self._initialized = False
        
        # Load API keys from environment
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")
        self.gemini_api_key = os.getenv("GEMINI_API_KEY", "")
    
    async def initialize(self):
        """Initialize LLM connection"""
        logger.info(f"Initializing LLM Interface with provider: {self.provider}")
        
        if self.provider == "openai" and OPENAI_AVAILABLE:
            openai.api_key = self.openai_api_key
            self.model = "gpt-4"
            logger.info("OpenAI GPT-4 initialized")
        
        elif self.provider == "gemini" and GEMINI_AVAILABLE:
            genai.configure(api_key=self.gemini_api_key)
            self.model = genai.GenerativeModel('gemini-pro')
            logger.info("Google Gemini initialized")
        
        else:
            logger.warning("No LLM provider available. Using fallback mode.")
            self.provider = "fallback"
        
        self._initialized = True
    
    async def reason(
        self,
        message: str,
        context: str = ""
    ) -> Dict[str, Any]:
        """
        Perform reasoning on a message
        Returns: reasoning steps and whether action is required
        """
        
        prompt = self._build_reasoning_prompt(message, context)
        
        if self.provider == "openai":
            response = await self._reason_openai(prompt)
        elif self.provider == "gemini":
            response = await self._reason_gemini(prompt)
        else:
            response = self._reason_fallback(message)
        
        return response
    
    async def generate_response(
        self,
        message: str,
        reasoning: str,
        actions: List[Dict[str, Any]],
        context: str = ""
    ) -> str:
        """
        Generate a natural language response
        """
        
        prompt = self._build_response_prompt(message, reasoning, actions, context)
        
        if self.provider == "openai":
            response = await self._generate_openai(prompt)
        elif self.provider == "gemini":
            response = await self._generate_gemini(prompt)
        else:
            response = self._generate_fallback(message, actions)
        
        return response
    
    async def analyze_results(
        self,
        task: str,
        execution_result: Dict[str, Any]
    ) -> str:
        """
        Analyze execution results
        """
        
        prompt = f"""
        Analyze the following task execution:
        
        Task: {task}
        
        Execution Results:
        {json.dumps(execution_result, indent=2)}
        
        Provide a concise analysis of:
        1. What was successful
        2. What failed (if any)
        3. Key insights
        4. Recommendations for improvement
        """
        
        if self.provider == "openai":
            analysis = await self._generate_openai(prompt)
        elif self.provider == "gemini":
            analysis = await self._generate_gemini(prompt)
        else:
            analysis = self._analyze_fallback(execution_result)
        
        return analysis
    
    def _build_reasoning_prompt(self, message: str, context: str) -> str:
        """Build prompt for reasoning"""
        return f"""
        You are an AI Virtual Engineer with expertise in software engineering and DevOps.
        
        Context:
        {context}
        
        User Message: {message}
        
        Analyze this message and provide:
        1. Understanding of what the user wants
        2. Whether this requires action (tool execution) or just information
        3. Step-by-step reasoning
        4. What tools or actions would be needed
        
        Respond in JSON format:
        {{
            "understanding": "what the user wants",
            "requires_action": true/false,
            "reasoning": "your reasoning process",
            "reasoning_steps": ["step 1", "step 2", ...],
            "suggested_tools": ["tool1", "tool2", ...]
        }}
        """
    
    def _build_response_prompt(
        self,
        message: str,
        reasoning: str,
        actions: List[Dict[str, Any]],
        context: str
    ) -> str:
        """Build prompt for response generation"""
        
        actions_summary = "\n".join([
            f"- {action.get('step', 'Action')}: {action.get('status', 'unknown')}"
            for action in actions
        ])
        
        return f"""
        You are an AI Virtual Engineer responding to a user.
        
        User Message: {message}
        
        Your Reasoning: {reasoning}
        
        Actions Taken:
        {actions_summary if actions_summary else "No actions taken"}
        
        Context:
        {context}
        
        Generate a helpful, concise response to the user explaining:
        1. What you understood
        2. What you did (if any actions were taken)
        3. The results
        4. Any recommendations
        
        Be professional but friendly. Keep it clear and actionable.
        """
    
    async def _reason_openai(self, prompt: str) -> Dict[str, Any]:
        """Reasoning using OpenAI"""
        try:
            response = await openai.ChatCompletion.acreate(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an AI Virtual Engineer."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            content = response.choices[0].message.content
            
            # Try to parse as JSON
            try:
                result = json.loads(content)
            except:
                result = {
                    "understanding": content,
                    "requires_action": "error" in content.lower() or "fix" in content.lower(),
                    "reasoning": content,
                    "reasoning_steps": [content],
                    "suggested_tools": []
                }
            
            return result
        
        except Exception as e:
            logger.error(f"OpenAI reasoning error: {e}")
            return self._reason_fallback(prompt)
    
    async def _reason_gemini(self, prompt: str) -> Dict[str, Any]:
        """Reasoning using Gemini"""
        try:
            response = self.model.generate_content(prompt)
            content = response.text
            
            try:
                result = json.loads(content)
            except:
                result = {
                    "understanding": content,
                    "requires_action": True,
                    "reasoning": content,
                    "reasoning_steps": [content],
                    "suggested_tools": []
                }
            
            return result
        
        except Exception as e:
            logger.error(f"Gemini reasoning error: {e}")
            return self._reason_fallback(prompt)
    
    def _reason_fallback(self, message: str) -> Dict[str, Any]:
        """Fallback reasoning (rule-based)"""
        
        message_lower = message.lower()
        
        requires_action = any(keyword in message_lower for keyword in [
            "error", "fix", "deploy", "install", "run", "execute",
            "debug", "analyze", "check", "restart"
        ])
        
        suggested_tools = []
        if "git" in message_lower:
            suggested_tools.append("git")
        if "docker" in message_lower:
            suggested_tools.append("docker")
        if "kubernetes" in message_lower or "k8s" in message_lower:
            suggested_tools.append("kubernetes")
        if "log" in message_lower:
            suggested_tools.append("log_analyzer")
        
        return {
            "understanding": f"User wants to: {message}",
            "requires_action": requires_action,
            "reasoning": "Analyzed user request using pattern matching",
            "reasoning_steps": [
                "Parsed user message",
                "Identified key keywords",
                "Determined action requirement"
            ],
            "suggested_tools": suggested_tools
        }
    
    async def _generate_openai(self, prompt: str) -> str:
        """Generate response using OpenAI"""
        try:
            response = await openai.ChatCompletion.acreate(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an AI Virtual Engineer."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            logger.error(f"OpenAI generation error: {e}")
            return "I understand your request and am working on it."
    
    async def _generate_gemini(self, prompt: str) -> str:
        """Generate response using Gemini"""
        try:
            response = self.model.generate_content(prompt)
            return response.text
        
        except Exception as e:
            logger.error(f"Gemini generation error: {e}")
            return "I understand your request and am working on it."
    
    def _generate_fallback(self, message: str, actions: List[Dict[str, Any]]) -> str:
        """Fallback response generation"""
        
        if actions:
            successful = sum(1 for a in actions if a.get("status") == "success")
            total = len(actions)
            
            return f"I've processed your request. Completed {successful} out of {total} actions successfully."
        else:
            return f"I understand you want to: {message}. Let me help you with that."
    
    def _analyze_fallback(self, execution_result: Dict[str, Any]) -> str:
        """Fallback analysis"""
        actions = execution_result.get("actions", [])
        successful = sum(1 for a in actions if a.get("status") == "success")
        total = len(actions)
        
        return f"Analysis: {successful}/{total} steps completed successfully."
