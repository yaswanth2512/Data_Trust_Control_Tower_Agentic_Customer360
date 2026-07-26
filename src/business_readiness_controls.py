"""Business-readiness controls mapped to the ten common analytics challenges."""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"


def write_csv(name: str, rows: list[dict[str, object]]) -> None:
    with (OUTPUTS / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    challenge_rows = [
        {"challenge_id": "C01", "challenge": "Data quality", "control": "DQ scorecard, MDM survivorship, anomaly and drift agents", "artifact": "data_quality_scorecard.csv; agent_anomaly_register.csv", "success_metric": "Overall quality score; duplicate resolution rate", "owner": "Data Steward", "status": "Implemented"},
        {"challenge_id": "C02", "challenge": "Data access", "control": "MCP read-only tools and governed output tables", "artifact": "mcp_data_trust_server.py", "success_metric": "Time to answer a release question", "owner": "Data Platform", "status": "Implemented"},
        {"challenge_id": "C03", "challenge": "Bad visualizations", "control": "Audience-led dashboard with release gate, trends and ranked queue", "artifact": "Data_Trust_Control_Tower_Dashboard.xlsx", "success_metric": "Decision clarity; zero formula errors", "owner": "BI Analyst", "status": "Implemented"},
        {"challenge_id": "C04", "challenge": "Privacy and security", "control": "Field classification and least-privilege access matrix", "artifact": "data_classification_inventory.csv", "success_metric": "Sensitive fields classified before sharing", "owner": "Data Governance", "status": "Implemented"},
        {"challenge_id": "C05", "challenge": "Talent shortage", "control": "Reusable runbook, automated agents, SQL/DAX/Python outputs", "artifact": "docs/case_study.md; powerbi/dax_measures.md", "success_metric": "Analyst hours saved per refresh", "owner": "Analytics Lead", "status": "Implemented"},
        {"challenge_id": "C06", "challenge": "Too many analytics tools", "control": "Single product contract with pipeline, agents, MCP and BI layers", "artifact": "docs/tooling_architecture.md", "success_metric": "Number of duplicated workflows retired", "owner": "Data Product Manager", "status": "Implemented"},
        {"challenge_id": "C07", "challenge": "Cost and ROI", "control": "Impact proxy and value-based exception prioritization", "artifact": "agent_business_impact.csv", "success_metric": "Impact proxy reviewed per analyst hour", "owner": "Operations Lead", "status": "Implemented"},
        {"challenge_id": "C08", "challenge": "Changing technology", "control": "Framework adapters: LangGraph, MCP, optional Google TFDV", "artifact": "src/langgraph_agent_orchestrator.py; src/google_tfdv_validation.py", "success_metric": "Tool swap without changing business rules", "owner": "Data Engineering", "status": "Implemented"},
        {"challenge_id": "C09", "challenge": "Resistance to change", "control": "Explainable recommendations and human approval boundary", "artifact": "agent_action_queue.csv; agent_graph_run_trace.csv", "success_metric": "Action adoption and approval turnaround", "owner": "Business Data Services", "status": "Implemented"},
        {"challenge_id": "C10", "challenge": "Goal setting", "control": "Product OKRs and release-gate KPIs", "artifact": "product_metrics.csv", "success_metric": "Release readiness; review SLA; quality trend", "owner": "Product Owner", "status": "Implemented"},
    ]
    classification_rows = [
        {"field": "golden_customer_id", "classification": "Internal", "contains_pii": "No", "allowed_roles": "Analyst; Data Steward; BI Lead", "handling_rule": "Use as reporting key"},
        {"field": "full_name", "classification": "Confidential", "contains_pii": "Yes", "allowed_roles": "Data Steward; Operations Analyst", "handling_rule": "Mask in demos outside approved workspace"},
        {"field": "email", "classification": "Confidential", "contains_pii": "Yes", "allowed_roles": "Data Steward; Operations Analyst", "handling_rule": "Do not export to public dashboards"},
        {"field": "phone", "classification": "Confidential", "contains_pii": "Yes", "allowed_roles": "Data Steward", "handling_rule": "Restrict to remediation workflow"},
        {"field": "total_revenue", "classification": "Internal", "contains_pii": "No", "allowed_roles": "Analyst; BI Lead; Operations Lead", "handling_rule": "Aggregate for executive reporting"},
        {"field": "risk_score", "classification": "Internal", "contains_pii": "No", "allowed_roles": "Analyst; Data Steward; BI Lead", "handling_rule": "Show with explanation and disclaimer"},
    ]
    metrics_rows = [
        {"metric": "North Star", "definition": "Trusted BI refreshes", "target": ">= 95% conditional releases without blocking control", "owner": "Product Owner", "cadence": "Weekly"},
        {"metric": "Data quality", "definition": "Overall quality score", "target": ">= 90%", "owner": "Data Steward", "cadence": "Every refresh"},
        {"metric": "Operations", "definition": "Critical action review SLA", "target": "< 1 business day", "owner": "Operations Lead", "cadence": "Daily"},
        {"metric": "Efficiency", "definition": "Manual review avoided", "target": ">= 30% of low-risk queue", "owner": "Analytics Lead", "cadence": "Monthly"},
        {"metric": "Governance", "definition": "Sensitive fields classified", "target": "100% before sharing", "owner": "Data Governance", "cadence": "Release"},
    ]
    write_csv("challenge_coverage_matrix.csv", challenge_rows)
    write_csv("data_classification_inventory.csv", classification_rows)
    write_csv("product_metrics.csv", metrics_rows)


if __name__ == "__main__":
    main()
