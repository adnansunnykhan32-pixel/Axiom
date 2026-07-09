"""Self-Correction Module
========================
Detects errors in tool execution and retries with fixes.
"""

from typing import Optional, Tuple
import re


class SelfCorrector:
    """Detects failures and attempts to fix them."""

    def __init__(self, llm_service):
        self.llm_service = llm_service
        self.max_retries = 2

    def execute_with_retry(self, tool, parameters: dict) -> Tuple[str, bool]:
        """
        Execute a tool with automatic retry on failure.
        
        Returns:
            (result, success)
        """
        last_error = None
        
        for attempt in range(1, self.max_retries + 1):
            print(f"[SelfCorrector] Attempt {attempt}/{self.max_retries}")
            
            try:
                result = tool.execute(**parameters)
                
                # Check if result contains error
                if result.startswith("Error:") or "not found" in result.lower():
                    last_error = result
                    print(f"[SelfCorrector] Tool returned error: {result}")
                    
                    # Try to fix parameters
                    parameters = self._fix_parameters(tool.name, parameters, result)
                    continue
                
                # Success!
                print(f"[SelfCorrector] Success on attempt {attempt}")
                return result, True
                
            except Exception as e:
                last_error = str(e)
                print(f"[SelfCorrector] Exception: {e}")
                parameters = self._fix_parameters(tool.name, parameters, str(e))
        
        # All retries failed
        return f"Failed after {self.max_retries} attempts. Last error: {last_error}", False

    def _fix_parameters(self, tool_name: str, params: dict, error: str) -> dict:
        """Attempt to fix parameters based on error."""
        fixed = params.copy()
        
        if tool_name == "calculator":
            # Fix math expression
            if "expression" in fixed:
                # Remove invalid characters
                expr = fixed["expression"]
                expr = re.sub(r'[^0-9+\-*/().^ ]', '', expr)
                fixed["expression"] = expr.strip()
                print(f"[SelfCorrector] Fixed expression: {expr}")
        
        elif tool_name == "file_reader":
            # Fix file path
            if "file_path" in fixed:
                path = fixed["file_path"]
                # Remove quotes if present
                path = path.strip('"\'')
                fixed["file_path"] = path
                print(f"[SelfCorrector] Fixed file path: {path}")
        
        elif tool_name == "browser":
            # Fix URL
            if "url" in fixed:
                url = fixed["url"]
                # Add https if missing
                if not url.startswith(('http://', 'https://')):
                    url = 'https://' + url
                fixed["url"] = url
                print(f"[SelfCorrector] Fixed URL: {url}")
        
        elif tool_name == "internet_search":
            # Fix query
            if "query" in fixed:
                query = fixed["query"]
                # Remove special chars that might break search
                query = re.sub(r'[^\w\s]', '', query)
                fixed["query"] = query
                print(f"[SelfCorrector] Fixed query: {query}")
        
        return fixed

    def reflect_on_result(self, task_description: str, result: str, original_request: str) -> str:
        """
        Analyze if the result actually answers the user's request.
        Returns improved answer if needed.
        """
        # Simple checks
        if not result or len(result.strip()) < 10:
            return f"I attempted to {task_description}, but got an incomplete result. Let me try again."
        
        if "Error" in result and "not found" in result:
            return f"I couldn't find what you asked for. Could you please provide more details or check if the information exists?"
        
        # Result seems okay
        return result