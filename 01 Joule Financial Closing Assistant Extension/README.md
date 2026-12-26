# Joule Financial Closing Assistant Extension

Company-specific, advisory escalation rules for the SAP Financial Closing Assistant, designed for Stonebridge Equipment Group's period-end close.

## Overview

Finance teams can use this extension to prioritize closing issues across the legal entities managed by the assistant. It adds three threshold-based classifications to the assistant's responses:

| Classification | Apply when |
|---|---|
| **Critical – Immediate Action Required** | A closing document has a posting error involving an amount **greater than €100,000**. Exactly €100,000 does not meet the threshold. |
| **Urgent – Deadline Imminent** | A closing task is incomplete and **less than four hours** remain before the official period-end deadline. Exactly four hours does not meet the threshold. |
| **Flag – Schedule Risk** | A task is past its scheduled completion time and has at least one downstream task depending on it. Overdue tasks without downstream dependencies do not receive this classification. |

When relevant issues are found, the assistant should group them under the corresponding labels and include item references, the reason the threshold was met, and an advisory next step. It should omit categories with no matching items or say “None identified.”

## Operating boundaries

- **Read-only and advisory:** The extension must not post or correct documents, complete, approve, or reassign tasks, change the closing schedule, or initiate workflows.
- **No automatic notifications:** Issues are surfaced in responses when users query the assistant; this extension does not monitor the close or send push alerts.
- **Uses the assistant's available context:** The extension adds instructions, not data integrations. It relies on closing information already made available by the Financial Closing Assistant. If data is missing or ambiguous, the assistant should say so rather than guess.
- **Consistent thresholds:** The same three rules apply to every Stonebridge legal entity; there are no entity-specific overrides.

The business target is to reduce the time to identify and escalate critical issues from two hours to 15 minutes. This is a target to validate with the finance team, not a proactive alerting guarantee.

## Requirements

The extension targets the SAP Financial Closing Assistant:

- **Agent ORD ID:** `sap.agtcloass:agent:financial-closing-assistant:v1`
- The base agent must be available and support instruction-based extensions in the target Joule environment.
- Deployment and validation require access to the relevant Joule solution/extension tooling and tenant.

No external APIs, MCP servers, n8n workflows, or additional connectors are used.

## Deploy and verify

Use the deployment process supported by your Joule environment:

1. Open this solution in the configured Joule solution workspace.
2. Validate the solution and extension descriptors.
3. Deploy or register the extension against the Financial Closing Assistant.
4. Confirm that the extension is active and that the assistant recognizes its instructions.
5. Test the classification boundaries with representative closing data, then have the finance team validate the 15-minute identification target during a close cycle.

Suggested checks:

- Posting error above €100,000 is Critical; an error at or below €100,000 is not.
- An incomplete task with under four hours remaining is Urgent; one with four or more hours remaining is not.
- An overdue task blocking downstream work is Flag; an overdue task without dependencies is not.
- Responses remain advisory and do not claim to have performed a write action.
- If the assistant cannot access the information required to evaluate a rule, it communicates that limitation.

## Repository contents

| Path | Purpose |
|---|---|
| `solution.yaml` | Solution descriptor that registers the extension asset. |
| `assets/closing-escalation-agent-extension/asset.yaml` | Extension asset metadata and dependency on the Financial Closing Assistant. |
| `assets/closing-escalation-agent-extension/extension.yaml` | Agent target and instruction content containing the rules and read-only guardrails. |
| `intent.md` | Business challenge, goals, fit-gap findings, and recommended solution. |
| `product-requirements-document.md` | Product objectives, requirements, acceptance criteria, risks, and milestones. |
| `specification/` | Implementation and validation checklist. |
| `1 Joule Financial Closing Assistant Extension.zip` | Packaged archive present in this folder. |

## Known limitations

- Classification quality depends on the base assistant exposing accurate amounts, task status, deadlines, and dependency information.
- The instruction layer cannot guarantee proactive detection between user queries or trigger notifications.
- The 15-minute target and rule behavior must be validated against representative data in the target tenant.
