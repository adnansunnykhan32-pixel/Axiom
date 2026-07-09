"""MCP Protocol Module
=====================
Model Context Protocol implementation.
Standardizes tool communication across different LLMs.
"""

import json
from typing import Dict, List, Any
from dataclasses import dataclass, asdict


@dataclass
class MCPTool:
    """Standardized tool definition."""
    name: str
    description: str
    parameters: Dict[str, Any]
    
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters
        }


@dataclass
class MCPRequest:
    """Standardized request format."""
    tool_name: str
    parameters: Dict[str, Any]
    
    def to_json(self) -> str:
        return json.dumps({
            "tool": self.tool_name,
            "params": self.parameters
        })


@dataclass
class MCPResponse:
    """Standardized response format."""
    success: bool
    result: str
    error: str = ""
    
    def to_json(self) -> str:
        return json.dumps({
            "success": self.success,
            "result": self.result,
            "error": self.error
        })


class MCPRegistry:
    """Registry for all MCP-compatible tools."""
    
    def __init__(self):
        self.tools: Dict[str, MCPTool] = {}
    
    def register(self, tool: MCPTool):
        """Register a tool."""
        self.tools[tool.name] = tool
        print(f"[MCP] Registered: {tool.name}")
    
    def discover(self) -> List[Dict]:
        """Return all available tools."""
        return [tool.to_dict() for tool in self.tools.values()]
    
    def execute(self, request: MCPRequest) -> MCPResponse:
        """Execute a tool request."""
        if request.tool_name not in self.tools:
            return MCPResponse(
                success=False,
                result="",
                error=f"Tool '{request.tool_name}' not found"
            )
        
        # In real implementation, this would route to actual tool
        return MCPResponse(
            success=True,
            result=f"Executed {request.tool_name} with params: {request.parameters}"
        )


class MCPAdapter:
    """Adapts existing tools to MCP format."""
    
    def __init__(self, llm_service):
        self.llm_service = llm_service
        self.registry = MCPRegistry()
        self._register_existing_tools()
    
    def _register_existing_tools(self):
        """Convert existing tools to MCP format."""
        for tool in self.llm_service.tools:
            mcp_tool = MCPTool(
                name=tool.name,
                description=tool.description,
                parameters=self._extract_params(tool)
            )
            self.registry.register(mcp_tool)
    
    def _extract_params(self, tool) -> Dict:
        """Extract parameters from existing tool."""
        # Map tool names to parameter schemas
        param_map = {
            "calculator": {
                "expression": {"type": "string", "required": True}
            },
            "file_reader": {
                "file_path": {"type": "string", "required": True}
            },
            "pdf_reader": {
                "file_path": {"type": "string", "required": True}
            },
            "image_analyzer": {
                "image_path": {"type": "string", "required": True},
                "question": {"type": "string", "required": False}
            },
            "internet_search": {
                "query": {"type": "string", "required": True},
                "max_results": {"type": "integer", "required": False}
            },
            "browser": {
                "url": {"type": "string", "required": True},
                "action": {"type": "string", "required": False}
            }
        }
        return param_map.get(tool.name, {})
    
    def list_tools(self) -> str:
        """List all MCP tools as JSON."""
        tools = self.registry.discover()
        return json.dumps(tools, indent=2)
    
    def call_tool(self, tool_name: str, params: Dict) -> str:
        """Call a tool through MCP protocol."""
        request = MCPRequest(tool_name=tool_name, parameters=params)
        response = self.registry.execute(request)
        return response.to_json()