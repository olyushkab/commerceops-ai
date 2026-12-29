import os
import asyncio
import sys
import json
from src.mcp.schema_converter import convert_all_tools

from mcp import Client, StdioServerParameters


class MCPToolClient:

    def __init__(self, api_key: str = ''):
        self.server_params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "src.mcp.server"],
            env={
                **os.environ,
                "COMMERCEOPS_SESSION_KEY": api_key
            },
        )

    async def discover_tools(self):
        async with Client(self.server_params) as client:
            result = await client.list_tools()
            return result.tools

    async def execute_tool(self, tool_name: str, arguments: dict):

        async with Client(self.server_params) as client:

            result = await client.call_tool(
                tool_name,
                arguments
            )

            if result.is_error:
                raise RuntimeError(str(result.content))

            # Prefer structured data when available
            if result.structured_content is not None:
                return result.structured_content

            # Extract all text content blocks
            text_blocks = [
                block.text
                for block in result.content
                if hasattr(block, "text")
            ]

            if not text_blocks:
                return None

            # Parse JSON responses
            parsed_results = []

            for text in text_blocks:
                try:
                    parsed_results.append(json.loads(text))
                except json.JSONDecodeError:
                    parsed_results.append(text)

            # Return one result directly, multiple results as a list
            if len(parsed_results) == 1:
                return parsed_results[0]

            return parsed_results


async def main():
    mcp_client = MCPToolClient()

    tools = await mcp_client.discover_tools()
    bedrock_tools = convert_all_tools(tools)

    print("\nBedrock tool definitions:")
    print(json.dumps(bedrock_tools, indent=2))

    print("Available MCP tools:")

    for tool in tools:
        print(f"- {tool.name}: {tool.description}")

    result = await mcp_client.execute_tool(
        "calculate_shipment_missing_inventory",
        {"shipment_id": "SHP020"}
    )

    print("\nTool result:")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())