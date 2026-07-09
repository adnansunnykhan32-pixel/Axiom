"""Main Entry Point
================
Interactive chat with:
- Persistent memory (SQLite)
- 6 Tools
- Task Planning
- Self-Correction
- Multi-Agent Architecture
- LangGraph Workflow
- MCP Protocol
- Logging System
- Config System
"""

from app.config.settings import settings
from services.llm_service import llm_service
from app.memory.conversation_memory import ConversationMemory
from app.planner.task_planner import TaskPlanner
from app.reflection.self_corrector import SelfCorrector
from app.agents.specialized_agents import (
    ResearchAgent, MathAgent, FileAgent, BrowserAgent, CoordinatorAgent
)
from app.langgraph_workflow.simple_graph import LangGraphWorkflow
from app.mcp.protocol import MCPAdapter
from app.logging.logger import logger
from app.tools.calculator_tool import calculator_tool
from app.tools.file_reader_tool import file_reader_tool
from app.tools.pdf_reader_tool import pdf_reader_tool
from app.tools.image_analyzer import image_analyzer
from app.tools.internet_search_tool import internet_search_tool
from app.tools.browser_tool import browser_tool


def main():
    """Interactive chat loop with config system."""
    print("=" * 60)
    print(f"🤖 {settings.app_name} v{settings.app_version}")
    print(f"   Model: {settings.llm_model}")
    print(f"   Memory: {settings.memory_type}")
    print(f"   Log Level: {settings.log_level}")
    print("=" * 60)
    print("Modes: plan | agent | graph | mcp")
    print("Commands: exit | quit | history | reload")
    print("=" * 60)

    # Register only enabled tools from config
    all_tools = {
        "calculator": calculator_tool,
        "file_reader": file_reader_tool,
        "pdf_reader": pdf_reader_tool,
        "image_analyzer": image_analyzer,
        "internet_search": internet_search_tool,
        "browser": browser_tool
    }

    for tool_name in settings.enabled_tools:
        if tool_name in all_tools:
            llm_service.register_tool(all_tools[tool_name])

    # Create self-corrector and planner
    corrector = SelfCorrector(llm_service)
    planner = TaskPlanner(llm_service, self_corrector=corrector)

    # Create multi-agent system
    coordinator = CoordinatorAgent(llm_service)
    coordinator.register_agent(ResearchAgent(llm_service, internet_search_tool))
    coordinator.register_agent(MathAgent(llm_service, calculator_tool))
    coordinator.register_agent(FileAgent(llm_service, file_reader_tool, pdf_reader_tool))
    coordinator.register_agent(BrowserAgent(llm_service, browser_tool))

    # Create LangGraph workflow
    graph = LangGraphWorkflow(coordinator)

    # Create MCP adapter
    mcp = MCPAdapter(llm_service)

    # Create memory
    memory = ConversationMemory()

    while True:
        print()
        user_input = input("📝 You: ").strip()

        if user_input.lower() in ["exit", "quit", "bye"]:
            print(f"\n👋 Goodbye!")
            break

        if user_input.lower() == "history":
            print(f"\n📊 Conversation ID: {memory.conversation_id}")
            print(f"📊 Messages: {len(memory)}")
            continue

        if user_input.lower() == "reload":
            settings.reload()
            logger.info("Configuration reloaded")
            continue

        if user_input.lower().startswith("plan "):
            task = user_input[5:]
            print(f"\n📋 Planning: {task}")
            plan = planner.create_plan(task)
            result = planner.execute_plan()
            print(f"\n✅ Result:\n{result}")
            memory.add_user_message(f"[PLANNED] {task}")
            memory.add_model_message(result)
            continue

        if user_input.lower().startswith("agent "):
            task = user_input[6:]
            print(f"\n🤖 Agent: {task}")
            result = coordinator.execute(task)
            print(f"\n✅ Result:\n{result}")
            memory.add_user_message(f"[AGENT] {task}")
            memory.add_model_message(result)
            continue

        if user_input.lower().startswith("graph "):
            task = user_input[6:]
            print(f"\n🔄 LangGraph: {task}")
            result = graph.run(task)
            print(f"\n✅ Result:\n{result}")
            memory.add_user_message(f"[GRAPH] {task}")
            memory.add_model_message(result)
            continue

        if user_input.lower() == "mcp list":
            print(f"\n📋 MCP Tools:")
            print(mcp.list_tools())
            memory.add_user_message("[MCP] list tools")
            memory.add_model_message("Listed MCP tools")
            continue

        if user_input.lower().startswith("mcp call "):
            parts = user_input[9:].split(" ", 1)
            if len(parts) == 2:
                tool_name, params_str = parts
                try:
                    import json
                    params = json.loads(params_str)
                    result = mcp.call_tool(tool_name, params)
                    print(f"\n✅ MCP Result:\n{result}")
                    memory.add_user_message(f"[MCP] call {tool_name}")
                    memory.add_model_message(result)
                except json.JSONDecodeError:
                    print("❌ Invalid JSON parameters")
            else:
                print("❌ Usage: mcp call tool_name {\"param\":\"value\"}")
            continue

        if not user_input:
            continue

        # Normal chat
        memory.add_user_message(user_input)

        try:
            response = llm_service.send_message(user_input, memory=memory)
            memory.add_model_message(response)
            print(f"\n🤖 Gemini: {response}")
        except Exception as e:
            logger.log_error(e, "main.chat_loop")
            print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()