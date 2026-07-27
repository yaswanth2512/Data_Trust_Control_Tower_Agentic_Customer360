# Data Trust Control Tower: Agentic Customer 360

## Project Overview

This is a real-world product analytics and Business Data Services project for a high-growth financial-services platform. Customer, transaction, and support data arrives from CRM, core banking, and web systems. The business needs a trusted answer to two questions before every executive dashboard refresh: **Can this data be released, and which fixes matter most to customers and revenue?**

The project builds a governed customer master, validates data quality, monitors source drift, detects business anomalies, estimates prioritization exposure, and routes explainable recommendations to a human steward. It ships as a reusable control-tower product with Excel/Power BI-ready outputs.

## Product Positioning

**Product name:** Data Trust Control Tower  
**Primary user:** Data analyst or data steward responsible for reliable business reporting  
**Decision:** Hold or conditionally release the executive BI refresh, then focus the team on the highest-impact fixes  
**Why it is unique:** It connects MDM, data quality, anomaly detection, process intelligence, and agentic recommendations in one auditable workflow.

## Why This Project Is Strong for - Business Data Services

| Requirement | Project Evidence |
|---|---|
| Supports data analysis and reporting tasks | Customer 360, segment summary, monthly trend, scorecard outputs |
| Learns analytics tools and delivery processes | Python pipeline, SQL checks, Excel workbook, Power BI design |
| Assists in report preparation and formatting | Executive summary, dashboard-ready workbook, BI mock design |
| Collaborates with team for task execution | Exception queue with owners and recommended actions |
| Ensures accuracy and completeness of work | Completeness, validity, uniqueness, KYC, MDM checks |
| Data Modeling | Golden customer master and reporting views |
| Data Quality | Scorecards, invalid email/phone checks, duplicate detection |
| Master Data Management | Survivorship logic and golden customer ID generation |
| Microsoft Excel / Power BI | Excel dashboard workbook and Power BI DAX measures |
| Agentic analytics | Contract, drift, anomaly, impact, action, and release-gate agents |
| Advanced product thinking | Release gate, human approval boundary, run log, evidence trail, and impact proxy |

## Business Problem

Enterprise reporting teams depend on customer data from multiple systems. Without a trusted customer master and release control, dashboards show wrong customer counts, duplicated revenue, incomplete KYC follow-up lists, and inaccurate support SLA reporting. The operational cost is not only a bad report: it is wasted analyst time, poor customer follow-up, and delayed decisions.

## Solution Workflow

1. Source ingestion from CRM, core banking, and web portal style records.
2. Standardization rules for names, phones, emails, cities, segments, and KYC values.
3. Data quality validation across completeness, validity, uniqueness, and compliance.
4. MDM survivorship to create a golden customer master.
5. Customer 360 reporting by joining master, transaction, and support data.
6. Exception prioritization using risk score, KYC status, customer value, duplicate status, and SLA risk.
7. Agentic control-tower run: contracts, drift, anomalies, impact, actions, and release decision.
8. Excel/Power BI-ready reporting outputs for management review.

## Agentic Architecture

The agents are transparent and deterministic in this portfolio implementation so every recruiter and stakeholder can reproduce the result. The architecture is ready for a production LLM planner, but no agent can mutate master data or approve a financial decision without human approval.

| Agent | Business question | Output |
|---|---|---|
| Data Contract Agent | Did each source deliver the expected structure and completeness? | `agent_source_contract_monitor.csv` |
| Drift Agent | Is one source behaving differently from the portfolio baseline? | `agent_drift_monitor.csv` |
| Anomaly Agent | Which customer records combine unusual value, quality, or SLA signals? | `agent_anomaly_register.csv` |
| Impact Agent | Where could fixing data create the greatest operational value? | `agent_business_impact.csv` |
| Action Agent | What should a human steward do next, and why? | `agent_action_queue.csv` |
| Release Gate Agent | Should the executive refresh be published or held? | `agent_release_gate.csv` |

## Advanced Product Metrics

- Data quality score and issue rate by source, city, segment, and dimension.
- Source drift gap against a portfolio baseline.
- Anomaly score with evidence-backed signals, not an opaque label.
- Revenue-at-risk proxy for prioritization, explicitly labelled as non-financial forecast.
- Action queue aging and human approval status.
- Release decision with run ID, blocking controls, and explanation.

## Outputs

- `golden_customer_master.csv`: one governed customer record per real customer.
- `customer_360_reporting_view.csv`: profile, revenue, support, risk, and steward priority.
- `data_quality_scorecard.csv`: quality metrics by dimension, owner, and score.
- `agent_source_contract_monitor.csv`: source contract and completeness observability.
- `agent_drift_monitor.csv`: source quality drift monitoring.
- `agent_anomaly_register.csv`: explainable anomalies and evidence.
- `agent_business_impact.csv`: business-impact prioritization proxy.
- `agent_action_queue.csv`: human-in-the-loop recommendation queue.
- `agent_release_gate.csv`: publish/hold decision for executive BI.
- `Genpact_BDS_Project_Dashboard.xlsx`: Excel dashboard workbook for stakeholder review.

## Tools and Skills Demonstrated

Python, SQL, Excel reporting, Power BI dashboard planning, data quality management, master data management, data modeling, process intelligence, anomaly detection, statistical drift monitoring, human-in-the-loop agent design, data observability, release gates, and decision traceability.

## How to Run

```bash
python src/generate_data.py
python src/data_quality_pipeline.py
python src/agentic_control_tower.py
```



**Data Trust Control Tower: Agentic Customer 360**

## Short  Description

Built a product-grade data trust control tower that resolves multi-source customer duplicates into a golden master, monitors schema/completeness drift, detects explainable revenue/SLA anomalies, prioritizes a revenue-at-risk proxy, and routes human-approved actions through Excel/Power BI release-gate dashboards.

## Real-World Reference and Framework Stack

This project models a public Google Cloud data-trust pattern: profile data, validate it against expectations, detect anomalies and drift, log the result, and require governance before production use. Google describes these as core practices for trustworthy analytics and ML systems.

Frameworks used in the project:

- **LangGraph:** orchestrates the analysis state graph and stops at a human-review boundary.
- **MCP:** exposes read-only tools, a run-log resource, and a release-review prompt to an AI host.
- **Google TFX/TFDV bridge:** provides a native integration path for schema inference, statistics, anomaly validation, and drift checks. The portfolio runs a lightweight fallback when TFDV is not installed, and labels the engine honestly.
- **Power BI / Excel outputs:** give business users a visible release decision and prioritized remediation queue.

These tools are tied to a real decision: prevent unreliable customer and revenue dashboards from reaching executives, while routing the highest-impact fixes to data stewards.

Reference sources:
- https://cloud.google.com/blog/products/data-analytics/dataplex-data-profiling-and-automatic-data-quality-are-ga?hl=en
- https://cloud.google.com/blog/products/ai-machine-learning/guidelines-for-developing-quality-ml-solutions
- https://www.tensorflow.org/tfx/data_validation/get_started
- https://docs.langchain.com/oss/python/langgraph/overview
- https://modelcontextprotocol.io/docs/learn/architecture

## Specialized Open-Source Data Stack

- **Splink adapter:** supports probabilistic record linkage for messy customer identity resolution; the current run records the existing deterministic MDM fallback because Splink is optional and not installed locally.
- **Apache DataFusion adapter:** provides a fast local SQL path; the current run uses DuckDB fallback because DataFusion is optional and not installed locally.
- **Evidence scaffold:** provides a SQL + Markdown, Git-friendly reporting layer alongside Power BI/Excel.

The `Open Source Stack` dashboard tab records the actual engine that ran. This is intentional: the project demonstrates tool choice and honest observability rather than claiming frameworks that were not executed.

Native framework run completed: Splink 4.0.16 generated probabilistic match evidence for 29 candidate pairs, Apache DataFusion executed a source-row count over 545 records, and Evidence generated the code-first report scaffold.
