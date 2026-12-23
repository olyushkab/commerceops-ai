import re

from src.agent.llm_client import invoke_llm
from src.agent.tool_registry import ToolRegistry


class Agent:

    def __init__(self):
        self.registry = ToolRegistry()
        self.max_iterations = 10

    def clean_response(self, text: str) -> str:
        text = re.sub(
            r"<thinking>.*?</thinking>",
            "",
            text,
            flags=re.DOTALL
        )

        text = text.replace("<response>", "")
        text = text.replace("</response>", "")

        return text.strip()

    def run(self, question: str) -> str:

        messages = [
            {
                "role": "user",
                "content": [{"text": question}]
            }
        ]

        for iteration in range(self.max_iterations):

            response = invoke_llm(messages)

            assistant_message = response["output"]["message"]
            messages.append(assistant_message)

            stop_reason = response["stopReason"]

            if stop_reason == "end_turn":

                final_answer = "\n".join(
                    block["text"]
                    for block in assistant_message["content"]
                    if "text" in block
                )

                return self.clean_response(final_answer)

            elif stop_reason == "tool_use":

                tool_results = []

                for block in assistant_message["content"]:

                    if "toolUse" in block:

                        tool_use = block["toolUse"]

                        tool_name = tool_use["name"]
                        arguments = tool_use["input"]
                        tool_use_id = tool_use["toolUseId"]

                        print(f"Executing tool: {tool_name}")
                        print(f"Arguments: {arguments}")

                        try:
                            result = self.registry.execute_tool(
                                tool_name,
                                arguments
                            )

                            status = "success"

                        except Exception as error:
                            print(f"Tool execution failed: {error}")

                            result = {
                                "error": (
                                    "Unable to execute the requested tool."
                                )
                            }

                            status = "error"

                        print(f"Tool result: {result}")

                        tool_results.append(
                            {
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
                            }
                        )

                if not tool_results:
                    raise RuntimeError(
                        "The model requested tool execution "
                        "but provided no tool calls."
                    )

                messages.append(
                    {
                        "role": "user",
                        "content": tool_results
                    }
                )

            else:
                raise RuntimeError(
                    f"Unexpected stop reason: {stop_reason}"
                )

        raise RuntimeError(
            "Agent reached the maximum number of iterations."
        )


if __name__ == "__main__":

    agent = Agent()

    question = (
        "Find all shipments for merchant M001 "
        "and check whether any of them have missing inventory."
    )

    answer = agent.run(question)

    print("\nFinal answer:")
    print(answer)