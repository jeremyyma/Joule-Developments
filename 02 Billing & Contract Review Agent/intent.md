# Customer Billing & Contract Review Agent

## Business challenge

A read-only AI agent that retrieves and compares relevant billing documents and contract information from SAP S/4HANA, explains differences that require attention, and produces a Customer Billing Review Summary with a justified recommendation. The agent must handle four distinct request types — billing-only, contract-only, complete customer review, and out-of-scope — and decline any action that would modify data (invoices, contracts, credits, write-offs, payment arrangements, or collections actions).

## Business Goals & Success Criteria

| Metric | Baseline | Target | Timeline | Process / Capability | Source |
|--------|----------|--------|----------|----------------------|--------|
| Billing review cycle time per account | ~30 min | < 3 min | — | Customer Billing Review / Invoice to Cash | user |
| Request routing & discrepancy detection accuracy | — | ≥ 95% | — | Billing-only / Contract-only / Full review / Out-of-scope decline | user |

## Key Milestones

1. **Request classified** — Agent correctly identifies request type (billing-only, contract-only, full review, or out-of-scope) and routes accordingly.
2. **Billing data retrieved** — Agent fetches billing documents from SAP S/4HANA for the given customer.
3. **Contract data retrieved** — Agent fetches relevant sales contract details from SAP S/4HANA for the given customer.
4. **Discrepancies identified** — Agent compares billing and contract data and surfaces payment-term or value differences requiring attention.
5. **Customer Billing Review Summary produced** — Agent delivers a structured summary with findings and a justified recommendation (or a clear out-of-scope decline message).

## Business Architecture (RBA)

### End-to-End Process

Lead to Cash Standard B2B

### Process Hierarchy

```
Lead to Cash Standard B2B
└── Invoice to Cash (physical products and services)
    └── Manage customer invoices (physical products and services)
        └── Prepare billing data
    └── Process accounts receivables and collect payment
        └── Manage receivables financing
```

### Summary

The challenge maps to the Lead to Cash E2E process, specifically the Invoice to Cash phase — covering customer invoice management to detect billing vs. contract discrepancies, and accounts receivable processing to support advisory review summaries.

## Fit Gap Analysis

| Requirement (business) | Standard asset(s) found | API ORD ID | MCP Server ORD ID | MCP Server Version | Webhook API ORD ID | Data Product ORD ID | Gap? | Notes / assumptions |
|------------------------|------------------------|------------|-------------------|--------------------|--------------------|---------------------|------|---------------------|
| Retrieve customer billing documents | SAP S/4HANA Cloud (Customer Invoice Processing) | `sap.s4:apiResource:CE_BILLINGDOCUMENT_0001:v1` | — | — | — | — | No | OData API available; MCP translation file to be generated |
| Retrieve sales contract details | SAP S/4HANA Cloud (Sales Contract) | `sap.s4:apiResource:CE_SALESCONTRACT_0001:v1` | — | — | — | — | No | OData API available; MCP translation file to be generated |
| Compare billing vs. contract data and identify discrepancies | — | — | — | — | — | — | Yes | AI reasoning layer required; no standard SAP capability for cross-document comparison |
| Route requests by type (billing-only, contract-only, full review, out-of-scope) | — | — | — | — | — | — | Yes | Custom agent skill / intent classification required |
| Decline out-of-scope requests (write-offs, credits, collections) | — | — | — | — | — | — | Yes | Custom guardrail / scope enforcement in agent prompt and logic |
| Produce Customer Billing Review Summary with recommendation | — | — | — | — | — | — | Yes | Custom agent output template required |

### Key findings

- SAP S/4HANA Cloud provides standard APIs for both billing documents and sales contracts; no pre-built MCP servers exist — MCP translation files must be generated for both APIs.
- The AI reasoning layer (discrepancy detection, request routing, summary generation) is a full custom gap with no standard SAP equivalent.
- Strictly read-only constraint is enforced at agent design level; only GET operations will be exposed through MCP tools.
- Unavailable APIs (Ariba contract compliance, SOAP contract queries, on-premise billing) are excluded from the solution.
- The convergent invoicing API (`CABILLINGDOCUMENT_0001`) is also available as a supplementary billing source if needed.

## Recommendations

### Read-Only Customer Billing & Contract Review AI Agent

#### Executive Summary

Python A2A agent using S/4HANA billing and contract APIs for read-only review

#### Recommended Solution

A Python-based AI agent (A2A protocol) built on the Joule Studio agent runtime. The agent integrates with SAP S/4HANA Cloud via two OData APIs — Billing Document and Sales Contract — exposed through generated MCP translation files. It classifies incoming requests, retrieves the appropriate data, compares billing terms against contract terms, and returns a structured Customer Billing Review Summary. Out-of-scope requests are declined with a clear explanation. The agent enforces read-only access at the tool level.

#### Recommended solution category

AI Agent

#### Intent fit
92%
