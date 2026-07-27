# Data Trust Control Tower: Agentic Customer 360

## Project Overview

Data Trust Control Tower is a product-style data analytics and governance platform for a high-growth financial-services environment. Customer, transaction, and support data arrives from CRM, core banking, and web systems. Before every executive dashboard refresh, the business needs trusted answers to two questions:

1. Can this data be released for reporting?
2. Which data fixes matter most to customers, operations, and revenue exposure?

The platform creates a governed customer master, validates data quality, monitors source drift, detects explainable business anomalies, estimates remediation priority, and routes recommendations to a human steward. It combines operational analytics with a visible release-control decision.

## Product Positioning

**Product:** Data Trust Control Tower  
**Primary users:** Data analysts, data stewards, reporting owners, and business operations teams  
**Core decision:** Release, conditionally release, or hold the next executive BI refresh  
**Main value:** Convert fragmented customer data into a trusted, explainable, and prioritized operating workflow

## Business Problem

Enterprise reporting teams depend on customer data from multiple systems. Without a governed customer master and release controls, dashboards can show duplicate customers, incorrect revenue totals, incomplete KYC follow-up lists, and inaccurate support SLA reporting.

The cost is not only an incorrect report. It also includes wasted analyst effort, poor customer follow-up, delayed decisions, and unresolved operational risk.

## Solution Workflow

1. Ingest CRM, core banking, web, transaction, and support records.
2. Standardize names, email addresses, phone numbers, cities, segments, and KYC values.
3. Validate completeness, validity, uniqueness, freshness, and source contracts.
4. Resolve duplicate identities and create one golden customer master record.
5. Build a customer 360 reporting view with profile, revenue, support, and risk attributes.
6. Detect source drift and explainable customer-level anomalies.
7. Prioritize issues using quality gaps, customer value, KYC status, duplicate evidence, and SLA risk.
8. Route recommended actions to a human steward with an owner, status, and review point.
9. Apply a release gate before the data is used for executive BI reporting.
10. Publish CSV, JSON, Excel, Power BI-ready, and interactive Panel outputs.

## Architecture

```text
CRM | Core Banking | Web | Transactions | Support
                         |
                 Source ingestion
                         |
          Standardization and quality rules
                         |
       Splink entity resolution and MDM survivorship
                         |
              Golden customer master
                         |
                 Customer 360 view
                         |
  LangGraph control-tower analysis state graph
                         |
 Contract -> Drift -> Anomaly -> Impact -> Action -> Release Gate
                         |
       Human approval boundary and evidence trail
                         |
 Panel UI | Excel / Power BI | Evidence SQL report | MCP tools
```

## Agentic Control Tower

The agents are transparent and deterministic in this portfolio implementation. Every recommendation is reproducible and linked to an output artifact. The design is ready for an LLM planner, while preserving an explicit human approval boundary.

| Agent | Business question | Output |
|---|---|---|
| Data Contract Agent | Did every source deliver the expected structure and completeness? | `agent_source_contract_monitor.csv` |
| Drift Agent | Is a source behaving differently from its expected baseline? | `agent_drift_monitor.csv` |
| Anomaly Agent | Which records combine unusual value, quality, or SLA signals? | `agent_anomaly_register.csv` |
| Impact Agent | Which fixes deserve attention first? | `agent_business_impact.csv` |
| Action Agent | What should the data steward do next, and why? | `agent_action_queue.csv` |
| Release Gate Agent | Should the executive refresh be published or held? | `agent_release_gate.csv` |

Agents recommend and explain. They do not mutate source master records or approve financial decisions without human review.

## Interactive Control Tower UI

The Panel application provides an operational interface for reviewing the current run:

- Overall data quality score
- BI release decision
- Critical action count
- Explainable anomaly count
- Source contract and drift monitoring
- Business impact prioritization
- Human-in-the-loop steward queue
- Agent execution trace
- Pipeline refresh action

Run locally:

```powershell
python -m pip install -r requirements-panel.txt
panel serve app.py --show
```

Open `http://localhost:5006`.

## Dashboard and Reporting Outputs

The generated workbook is:

```text
outputs/Data_Trust_Control_Tower_Dashboard.xlsx
```

It contains control-tower, agent, release-gate, quality-scorecard, customer-segment, challenge-coverage, product-metrics, open-source-stack, and process-intelligence sheets for business reporting.

Important generated artifacts include:

- `golden_customer_master.csv`: one governed record per resolved customer
- `customer_360_reporting_view.csv`: customer profile, revenue, support, risk, and priority
- `data_quality_scorecard.csv`: quality metrics by dimension and owner
- `agent_source_contract_monitor.csv`: source schema and completeness monitoring
- `agent_drift_monitor.csv`: source quality drift monitoring
- `agent_anomaly_register.csv`: explainable anomalies and evidence
- `agent_business_impact.csv`: remediation prioritization proxy
- `agent_action_queue.csv`: human review and steward recommendations
- `agent_release_gate.csv`: publish or hold decision
- `agent_graph_run_trace.csv`: agent graph state and completed nodes
- `splink_match_evidence.csv`: probabilistic entity-resolution evidence
- `google_tfdv_quality_summary.csv`: validation summary and engine status
- `challenge_coverage_matrix.csv`: business challenge-to-control mapping
- `product_metrics.csv`: product and operational metrics

All revenue-at-risk values are prioritization proxies and must be validated by a business owner before financial use.

## Open-Source Technology Stack

- **Python and Pandas:** transformation, profiling, and reporting preparation
- **LangGraph:** explicit agent orchestration and state traceability
- **MCP:** read-only governed tools, resources, and release-review prompt
- **Splink:** probabilistic record linkage and duplicate evidence
- **Apache DataFusion:** local Arrow-based SQL execution over source files
- **Panel:** open-source operational analytics interface
- **Evidence:** SQL and Markdown reporting scaffold
- **DuckDB:** analytical SQL support and fallback execution path
- **Excel and Power BI:** management reporting and dashboard delivery
- **GitHub Actions:** automated testing and container publishing
- **Docker:** reproducible application runtime

The current framework run records the actual engine used. The latest native run executed Splink, DataFusion, and Evidence generation rather than claiming tools that were not run.

## Run the Complete Pipeline

From the repository root:

```powershell
python src/run_pipeline.py
```

This executes:

```text
src/data_quality_pipeline.py
src/agentic_control_tower.py
src/langgraph_agent_orchestrator.py
src/hidden_gems_stack.py
src/business_readiness_controls.py
src/publish_framework_outputs.py
```

The results are written to `outputs/`.

## Run with Docker

### Panel UI container

```powershell
docker compose -f docker-compose.panel.yml up --build
```

Open `http://localhost:5006`.

### Pipeline container

```powershell
docker build -t data-trust-control-tower:local .
docker run --rm -v "${PWD}/outputs:/app/outputs" data-trust-control-tower:local python src/run_pipeline.py
```

The Panel image can also be built directly:

```powershell
docker build -f Dockerfile.panel -t data-trust-control-tower-panel .
docker run --rm -p 5006:5006 -v "${PWD}/outputs:/app/outputs" data-trust-control-tower-panel
```

## Quality and Governance Controls

- Required-field and schema contract checks
- Completeness, validity, freshness, and quality scoring
- Source-system drift monitoring
- Probabilistic and deterministic duplicate resolution
- Explainable anomaly signals instead of opaque labels
- Customer-value and SLA-based prioritization
- Human approval before executive BI release
- Run ID, agent trace, and evidence outputs for review
- No autonomous changes to customer master records
- Automated tests for data rules and generated outputs

## Testing and Automation

Run the tests locally:

```powershell
python -m pytest -q tests
```

GitHub Actions workflows provide:

- Automated Python tests on pushes and pull requests
- Pipeline container publishing to GitHub Container Registry
- Panel UI container publishing to GitHub Container Registry

Published Panel image:

```text
ghcr.io/yaswanth2512/data-trust-control-tower-panel:latest
```

## Repository Structure

```text
app.py                              Panel operational UI
data/                               Synthetic multi-source business data
src/                                Pipeline, agents, MCP, and integrations
outputs/                            Generated analytics and governance artifacts
powerbi/                            Dashboard workbook builder and design notes
evidence/                           SQL and Markdown reporting scaffold
tests/                              Automated data and output tests
Dockerfile                          Pipeline container
Dockerfile.panel                    Panel UI container
docker-compose.panel.yml            Local UI orchestration
.github/workflows/                  CI and container publishing
```

## Project Outcome

Data Trust Control Tower turns fragmented customer data into a governed operational decision. It gives analysts one place to understand data quality, find the highest-impact exceptions, review agent reasoning, and decide whether the next business intelligence refresh is ready for release.
