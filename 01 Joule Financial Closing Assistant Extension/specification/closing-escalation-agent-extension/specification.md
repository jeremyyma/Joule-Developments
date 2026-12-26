# Specification: closing-escalation-agent-extension

> **Guidelines**: Read [guidelines.md](../guidelines.md) and [guidelines-agent-extension.md](../guidelines-agent-extension.md) before executing ANY tasks below. Follow all constraints described there throughout execution.

## Basic Setup

- [x] Read the project input (`product-requirements-document.md`, `intent.md`, or the user prompt that triggered this specification)
- [x] Confirm the base agent to extend:
  - **ORD ID**: `sap.agtcloass:agent:financial-closing-assistant:v1`
  - **Version**: `v1`
  - Source: `intent.md` Fit Gap Analysis and PRD Solution Architecture

## Feature Flag Check

- [x] Run the feature flag check (Step 0 in `execution.md`) to determine which capabilities are enabled:
  - `enable_agent_extension_mcp_server` — `false` (tools capability disabled)
  - `enable_agent_extension_n8n_hooks` — `false` (hooks capability disabled)
- [x] Record the flag results; proceed only with capabilities whose flag is `true`
- [x] **Note**: This extension is instruction-only by design (no APIs, no MCP server, no n8n hooks). Both flags are `false` — expected and correct — continuing with instruction capability only.

## Agent Discovery

- [x] Call `get_extensible_agents` to verify `sap.agtcloass:agent:financial-closing-assistant:v1` is available and extensible in this landscape
- [x] Confirm `instructionSupported: true` on the agent card
- [x] Record the agent `ordId` and `version` for use in `extension.yaml` and `asset.yaml`

## Escalation Rule: High-Value Posting Errors (R1)

- [x] Define instruction rule R1 in `extension.yaml` `capabilityImplementations.instruction`:
  - **Trigger**: closing document has a posting error AND the amount involved exceeds €100,000
  - **Classification**: `Critical – Immediate Action Required`
  - **Threshold boundary**: amounts of exactly €100,000 or less are NOT classified under this tier
  - **Output format**: surface the document reference, error description, amount, and label `Critical – Immediate Action Required`
  - **Advisory framing**: present as an observation — "This document requires immediate attention"; never as a completed action

## Escalation Rule: Close Deadline Proximity (R2)

- [x] Define instruction rule R2 in `extension.yaml` `capabilityImplementations.instruction`:
  - **Trigger**: closing task is incomplete AND fewer than four hours remain before the official period-end deadline
  - **Classification**: `Urgent – Deadline Imminent`
  - **Threshold boundary**: tasks with four or more hours remaining are NOT classified under this tier
  - **Output format**: surface the task name, responsible owner, time remaining, and label `Urgent – Deadline Imminent`
  - **Advisory framing**: present as an observation — "This task requires immediate resource allocation"; never as a completed action

## Escalation Rule: Overdue Task Escalation (R3)

- [x] Define instruction rule R3 in `extension.yaml` `capabilityImplementations.instruction`:
  - **Trigger**: closing task has passed its scheduled completion time AND has one or more downstream tasks depending on it
  - **Classification**: `Flag – Schedule Risk`
  - **Boundary condition**: overdue tasks with NO downstream dependencies may be noted but must NOT be classified under this tier
  - **Output format**: surface the task name, scheduled completion time, actual status, number of blocked downstream tasks, and label `Flag – Schedule Risk`
  - **Advisory framing**: present as an observation — "This task is blocking downstream activities"; never as a completed action

## Read-Only Advisory Mode (R4)

- [x] Add an explicit read-only constraint to the instruction in `extension.yaml`:
  - The assistant MUST NOT post documents, complete tasks, approve entries, or modify the closing schedule
  - All outputs must be framed as observations and recommendations, never as actions taken or initiated
  - If closing data is unavailable or ambiguous, the assistant must communicate this clearly rather than making assumptions about escalation status

## Multi-Entity Rule Consistency (R5)

- [x] Add a multi-entity consistency directive to the instruction in `extension.yaml`:
  - All three escalation rules apply uniformly across every Stonebridge legal entity managed within the Financial Closing Assistant
  - No entity-specific threshold overrides are permitted
  - When queried for a specific legal entity, apply the same thresholds: €100,000 / 4 hours / overdue + blocking

## Response Structure

- [x] Instruct the assistant to structure its escalation response in three labelled sections when issues are found:
  1. **CRITICAL – Immediate Action Required**: list all posting error items exceeding €100,000
  2. **URGENT – Deadline Imminent**: list all incomplete tasks with fewer than 4 hours to deadline
  3. **FLAG – Schedule Risk**: list all overdue tasks blocking downstream dependencies
- [x] If no items meet a threshold in a given tier, omit that section or state "None identified"
- [x] Each listed item must include: item reference, brief description of the issue, threshold value that triggered classification, and recommended next step (advisory only)

## Milestone Instrumentation

- [x] Embed structured log guidance in the instruction for the following milestones:
  - `M1.achieved: closing-escalation-extension deployed and active on financial-closing-assistant`
  - `M1.missed: extension deployment did not complete or rules not recognized by assistant`
  - `M2.achieved: all three escalation rules (Critical/Urgent/Flag) verified and operational`
  - `M2.missed: one or more escalation rules not applied correctly during verification`
  - `M3.achieved: 15-minute issue identification target confirmed by finance team`
  - `M3.missed: issue identification time exceeds 15-minute target or finance team validation not completed`

## Extension Asset Generation

- [x] No `api-specs/` or `mcp-specs/` directories are needed — this extension has no API or MCP server integrations
- [x] Skip `mcp-translation-file` skill invocation (not applicable)
- [x] Invoke `setup-solution` skill to create `solution.yaml` and register the extension asset
- [x] Invoke the `create-agent-extension` skill from `assets/closing-escalation-agent-extension/` to generate:
  - `extension.yaml` — with `capabilityImplementations.instruction` populated with all five rules (R1–R5) and response structure
  - `asset.yaml` — with `requires` referencing the base agent `sap.agtcloass:agent:financial-closing-assistant:v1`
- [x] Ensure `extension.yaml` only declares `instruction` capability (no `tools`, no `hooks` — both are out of scope for this extension)

## Final Validation

Confirm all files are present and correctly cross-referenced before marking this spec complete:

**Agent Extension**:
- [x] `assets/closing-escalation-agent-extension/extension.yaml` exists and is well-formed
  - `capabilityImplementations.instruction` contains all three escalation rules (R1, R2, R3) with exact thresholds
  - `capabilityImplementations.instruction` contains the read-only constraint (R4)
  - `capabilityImplementations.instruction` contains the multi-entity consistency directive (R5)
  - No `tools[]` or `hooks[]` sections present (not applicable)
- [x] `assets/closing-escalation-agent-extension/asset.yaml` exists and is well-formed
  - `requires` references `sap.agtcloass:agent:financial-closing-assistant:v1` with `kind: agent`
- [x] `solution.yaml` `assets:` list includes `./assets/closing-escalation-agent-extension/asset.yaml`
