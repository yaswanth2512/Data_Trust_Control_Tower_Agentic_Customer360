from __future__ import annotations

import csv
import math
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def pct(value: float) -> str:
    return f"{value:.1f}%"


def median(values: list[float]) -> float:
    values = sorted(values)
    if not values:
        return 0.0
    mid = len(values) // 2
    return values[mid] if len(values) % 2 else (values[mid - 1] + values[mid]) / 2


def z_score(value: float, values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    mean = sum(values) / len(values)
    variance = sum((v - mean) ** 2 for v in values) / len(values)
    std = math.sqrt(variance)
    return 0.0 if std == 0 else (value - mean) / std


def main() -> None:
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    customers = read_csv(DATA / "raw_customers.csv")
    transactions = read_csv(DATA / "transactions.csv")
    tickets = read_csv(DATA / "support_tickets.csv")
    golden = read_csv(OUTPUTS / "golden_customer_master.csv")
    customer_360 = read_csv(OUTPUTS / "customer_360_reporting_view.csv")

    # Agent 1: Data Contract Agent. Treat every source as a contract and record freshness/completeness.
    required = {
        "CRM": {"source_customer_id", "full_name", "email", "phone", "city", "segment", "kyc_status"},
        "CORE_BANKING": {"source_customer_id", "full_name", "email", "phone", "city", "segment", "kyc_status", "annual_value"},
        "WEB_PORTAL": {"source_customer_id", "full_name", "email", "phone", "city", "segment"},
    }
    source_groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in customers:
        source_groups[row["source_system"]].append(row)
    contract_rows = []
    for source, rows in sorted(source_groups.items()):
        fields = set(rows[0]) if rows else set()
        missing_required = sorted(required.get(source, set()) - fields)
        null_cells = sum(1 for row in rows for key in required.get(source, set()) if not row.get(key, "").strip())
        total_cells = len(rows) * len(required.get(source, set()))
        completeness = 1 - (null_cells / total_cells if total_cells else 0)
        contract_rows.append({
            "source_system": source,
            "records_received": len(rows),
            "required_fields": len(required.get(source, set())),
            "schema_status": "Pass" if not missing_required else "Fail",
            "missing_columns": ", ".join(missing_required) or "None",
            "completeness_score": pct(completeness * 100),
            "freshness_sla": "Daily",
            "control_owner": "Data Platform",
        })

    # Agent 2: Drift Agent. Compare source-system quality profiles to the portfolio baseline.
    baseline_missing = sum(1 for row in customers if not row.get("email", "").strip()) / len(customers)
    drift_rows = []
    for source, rows in sorted(source_groups.items()):
        missing_email = sum(1 for row in rows if not row.get("email", "").strip()) / len(rows)
        invalid_email = sum(1 for row in rows if row.get("email", "") and "." not in row["email"]) / len(rows)
        drift = max(abs(missing_email - baseline_missing), abs(invalid_email - baseline_missing))
        drift_rows.append({
            "source_system": source,
            "baseline_email_issue_rate": pct(baseline_missing * 100),
            "observed_missing_email_rate": pct(missing_email * 100),
            "observed_invalid_email_rate": pct(invalid_email * 100),
            "drift_gap": pct(drift * 100),
            "drift_status": "Investigate" if drift >= 0.05 else "Stable",
            "explanation": "Source profile differs from portfolio baseline" if drift >= 0.05 else "Within expected range",
        })

    # Agent 3: Anomaly Agent. Use robust business-value outlier detection to surface records worth reviewing.
    revenue_values = [int(row["total_revenue"]) for row in customer_360]
    revenue_median = median(revenue_values)
    city_revenue: dict[str, list[int]] = defaultdict(list)
    for row in customer_360:
        city_revenue[row["city"]].append(int(row["total_revenue"]))
    anomaly_rows = []
    for row in customer_360:
        revenue = int(row["total_revenue"])
        local_z = z_score(revenue, city_revenue[row["city"]])
        quality = int(row["customer_quality_score"])
        signals = []
        if revenue > max(revenue_median * 3, 100000):
            signals.append("High revenue exposure")
        if local_z >= 2:
            signals.append("City revenue outlier")
        if quality < 70:
            signals.append("Low data quality")
        if int(row["overdue_tickets"]) > 0:
            signals.append("SLA breach risk")
        if signals:
            anomaly_score = min(100, 25 * len(signals) + (20 if revenue > 100000 else 0))
            anomaly_rows.append({
                "golden_customer_id": row["golden_customer_id"],
                "customer_name": row["full_name"],
                "segment": row["segment"],
                "city": row["city"],
                "revenue": revenue,
                "quality_score": quality,
                "city_revenue_zscore": round(local_z, 2),
                "anomaly_score": anomaly_score,
                "signals": "; ".join(signals),
                "explainability": "Rule-based evidence: " + "; ".join(signals),
            })
    anomaly_rows.sort(key=lambda row: row["anomaly_score"], reverse=True)

    # Agent 4: Impact Agent. Estimate exposure as a prioritization aid, not a financial forecast.
    impact_rows = []
    for row in customer_360:
        revenue = int(row["total_revenue"])
        quality = int(row["customer_quality_score"])
        open_tickets = int(row["open_tickets"])
        duplicate_count = max(int(row["record_count_merged"]) - 1, 0)
        impact = round(revenue * (100 - quality) / 100 + open_tickets * 2500 + duplicate_count * 1500)
        if impact <= 0:
            continue
        impact_rows.append({
            "golden_customer_id": row["golden_customer_id"],
            "customer_name": row["full_name"],
            "segment": row["segment"],
            "revenue_at_risk_proxy": impact,
            "driver_quality_gap": 100 - quality,
            "driver_open_tickets": open_tickets,
            "driver_duplicate_records": duplicate_count,
            "impact_band": "Critical" if impact >= 75000 else "High" if impact >= 30000 else "Medium" if impact >= 10000 else "Low",
            "disclaimer": "Prioritization proxy; validate with business owner before financial use",
        })
    impact_rows.sort(key=lambda row: row["revenue_at_risk_proxy"], reverse=True)

    # Agent 5: Action Agent. Generate human-in-the-loop recommendations with evidence and ownership.
    action_rows = []
    for row in impact_rows[:100]:
        evidence = []
        if int(row["driver_quality_gap"]) >= 30:
            evidence.append("repair low-quality golden profile")
        if int(row["driver_open_tickets"]) > 0:
            evidence.append("triage open support tickets")
        if int(row["driver_duplicate_records"]) > 0:
            evidence.append("confirm MDM survivorship")
        action = " + ".join(evidence) if evidence else "validate profile before BI publish"
        action_rows.append({
            "decision_id": f"DEC-{len(action_rows)+1:04d}",
            "golden_customer_id": row["golden_customer_id"],
            "customer_name": row["customer_name"],
            "priority": row["impact_band"],
            "recommended_action": action,
            "reasoning": f"Impact proxy INR {int(row['revenue_at_risk_proxy']):,}; quality gap {row['driver_quality_gap']} points; open tickets {row['driver_open_tickets']}",
            "human_approval": "Required",
            "owner": "Data Steward" if "quality" in action else "Operations Analyst",
            "status": "Queued",
            "next_review": "Before next BI refresh",
        })

    # Agent 6: Release Gate Agent. Decide whether executive reporting can be published.
    quality_scores = [float(row["quality_score"]) for row in read_csv(OUTPUTS / "data_quality_scorecard.csv")[:5]]
    overall_score = sum(quality_scores) / len(quality_scores)
    investigate_sources = sum(row["drift_status"] == "Investigate" for row in drift_rows)
    critical_actions = sum(row["priority"] == "Critical" for row in action_rows)
    release_status = "HOLD_FOR_REVIEW" if overall_score < 80 or investigate_sources > 1 or critical_actions > 0 else "CONDITIONAL_RELEASE"
    gate_rows = [{
        "gate": "Executive BI release gate",
        "run_id": datetime.now().strftime("RUN-%Y%m%d-%H%M"),
        "overall_quality_score": round(overall_score, 2),
        "source_drift_flags": investigate_sources,
        "critical_actions": critical_actions,
        "anomaly_records": len(anomaly_rows),
        "decision": release_status,
        "decision_explanation": "Human review required for high-impact exceptions before publishing" if release_status == "HOLD_FOR_REVIEW" else "No blocking control exceeded threshold",
        "approved_by": "Pending human steward",
    }]

    write_csv(OUTPUTS / "agent_source_contract_monitor.csv", contract_rows)
    write_csv(OUTPUTS / "agent_drift_monitor.csv", drift_rows)
    write_csv(OUTPUTS / "agent_anomaly_register.csv", anomaly_rows)
    write_csv(OUTPUTS / "agent_business_impact.csv", impact_rows)
    write_csv(OUTPUTS / "agent_action_queue.csv", action_rows)
    write_csv(OUTPUTS / "agent_release_gate.csv", gate_rows)

    (OUTPUTS / "agent_run_log.md").write_text(
        "\n".join([
            "# Agent Run Log",
            "",
            f"Run ID: {gate_rows[0]['run_id']}",
            "",
            "This project uses transparent, deterministic agent roles so a recruiter or stakeholder can trace every recommendation back to data evidence. A production implementation could swap in an LLM planner, but the control rules, thresholds, and human approval boundary remain auditable.",
            "",
            "| Agent | Responsibility | Output |",
            "|---|---|---|",
            "| Data Contract Agent | Schema, required fields, completeness, freshness | agent_source_contract_monitor.csv |",
            "| Drift Agent | Source-system quality profile vs portfolio baseline | agent_drift_monitor.csv |",
            "| Anomaly Agent | Revenue, quality, and SLA signals with explanation | agent_anomaly_register.csv |",
            "| Impact Agent | Prioritization proxy for business exposure | agent_business_impact.csv |",
            "| Action Agent | Human-in-the-loop recommended next action | agent_action_queue.csv |",
            "| Release Gate Agent | Publish/hold decision for executive BI | agent_release_gate.csv |",
            "",
            f"Release decision: **{release_status}**",
            "",
            "Guardrail: agents recommend and explain; they do not change customer master records or approve financial decisions without a human steward.",
        ]),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
