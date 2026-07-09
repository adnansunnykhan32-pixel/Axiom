"""Logging System Module
=======================
Centralized logging for the entire application.
Logs to both console and file.
"""

import logging
import os
from datetime import datetime
from typing import Optional


class AgentLogger:
    """Custom logger for the AgenticAI system."""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._setup_logger()
        return cls._instance
    
    def _setup_logger(self):
        """Setup logger with file and console handlers."""
        # Create logs directory
        os.makedirs("logs", exist_ok=True)
        
        # Create logger
        self.logger = logging.getLogger("AgenticAI")
        self.logger.setLevel(logging.DEBUG)
        
        # Prevent duplicate handlers
        if self.logger.handlers:
            return
        
        # File handler - detailed logs
        log_file = f"logs/agent_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_format = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_format)
        
        # Console handler - important logs only
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter('%(levelname)s: %(message)s')
        console_handler.setFormatter(console_format)
        
        # Add handlers
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        
        self.logger.info("Logging system initialized")
    
    def debug(self, message: str):
        self.logger.debug(message)
    
    def info(self, message: str):
        self.logger.info(message)
    
    def warning(self, message: str):
        self.logger.warning(message)
    
    def error(self, message: str):
        self.logger.error(message)
    
    def critical(self, message: str):
        self.logger.critical(message)
    
    def log_tool_call(self, tool_name: str, params: dict, result: str):
        """Log a tool call with parameters and result."""
        self.logger.info(f"TOOL_CALL | {tool_name} | Params: {params} | Result: {result[:100]}...")
    
    def log_agent_action(self, agent_name: str, action: str, result: str):
        """Log an agent action."""
        self.logger.info(f"AGENT_ACTION | {agent_name} | {action} | Result: {result[:100]}...")
    
    def log_llm_request(self, prompt: str, response: str):
        """Log LLM request and response."""
        self.logger.debug(f"LLM_REQUEST | Prompt: {prompt[:200]}...")
        self.logger.debug(f"LLM_RESPONSE | Response: {response[:200]}...")
    
    def log_error(self, error: Exception, context: str = ""):
        """Log an error with context."""
        self.logger.error(f"ERROR | {context} | {type(error).__name__}: {str(error)}")
    
    def get_log_file_path(self) -> str:
        """Get today's log file path."""
        return f"logs/agent_{datetime.now().strftime('%Y%m%d')}.log"


# Global logger instance
logger = AgentLogger()