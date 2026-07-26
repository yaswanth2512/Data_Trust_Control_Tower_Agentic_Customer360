"""Publish compact CSV summaries for the framework layer and dashboard."""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"


def write_csv(name: str, rows: list[dict[str, object]]) -> None:
    if not rows:
        return
    with (OUTPUTS / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    trace = json.loads((OUTPUTS / "agent_graph_run_trace.json").read_text(encoding="utf-8"))
    write_csv("agent_graph_run_trace.csv", [{
        "run_id": trace["run_id"],
        "release_decision": trace["release_decision"],
        "quality_score": trace["quality_score"],
        "critical_actions": trace["critical_actions"],
        "human_review_required": trace["human_review_required"],
        "next_step": trace["next_step"],
        "completed_nodes": " > ".join(trace["completed_nodes"]),
    }])
    profile = json.loads((OUTPUTS / "google_tfdv_profile.json").read_text(encoding="utf-8"))
    rows = []
    for field, details in profile.get("features", {}).items():
        rows.append({
            "engine": profile.get("engine", "unknown"),
            "feature": field,
            "num_examples": details.get("num_examples", ""),
            "missing_count": details.get("missing_count", ""),
            "presence_percent": details.get("presence_percent", ""),
            "unique_values": details.get("unique_values", ""),
            "status": "Investigate" if details.get("presence_percent", 100) < 95 else "Pass",
        })
    write_csv("google_tfdv_quality_summary.csv", rows)


if __name__ == "__main__":
    main()
