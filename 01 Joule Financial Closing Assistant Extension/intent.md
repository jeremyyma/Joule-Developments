# Stonebridge Financial Closing Escalation Extension

Stonebridge Equipment Group — Agent extension for the SAP Financial Closing Assistant

## Business challenge

Stonebridge Equipment Group is an industrial equipment manufacturer operating across multiple legal entities. The finance team manages a complex period-end closing process involving hundreds of interdependent tasks, reconciliations, and document postings.

The company uses the SAP Financial Closing Assistant to coordinate and monitor period-end closing activities. However, the finance team needs additional company-specific rules to identify critical closing issues, prioritize time-sensitive tasks, and prevent delays that could affect financial reporting deadlines.

The goal is to reduce the time required to identify and escalate critical closing issues from two hours to 15 minutes by extending the Financial Closing Assistant with three company-specific escalation rules — all operating in read-only, advisory mode.

## Business Goals & Success Criteria

| Metric | Baseline | Target | Timeline | Process / Capability | Source |
|--------|----------|--------|----------|----------------------|--------|
| Time to identify & escalate critical closing issues | 2 hours | 15 minutes | — | Period-end financial closing | user |

**Hard business rules (non-negotiable thresholds):**
- High-Value Posting Errors: closing documents with posting errors involving amounts exceeding €100,000 → classified as **Critical – Immediate Action Required**
- Close Deadline Proximity: incomplete closing tasks with fewer than four hours remaining before the official period-end deadline → classified as **Urgent – Deadline Imminent**
- Overdue Task Escalation: closing tasks that have passed their scheduled completion time and are blocking downstream dependencies → classified as **Flag – Schedule Risk**
- Read-only constraint: the extension must not post documents, complete tasks, approve entries, or modify the closing schedule; all recommendations are advisory only

## Key Milestones

| Milestone | Condition |
|-----------|-----------|
| Extension deployed | Agent extension successfully registered and active on the Financial Closing Assistant |
| Escalation rules active | All three classification rules (Critical / Urgent / Flag) are recognized and surfaced by the assistant |
| Response time validated | Finance team confirms critical issues are surfaced within 15 minutes of occurrence |

## Business Architecture (RBA)

### End-to-End Process

Finance — Record to Report

### Process Hierarchy

```
Finance (End-to-End)
└── Record to Report (generic)
    └── Perform accounting and financial close (BPS-413)
        └── Perform financial closing
```

**Industry variants:** Record to Report (manufacturing), Record to Report with central finance (multi-entity)

### Summary

The challenge maps to BPS-413 — Perform accounting and financial close — within the Record to Report process, with the manufacturing variant as the primary context and central finance supporting multi-entity consolidation across Stonebridge's legal entities.

## Fit Gap Analysis

| Requirement (business) | Standard asset(s) found | API ORD ID | MCP Server ORD ID | MCP Server Version | Webhook API ORD ID | Data Product ORD ID | Gap? | Notes / assumptions |
|------------------------|-------------------------|------------|-------------------|--------------------|--------------------|---------------------|------|---------------------|
| Identify posting errors > €100,000 and classify as Critical | SAP Advanced Financial Closing, SAP S/4HANA Cloud (SC5460, SC6170, SC6171) | — | — | — | — | — | Yes | No closing API available in landscape; rule applied via agent instruction |
| Detect tasks with < 4 hours to close deadline and classify as Urgent | SAP Advanced Financial Closing (SC6170, SC6171) | — | — | — | — | — | Yes | No task scheduling API available; rule applied via agent instruction |
| Flag overdue tasks blocking downstream dependencies as Schedule Risk | SAP Advanced Financial Closing (SC6170, SC6171) | — | — | — | — | — | Yes | No dependency tracking API available; rule applied via agent instruction |
| Read-only advisory output (no data modification) | Financial Closing Assistant (native capability) | — | — | — | — | — | No | Extension instruction layer enforces read-only constraint |

### Key findings

- SAP Advanced Financial Closing and SAP S/4HANA Cloud collectively cover 20 capabilities for BPS-413, confirming strong standard product coverage for the closing process itself.
- All Financial Closing-related APIs discovered (task service, posting documents, scheduling) are marked unavailable in the customer's landscape — no API or MCP server integration is possible.
- The extension will operate exclusively through the agent's instruction capability, embedding the three escalation rules as behavioral guidance for the Financial Closing Assistant.
- Read-only mode is enforced by design — the instruction layer explicitly prohibits any write operations.
- Multi-entity context (multiple legal entities) is handled by the existing assistant; the extension adds classification logic on top of existing data surfaced by the assistant.
- No n8n workflows or MCP servers are required for this extension.

## Recommendations

### Instruction-based Agent Extension for Financial Closing Escalation

#### Executive Summary

Extend the Financial Closing Assistant with company-specific advisory escalation rules via instruction.

#### Recommended Solution

Extend the SAP Financial Closing Assistant (`sap.agtcloass:agent:financial-closing-assistant:v1`) with an agent extension that injects company-specific escalation instructions. The extension defines three classification rules — Critical, Urgent, and Flag — with explicit monetary and time thresholds. It operates in read-only advisory mode, surfacing prioritized alerts to finance controllers without modifying any data or workflow state.

No API integrations or MCP servers are required. The extension leverages the Financial Closing Assistant's native instruction support to embed the business logic directly into the agent's reasoning layer.

#### Problem Statement

Finance controllers at Stonebridge spend up to two hours manually reviewing closing dashboards to identify which issues need immediate attention. Without automated prioritization, critical issues such as large posting errors or tasks approaching deadline are discovered too late, risking financial reporting delays across multiple legal entities.

#### Affected User Roles

- Finance Controllers
- Period-End Close Managers
- Group Reporting Leads (multi-entity consolidation)

#### Important factors

##### Reduces escalation discovery time through rule-based prioritization

By embedding the three escalation rules directly into the assistant's instruction layer, the assistant proactively classifies and surfaces critical issues without requiring manual review of raw closing data.

##### Non-disruptive — no process or data changes

The extension is purely additive. It does not alter the closing schedule, complete tasks, or modify any financial data. Finance teams retain full control; the assistant acts as an advisory overlay.

##### Multi-entity coverage

The Financial Closing Assistant already supports multi-entity structures. The extension's rules apply uniformly across all legal entities managed within the assistant.

#### Potential risks

##### Accuracy of threshold-based classification

The rules rely on the assistant correctly interpreting closing document amounts and task timestamps. If the underlying assistant does not expose sufficient context about amounts or deadlines, rule application may be incomplete.

##### Advisory-only limitation

The extension cannot trigger automatic notifications or escalation workflows — it surfaces issues when queried. If proactive push alerting is required in the future, additional workflow automation (e.g. n8n) would need to be introduced.

#### Recommended solution category

Agent Extension

#### Intent fit

90%
