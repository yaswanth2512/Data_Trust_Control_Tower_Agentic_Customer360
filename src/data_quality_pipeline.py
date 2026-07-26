from __future__ import annotations

import csv
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def normalize_phone(value: str) -> str:
    digits = re.sub(r"\D", "", value or "")
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    return digits


def is_email_valid(value: str) -> bool:
    return bool(re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", value or ""))


def standardize_customer(row: dict) -> dict:
    cleaned = dict(row)
    cleaned["full_name"] = " ".join((row["full_name"] or "").title().split())
    cleaned["email"] = (row["email"] or "").strip().lower()
    cleaned["phone"] = normalize_phone(row["phone"])
    cleaned["city"] = (row["city"] or "").strip().title()
    cleaned["segment"] = (row["segment"] or "Unknown").strip().title()
    cleaned["kyc_status"] = (row["kyc_status"] or "Pending").strip().title()
    return cleaned


def customer_match_key(row: dict) -> str:
    if is_email_valid(row["email"]):
        return f"EMAIL:{row['email']}"
    if len(row["phone"]) == 10:
        return f"PHONE:{row['phone']}"
    return f"NAMECITY:{row['full_name']}|{row['city']}"


def score_customer(row: dict) -> int:
    score = 0
    if is_email_valid(row["email"]):
        score += 30
    if len(row["phone"]) == 10:
        score += 25
    if row["kyc_status"] == "Verified":
        score += 25
    if row["city"] and row["state"]:
        score += 10
    if row["segment"] != "Unknown":
        score += 10
    return score


def quality_band(score: int) -> str:
    if score >= 90:
        return "Green"
    if score >= 70:
        return "Amber"
    return "Red"


def month_key(value: str) -> str:
    return datetime.strptime(value, "%Y-%m-%d").strftime("%Y-%m")


def main() -> None:
    customers = [standardize_customer(row) for row in read_csv(DATA / "raw_customers.csv")]
    transactions = read_csv(DATA / "transactions.csv")
    tickets = read_csv(DATA / "support_tickets.csv")

    groups: dict[str, list[dict]] = defaultdict(list)
    for row in customers:
        row["match_key"] = customer_match_key(row)
        row["quality_score"] = str(score_customer(row))
        row["quality_band"] = quality_band(int(row["quality_score"]))
        groups[row["match_key"]].append(row)

    golden = []
    source_to_golden = {}
    duplicate_rows = []
    for idx, (match_key, rows) in enumerate(groups.items(), start=1):
        best = sorted(rows, key=lambda r: int(r["quality_score"]), reverse=True)[0]
        golden_id = f"GC{idx:05d}"
        for row in rows:
            source_to_golden[row["source_customer_id"]] = golden_id
            if row is not best:
                duplicate_rows.append(
                    {
                        "golden_customer_id": golden_id,
                        "duplicate_source_customer_id": row["source_customer_id"],
                        "matched_with": best["source_customer_id"],
                        "match_key": match_key,
                        "reason": "Same validated email, phone, or fallback name-city key",
                    }
                )
        golden.append(
            {
                "golden_customer_id": golden_id,
                "full_name": best["full_name"],
                "email": best["email"],
                "phone": best["phone"],
                "city": best["city"],
                "state": best["state"],
                "segment": best["segment"],
                "kyc_status": best["kyc_status"],
                "customer_quality_score": best["quality_score"],
                "quality_band": best["quality_band"],
                "record_count_merged": str(len(rows)),
                "survivor_source_system": best["source_system"],
                "survivor_source_customer_id": best["source_customer_id"],
            }
        )

    quality_checks = [
        ("Completeness", "Missing email", sum(not r["email"] for r in customers), len(customers), "issue"),
        ("Validity", "Invalid email", sum(bool(r["email"]) and not is_email_valid(r["email"]) for r in customers), len(customers), "issue"),
        ("Validity", "Invalid phone", sum(len(r["phone"]) != 10 for r in customers), len(customers), "issue"),
        ("Uniqueness", "Duplicate customer", len(duplicate_rows), len(customers), "issue"),
        ("Compliance", "Pending or rejected KYC", sum(r["kyc_status"] != "Verified" for r in customers), len(customers), "issue"),
        ("MDM Output", "Golden customer coverage", len(golden), len(customers), "coverage"),
    ]
    scorecard = []
    for dimension, metric, count, total, score_type in quality_checks:
        percent = round(count / total * 100, 2) if total else 0
        score = round(100 - percent, 2) if score_type == "issue" else percent
        scorecard.append(
            {
                "dimension": dimension,
                "metric": metric,
                "record_count": str(count),
                "total_records": str(total),
                "percent": str(percent),
                "quality_score": str(score),
                "owner": "Data Steward" if dimension in {"Completeness", "Validity", "Compliance"} else "Business Data Services",
            }
        )

    revenue_by_customer = Counter()
    completed_orders = Counter()
    monthly_revenue = Counter()
    cancelled_orders = Counter()
    for row in transactions:
        golden_id = source_to_golden.get(row["source_customer_id"], "UNMATCHED")
        if row["status"] == "Completed":
            revenue_by_customer[golden_id] += int(row["revenue"])
            completed_orders[golden_id] += 1
            monthly_revenue[month_key(row["order_date"])] += int(row["revenue"])
        if row["status"] in {"Cancelled", "Returned"}:
            cancelled_orders[golden_id] += 1

    open_tickets = Counter()
    high_priority_tickets = Counter()
    overdue_tickets = Counter()
    for row in tickets:
        golden_id = source_to_golden.get(row["source_customer_id"], "UNMATCHED")
        if row["status"] != "Closed":
            open_tickets[golden_id] += 1
            if int(row["sla_days"]) > 5:
                overdue_tickets[golden_id] += 1
        if row["priority"] == "High":
            high_priority_tickets[golden_id] += 1

    customer_360 = []
    exception_queue = []
    golden_lookup = {row["golden_customer_id"]: row for row in golden}
    for row in golden:
        gid = row["golden_customer_id"]
        revenue = revenue_by_customer[gid]
        score = int(row["customer_quality_score"])
        open_count = open_tickets[gid]
        overdue_count = overdue_tickets[gid]
        risk_points = 0
        reasons = []
        if score < 70:
            risk_points += 35
            reasons.append("Low data quality score")
        if row["kyc_status"] != "Verified":
            risk_points += 25
            reasons.append("KYC not verified")
        if int(row["record_count_merged"]) > 1:
            risk_points += 15
            reasons.append("Duplicate profile merged")
        if revenue > 100_000:
            risk_points += 15
            reasons.append("High-value customer")
        if overdue_count > 0:
            risk_points += 10
            reasons.append("Open SLA risk")
        priority = "Critical" if risk_points >= 65 else "High" if risk_points >= 45 else "Medium" if risk_points >= 25 else "Low"
        customer_360.append(
            {
                **row,
                "completed_orders": str(completed_orders[gid]),
                "total_revenue": str(revenue),
                "cancelled_or_returned_orders": str(cancelled_orders[gid]),
                "open_tickets": str(open_count),
                "overdue_tickets": str(overdue_count),
                "high_priority_tickets": str(high_priority_tickets[gid]),
                "steward_priority": priority,
                "risk_score": str(risk_points),
            }
        )
        if priority in {"Critical", "High"}:
            exception_queue.append(
                {
                    "priority": priority,
                    "golden_customer_id": gid,
                    "customer_name": row["full_name"],
                    "segment": row["segment"],
                    "city": row["city"],
                    "risk_score": str(risk_points),
                    "issue_summary": "; ".join(reasons),
                    "recommended_action": "Steward review before next BI refresh",
                    "owner": "Business Data Services Analyst",
                }
            )

    segment_summary = defaultdict(lambda: {"customers": 0, "revenue": 0, "open_tickets": 0, "critical_high": 0})
    city_quality = defaultdict(lambda: {"customers": 0, "quality_total": 0, "exceptions": 0})
    for row in customer_360:
        seg = row["segment"]
        segment_summary[seg]["customers"] += 1
        segment_summary[seg]["revenue"] += int(row["total_revenue"])
        segment_summary[seg]["open_tickets"] += int(row["open_tickets"])
        if row["steward_priority"] in {"Critical", "High"}:
            segment_summary[seg]["critical_high"] += 1
        city_quality[row["city"]]["customers"] += 1
        city_quality[row["city"]]["quality_total"] += int(row["customer_quality_score"])
        if row["steward_priority"] in {"Critical", "High"}:
            city_quality[row["city"]]["exceptions"] += 1

    segment_rows = []
    for segment, values in sorted(segment_summary.items()):
        segment_rows.append(
            {
                "segment": segment,
                "golden_customers": str(values["customers"]),
                "total_revenue": str(values["revenue"]),
                "avg_revenue_per_customer": str(round(values["revenue"] / values["customers"], 2)),
                "open_tickets": str(values["open_tickets"]),
                "critical_high_exceptions": str(values["critical_high"]),
            }
        )

    city_rows = []
    for city, values in sorted(city_quality.items()):
        city_rows.append(
            {
                "city": city,
                "golden_customers": str(values["customers"]),
                "avg_quality_score": str(round(values["quality_total"] / values["customers"], 2)),
                "critical_high_exceptions": str(values["exceptions"]),
                "exception_rate": str(round(values["exceptions"] / values["customers"] * 100, 2)),
            }
        )

    trend_rows = []
    previous = None
    for month, revenue in sorted(monthly_revenue.items()):
        growth = "" if previous in {None, 0} else str(round((revenue - previous) / previous * 100, 2))
        trend_rows.append({"month": month, "completed_revenue": str(revenue), "mom_growth_percent": growth})
        previous = revenue

    process_rows = [
        {"process_step": "Source ingestion", "status": "Completed", "control": "All CSV sources loaded", "business_value": "Single refresh pipeline"},
        {"process_step": "Standardization", "status": "Completed", "control": "Name, phone, city, segment normalized", "business_value": "Consistent reporting dimensions"},
        {"process_step": "Data quality gates", "status": "Completed", "control": "Completeness, validity, uniqueness, KYC checks", "business_value": "Prevents inaccurate dashboards"},
        {"process_step": "MDM survivorship", "status": "Completed", "control": "Best record selected by quality score", "business_value": "Trusted golden customer view"},
        {"process_step": "Exception prioritization", "status": "Completed", "control": "Risk scoring for steward review", "business_value": "Focuses action on high-impact records"},
        {"process_step": "BI publishing", "status": "Ready", "control": "Power BI-ready output tables", "business_value": "Executive and operations reporting"},
    ]

    write_csv(OUTPUTS / "golden_customer_master.csv", golden)
    write_csv(OUTPUTS / "duplicate_resolution_log.csv", duplicate_rows)
    write_csv(OUTPUTS / "data_quality_scorecard.csv", scorecard)
    write_csv(OUTPUTS / "customer_360_reporting_view.csv", customer_360)
    write_csv(OUTPUTS / "segment_summary.csv", segment_rows)
    write_csv(OUTPUTS / "city_quality_summary.csv", city_rows)
    write_csv(OUTPUTS / "monthly_revenue_trend.csv", trend_rows)
    write_csv(OUTPUTS / "exception_priority_queue.csv", sorted(exception_queue, key=lambda r: int(r["risk_score"]), reverse=True))
    write_csv(OUTPUTS / "process_intelligence_summary.csv", process_rows)

    overall_score = round(sum(float(row["quality_score"]) for row in scorecard[:5]) / 5, 2)
    critical_high = sum(1 for row in exception_queue if row["priority"] in {"Critical", "High"})
    total_revenue = sum(revenue_by_customer.values())
    (OUTPUTS / "executive_summary.md").write_text(
        "\n".join(
            [
                "# Executive Summary",
                "",
                "## Business Problem",
                "A client has customer records spread across CRM, core banking, and web systems. Duplicate profiles, invalid contact details, and incomplete KYC status are causing unreliable Power BI reports, repeated customer outreach, and slow business follow-up.",
                "",
                "## Delivery Outcome",
                f"- Source customer records processed: {len(customers)}",
                f"- Golden customer records created: {len(golden)}",
                f"- Duplicate records resolved: {len(duplicate_rows)}",
                f"- Total completed revenue analyzed: INR {total_revenue:,}",
                f"- Overall data quality score: {overall_score}%",
                f"- Critical or high-priority steward exceptions identified: {critical_high}",
                "",
                "## Business Impact",
                "- Improved reporting accuracy by replacing duplicate source records with one governed golden customer view.",
                "- Reduced analyst review effort by prioritizing exceptions using risk score, KYC status, customer value, and SLA risk.",
                "- Created Power BI-ready tables for data quality, segment performance, city quality, revenue trend, and customer 360 reporting.",
                "- Added process intelligence documentation so delivery teams can understand the data lifecycle and refresh controls.",
                "",
                "## Recommended Actions",
                "1. Review Critical and High records before the next weekly BI refresh.",
                "2. Assign invalid email and phone issues to data stewards for source correction.",
                "3. Track KYC exceptions as an operations KPI by segment and city.",
                "4. Publish the Excel/Power BI scorecard to business stakeholders for weekly review.",
            ]
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
