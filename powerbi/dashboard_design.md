# Power BI Dashboard Design: Data Trust Control Tower

## Product Goal

Give product, operations, and data leaders one decision surface before the executive reporting refresh: release, conditionally release, or hold for human review.

## Page 1: Executive Release Control Tower

Cards: Release decision, overall data quality score, high-impact actions, anomaly records, source drift flags, golden customers, revenue analyzed.

Visuals: impact-ranked action queue, quality by control, revenue trend, segment revenue versus high-impact exceptions.

## Page 2: Source Observability

Visuals: source contract status, completeness score by source, drift gap by source, missing-column exceptions, freshness SLA.

## Page 3: Explainable Anomalies

Visuals: anomaly score versus revenue, signals by customer, quality score versus business value, evidence detail table.

## Page 4: Steward Work Queue

Visuals: priority, action, reasoning, owner, approval status, next review. Use conditional formatting for Critical/High priorities and queued actions.

## Page 5: Customer 360 and MDM

Filters: segment, city, KYC status, survivor source system, steward priority.

Visuals: golden customer master, revenue by segment, quality score versus revenue, open support tickets, duplicate resolution.

## Power BI Model

- `golden_customer_master`: dimension of governed customer records.
- `customer_360_reporting_view`: customer-level analytical mart.
- `data_quality_scorecard`: quality controls and owners.
- `agent_*`: observability, anomaly, impact, action, and release-gate tables.
- `segment_summary`, `monthly_revenue_trend`, `process_intelligence_summary`: reporting aggregates and process views.

## Product Guardrails

Agents recommend and explain. A data steward approves changes. The impact proxy is for prioritization only and must not be presented as a financial forecast without business validation.
