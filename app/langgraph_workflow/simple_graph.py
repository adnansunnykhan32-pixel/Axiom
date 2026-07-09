"""Simple LangGraph Workflow
===========================
A basic graph that routes tasks to correct agent.
"""

from typing import TypedDict
from langgraph.graph import StateGraph, END
import re


class AgentState(TypedDict):
    """State that flows through the graph."""
    task: str
    agent_name: str
    result: str
    done: bool


class LangGraphWorkflow:
    """A simple workflow using LangGraph."""

    def __init__(self, coordinator):
        self.coordinator = coordinator
        self.graph = self._build_graph()

    def _build_graph(self):
        """Build the state graph."""
        
        workflow = StateGraph(AgentState)

        # Add nodes
        workflow.add_node("classify", self._classify_task)
        workflow.add_node("execute", self._execute_task)
        workflow.add_node("reflect", self._reflect_result)

        # Add edges
        workflow.set_entry_point("classify")
        workflow.add_edge("classify", "execute")
        workflow.add_edge("execute", "reflect")
        
        # Conditional edge
        workflow.add_conditional_edges(
            "reflect",
            self._should_end,
            {
                True: END,
                False: "execute"
            }
        )

        return workflow.compile()

    def _classify_task(self, state: AgentState) -> AgentState:
        """Classify which agent should handle this task."""
        print(f"[LangGraph] Classifying: {state['task']}")
        
        task = state["task"].lower()
        
        if any(kw in task for kw in ["search", "find", "news", "latest"]):
            state["agent_name"] = "research"
        elif any(kw in task for kw in ["calculate", "math", "+", "-", "*", "/"]) and re.search(r'\d', task):
            state["agent_name"] = "math"
        elif any(kw in task for kw in ["read", "file", "show me"]) and re.search(r'\.\w+', task):
            state["agent_name"] = "file"
        elif any(kw in task for kw in ["go to", "website", "browse"]) or ".com" in task:
            state["agent_name"] = "browser"
        else:
            state["agent_name"] = "llm"
        
        print(f"[LangGraph] → Routed to: {state['agent_name']}")
        return state

    def _execute_task(self, state: AgentState) -> AgentState:
        """Execute the task using the classified agent."""
        print(f"[LangGraph] Executing with: {state['agent_name']}")
        
        for agent in self.coordinator.agents:
            if agent.name.lower().replace("agent", "") == state["agent_name"]:
                state["result"] = agent.execute(state["task"])
                break
        else:
            state["result"] = self.coordinator.llm_service.send_message(state["task"])
        
        return state

    def _reflect_result(self, state: AgentState) -> AgentState:
        """Check if result is satisfactory."""
        print(f"[LangGraph] Reflecting on result...")
        
        if "error" in state["result"].lower() or "failed" in state["result"].lower():
            state["done"] = False
            print(f"[LangGraph] ❌ Result has issues, will retry")
        else:
            state["done"] = True
            print(f"[LangGraph] ✅ Result looks good")
        
        return state

    def _should_end(self, state: AgentState) -> bool:
        """Determine if workflow should end."""
        return state.get("done", True)

    def run(self, task: str) -> str:
        """Run the workflow on a task."""
        print(f"\n🔄 [LangGraph] Starting workflow for: {task}")
        
        initial_state = {
            "task": task,
            "agent_name": "",
            "result": "",
            "done": False
        }
        
        final_state = self.graph.invoke(initial_state)
        return final_state["result"]