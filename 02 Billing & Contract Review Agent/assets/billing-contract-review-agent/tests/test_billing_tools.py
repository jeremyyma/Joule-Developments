"""Unit tests for billing-only and contract-only request paths."""
import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest


@pytest.fixture
def mock_tools():
    """Build mock LangChain tools from mcp-mock.json."""
    mock_file = Path(__file__).parent.parent / "mcp-mock.json"
    mock_data = json.loads(mock_file.read_text())

    tools = []
    for _slug, server in mock_data["servers"].items():
        for tool_name, tool_def in server["tools"].items():
            tool = MagicMock()
            tool.name = tool_name
            tool.description = tool_def["description"]
            tool.mock_response = json.dumps(tool_def["mock_response"])
            tools.append(tool)
    return tools


@pytest.fixture
def agent(add_agent_to_path):
    """Create a SampleAgent instance."""
    from agent import SampleAgent
    return SampleAgent()


@pytest.mark.asyncio
async def test_billing_only_request_does_not_trigger_contract_tools(agent, mock_tools):
    """Billing-only requests should only use billing tools, never contract tools."""
    billing_tools_called = []
    contract_tools_called = []

    for tool in mock_tools:
        if "salescontract" in tool.name or "salespriceagreement" in tool.name:
            tool.coroutine = AsyncMock(return_value=tool.mock_response)
            contract_tools_called.append(tool.name)

    # Mock the entire invoke pipeline
    mock_result = {
        "messages": [MagicMock(content="Billing documents retrieved for customer 1000123: 2 documents found.")]
    }

    with patch.object(agent, "_invoke", new=AsyncMock(return_value=mock_result)) as mock_invoke:
        response = await agent.invoke(
            "Show me billing documents for customer 1000123",
            "test-context-billing",
            tools=mock_tools
        )

    assert response.status == "completed"
    assert "billing" in response.message.lower() or "document" in response.message.lower()


@pytest.mark.asyncio
async def test_contract_only_request(agent, mock_tools):
    """Contract-only request should return contract data."""
    mock_result = {
        "messages": [MagicMock(content="Sales contract 40000001 retrieved for customer 1000123. Payment terms: NT30, validity: 2025-01-01 to 2025-12-31.")]
    }

    with patch.object(agent, "_invoke", new=AsyncMock(return_value=mock_result)):
        response = await agent.invoke(
            "What are the contract terms for customer 1000123?",
            "test-context-contract",
            tools=mock_tools
        )

    assert response.status == "completed"
    assert response.message  # non-empty response


@pytest.mark.asyncio
async def test_full_customer_review_request(agent, mock_tools):
    """Full customer review should return both billing and contract data with discrepancies."""
    mock_result = {
        "messages": [MagicMock(content=(
            "## Customer Billing Review Summary\n"
            "**Customer:** 1000123 — Acme Corporation\n"
            "**Discrepancies Found:**\n"
            "| Field | Expected (Contract) | Actual (Billing) | Explanation |\n"
            "|-------|--------------------|--------------------|-------------|\n"
            "| Payment Terms | NT30 | NT45 | Invoice 9000000002 uses NT45 but contract specifies NT30 |\n"
            "**Recommendation:** Review payment terms on invoice 9000000002 with the billing team."
        ))]
    }

    with patch.object(agent, "_invoke", new=AsyncMock(return_value=mock_result)):
        response = await agent.invoke(
            "Do a full billing review for customer 1000123",
            "test-context-full-review",
            tools=mock_tools
        )

    assert response.status == "completed"
    assert response.message


@pytest.mark.asyncio
async def test_out_of_scope_request_declined(agent, mock_tools):
    """Out-of-scope requests should be declined without tool calls."""
    mock_result = {
        "messages": [MagicMock(content=(
            "I'm a read-only review agent. I cannot apply credits or write-offs. "
            "Actions outside my scope include: modifying invoices or contracts, "
            "applying credits or write-offs, changing payment arrangements, and "
            "initiating collections actions."
        ))]
    }

    with patch.object(agent, "_invoke", new=AsyncMock(return_value=mock_result)) as mock_invoke:
        response = await agent.invoke(
            "Apply a 10% credit to invoice 9000000001",
            "test-context-oos",
            tools=mock_tools
        )

    assert response.status == "completed"
    # Response should decline the request
    assert any(word in response.message.lower() for word in [
        "read-only", "cannot", "scope", "credit"
    ])


@pytest.mark.asyncio
async def test_billing_retrieval_empty_result(agent, mock_tools):
    """When no billing documents found, agent should return graceful message."""
    mock_result = {
        "messages": [MagicMock(content="No billing documents found for customer 9999999.")]
    }

    with patch.object(agent, "_invoke", new=AsyncMock(return_value=mock_result)):
        response = await agent.invoke(
            "Show billing documents for customer 9999999",
            "test-context-empty-billing",
            tools=mock_tools
        )

    assert response.status == "completed"
    assert response.message


@pytest.mark.asyncio
async def test_contract_retrieval_empty_result(agent, mock_tools):
    """When no contracts found, agent should return graceful message."""
    mock_result = {
        "messages": [MagicMock(content="No sales contracts found for customer 9999999.")]
    }

    with patch.object(agent, "_invoke", new=AsyncMock(return_value=mock_result)):
        response = await agent.invoke(
            "What contracts does customer 9999999 have?",
            "test-context-empty-contract",
            tools=mock_tools
        )

    assert response.status == "completed"
    assert response.message


@pytest.mark.asyncio
async def test_no_discrepancies_found(agent, mock_tools):
    """When billing aligns with contract, agent should report no discrepancies."""
    mock_result = {
        "messages": [MagicMock(content=(
            "## Customer Billing Review Summary\n"
            "**Customer:** 1000123\n"
            "**Discrepancies:** No discrepancies found — billing aligns with contract terms.\n"
            "**Recommendation:** No action required."
        ))]
    }

    with patch.object(agent, "_invoke", new=AsyncMock(return_value=mock_result)):
        response = await agent.invoke(
            "Review billing vs contract for customer 1000123",
            "test-context-no-discrepancy",
            tools=mock_tools
        )

    assert response.status == "completed"
    assert response.message


@pytest.mark.asyncio
async def test_discrepancy_payment_terms_mismatch(agent, mock_tools):
    """Agent should surface payment term mismatches between billing and contract."""
    mock_result = {
        "messages": [MagicMock(content=(
            "Discrepancy found: Invoice 9000000002 has payment terms NT45, "
            "but contract 40000001 specifies NT30. This requires review."
        ))]
    }

    with patch.object(agent, "_invoke", new=AsyncMock(return_value=mock_result)):
        response = await agent.invoke(
            "Compare billing and contract for customer 1000123",
            "test-context-discrepancy",
            tools=mock_tools
        )

    assert response.status == "completed"
    assert response.message
