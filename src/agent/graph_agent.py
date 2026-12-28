import operator

import asyncio

from src.mcp.client import MCPToolClient
from src.mcp.schema_converter import convert_all_tools
from typing import TypedDict, Annotated

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command

from src.agent.tool_registry import ToolRegistry
from src.agent.tool_definitions import (
    TOOL_DEFINITIONS,
    INVESTIGATION_TOOL
)
from src.agent.llm_client import SYSTEM_PROMPT
from src.rag.generation import get_llm_client, MODEL_NAME
from src.agent.agent import Agent
from src.tools.inventory_tools import calculate_missing_inventory
from src.tools.investigation_tools import submit_investigation


class AgentState(TypedDict):
    messages: Annotated[list, operator.add]
    stop_reason: str
    final_answer: str


class GraphAgent:

    def __init__(self):
        self.registry = ToolRegistry()
        self.mcp_client = MCPToolClient()

        mcp_tools = asyncio.run(
            self.mcp_client.discover_tools()
        )

        self.mcp_tool_names = {
            tool.name for tool in mcp_tools
        }

        self.mcp_tool_definitions = convert_all_tools(mcp_tools)

        self.native_tool_definitions = [
            tool for tool in TOOL_DEFINITIONS
            if tool["toolSpec"]["name"] == "diagnose_listing"
        ] + [INVESTIGATION_TOOL]

        self.checkpointer = InMemorySaver()
        self.graph = self.build_graph()

    def llm_node(self, state: AgentState) -> dict:

        client = get_llm_client()

        response = client.converse(
            modelId=MODEL_NAME,
            system=[{
                "text": SYSTEM_PROMPT + (
                    "\nWhen the merchant explicitly requests an investigation, "
                    "call the submit_investigation tool. "
                    "Do not ask for confirmation in a text response. "
                    "The tool itself handles human approval. "
                    "Never claim an investigation was submitted "
                    "unless the tool confirms it. "
                    "Respect rejected investigation requests. "
                    "If an investigation is rejected, explicitly state "
                    "that it was NOT submitted. Never say an investigation "
                    "was submitted unless the tool confirms successful submission. "
                    "Do not retry a rejected submission."
                )
            }],
            messages=state["messages"],
            toolConfig={
                "tools": (
                    self.mcp_tool_definitions
                    + self.native_tool_definitions
                    )
                },
            inferenceConfig={
                "temperature": 0.1,
                "maxTokens": 1000
            }
        )

        return {
            "messages": [response["output"]["message"]],
            "stop_reason": response["stopReason"]
        }

    def approve_investigation(self, shipment_id: str) -> dict:

        inventory = calculate_missing_inventory(shipment_id)

        if not inventory:
            return {
                "status": "error",
                "message": "Shipment not found."
            }

        if inventory["quantity_missing"] <= 0:
            return {
                "status": "error",
                "message": "Shipment has no missing inventory."
            }

        decision = interrupt({
            "action": "submit_investigation",
            "shipment_id": shipment_id,
            "quantity_missing": inventory["quantity_missing"],
            "message": "Approve this investigation?"
        })

        if decision is not True:
            return {
                "status": "rejected",
                "message": "Human rejected the investigation."
            }

        try:
            return submit_investigation(shipment_id)

        except Exception as error:
            print(f"Investigation submission failed: {error}")

            return {
                "status": "error",
                "message": "Unable to submit the investigation."
            }

    def tool_node(self, state: AgentState) -> dict:

        assistant_message = state["messages"][-1]
        tool_results = []

        for block in assistant_message["content"]:

            if "toolUse" not in block:
                continue

            tool_use = block["toolUse"]

            tool_name = tool_use["name"]
            arguments = tool_use["input"]
            tool_use_id = tool_use["toolUseId"]

            print(f"Executing tool: {tool_name}")
            print(f"Arguments: {arguments}")

            if tool_name == "submit_investigation":

                result = self.approve_investigation(
                    arguments["shipment_id"]
                )

                status = (
                    "error"
                    if result["status"] == "error"
                    else "success"
                )

            else:

                try:
                    if tool_name in self.mcp_tool_names:
                         result = asyncio.run(
                            self.mcp_client.execute_tool(
                                tool_name,
                                arguments
                            )
                        )
                    elif tool_name == "diagnose_listing":
                        result = self.registry.execute_tool(
                            tool_name,
                            arguments
                        )
                    else:
                        raise ValueError(f"Unknown tool: {tool_name}")

                    status = "success"

                except Exception as error:

                    print(f"Tool execution failed: {error}")

                    result = {
                        "error": "Unable to execute the requested tool."
                    }

                    status = "error"

            print(f"Tool result: {result}")

            tool_results.append({
                "toolResult": {
                    "toolUseId": tool_use_id,
                    "status": status,
                    "content": [
                        {
                            "json": {
                                "result": result
                            }
                        }
                    ]
                }
            })

        if not tool_results:
            raise RuntimeError(
                "The model requested tools but provided no tool calls."
            )

        return {
            "messages": [
                {
                    "role": "user",
                    "content": tool_results
                }
            ]
        }

    def final_answer_node(self, state: AgentState) -> dict:

        assistant_message = state["messages"][-1]

        final_answer = "\n".join(
            block["text"]
            for block in assistant_message["content"]
            if "text" in block
        )

        return {
            "final_answer": Agent.clean_response(
                self, final_answer
            )
        }

    def route_after_llm(self, state: AgentState) -> str:

        if state["stop_reason"] == "tool_use":
            return "tools"

        elif state["stop_reason"] == "end_turn":
            return "final_answer"

        else:
            raise RuntimeError(
                f"Unexpected stop reason: {state['stop_reason']}"
            )

    def build_graph(self):

        workflow = StateGraph(AgentState)

        workflow.add_node("llm", self.llm_node)
        workflow.add_node("tools", self.tool_node)
        workflow.add_node(
            "final_answer", self.final_answer_node
        )

        workflow.add_edge(START, "llm")

        workflow.add_conditional_edges(
            "llm",
            self.route_after_llm,
            {
                "tools": "tools",
                "final_answer": "final_answer"
            }
        )

        workflow.add_edge("tools", "llm")
        workflow.add_edge("final_answer", END)

        return workflow.compile(
            checkpointer=self.checkpointer
        )

    def get_config(self, thread_id: str) -> dict:

        return {
            "configurable": {
                "thread_id": thread_id
            },
            "recursion_limit": 20
        }

    def run(self, question: str, thread_id: str) -> dict:

        initial_state = {
            "messages": [
                {
                    "role": "user",
                    "content": [{"text": question}]
                }
            ],
            "stop_reason": "",
            "final_answer": ""
        }

        return self.graph.invoke(
            initial_state,
            config=self.get_config(thread_id)
        )

    def resume(self, approved: bool, thread_id: str) -> dict:

        if type(approved) is not bool:
            raise ValueError("Approval must be a boolean.")

        return self.graph.invoke(
            Command(resume=approved),
            config=self.get_config(thread_id)
        )


if __name__ == "__main__":

    agent = GraphAgent()

    thread_id = "investigation_001"

    result = agent.run(
     "Calculate how many units are missing from shipment "
     "SHP020 and submit an investigation request.",
        thread_id=thread_id
    )

    while result.get("__interrupt__"):

        approval_request = result["__interrupt__"][0].value

        print("\n--- Human approval required ---")
        print(approval_request)

        decision = input(
            "\nApprove investigation? (yes/no): "
        ).strip().lower()

        while decision not in ("yes", "no"):
            decision = input(
                "Please enter yes or no: "
            ).strip().lower()

        result = agent.resume(
            approved=(decision == "yes"),
            thread_id=thread_id
        )

    print("\nFinal answer:")
    print(result["final_answer"])