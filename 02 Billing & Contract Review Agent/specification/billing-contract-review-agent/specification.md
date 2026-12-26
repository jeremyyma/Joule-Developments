# Specification: billing-contract-review-agent

> **Guidelines**: Read all applicable guidelines before executing ANY tasks below:
> - [guidelines.md](../guidelines.md) — Universal execution rules
> - [guidelines-agent.md](../guidelines-agent.md) — Universal agent patterns
> - [guidelines-agent-python.md](../guidelines-agent-python.md) — Python implementation details
> - [guidelines-agent-skills.md](../guidelines-agent-skills.md) — Runtime skills patterns
> - [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) — MCP integration patterns

---

## Basic Setup

- [x] Read `product-requirements-document.md` and `intent.md` for full context
- [x] Bootstrap agent code in `assets/billing-contract-review-agent/` using instructions from the sap-agent-bootstrap section. (invoke from inside `assets/billing-contract-review-agent/`, use copy commands — do NOT create files manually)
- [x] Install dependencies, validate the agent starts and responds at `/.well-known/agent.json`

---

## Runtime Skills

- [x] Create a runtime skill `assets/billing-contract-review-agent/app/skills/billing-review/SKILL.md` covering:
  - Request classification rules (billing-only vs. contract-only vs. full review vs. out-of-scope)
  - Out-of-scope action list: modifying invoices, applying credits/write-offs, changing payment arrangements, initiating collections
  - Comparison logic: how to identify mismatches between billing document fields and contract terms (payment terms, amounts, prices, validity)
  - Customer Billing Review Summary output template: sections for customer ID, data sources used, discrepancies found (table), and justified recommendation

---

## Project-Specific Tasks

### Request Classification & Routing

- [x] Implement intent/request classifier in `app/agent.py` system prompt that routes to exactly one of four paths:
  - **billing-only**: retrieve billing documents only
  - **contract-only**: retrieve sales contract data only
  - **full-customer-review**: retrieve both, compare, and produce summary
  - **out-of-scope**: decline clearly and explain what the agent can/cannot do
- [x] Ensure the agent never conflates paths — a billing-only request must NOT trigger contract retrieval and vice versa

### Read-Only Guardrails

- [x] Add explicit system prompt guardrails:
  - The agent MUST NOT modify invoices, contracts, or any SAP data
  - The agent MUST NOT apply credits, write-offs, or payment arrangements
  - The agent MUST NOT initiate or trigger collections actions
  - The agent MUST decline any such request clearly and immediately
- [x] Only expose GET/read tools in MCP tool scope — no create, update, or delete operations

### Billing Document Retrieval

- [x] Implement task to retrieve billing documents for a specified customer using the MCP tool generated from `CE_BILLINGDOCUMENT_0001` API
- [x] Extract key billing fields: document number, billing date, net amount, payment terms, billing type, customer reference
- [x] Handle the case where no billing documents are found for the customer

### Sales Contract Retrieval

- [x] Implement task to retrieve sales contract details for a specified customer using the MCP tool generated from `CE_SALESCONTRACT_0001` API
- [x] Extract key contract fields: contract number, validity start/end, payment terms, net value, sold-to party, contract items with pricing
- [x] Handle the case where no contracts are found for the customer

### Discrepancy Detection & Comparison (full-review path only)

- [x] Implement comparison logic that detects mismatches between:
  - Payment terms in billing document vs. contract
  - Billed amounts vs. contract net value / pricing conditions
  - Billing date vs. contract validity period (flag billing outside contract validity)
- [x] Present each discrepancy with: field name, expected value (from contract), actual value (from billing), and a plain-language explanation
- [x] Include a "No discrepancies found" outcome if everything aligns

### Customer Billing Review Summary Output

- [x] Implement structured summary output for the full-review path with sections:
  1. **Customer** — customer ID and name
  2. **Data sources** — billing document IDs and contract IDs used
  3. **Discrepancies** — table of field / expected / actual / explanation (or "None found")
  4. **Recommendation** — justified conclusion referencing specific findings
- [x] Ensure billing-only and contract-only paths return a concise data summary (not the full review template)
- [x] Ensure out-of-scope responses include a clear explanation of scope boundaries

---

## MCP API Scope

```text
MCP API: sap.s4:apiResource:CE_BILLINGDOCUMENT_0001:v1
MCP tool scope: read-only
Resources in scope: BillingDocument, BillingDocumentItem, BillingDocumentItemPartner

MCP API: sap.s4:apiResource:CE_SALESCONTRACT_0001:v1
MCP tool scope: read-only
Resources in scope: SalesContract, SalesContractItem, SalesContractItemPricingElement
```

---

## Business Instrumentation

- [x] Implement business step instrumentation for all five PRD milestones using structured logging pattern `[MILESTONE_ID].[achieved|missed]: [description]` and OpenTelemetry custom spans:
  - `M1.achieved: request classified as [type] for customer [id]`
  - `M1.missed: request classification did not complete or type was ambiguous`
  - `M2.achieved: billing documents retrieved for customer [id], count=[n]`
  - `M2.missed: billing document retrieval failed or returned no results for customer [id]`
  - `M3.achieved: contract data retrieved for customer [id], count=[n]`
  - `M3.missed: contract data retrieval failed or returned no results for customer [id]`
  - `M4.achieved: discrepancy analysis complete, issues_found=[n]`
  - `M4.missed: comparison step did not complete due to missing data or error`
  - `M5.achieved: billing review summary delivered for customer [id]`
  - `M5.missed: summary generation failed or was incomplete`
- [x] Extract business logic from `stream()` into a plain async helper to avoid `GeneratorExit` context errors
- [x] Verify `bootstrap(app)` is called after `app = server.build()` in `main.py`

---

## MCP Tool Integration

- [x] API specs are pre-downloaded:
  - `specification/billing-contract-review-agent/api-specs/CE_BILLINGDOCUMENT_0001.edmx`
  - `specification/billing-contract-review-agent/api-specs/CE_SALESCONTRACT_0001.edmx`
- [x] Invoke `mcp-translation-file` skill for `CE_BILLINGDOCUMENT_0001.edmx` (read-only scope: BillingDocument, BillingDocumentItem, BillingDocumentItemPartner)
- [x] Invoke `mcp-translation-file` skill for `CE_SALESCONTRACT_0001.edmx` (read-only scope: SalesContract, SalesContractItem, SalesContractItemPricingElement)
- [x] Invoke `setup-solution` to register both MCP server assets in `solution.yaml` and create `asset.yaml` files
- [x] Wire MCP tool loading in `agent.py` using `get_mcp_tools()` from the `mcp_tools` module — NEVER import directly from `sap_cloud_sdk.agentgateway` and NEVER create direct HTTP clients
- [x] Add MCP server dependencies to `asset.yaml` under `requires` — one entry per generated MCP server with exact ORD IDs
- [x] Generate `mcp-mock.json` using the `mcp-mock-config` skill after MCP translation files are complete (required before tests can run)

---

## Testing

- [x] `conftest.py` only sets `IBD_TESTING=true` — agent runs with mock MCP tool results during tests
- [x] Write unit tests in `assets/billing-contract-review-agent/tests/` — one per tool/capability:
  - Test: billing-only request → only billing tools called, no contract tools
  - Test: contract-only request → only contract tools called, no billing tools
  - Test: full-review request → both tools called, discrepancies detected and summarised
  - Test: out-of-scope request (e.g. "apply credit") → agent declines, no tools called
  - Test: billing retrieval returns empty → graceful "no documents found" response
  - Test: contract retrieval returns empty → graceful "no contracts found" response
  - Test: discrepancy detection with matching data → "no discrepancies found" output
  - Test: discrepancy detection with payment term mismatch → discrepancy surfaced correctly
- [x] Write one integration test executing end-to-end agent flow with mocked LLM responses and mocked external systems (must run offline)
- [x] Run `pytest` from `assets/billing-contract-review-agent/` (no args) — if coverage < 70%, add tests until threshold met
- [x] Run `pytest` again from `assets/billing-contract-review-agent/` to generate final `test_report.json`
- [x] Verify `test_report.json` exists in `assets/billing-contract-review-agent/`
