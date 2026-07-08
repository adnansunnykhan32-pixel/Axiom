"""
Image Analyzer Tool
===================
Analyzes images using Gemini's vision capabilities.
Gemini can describe, read text from, and answer questions about images.
"""

import os
from app.tools.base_tool import BaseTool
from google import genai
from google.genai import types


class ImageAnalyzer(BaseTool):
    """
    A tool to analyze images using Gemini's vision model.
    
    Supports:
    - Describing what's in an image
    - Reading text from images (OCR)
    - Answering questions about image content
    """
    
    @property
    def name(self) -> str:
        return "image_analyzer"
    
    @property
    def description(self) -> str:
        return (
            "Analyze an image file. Use this when the user asks about an image, "
            "wants to know what's in a picture, needs text extracted from an image, "
            "or wants to understand a diagram, chart, or screenshot. "
            "Examples: 'Describe this image.jpg', 'What does chart.png show?', "
            "'Read the text from receipt.png'"
        )
    
    def execute(self, image_path: str, question: str = "Describe this image in detail.") -> str:
        """
        Analyze an image and answer a question about it.
        
        Args:
            image_path: Path to the image file.
            question: What to ask about the image.
            
        Returns:
            Gemini's analysis of the image.
        """
        try:
            # Security: Normalize path
            full_path = os.path.abspath(image_path)
            project_root = os.path.abspath(".")
            
            if not full_path.startswith(project_root):
                return "Error: Access denied. Can only read files within the project directory."
            
            if not os.path.exists(full_path):
                return f"Error: Image '{image_path}' not found."
            
            # Check file extension
            valid_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp')
            if not image_path.lower().endswith(valid_extensions):
                return f"Error: '{image_path}' is not a valid image file. Supported: {valid_extensions}"
            
            # Read image file
            with open(full_path, "rb") as f:
                image_data = f.read()
            
            # Determine MIME type
            ext = image_path.lower().split('.')[-1]
            mime_types = {
                'png': 'image/png',
                'jpg': 'image/jpeg',
                'jpeg': 'image/jpeg',
                'gif': 'image/gif',
                'webp': 'image/webp',
                'bmp': 'image/bmp'
            }
            mime_type = mime_types.get(ext, 'image/jpeg')
            
            # Create a new client for image analysis (uses same API key)
            api_key = os.getenv("GEMINI_API_KEY")
            client = genai.Client(api_key=api_key)
            
            # Send image + question to Gemini
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[
                    types.Content(
                        role="user",
                        parts=[
                            types.Part(text=question),
                            types.Part(
                                inline_data=types.Blob(
                                    mime_type=mime_type,
                                    data=image_data
                                )
                            )
                        ]
                    )
                ]
            )
            
            return f"Image Analysis of '{image_path}':\n\n{response.text}"
            
        except Exception as e:
            return f"Error analyzing image '{image_path}': {str(e)}"


# Create instance
image_analyzer = ImageAnalyzer()