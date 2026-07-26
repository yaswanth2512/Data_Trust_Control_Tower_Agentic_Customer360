# Case Study: Data Trust Control Tower

## Product Problem

A financial-services platform cannot confidently publish its executive BI refresh because customer data arrives from CRM, core banking, and web systems with duplicate profiles, invalid contacts, incomplete KYC, and inconsistent source behavior. The analyst needs to answer: **Can this data be released, and which remediation will create the most operational value?**

## Product Users

- Data analyst: measures quality and explains business impact.
- Data steward: reviews and approves record-level actions.
- Operations lead: owns SLA and customer follow-up risk.
- Product/data leader: decides whether the reporting refresh is released.

## Product Workflow

1. Ingest source data and validate source contracts.
2. Standardize fields and build a golden customer master through MDM survivorship.
3. Calculate data quality, customer 360, revenue, support, and SLA metrics.
4. Monitor drift against a portfolio baseline.
5. Detect explainable anomalies using revenue, quality, duplication, and SLA signals.
6. Estimate a business-impact prioritization proxy.
7. Generate an action queue with owner, reasoning, and human approval status.
8. Apply a release gate before executive BI publication.

## Agent Design

The portfolio implementation uses transparent deterministic agents so every result can be reproduced. In production, an LLM planner could select tools and draft explanations, but the thresholds, data contracts, evidence, and human approval boundary remain governed.

| Agent | Responsibility | Guardrail |
|---|---|---|
| Data Contract Agent | Checks required fields, schema, completeness and freshness | Fails closed when a required field is missing |
| Drift Agent | Compares source quality profile to baseline | Flags investigation, never auto-corrects source data |
| Anomaly Agent | Finds unusual value/quality/SLA combinations | Emits evidence-backed signals |
| Impact Agent | Ranks remediation by exposure proxy | Clearly labelled as prioritization, not forecast |
| Action Agent | Recommends the next analyst/steward step | Human approval required |
| Release Gate Agent | Publishes or holds executive refresh | Cannot approve itself |

## Success Metrics

- Golden customer coverage and duplicate resolution.
- Overall data quality score and issue rate.
- Source drift gap and count of flagged sources.
- Number of explainable anomalies and high-impact actions.
- Time-to-review for critical actions.
- Percentage of BI refreshes released with no blocking control.

## Business Impact

The project turns raw multi-source data into a decision product: executives see a clear publish/hold decision, analysts get a ranked workload, and data stewards get evidence rather than an opaque model score. This demonstrates Genpact Business Data Services skills while matching product-company expectations around observability, automation, explainability, and safe human-in-the-loop AI.

## Public Reference Pattern

The design is inspired by documented Google Cloud data-quality and ML-quality practices: profiling, schema expectations, anomaly/drift detection, continuous monitoring, logging, and governance before production reporting. It is a portfolio scenario using synthetic data, not a claim about private Google internal data.

## Framework Implementation

The project includes a real LangGraph state graph, an MCP server with read-only data-trust tools, and a Google TFX/TFDV validation bridge. The core business rules remain deterministic and auditable; frameworks orchestrate and expose them. This makes the system useful for Genpact reporting operations and credible for product/data-platform teams.
