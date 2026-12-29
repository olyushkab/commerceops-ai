import operator
import hashlib

from src.security.validation import (
    validate_question,
    validate_id,
    TOOL_ARGUMENTS,
)
from src.security.guardrails import (
    screen_input,
    validate_output,
    investigation_response,
    SECURITY_PROMPT,
)
from src.security.auth import authorize_tool, authenticate
from src.security.audit import audit_event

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
    investigation_result: dict


class GraphAgent:

    def __init__(self, api_key: str):
        self.merchant_id = authenticate(api_key)
        self.registry = ToolRegistry()
        self.mcp_client = MCPToolClient(api_key=api_key)

        mcp_tools = asyncio.run(
            self.mcp_client.discover_tools()
        )

        mcp_tools = [
            tool for tool in mcp_tools
            if tool.name in TOOL_ARGUMENTS
            and tool.name not in {
                "submit_investigation", "diagnose_listing"
            }
        ]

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
                "text": SYSTEM_PROMPT + SECURITY_PROMPT + (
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

        audit_event(
            "human_approval",
            self.merchant_id,
            "submit_investigation",
            "approved" if decision is True else "rejected"
        )

        if decision is not True:
            return {
                "status": "rejected",
                "message": "Human rejected the investigation."
            }

        try:
            return submit_investigation(shipment_id)

        except Exception as error:
            audit_event(
                "investigation_failure",
                self.merchant_id,
                "submit_investigation",
                "error"
            )

            return {
                "status": "error",
                "message": "Unable to submit the investigation."
            }

    def tool_node(self, state: AgentState) -> dict:

        assistant_message = state["messages"][-1]
        tool_results = []
        action_result = state.get("investigation_result", {})

        for block in assistant_message["content"]:

            if "toolUse" not in block:
                continue

            tool_use = block["toolUse"]

            tool_name = tool_use["name"]
            arguments = tool_use["input"]
            tool_use_id = tool_use["toolUseId"]

            try:
                authorize_tool(
                    self.merchant_id,
                    tool_name,
                    arguments
                )
            except Exception:
                audit_event(
                    "authorization",
                    self.merchant_id,
                    tool_name,
                    "denied"
                )
                result = {"status": "error",
                          "message": "Tool access denied."}
                status = "error"
            else:
                audit_event(
                    "authorization",
                    self.merchant_id,
                    tool_name,
                    "allowed"
                )

                if tool_name == "submit_investigation":
                    if action_result:
                        result = {
                            "status": "error",
                            "message": "Only one investigation attempt is allowed per request."
                        }
                    else:
                        result = self.approve_investigation(
                            arguments["shipment_id"]
                        )
                        action_result = result

                    status = (
                        "success"
                        if result.get("status") == "submitted"
                        else "error"
                    )
                else:
                    try:
                        if tool_name in self.mcp_tool_names:
                            result = asyncio.run(
                                self.mcp_client.execute_tool(
                                    tool_name, arguments
                                )
                            )
                        elif tool_name == "diagnose_listing":
                            result = self.registry.execute_tool(
                                tool_name, arguments
                            )
                        else:
                            raise PermissionError("Tool not allowed.")

                        status = "success"
                    except Exception:
                        result = {"error": "Tool execution failed."}
                        status = "error"

            audit_event(
                "tool_execution",
                self.merchant_id,
                tool_name,
                status
            )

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
            "investigation_result": action_result,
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

        action_result = state.get("investigation_result")

        if action_result:
            final_answer = investigation_response(action_result)
        else:
            final_answer = Agent.clean_response(self, final_answer)

        return {"final_answer": validate_output(final_answer)}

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
                "thread_id": hashlib.sha256(
                    f"{self.merchant_id}:{thread_id}".encode()
                ).hexdigest()
            },
            "recursion_limit": 20
        }

    def run(self, question: str, thread_id: str) -> dict:

        question = validate_question(question)
        screen_input(question)

        snapshot = self.graph.get_state(
            self.get_config(thread_id)
        )
        if snapshot.next:
            raise ValueError("A request is awaiting completion.")

        audit_event(
            "agent_request",
            self.merchant_id,
            status="accepted"
        )

        initial_state = {
            "investigation_result": {},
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

        snapshot = self.graph.get_state(
            self.get_config(thread_id)
        )
        if not any(task.interrupts for task in snapshot.tasks):
            raise ValueError("No pending approval.")

        return self.graph.invoke(
            Command(resume=approved),
            config=self.get_config(thread_id)
        )


if __name__ == "__main__":

    from getpass import getpass

    agent = GraphAgent(
        api_key=getpass("Merchant API key: ")
    )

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