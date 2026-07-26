"""Local MCP server exposing Data Trust Control Tower tools.

Run with:
    python src/mcp_data_trust_server.py

The server exposes read-only analysis tools and a safe recommendation tool.
It never mutates source data or approves a release.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from mcp.server.fastmcp import FastMCP

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
mcp = FastMCP("data-trust-control-tower")


def read_rows(filename: str) -> list[dict[str, str]]:
    with (OUTPUTS / filename).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


@mcp.tool()
def get_release_gate() -> dict:
    """Return the current executive BI release decision and blocking controls."""
    return read_rows("agent_release_gate.csv")[0]


@mcp.tool()
def get_source_observability() -> dict:
    """Return schema contract and source drift signals for data-platform review."""
    return {
        "contracts": read_rows("agent_source_contract_monitor.csv"),
        "drift": read_rows("agent_drift_monitor.csv"),
    }


@mcp.tool()
def get_explainable_anomalies(limit: int = 10) -> list[dict[str, str]]:
    """Return top explainable customer anomalies for analyst investigation."""
    rows = read_rows("agent_anomaly_register.csv")
    return rows[: max(1, min(limit, 50))]


@mcp.tool()
def get_steward_action_queue(limit: int = 10) -> list[dict[str, str]]:
    """Return prioritized human-in-the-loop actions; no action is auto-approved."""
    rows = read_rows("agent_action_queue.csv")
    return rows[: max(1, min(limit, 50))]


@mcp.resource("trust://run-log")
def run_log() -> str:
    """Expose the auditable agent run log as MCP context."""
    return (OUTPUTS / "agent_run_log.md").read_text(encoding="utf-8")


@mcp.prompt()
def review_release() -> str:
    """Prompt template for a human analyst reviewing the dashboard release gate."""
    return "Review the release gate, source drift, anomalies, and action queue. Recommend publish or hold with evidence. Do not approve financial decisions automatically."


if __name__ == "__main__":
    mcp.run(transport="stdio")
