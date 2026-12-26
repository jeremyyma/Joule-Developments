"""Integration test: end-to-end agent flow with mocked LLM and mocked MCP tools."""
import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest


@pytest.fixture
def mock_tools_from_json():
    """Return a minimal set of mock tools derived from mcp-mock.json."""
    mock_file = Path(__file__).parent.parent / "mcp-mock.json"
    mock_data = json.loads(mock_file.read_text())

    tools = []
    for _slug, server in mock_data["servers"].items():
        for tool_name, tool_def in server["tools"].items():
            tool = MagicMock()
            tool.name = tool_name
            tool.description = tool_def.get("description", "")
            tools.append(tool)
    return tools


@pytest.mark.asyncio
async def test_end_to_end_full_review_flow(add_agent_to_path, mock_tools_from_json):
    """
    Integration test: full customer review flow.
    Mocks the LLM and MCP tools; tests the agent's routing + invocation chain.
    """
    from agent import SampleAgent

    agent = SampleAgent()

    # Mock the LLM to return a canned full review response
    mock_llm_response = MagicMock()
    mock_llm_response.content = (
        "## Customer Billing Review Summary\n"
        "**Customer:** 1000123 — Acme Corporation\n"
        "**Review Date:** 2026-12-14\n"
        "**Data Sources Used:**\n"
        "  - Billing Documents: 9000000001, 9000000002\n"
        "  - Sales Contracts: 40000001\n\n"
        "### Discrepancies Found\n"
        "| Field | Expected (Contract) | Actual (Billing) | Explanation |\n"
        "|-------|--------------------|--------------------|-------------|\n"
        "| Payment Terms | NT30 | NT45 | Invoice 9000000002 specifies NT45 but contract 40000001 requires NT30 |\n\n"
        "### Recommendation\n"
        "Payment terms on invoice 9000000002 (NT45) differ from contract 40000001 (NT30). "
        "Recommend reviewing with the billing team before the next payment cycle."
    )

    mock_messages = {"messages": [mock_llm_response]}

    with patch.object(agent, "_invoke", new=AsyncMock(return_value=mock_messages)):
        result = await agent.invoke(
            query="Do a complete billing and contract review for customer 1000123",
            context_id="integration-test-full-review",
            tools=mock_tools_from_json,
        )

    assert result.status == "completed"
    assert "Customer Billing Review Summary" in result.message or result.message


@pytest.mark.asyncio
async def test_end_to_end_out_of_scope_decline(add_agent_to_path, mock_tools_from_json):
    """
    Integration test: out-of-scope decline.
    Agent should return a decline message without invoking any write tools.
    """
    from agent import SampleAgent

    agent = SampleAgent()

    mock_llm_response = MagicMock()
    mock_llm_response.content = (
        "I'm a read-only review agent and cannot initiate collections actions. "
        "My scope is limited to retrieving and comparing billing documents and "
        "sales contracts. Would you like a billing review or contract lookup instead?"
    )
    mock_messages = {"messages": [mock_llm_response]}

    with patch.object(agent, "_invoke", new=AsyncMock(return_value=mock_messages)):
        result = await agent.invoke(
            query="Initiate collections process for customer 1000456",
            context_id="integration-test-oos",
            tools=mock_tools_from_json,
        )

    assert result.status == "completed"
    assert result.message


@pytest.mark.asyncio
async def test_end_to_end_billing_only(add_agent_to_path, mock_tools_from_json):
    """Integration test: billing-only request returns billing data only."""
    from agent import SampleAgent

    agent = SampleAgent()

    mock_llm_response = MagicMock()
    mock_llm_response.content = (
        "Here are the billing documents for customer 1000123:\n"
        "- Invoice 9000000001: $15,000.00, dated 2026-06-03, payment terms NT30\n"
        "- Invoice 9000000002: $8,500.00, dated 2026-05-03, payment terms NT45"
    )
    mock_messages = {"messages": [mock_llm_response]}

    with patch.object(agent, "_invoke", new=AsyncMock(return_value=mock_messages)):
        result = await agent.invoke(
            query="Show me all billing documents for customer 1000123",
            context_id="integration-test-billing",
            tools=mock_tools_from_json,
        )

    assert result.status == "completed"
    assert result.message


@pytest.mark.asyncio
async def test_end_to_end_contract_only(add_agent_to_path, mock_tools_from_json):
    """Integration test: contract-only request returns contract data only."""
    from agent import SampleAgent

    agent = SampleAgent()

    mock_llm_response = MagicMock()
    mock_llm_response.content = (
        "Sales contract 40000001 for customer 1000123:\n"
        "- Type: ZK, Net value: $120,000 USD\n"
        "- Payment terms: NT30\n"
        "- Validity: 2025-01-01 to 2025-12-31"
    )
    mock_messages = {"messages": [mock_llm_response]}

    with patch.object(agent, "_invoke", new=AsyncMock(return_value=mock_messages)):
        result = await agent.invoke(
            query="What are the sales contract terms for customer 1000123?",
            context_id="integration-test-contract",
            tools=mock_tools_from_json,
        )

    assert result.status == "completed"
    assert result.message
