import pytest

from src.agent.agent import Agent
from src.agent.tool_registry import ToolRegistry


@pytest.fixture(scope="module")
def agent():
    return Agent()


def test_tool_registry(agent):
    assert len(agent.registry.tools) == 4


def test_execute_tool(agent):
    result = agent.registry.execute_tool(
        "calculate_missing_inventory",
        {"shipment_id": "SHP001"}
    )

    assert result["shipment_id"] == "SHP001"

    assert result["quantity_missing"] == (
        result["quantity_shipped"]
        - result["quantity_received"]
    )


def test_unknown_tool(agent):
    with pytest.raises(ValueError):
        agent.registry.execute_tool("unknown_tool", {})


def test_clean_response(agent):
    text = (
        "<thinking>Internal reasoning</thinking>"
        "<response>There are 8 missing units.</response>"
    )

    assert agent.clean_response(text) == (
        "There are 8 missing units."
    )


def test_clean_plain_response(agent):
    text = "There are no missing units."

    assert agent.clean_response(text) == text