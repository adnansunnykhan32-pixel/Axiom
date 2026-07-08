"""
Base Tool Module
================
All tools must inherit from BaseTool.
This ensures every tool has the same interface.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseTool(ABC):
    """
    Abstract base class for all tools.
    
    Every tool must have:
    - name: Unique identifier
    - description: What the tool does (Gemini reads this to decide when to use it)
    - execute(): The actual function that runs
    """
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Return the tool name."""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Return the tool description for Gemini."""
        pass
    
    @abstractmethod
    def execute(self, **kwargs) -> str:
        """
        Execute the tool with given parameters.
        
        Returns:
            String result that Gemini will use.
        """
        pass
    
    def get_tool_definition(self) -> Dict[str, Any]:
        """
        Return the tool definition in Gemini's expected format.
        """
        return {
            "name": self.name,
            "description": self.description,
        }