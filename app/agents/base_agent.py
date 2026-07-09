"""Base Agent Module
===================
All agents inherit from BaseAgent.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseAgent(ABC):
    """Base class for all specialized agents."""

    def __init__(self, name: str, llm_service):
        self.name = name
        self.llm_service = llm_service

    @abstractmethod
    def can_handle(self, task: str) -> bool:
        """Check if this agent can handle the given task."""
        pass

    @abstractmethod
    def execute(self, task: str, **kwargs) -> str:
        """Execute the task and return result."""
        pass

    def think(self, task: str) -> str:
        """Agent 'thinks' about how to approach the task."""
        return f"[{self.name}] Analyzing task: {task[:50]}..."