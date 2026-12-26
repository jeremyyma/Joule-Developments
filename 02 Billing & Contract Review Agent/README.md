# Customer Billing & Contract Review Agent

A read-only Joule agent that retrieves customer billing documents and sales contract details from SAP S/4HANA, compares them, and returns a grounded review summary.

## What it does

The agent classifies each request into one of four paths:

| Request type | Behavior |
|---|---|
| **Billing-only** | Retrieves and summarizes billing documents for the customer. |
| **Contract-only** | Retrieves and summarizes sales contract details for the customer. |
| **Full customer review** | Retrieves both data sets, checks for discrepancies, and returns a Customer Billing Review Summary with a justified recommendation. |
| **Out of scope** | Clearly declines requests to change data or perform actions; does not call tools. |

For a full review, it checks payment terms, billed amount versus contract value, billing date versus contract validity, and item pricing conditions. Findings include the expected and actual values and an explanation. Recommendations are advisory and reference the retrieved data.

The product targets reducing review time from approximately 30 minutes to under three minutes per account, with a target of at least 95% request-routing and discrepancy-detection accuracy. These targets require validation in the target environment.

## Read-only scope

The agent exposes read operations only. It must not create, update, delete, or otherwise modify billing documents or contracts. It declines requests to apply credits or write-offs, change payment arrangements, modify invoices or contracts, or initiate collections actions. Missing or unavailable data should be reported clearly rather than guessed.

## Architecture and prerequisites

The solution contains a Python A2A agent and two MCP server assets connected to SAP S/4HANA Cloud OData APIs:

- Billing documents: `CE_BILLINGDOCUMENT_0001` (`sap.s4:apiResource:CE_BILLINGDOCUMENT_0001:v1`)
- Sales contracts: `CE_SALESCONTRACT_0001` (`sap.s4:apiResource:CE_SALESCONTRACT_0001:v1`)

Deployment requires the relevant APIs, MCP assets, credentials, and Joule agent runtime to be configured in the target environment. Only read operations should be made available to the agent.

## Deploy and verify

Use the solution deployment process configured for your Joule environment:

1. Open this solution in the configured Joule solution workspace.
2. Validate the solution and all three asset descriptors.
3. Configure the required SAP S/4HANA API access and deploy the MCP servers and agent.
4. Confirm the agent is reachable through its A2A endpoint and can retrieve data using the configured read-only access.
5. Test each request path, discrepancy checks, and out-of-scope declines with representative data.

Suggested verification:

- A billing-only query retrieves billing data without requesting contract data.
- A contract-only query retrieves contract data without requesting billing data.
- A full review retrieves both and returns the structured summary with data sources, discrepancies (or none found), and a justified recommendation.
- An out-of-scope request is declined without calling tools.
- Missing customer identifiers, empty results, and API errors are communicated clearly.
- No write-capable tool is exposed or invoked.

## Local development and tests

The agent source, runtime configuration, and local setup instructions are in [`assets/billing-contract-review-agent/`](./assets/billing-contract-review-agent/). Follow its [README](./assets/billing-contract-review-agent/README.md) to configure the local environment and run the A2A server.

Run the agent tests from that directory after configuring the required environment:

```bash
pytest
```

The repository also includes agent evaluations under `assets/billing-contract-review-agent/aeval/`, including cases for routing, discrepancy detection, out-of-scope declines, groundedness, and no-discrepancy results.

## Repository contents

| Path | Purpose |
|---|---|
| `solution.yaml` | Solution descriptor registering the agent and its two MCP server assets. |
| `assets/billing-contract-review-agent/` | Python A2A agent, billing review skill, tests, evaluations, and local development guide. |
| `assets/sap-s4-ce-billingdocument-0001-mcp-server/` | Read-only SAP S/4HANA billing document MCP server asset. |
| `assets/sap-s4-ce-salescontract-0001-mcp-server/` | Read-only SAP S/4HANA sales contract MCP server asset. |
| `intent.md` | Business challenge, target outcomes, process context, and solution recommendation. |
| `product-requirements-document.md` | Product objectives, requirements, architecture, and milestones. |
| `specification/` | Implementation specifications, API definitions, and MCP translations. |

## Limitations

- Results depend on the data available through the configured SAP APIs and the accuracy of customer, billing, and contract records.
- Comparisons may be incomplete if relevant billing or contract data is missing, ambiguous, or not returned by the APIs.
- The agent provides review findings and recommendations only; a person remains responsible for any corrective action.
