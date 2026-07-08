"""
LLM Service Module
==================
Handles all communication with Google's Gemini API.
Supports tool calling with proper parameter declarations for:
- calculator
- file_reader
- pdf_reader
- image_analyzer
- internet_search
"""

import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from typing import List, Dict, Optional

# Load environment variables when this module is imported
load_dotenv()


class LLMService:
    """
    A service class that wraps the Gemini API.
    Supports tools and conversation memory.
    """
    
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        """
        Initialize the LLM Service.
        
        Args:
            model_name: Which Gemini model to use.
        """
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found. Check your .env file.")
        
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name
        self.tools = []  # List of tool instances
        
        print(f"[LLMService] Initialized with model: {model_name}")
    
    def register_tool(self, tool_instance):
        """
        Register a tool so Gemini can use it.
        
        Args:
            tool_instance: An object with name, description, and execute() method.
        """
        self.tools.append(tool_instance)
        print(f"[LLMService] Registered tool: {tool_instance.name}")
    
    def _build_tool_definitions(self):
        """
        Build tool definitions in Gemini's expected format with parameters.
        """
        tool_definitions = []
        for tool in self.tools:
            # Define parameters based on tool name
            if tool.name == "calculator":
                parameters = {
                    "type": "object",
                    "properties": {
                        "expression": {
                            "type": "string",
                            "description": "The mathematical expression to evaluate, e.g. '15 * 23 + 7'"
                        }
                    },
                    "required": ["expression"]
                }
            elif tool.name == "file_reader":
                parameters = {
                    "type": "object",
                    "properties": {
                        "file_path": {
                            "type": "string",
                            "description": "The relative path to the file, e.g. 'requirements.txt' or 'main.py'"
                        }
                    },
                    "required": ["file_path"]
                }
            elif tool.name == "pdf_reader":
                parameters = {
                    "type": "object",
                    "properties": {
                        "file_path": {
                            "type": "string",
                            "description": "The relative path to the PDF file, e.g. 'data/report.pdf'"
                        }
                    },
                    "required": ["file_path"]
                }
            elif tool.name == "image_analyzer":
                parameters = {
                    "type": "object",
                    "properties": {
                        "image_path": {
                            "type": "string",
                            "description": "The relative path to the image file, e.g. 'data/photo.jpg' or 'screenshot.png'"
                        },
                        "question": {
                            "type": "string",
                            "description": "What to ask about the image, e.g. 'Describe this image' or 'What text is in this image?'"
                        }
                    },
                    "required": ["image_path"]
                }
            elif tool.name == "internet_search":
                parameters = {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The search query, e.g. 'latest AI news' or 'weather in Lahore'"
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "Number of results to return (default 5)"
                        }
                    },
                    "required": ["query"]
                }
            else:
                parameters = {"type": "object", "properties": {}}
            
            tool_definitions.append(types.Tool(function_declarations=[types.FunctionDeclaration(
                name=tool.name,
                description=tool.description,
                parameters=parameters
            )]))
        
        return tool_definitions
    
    def send_message(self, prompt: str, memory=None) -> str:
        """
        Send a message to Gemini. Supports tools and memory.
        
        Args:
            prompt: The current message from the user.
            memory: A ConversationMemory object containing previous messages.
            
        Returns:
            The AI's response as a string.
        """
        try:
            # Build the contents to send to Gemini
            if memory and len(memory) > 0:
                contents = []
                for msg in memory.get_history():
                    role = "user" if msg["role"] == "user" else "model"
                    contents.append(types.Content(
                        role=role,
                        parts=[types.Part(text=msg["content"])]
                    ))
                contents.append(types.Content(
                    role="user",
                    parts=[types.Part(text=prompt)]
                ))
                print(f"[LLMService] Sending with {len(memory)} previous messages...")
            else:
                contents = prompt
                print(f"[LLMService] Sending prompt: {prompt[:50]}...")
            
            # Build tool definitions
            tool_definitions = self._build_tool_definitions()
            
            # Call Gemini
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    tools=tool_definitions if tool_definitions else None
                )
            )
            
            # Check if Gemini wants to use a tool
            if response.candidates and response.candidates[0].content.parts:
                part = response.candidates[0].content.parts[0]
                
                if hasattr(part, 'function_call') and part.function_call:
                    func_call = part.function_call
                    tool_name = func_call.name
                    args = dict(func_call.args) if func_call.args else {}
                    
                    print(f"[LLMService] Tool call detected: {tool_name}({args})")
                    
                    # Find and execute the tool
                    for tool in self.tools:
                        if tool.name == tool_name:
                            result = tool.execute(**args)
                            print(f"[LLMService] Tool result: {result[:60]}...")
                            
                            # Send result back to Gemini for final answer
                            return self._send_tool_result(contents, tool_name, args, result, tool_definitions)
                    
                    return f"Error: Tool '{tool_name}' not found."
            
            # Normal text response
            print(f"[LLMService] Response received.")
            return response.text
            
        except Exception as e:
            print(f"[LLMService] ERROR: {e}")
            raise
    
    def _send_tool_result(self, contents, tool_name, args, result, tool_definitions):
        """
        Send tool result back to Gemini for final answer.
        """
        tool_response = types.Content(
            role="user",
            parts=[types.Part(
                function_response=types.FunctionResponse(
                    name=tool_name,
                    response={"result": result}
                )
            )]
        )
        
        if isinstance(contents, list):
            new_contents = contents + [tool_response]
        else:
            new_contents = [
                types.Content(role="user", parts=[types.Part(text=contents)]),
                tool_response
            ]
        
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=new_contents,
            config=types.GenerateContentConfig(tools=tool_definitions if tool_definitions else None)
        )
        
        return response.text


# Default instance that can be imported directly
llm_service = LLMService()