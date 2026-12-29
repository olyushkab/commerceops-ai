from unittest.mock import patch

import pytest

from src.agent.graph_agent import GraphAgent


@pytest.fixture
def setup_agent():

    with (
        patch("src.agent.graph_agent.ToolRegistry"),
        patch("src.agent.graph_agent.get_llm_client") as client,
        patch(
            "src.agent.graph_agent.calculate_missing_inventory"
        ) as inventory,
        patch(
            "src.agent.graph_agent.submit_investigation"
        ) as submit
    ):

        inventory.return_value = {
            "shipment_id": "SHP020",
            "quantity_shipped": 343,
            "quantity_received": 335,
            "quantity_missing": 8
        }

        submit.return_value = {
            "investigation_id": 1,
            "shipment_id": "SHP020",
            "quantity_missing": 8,
            "status": "submitted"
        }

        client.return_value.converse.side_effect = [
            {
                "stopReason": "tool_use",
                "output": {
                    "message": {
                        "role": "assistant",
                        "content": [{
                            "toolUse": {
                                "toolUseId": "test_tool_1",
                                "name": "submit_investigation",
                                "input": {
                                    "shipment_id": "SHP020"
                                }
                            }
                        }]
                    }
                }
            },
            {
                "stopReason": "end_turn",
                "output": {
                    "message": {
                        "role": "assistant",
                        "content": [{
                            "text": "Request processed."
                        }]
                    }
                }
            }
        ]

        with patch.dict(
            "os.environ",
            {"MERCHANT_API_KEYS": '{"M001": "test-key"}'}
        ):
            yield GraphAgent(api_key="test-key"), submit


def test_pause_before_approval(setup_agent):

    agent, submit = setup_agent

    result = agent.run(
        "Submit investigation for SHP020",
        thread_id="test_pause"
    )

    assert result.get("__interrupt__")
    submit.assert_not_called()


def test_rejection_prevents_submission(setup_agent):

    agent, submit = setup_agent

    agent.run(
        "Submit investigation for SHP020",
        thread_id="test_rejection"
    )

    result = agent.resume(
        approved=False,
        thread_id="test_rejection"
    )

    assert not result.get("__interrupt__")
    submit.assert_not_called()
    assert "No investigation was submitted" in result["final_answer"]


def test_approval_allows_submission(setup_agent):

    agent, submit = setup_agent

    agent.run(
        "Submit investigation for SHP020",
        thread_id="test_approval"
    )

    result = agent.resume(
        approved=True,
        thread_id="test_approval"
    )

    assert not result.get("__interrupt__")
    submit.assert_called_once_with("SHP020")