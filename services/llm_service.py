"""LLM Service Module
==================
Handles all communication with Google's Gemini API.
With retry and error handling.
"""

import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from typing import List, Dict, Optional

from app.logging.logger import logger
from app.retry.decorator import retry_llm_call, retry_tool_call

load_dotenv()


class LLMService:
    """A service class that wraps the Gemini API."""

    def __init__(self, model_name: str = "gemini-2.5-flash"):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found. Check your .env file.")

        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name
        self.tools = []

        logger.info(f"LLMService initialized with model: {model_name}")
        print(f"[LLMService] Initialized with model: {model_name}")

    def register_tool(self, tool_instance):
        """Register a tool so Gemini can use it."""
        self.tools.append(tool_instance)
        logger.info(f"Tool registered: {tool_instance.name}")
        print(f"[LLMService] Registered tool: {tool_instance.name}")

    def _build_tool_definitions(self):
        """Build tool definitions in Gemini's expected format with parameters."""
        tool_definitions = []
        for tool in self.tools:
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
                            "description": "The relative path to the image file, e.g. 'data/photo.jpg'"
                        },
                        "question": {
                            "type": "string",
                            "description": "What to ask about the image, e.g. 'Describe this image'"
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
                            "description": "The search query, e.g. 'latest AI news'"
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "Number of results to return (default 5)"
                        }
                    },
                    "required": ["query"]
                }
            elif tool.name == "browser":
                parameters = {
                    "type": "object",
                    "properties": {
                        "url": {
                            "type": "string",
                            "description": "The URL to navigate to, e.g. 'google.com'"
                        },
                        "action": {
                            "type": "string",
                            "description": "What to do: 'get_content' (default), 'screenshot', or 'get_title'"
                        }
                    },
                    "required": ["url"]
                }
            else:
                parameters = {"type": "object", "properties": {}}

            tool_definitions.append(types.Tool(function_declarations=[types.FunctionDeclaration(
                name=tool.name,
                description=tool.description,
                parameters=parameters
            )]))

        return tool_definitions

    @retry_llm_call
    def send_message(self, prompt: str, memory=None) -> str:
        """Send a message to Gemini. Supports tools and memory."""
        try:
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
                logger.info(f"Sending prompt with {len(memory)} previous messages")
                print(f"[LLMService] Sending with {len(memory)} previous messages...")
            else:
                contents = prompt
                logger.info(f"Sending prompt: {prompt[:50]}...")
                print(f"[LLMService] Sending prompt: {prompt[:50]}...")

            tool_definitions = self._build_tool_definitions()

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    tools=tool_definitions if tool_definitions else None
                )
            )

            if response.candidates and response.candidates[0].content.parts:
                part = response.candidates[0].content.parts[0]

                if hasattr(part, 'function_call') and part.function_call:
                    func_call = part.function_call
                    tool_name = func_call.name
                    args = dict(func_call.args) if func_call.args else {}

                    logger.info(f"Tool call detected: {tool_name}({args})")
                    print(f"[LLMService] Tool call detected: {tool_name}({args})")

                    for tool in self.tools:
                        if tool.name == tool_name:
                            result = self._execute_tool_with_retry(tool, args)
                            logger.log_tool_call(tool_name, args, result)
                            print(f"[LLMService] Tool result: {result[:60]}...")

                            return self._send_tool_result(contents, tool_name, args, result, tool_definitions)

                    return f"Error: Tool '{tool_name}' not found."

            logger.info("Response received successfully")
            print(f"[LLMService] Response received.")
            return response.text

        except Exception as e:
            logger.log_error(e, "LLMService.send_message")
            print(f"[LLMService] ERROR: {e}")
            raise

    @retry_tool_call
    def _execute_tool_with_retry(self, tool, args):
        """Execute tool with retry logic."""
        return tool.execute(**args)

    def _send_tool_result(self, contents, tool_name, args, result, tool_definitions):
        """Send tool result back to Gemini for final answer."""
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


llm_service = LLMService()