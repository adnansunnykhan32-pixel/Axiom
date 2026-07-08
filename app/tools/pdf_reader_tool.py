"""
PDF Reader Tool
===============
Extracts text from PDF files.
Gemini uses this when the user asks about PDF documents.
"""

import os
from app.tools.base_tool import BaseTool

try:
    from pypdf import PdfReader
except ImportError:
    from PyPDF2 import PdfReader


class PDFReaderTool(BaseTool):
    """
    A tool to read PDF files and extract text.
    
    Security: Only reads files within the project directory.
    """
    
    @property
    def name(self) -> str:
        return "pdf_reader"
    
    @property
    def description(self) -> str:
        return (
            "Read and extract text from a PDF file. "
            "Use this when the user asks about PDF documents, reports, or files ending in .pdf. "
            "Examples: 'Read report.pdf', 'Summarize the PDF', 'What does document.pdf say?'"
        )
    
    def execute(self, file_path: str) -> str:
        """
        Read a PDF file and extract text.
        
        Args:
            file_path: Path to the PDF file (relative to project root).
            
        Returns:
            Extracted text or error message.
        """
        try:
            # Security: Normalize path
            full_path = os.path.abspath(file_path)
            project_root = os.path.abspath(".")
            
            if not full_path.startswith(project_root):
                return "Error: Access denied. Can only read files within the project directory."
            
            if not os.path.exists(full_path):
                return f"Error: File '{file_path}' not found."
            
            if not os.path.isfile(full_path):
                return f"Error: '{file_path}' is not a file."
            
            # Check it's a PDF
            if not file_path.lower().endswith('.pdf'):
                return f"Error: '{file_path}' is not a PDF file."
            
            # Read PDF
            reader = PdfReader(full_path)
            num_pages = len(reader.pages)
            
            if num_pages == 0:
                return "Error: PDF has no pages."
            
            # Extract text from all pages
            full_text = ""
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    full_text += f"\n--- Page {i + 1} ---\n{text}"
            
            # Truncate if very long
            if len(full_text) > 8000:
                full_text = full_text[:8000] + "\n\n... [truncated, PDF too long]"
            
            return f"PDF '{file_path}' ({num_pages} pages):\n{full_text}"
            
        except Exception as e:
            return f"Error reading PDF '{file_path}': {str(e)}"


# Create instance
pdf_reader_tool = PDFReaderTool()