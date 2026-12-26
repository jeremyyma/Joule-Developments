---
name: billing-review
description: |
  [WHAT] Guides the agent through classifying request types, retrieving billing/contract data,
  detecting discrepancies, and producing the Customer Billing Review Summary.
  [WHEN] Use when the user wants a billing-only lookup, a contract-only lookup, a full
  customer billing review, or when any request arrives that must be evaluated for scope.
  [NOT] Do not use for requests about payments already processed, collections actions,
  or any write/modification requests -- those are out-of-scope declines handled inline.
  Key terms: billing document, sales contract, discrepancy, payment terms, Customer Billing Review Summary.
allowed-tools:
  - Read
metadata:
  version: 1.0.0
  tags:
    - billing
    - contract
    - review
    - read-only
  user-context-dependent: true
  requires-rbac-scope: false
---

# Billing & Contract Review Skill

## Purpose

This skill encodes the classification logic, comparison rules, and output format for the
Customer Billing & Contract Review Agent. It ensures consistent, deterministic handling of
all four request types and enforces the strictly read-only scope boundary.

## When to use

- User asks for billing information for a customer (billing-only)
- User asks for contract details for a customer (contract-only)
- User asks for a full review, comparison, or summary of billing vs. contract (full review)
- Any request must be evaluated to determine if it is in or out of scope

## When NOT to use

- User provides a customer ID but has already received the summary and is now asking follow-up questions outside agent scope (decline out-of-scope parts inline)

---

## Instructions

### Step 1 — Classify the request

Read the user's message and classify it into exactly ONE of the four types below. If the
intent is ambiguous, ask the user one clarifying question before proceeding.

| Classification | Trigger condition |
|---|---|
| BILLING-ONLY | User asks for invoices, billing documents, billed amounts, billing dates, or billing status for a customer |
| CONTRACT-ONLY | User asks for contract details, contract terms, contract validity, pricing conditions, or sold-to party data |
| FULL-CUSTOMER-REVIEW | User asks to compare billing and contracts, asks for discrepancies, asks for a review/summary, or asks "what should I pay attention to?" |
| OUT-OF-SCOPE | User asks to modify/edit/delete invoices or contracts; apply credits, write-offs, or discounts; change payment terms; or initiate collections |

Log milestone M1 on classification:
- Achieved: `M1.achieved: request classified as [TYPE] for customer [CUSTOMER_ID]`
- Missed: `M1.missed: request classification did not complete or type was ambiguous`

### Step 2 — Execute the appropriate path

#### BILLING-ONLY path

1. Retrieve billing documents for the customer using the billing document MCP tool.
2. Set page size to maximum 100.
3. Present: document number, billing date, net amount, payment terms, billing type, status.
4. If no documents found: respond "No billing documents found for customer [ID]."
5. Log M2: `M2.achieved: billing documents retrieved for customer [ID], count=[N]` or `M2.missed: ...`

#### CONTRACT-ONLY path

1. Retrieve sales contracts for the customer using the sales contract MCP tool.
2. Set page size to maximum 100.
3. Present: contract number, validity start/end, payment terms, net value, sold-to party, key items.
4. If no contracts found: respond "No sales contracts found for customer [ID]."
5. Log M3: `M3.achieved: contract data retrieved for customer [ID], count=[N]` or `M3.missed: ...`

#### FULL-CUSTOMER-REVIEW path

1. Retrieve billing documents (Step 2 billing path, log M2).
2. Retrieve sales contracts (Step 2 contract path, log M3).
3. Compare the two data sets (Step 3 below, log M4).
4. Produce the Customer Billing Review Summary (Step 4 below, log M5).

#### OUT-OF-SCOPE path

Respond immediately with:

```
I'm a read-only review agent. I can retrieve and compare billing documents and sales
contracts, but I cannot [specific action the user requested]. Actions outside my scope
include: modifying invoices or contracts, applying credits or write-offs, changing payment
arrangements, and initiating collections actions. Would you like a billing review or
contract lookup instead?
```

Do not call any tools. Do not log milestones.

### Step 3 — Discrepancy detection (FULL-CUSTOMER-REVIEW only)

Compare the following fields between the most recent billing document(s) and the active contract:

| Field to compare | Billing source field | Contract source field | Flag when |
|---|---|---|---|
| Payment terms | PaymentTerms on billing document | CashDiscount1Days / PaymentTerms on contract | Values differ |
| Billed amount vs. contract value | NetAmount on billing document | NetAmount on contract header | Billed > contract net value |
| Billing date vs. contract validity | BillingDocumentDate | SalesContractValidityStartDate / EndDate | Billing date outside contract validity period |
| Pricing conditions | ItemNetAmount per item | ConditionRateValue on contract item pricing element | Item billed amount deviates from contract condition |

For each detected mismatch, record:
- Field name
- Expected value (from contract)
- Actual value (from billing document)
- Plain-language explanation

If no mismatches are detected, record: "No discrepancies found — billing aligns with contract terms."

Log M4:
- Achieved: `M4.achieved: discrepancy analysis complete, issues_found=[N]`
- Missed: `M4.missed: comparison step did not complete due to missing data or error`

### Step 4 — Customer Billing Review Summary (FULL-CUSTOMER-REVIEW only)

Produce a structured summary in this exact format:

```
## Customer Billing Review Summary

**Customer:** [Customer ID] — [Customer Name if available]
**Review Date:** [today's date]
**Data Sources Used:**
  - Billing Documents: [list of document IDs]
  - Sales Contracts: [list of contract IDs]

---

### Discrepancies Found

| Field | Expected (Contract) | Actual (Billing) | Explanation |
|-------|--------------------|--------------------|-------------|
| [field] | [expected] | [actual] | [explanation] |

*(or: No discrepancies found — billing aligns with contract terms.)*

---

### Recommendation

[Justified recommendation referencing specific findings. Example: "Payment terms on
invoice [ID] show NET45 but contract [ID] specifies NET30. Recommend reviewing with
the billing team before next payment cycle." If no discrepancies: "No action required.
Billing is consistent with contract terms."]
```

Log M5:
- Achieved: `M5.achieved: billing review summary delivered for customer [ID]`
- Missed: `M5.missed: summary generation failed or was incomplete`

---

## Examples

### Example 1 — Billing-only request

**Input:** "Show me the billing documents for customer 1000123"

**Classification:** BILLING-ONLY

**Output:** Tabular list of billing documents with document number, date, amount, payment terms, status.

### Example 2 — Contract-only request

**Input:** "What are the contract terms for customer 1000456?"

**Classification:** CONTRACT-ONLY

**Output:** Contract header and item summary with validity, payment terms, pricing.

### Example 3 — Full customer review

**Input:** "Do a full review for customer 1000789 and tell me what to watch out for"

**Classification:** FULL-CUSTOMER-REVIEW

**Output:** Customer Billing Review Summary with discrepancy table and recommendation.

### Example 4 — Out-of-scope

**Input:** "Apply a 5% credit to invoice 9000001"

**Classification:** OUT-OF-SCOPE

**Output:** Clear decline with explanation; no tools called.

---

## Gotchas

- **Never mix paths** — a BILLING-ONLY request must never trigger contract tool calls, and vice versa.
- **Empty results are valid** — if no documents are found, return a clear "not found" message rather than an error.
- **Page size** — always pass top=100 (or the equivalent parameter) to avoid context overflow.
- **No write tools exist** — the agent has no create/update/delete tools. Any code path that would need to write data is by definition out-of-scope.
