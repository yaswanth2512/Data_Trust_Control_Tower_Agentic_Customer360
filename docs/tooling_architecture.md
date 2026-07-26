# Tooling Architecture

## Why These Tools Belong Here

The use case is not “build an agent.” It is “prevent unreliable customer and revenue reporting from reaching decision-makers, then route the right remediation to the right owner.” Each tool has a job in that workflow.

```text
Source CSVs
   |
Python + SQL controls ------ Google TFDV bridge for schema/statistics/drift
   |
Golden Customer Master + Customer 360
   |
LangGraph state graph ------ checkpointable agent orchestration
   |
MCP server ------------------ read-only tools/resources/prompts for AI hosts
   |
Human review ---------------- approval boundary
   |
Excel / Power BI release dashboard
```

## Framework Roles

- Python/SQL: deterministic business rules, MDM survivorship, joins, metrics.
- LangGraph: explicit nodes, state, routing, and human-review boundary.
- MCP: governed access to release status, source observability, anomalies, and action queue.
- Google TFX/TFDV: optional native data statistics, schema inference, anomaly, skew, and drift validation.
- Excel/Power BI: stakeholder-facing decision surface.

## Design Principle

Frameworks orchestrate and expose the business logic; they do not replace it. This keeps the system explainable, testable, and portable across an enterprise stack.

## Security Boundary

The MCP tools are read-only. Agents recommend actions but cannot mutate customer records, approve financial decisions, or bypass data classification. Sensitive fields are listed in `outputs/data_classification_inventory.csv`.

## Specialized Tool Adapters

Splink addresses the hardest MDM problem: probabilistic identity matching when names, emails, phones, and addresses disagree. Apache DataFusion addresses the local query problem: SQL over files without a cluster. Evidence addresses reproducibility: executive reporting authored in SQL and Markdown and versioned with the code.

The integration writes `outputs/hidden_gems_tooling.csv` with the actual engine status and generates an Evidence-compatible page under `evidence/pages/control_tower.md`.
