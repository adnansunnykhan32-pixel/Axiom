"""Specialized Agents Module
===========================
Different agents for different tasks.
"""

from app.agents.base_agent import BaseAgent
import re


class ResearchAgent(BaseAgent):
    """Agent that specializes in research and search tasks."""

    def __init__(self, llm_service, search_tool):
        super().__init__("ResearchAgent", llm_service)
        self.search_tool = search_tool

    def can_handle(self, task: str) -> bool:
        keywords = ["search", "find", "research", "news", "latest", "information about", "who is", "what is"]
        return any(kw in task.lower() for kw in keywords)

    def execute(self, task: str, **kwargs) -> str:
        print(f"[{self.name}] 🔍 Researching: {task}")
        # Clean the task before sending to search
        clean_task = task.replace("search ", "").replace("find ", "").strip()
        result = self.search_tool.execute(query=clean_task, max_results=3)
        return f"Research findings:\n{result}"


class MathAgent(BaseAgent):
    """Agent that specializes in math and calculations."""

    def __init__(self, llm_service, calculator_tool):
        super().__init__("MathAgent", llm_service)
        self.calculator = calculator_tool

    def can_handle(self, task: str) -> bool:
        has_numbers = bool(re.search(r'\d', task))
        has_ops = any(op in task for op in ["+", "-", "*", "/", "calculate", "math", "sum", "multiply"])
        return has_numbers and has_ops

    def execute(self, task: str, **kwargs) -> str:
        print(f"[{self.name}] 🔢 Calculating: {task}")
        # Extract expression
        expr = re.search(r'[\d\s\+\-\*\/\(\)\.]+', task)
        if expr:
            result = self.calculator.execute(expression=expr.group(0).strip())
            return f"Math result: {result}"
        return "Could not extract math expression."


class FileAgent(BaseAgent):
    """Agent that specializes in file operations."""

    def __init__(self, llm_service, file_tool, pdf_tool):
        super().__init__("FileAgent", llm_service)
        self.file_tool = file_tool
        self.pdf_tool = pdf_tool

    def can_handle(self, task: str) -> bool:
        return "read" in task.lower() or "show me" in task.lower() or "file" in task.lower()

    def execute(self, task: str, **kwargs) -> str:
        print(f"[{self.name}] 📄 Reading file: {task}")
        # Extract file path
        match = re.search(r'[\w\.\/\\]+\.\w+', task)
        if match:
            path = match.group(0)
            if path.lower().endswith('.pdf'):
                result = self.pdf_tool.execute(file_path=path)
            else:
                result = self.file_tool.execute(file_path=path)
            return f"File contents:\n{result}"
        return "Could not extract file path."


class BrowserAgent(BaseAgent):
    """Agent that specializes in web browsing."""

    def __init__(self, llm_service, browser_tool):
        super().__init__("BrowserAgent", llm_service)
        self.browser = browser_tool

    def can_handle(self, task: str) -> bool:
        return "go to" in task.lower() or "website" in task.lower() or ".com" in task.lower()

    def execute(self, task: str, **kwargs) -> str:
        print(f"[{self.name}] 🌐 Browsing: {task}")
        match = re.search(r'[\w\.-]+\.\w+', task)
        if match:
            url = match.group(0)
            result = self.browser.execute(url=url, action="get_content")
            return f"Web content:\n{result}"
        return "Could not extract URL."


class CoordinatorAgent(BaseAgent):
    """The main coordinator that delegates tasks to other agents."""

    def __init__(self, llm_service):
        super().__init__("Coordinator", llm_service)
        self.agents = []

    def register_agent(self, agent: BaseAgent):
        self.agents.append(agent)
        print(f"[Coordinator] Registered: {agent.name}")

    def can_handle(self, task: str) -> bool:
        return True  # Coordinator handles everything

    def execute(self, task: str, **kwargs) -> str:
        print(f"[{self.name}] 🎯 Received task: {task}")
        
        # Find the best agent
        for agent in self.agents:
            if agent.can_handle(task):
                print(f"[{self.name}] → Delegating to {agent.name}")
                return agent.execute(task, **kwargs)
        
        # No agent found, use LLM directly
        print(f"[{self.name}] → No specialist found, using LLM directly")
        return self.llm_service.send_message(task)