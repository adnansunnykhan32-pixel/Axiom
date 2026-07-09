"""Task Planner Module
=====================
Breaks down complex user requests into step-by-step tasks.
Now with Self-Correction!
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum


class TaskStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Task:
    """A single step in a plan."""
    id: int
    description: str
    tool_name: Optional[str] = None
    parameters: Dict = field(default_factory=dict)
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[str] = None


class TaskPlanner:
    """Plans and executes multi-step tasks with self-correction."""

    def __init__(self, llm_service, self_corrector=None):
        self.llm_service = llm_service
        self.self_corrector = self_corrector
        self.tasks: List[Task] = []
        self.task_counter = 0

    def create_plan(self, user_request: str) -> List[Task]:
        """Break down user request into tasks."""
        self.tasks = []
        
        if "calculate" in user_request.lower() or any(op in user_request for op in ["+", "-", "*", "/"]):
            self.tasks.append(Task(
                id=1,
                description="Perform calculation",
                tool_name="calculator",
                parameters={"expression": self._extract_math(user_request)}
            ))
        
        elif "read" in user_request.lower() and ".pdf" in user_request.lower():
            self.tasks.append(Task(
                id=1,
                description="Read PDF file",
                tool_name="pdf_reader",
                parameters={"file_path": self._extract_file_path(user_request)}
            ))
        
        elif "read" in user_request.lower() or "show me" in user_request.lower():
            self.tasks.append(Task(
                id=1,
                description="Read file contents",
                tool_name="file_reader",
                parameters={"file_path": self._extract_file_path(user_request)}
            ))
        
        elif "search" in user_request.lower() or "news" in user_request.lower() or "latest" in user_request.lower():
            self.tasks.append(Task(
                id=1,
                description="Search internet",
                tool_name="internet_search",
                parameters={"query": user_request}
            ))
        
        elif "go to" in user_request.lower() or "website" in user_request.lower() or ".com" in user_request.lower():
            self.tasks.append(Task(
                id=1,
                description="Browse website",
                tool_name="browser",
                parameters={"url": self._extract_url(user_request), "action": "get_content"}
            ))
        
        else:
            self.tasks.append(Task(
                id=1,
                description="Answer directly using LLM",
                tool_name=None,
                parameters={"prompt": user_request}
            ))
        
        return self.tasks

    def execute_plan(self) -> str:
        """Execute all planned tasks with self-correction."""
        results = []
        
        for task in self.tasks:
            task.status = TaskStatus.IN_PROGRESS
            print(f"[Planner] Executing: {task.description}")
            
            if task.tool_name is None:
                result = self.llm_service.send_message(task.parameters["prompt"])
                task.result = result
                task.status = TaskStatus.COMPLETED
            
            else:
                # Find tool
                tool = None
                for t in self.llm_service.tools:
                    if t.name == task.tool_name:
                        tool = t
                        break
                
                if tool is None:
                    task.result = f"Error: Tool '{task.tool_name}' not found"
                    task.status = TaskStatus.FAILED
                else:
                    # Use self-corrector if available
                    if self.self_corrector:
                        result, success = self.self_corrector.execute_with_retry(tool, task.parameters)
                        task.result = result
                        task.status = TaskStatus.COMPLETED if success else TaskStatus.FAILED
                        
                        # Reflect on result
                        result = self.self_corrector.reflect_on_result(
                            task.description, result, task.description
                        )
                    else:
                        # Direct execution
                        task.result = tool.execute(**task.parameters)
                        task.status = TaskStatus.COMPLETED
                        result = task.result
            
            results.append(f"Step {task.id}: {task.description}\nResult: {result}")
        
        return "\n\n".join(results)

    def _extract_math(self, text: str) -> str:
        import re
        match = re.search(r'[\d\s\+\-\*\/\(\)\.]+', text)
        return match.group(0).strip() if match else text

    def _extract_file_path(self, text: str) -> str:
        import re
        match = re.search(r'[\w\.\/\\]+\.\w+', text)
        return match.group(0) if match else "unknown.txt"

    def _extract_url(self, text: str) -> str:
        import re
        match = re.search(r'[\w\.-]+\.\w+', text)
        return match.group(0) if match else "google.com"