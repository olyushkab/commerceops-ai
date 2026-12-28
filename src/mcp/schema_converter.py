def convert_to_bedrock(tool) -> dict:
    return {
        "toolSpec": {
            "name": tool.name,
            "description": tool.description,
            "inputSchema": {
                "json": tool.input_schema
            }
        }
    }


def convert_all_tools(tools: list) -> list:
    return [
        convert_to_bedrock(tool)
        for tool in tools
    ]