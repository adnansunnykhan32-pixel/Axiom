"""
File Reader Tool
================
Reads text files and returns their contents.
Gemini uses this when the user asks about files.
"""

import os
from app.tools.base_tool import BaseTool


class FileReaderTool(BaseTool):
    """
    A tool to read text files safely.
    
    Security: Only reads files within the project directory.
    Blocks access to system files, passwords, etc.
    """
    
    # Allowed directories (security boundary)
    ALLOWED_DIRS = [
        "app", "services", "data", "logs", ".",
    ]
    
    @property
    def name(self) -> str:
        return "file_reader"
    
    @property
    def description(self) -> str:
        return (
            "Read the contents of a text file. "
            "Use this when the user asks about file contents, code, logs, or documents. "
            "Examples: 'Read requirements.txt', 'Show me main.py', 'What's in the logs?'"
        )
    
    def execute(self, file_path: str) -> str:
        """
        Read a file safely.
        
        Args:
            file_path: Path to the file (relative to project root).
            
        Returns:
            File contents or error message.
        """
        try:
            # Security: Normalize path and check it's within allowed areas
            full_path = os.path.abspath(file_path)
            project_root = os.path.abspath(".")
            
            # Check if path is within project
            if not full_path.startswith(project_root):
                return "Error: Access denied. Can only read files within the project directory."
            
            # Check if file exists
            if not os.path.exists(full_path):
                return f"Error: File '{file_path}' not found."
            
            # Check if it's a file (not directory)
            if not os.path.isfile(full_path):
                return f"Error: '{file_path}' is not a file."
            
            # Check file size (limit to 1MB for safety)
            size = os.path.getsize(full_path)
            if size > 1_000_000:
                return f"Error: File too large ({size} bytes). Max allowed: 1MB."
            
            # Read the file
            with open(full_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            # Truncate if very long
            if len(content) > 5000:
                content = content[:5000] + "\n... [truncated, file too long]"
            
            return f"Contents of '{file_path}':\n\n{content}"
            
        except Exception as e:
            return f"Error reading file '{file_path}': {str(e)}"


# Create instance
file_reader_tool = FileReaderTool()