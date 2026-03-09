"""
Log Analyzer - Analyzes logs to detect errors, patterns, and anomalies
"""

import re
from typing import Dict, Any, List
from datetime import datetime
from loguru import logger


class LogAnalyzer:
    """
    Analyzes logs for errors, patterns, and root cause analysis
    """
    
    description = "Analyzes logs and identifies errors, patterns, and anomalies"
    
    def __init__(self):
        self.error_patterns = self._load_error_patterns()
        self.known_issues = self._load_known_issues()
    
    async def initialize(self):
        """Initialize log analyzer"""
        logger.info("Log Analyzer initialized")
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute log analysis"""
        
        task = parameters.get("task", "analyze")
        
        if task == "analyze_error":
            return await self.analyze_error(parameters)
        elif task == "analyze_patterns":
            return await self.analyze_patterns(parameters)
        elif task == "identify_root_cause":
            return await self.identify_root_cause(parameters)
        elif task == "suggest_fix":
            return await self.suggest_fix(parameters)
        elif task == "detect_anomalies":
            return await self.detect_anomalies(parameters)
        elif task == "generate_report":
            return await self.generate_report(parameters)
        else:
            return {
                "success": False,
                "error": f"Unknown task: {task}"
            }
    
    async def analyze_error(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze error messages"""
        
        error_text = parameters.get("error", "")
        context = parameters.get("context", {})
        
        # Extract error type
        error_type = self._extract_error_type(error_text)
        
        # Find matching patterns
        matching_patterns = self._match_patterns(error_text)
        
        # Get severity
        severity = self._determine_severity(error_text, error_type)
        
        return {
            "success": True,
            "error_type": error_type,
            "severity": severity,
            "matching_patterns": matching_patterns,
            "analysis": f"Detected {error_type} error with {severity} severity"
        }
    
    async def analyze_patterns(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze log patterns"""
        
        logs = parameters.get("logs", "")
        
        # Parse logs
        log_entries = self._parse_logs(logs)
        
        # Detect patterns
        patterns = {
            "total_entries": len(log_entries),
            "error_count": self._count_errors(log_entries),
            "warning_count": self._count_warnings(log_entries),
            "time_range": self._get_time_range(log_entries),
            "frequent_errors": self._get_frequent_errors(log_entries)
        }
        
        return {
            "success": True,
            "patterns": patterns
        }
    
    async def identify_root_cause(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Identify root cause of issues"""
        
        error_text = parameters.get("error", parameters.get("logs", ""))
        
        # Check known issues
        for issue in self.known_issues:
            if self._matches_pattern(error_text, issue["pattern"]):
                return {
                    "success": True,
                    "root_cause": issue["cause"],
                    "confidence": "high",
                    "known_issue": True
                }
        
        # Analyze for common causes
        root_cause = self._infer_root_cause(error_text)
        
        return {
            "success": True,
            "root_cause": root_cause,
            "confidence": "medium",
            "known_issue": False
        }
    
    async def suggest_fix(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Suggest fixes for errors"""
        
        error_text = parameters.get("error", "")
        root_cause = parameters.get("root_cause", "")
        
        # Find matching solutions
        suggestions = []
        
        for issue in self.known_issues:
            if self._matches_pattern(error_text, issue["pattern"]):
                suggestions.append({
                    "solution": issue["solution"],
                    "steps": issue.get("steps", []),
                    "confidence": "high"
                })
        
        # If no known solution, provide general recommendations
        if not suggestions:
            suggestions = self._generate_general_suggestions(error_text, root_cause)
        
        return {
            "success": True,
            "suggestions": suggestions
        }
    
    async def detect_anomalies(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Detect anomalies in logs"""
        
        logs = parameters.get("logs", "")
        log_entries = self._parse_logs(logs)
        
        anomalies = []
        
        # Check for sudden spike in errors
        error_rate = self._calculate_error_rate(log_entries)
        if error_rate > 0.1:  # More than 10% errors
            anomalies.append({
                "type": "high_error_rate",
                "severity": "high",
                "details": f"Error rate: {error_rate * 100:.1f}%"
            })
        
        # Check for repeated errors
        repeated = self._find_repeated_errors(log_entries)
        if repeated:
            anomalies.append({
                "type": "repeated_errors",
                "severity": "medium",
                "details": f"Found {len(repeated)} repeated error patterns"
            })
        
        return {
            "success": True,
            "anomalies": anomalies,
            "total_anomalies": len(anomalies)
        }
    
    async def generate_report(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Generate analysis report"""
        
        logs = parameters.get("logs", "")
        log_entries = self._parse_logs(logs)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_entries": len(log_entries),
                "errors": self._count_errors(log_entries),
                "warnings": self._count_warnings(log_entries),
                "info": len(log_entries) - self._count_errors(log_entries) - self._count_warnings(log_entries)
            },
            "top_errors": self._get_frequent_errors(log_entries)[:5],
            "recommendations": self._generate_recommendations(log_entries)
        }
        
        return {
            "success": True,
            "report": report
        }
    
    def _load_error_patterns(self) -> List[Dict[str, str]]:
        """Load common error patterns"""
        return [
            {"pattern": r"NullPointerException", "type": "null_pointer", "severity": "high"},
            {"pattern": r"OutOfMemoryError", "type": "memory", "severity": "critical"},
            {"pattern": r"ConnectionRefused", "type": "connection", "severity": "high"},
            {"pattern": r"TimeoutException", "type": "timeout", "severity": "medium"},
            {"pattern": r"FileNotFoundException", "type": "file_not_found", "severity": "medium"},
            {"pattern": r"PermissionDenied", "type": "permission", "severity": "high"},
            {"pattern": r"404", "type": "not_found", "severity": "medium"},
            {"pattern": r"500", "type": "server_error", "severity": "high"},
            {"pattern": r"ECONNREFUSED", "type": "connection_refused", "severity": "high"},
        ]
    
    def _load_known_issues(self) -> List[Dict[str, Any]]:
        """Load known issues and solutions"""
        return [
            {
                "pattern": r"OutOfMemoryError",
                "cause": "Insufficient heap memory allocated to JVM",
                "solution": "Increase JVM heap size using -Xmx flag",
                "steps": [
                    "Set JAVA_OPTS with -Xmx2g or higher",
                    "Restart the application",
                    "Monitor memory usage"
                ]
            },
            {
                "pattern": r"Connection refused",
                "cause": "Target service is not running or not accessible",
                "solution": "Check if the service is running and firewall rules",
                "steps": [
                    "Verify service is running",
                    "Check network connectivity",
                    "Verify port is open"
                ]
            },
            {
                "pattern": r"Port \d+ already in use",
                "cause": "Another process is using the required port",
                "solution": "Stop the process using the port or use a different port",
                "steps": [
                    "Identify process using the port",
                    "Stop the process or change port configuration"
                ]
            }
        ]
    
    def _extract_error_type(self, error_text: str) -> str:
        """Extract error type from text"""
        for pattern_info in self.error_patterns:
            if re.search(pattern_info["pattern"], error_text, re.IGNORECASE):
                return pattern_info["type"]
        return "unknown"
    
    def _match_patterns(self, text: str) -> List[str]:
        """Match text against known patterns"""
        matches = []
        for pattern_info in self.error_patterns:
            if re.search(pattern_info["pattern"], text, re.IGNORECASE):
                matches.append(pattern_info["type"])
        return matches
    
    def _determine_severity(self, error_text: str, error_type: str) -> str:
        """Determine error severity"""
        for pattern_info in self.error_patterns:
            if pattern_info["type"] == error_type:
                return pattern_info.get("severity", "medium")
        
        # Default severity based on keywords
        if any(word in error_text.lower() for word in ["critical", "fatal", "crash"]):
            return "critical"
        elif any(word in error_text.lower() for word in ["error", "exception", "failed"]):
            return "high"
        elif "warning" in error_text.lower():
            return "medium"
        else:
            return "low"
    
    def _parse_logs(self, logs: str) -> List[Dict[str, Any]]:
        """Parse log text into entries"""
        lines = logs.split("\n")
        entries = []
        
        for line in lines:
            if line.strip():
                entry = {
                    "text": line,
                    "level": self._extract_log_level(line),
                    "timestamp": self._extract_timestamp(line)
                }
                entries.append(entry)
        
        return entries
    
    def _extract_log_level(self, line: str) -> str:
        """Extract log level from line"""
        line_upper = line.upper()
        if "ERROR" in line_upper or "FATAL" in line_upper:
            return "ERROR"
        elif "WARN" in line_upper:
            return "WARNING"
        elif "INFO" in line_upper:
            return "INFO"
        elif "DEBUG" in line_upper:
            return "DEBUG"
        return "INFO"
    
    def _extract_timestamp(self, line: str) -> str:
        """Extract timestamp from log line"""
        # Simple timestamp extraction (can be enhanced)
        timestamp_pattern = r'\d{4}-\d{2}-\d{2}[\sT]\d{2}:\d{2}:\d{2}'
        match = re.search(timestamp_pattern, line)
        return match.group(0) if match else ""
    
    def _count_errors(self, log_entries: List[Dict[str, Any]]) -> int:
        """Count error entries"""
        return sum(1 for entry in log_entries if entry["level"] == "ERROR")
    
    def _count_warnings(self, log_entries: List[Dict[str, Any]]) -> int:
        """Count warning entries"""
        return sum(1 for entry in log_entries if entry["level"] == "WARNING")
    
    def _get_time_range(self, log_entries: List[Dict[str, Any]]) -> Dict[str, str]:
        """Get time range of logs"""
        timestamps = [entry["timestamp"] for entry in log_entries if entry["timestamp"]]
        if timestamps:
            return {"start": timestamps[0], "end": timestamps[-1]}
        return {"start": "", "end": ""}
    
    def _get_frequent_errors(self, log_entries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Get most frequent errors"""
        error_counts = {}
        
        for entry in log_entries:
            if entry["level"] == "ERROR":
                # Simplify error message for grouping
                simplified = re.sub(r'\d+', 'N', entry["text"][:100])
                error_counts[simplified] = error_counts.get(simplified, 0) + 1
        
        # Sort by frequency
        frequent = sorted(error_counts.items(), key=lambda x: x[1], reverse=True)
        
        return [{"error": err, "count": count} for err, count in frequent]
    
    def _matches_pattern(self, text: str, pattern: str) -> bool:
        """Check if text matches pattern"""
        return bool(re.search(pattern, text, re.IGNORECASE))
    
    def _infer_root_cause(self, error_text: str) -> str:
        """Infer root cause from error text"""
        error_lower = error_text.lower()
        
        if "memory" in error_lower or "heap" in error_lower:
            return "Memory exhaustion or leak"
        elif "connection" in error_lower or "network" in error_lower:
            return "Network connectivity issue"
        elif "timeout" in error_lower:
            return "Operation timeout - possibly slow response or deadlock"
        elif "permission" in error_lower or "access denied" in error_lower:
            return "Permission or access control issue"
        elif "not found" in error_lower:
            return "Missing resource or configuration"
        else:
            return "Unknown - requires deeper investigation"
    
    def _generate_general_suggestions(self, error_text: str, root_cause: str) -> List[Dict[str, Any]]:
        """Generate general suggestions"""
        return [
            {
                "solution": "Check application logs for more details",
                "confidence": "medium"
            },
            {
                "solution": "Verify system resources (CPU, memory, disk)",
                "confidence": "medium"
            },
            {
                "solution": "Review recent configuration changes",
                "confidence": "low"
            }
        ]
    
    def _calculate_error_rate(self, log_entries: List[Dict[str, Any]]) -> float:
        """Calculate error rate"""
        if not log_entries:
            return 0.0
        
        error_count = self._count_errors(log_entries)
        return error_count / len(log_entries)
    
    def _find_repeated_errors(self, log_entries: List[Dict[str, Any]]) -> List[str]:
        """Find repeated error patterns"""
        error_texts = [entry["text"] for entry in log_entries if entry["level"] == "ERROR"]
        
        repeated = []
        seen = {}
        
        for error in error_texts:
            simplified = re.sub(r'\d+', 'N', error[:100])
            seen[simplified] = seen.get(simplified, 0) + 1
        
        repeated = [err for err, count in seen.items() if count > 3]
        return repeated
    
    def _generate_recommendations(self, log_entries: List[Dict[str, Any]]) -> List[str]:
        """Generate recommendations based on logs"""
        recommendations = []
        
        error_count = self._count_errors(log_entries)
        warning_count = self._count_warnings(log_entries)
        
        if error_count > 10:
            recommendations.append("High number of errors detected - investigate immediately")
        
        if warning_count > error_count * 5:
            recommendations.append("Many warnings may indicate configuration issues")
        
        if not log_entries:
            recommendations.append("No log data available - check logging configuration")
        
        if not recommendations:
            recommendations.append("System appears healthy")
        
        return recommendations
    
    def get_capabilities(self) -> List[str]:
        """Get analyzer capabilities"""
        return [
            "analyze_error",
            "analyze_patterns",
            "identify_root_cause",
            "suggest_fix",
            "detect_anomalies",
            "generate_report"
        ]
