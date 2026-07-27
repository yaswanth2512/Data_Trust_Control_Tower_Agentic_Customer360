"""Panel UI for the Data Trust Control Tower."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pandas as pd
import panel as pn

pn.extension("tabulator", sizing_mode="stretch_width")

ROOT = Path(__file__).resolve().parent
OUTPUTS = ROOT / "outputs"


def load_csv(name: str) -> pd.DataFrame:
    path = OUTPUTS / name
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


def metric(label: str, value: str, accent: str = "#2563eb") -> pn.pane.HTML:
    return pn.pane.HTML(
        f"<div style='border-left:4px solid {accent};padding:12px 16px;background:#ffffff;box-shadow:0 1px 5px #d8dee9'><div style='font-size:12px;color:#64748b'>{label}</div><div style='font-size:25px;font-weight:700;color:#0f172a;margin-top:4px'>{value}</div></div>",
        height=82,
    )


def frame_table(frame: pd.DataFrame, height: int = 330) -> pn.widgets.Tabulator:
    return pn.widgets.Tabulator(frame.fillna("").head(250), pagination="local", page_size=15, height=height, show_index=False, selectable=False, theme="site")


def run_pipeline(event: object) -> None:
    status.object = "Running the six-agent pipeline..."
    try:
        subprocess.run([sys.executable, str(ROOT / "src" / "run_pipeline.py")], check=True)
        status.object = "Pipeline refreshed successfully. Reload the page to view the latest run."
    except subprocess.CalledProcessError as exc:
        status.object = f"Pipeline failed with exit code {exc.returncode}. Check the container logs."


gate = load_csv("agent_release_gate.csv")
scorecard = load_csv("data_quality_scorecard.csv")
actions = load_csv("agent_action_queue.csv")
anomalies = load_csv("agent_anomaly_register.csv")
sources = load_csv("agent_source_contract_monitor.csv")
drift = load_csv("agent_drift_monitor.csv")
trace = load_csv("agent_graph_run_trace.csv")
impact = load_csv("agent_business_impact.csv")

decision = str(gate.iloc[0].get("decision", "UNKNOWN")) if not gate.empty else "NO DATA"
quality = str(gate.iloc[0].get("overall_quality_score", "-") if not gate.empty else "-")
critical = str(gate.iloc[0].get("critical_actions", "-") if not gate.empty else "-")
decision_color = "#dc2626" if decision == "HOLD_FOR_REVIEW" else "#16a34a"

status = pn.pane.Markdown("Ready.", styles={"color": "#475569"})
refresh = pn.widgets.Button(name="Run pipeline", button_type="primary", icon="refresh")
refresh.on_click(run_pipeline)

header = pn.Column(pn.pane.Markdown("# Data Trust Control Tower", styles={"color": "#0f172a", "margin": "0"}), pn.pane.Markdown("Agentic customer 360 quality operations and governed BI release control."), pn.Row(refresh, status))
overview = pn.Column(pn.Row(metric("Overall data quality", f"{quality}%"), metric("Release decision", decision, decision_color), metric("Critical actions", critical, "#f59e0b"), metric("Explainable anomalies", str(len(anomalies)), "#7c3aed")), pn.pane.Markdown("## Release Gate"), frame_table(gate, 180), pn.pane.Markdown("## Business Impact Prioritization"), frame_table(impact, 300))
quality_view = pn.Column(pn.pane.Markdown("## Source Contracts and Drift"), pn.pane.Markdown("Source completeness, schema controls, freshness ownership, and observed quality drift."), frame_table(sources, 280), frame_table(drift, 280), pn.pane.Markdown("## Quality Scorecard"), frame_table(scorecard, 280))
exceptions = pn.Column(pn.pane.Markdown("## Explainable Anomaly Register"), frame_table(anomalies, 420), pn.pane.Markdown("## Human-in-the-loop Steward Queue"), frame_table(actions, 420))
agent_trace = pn.Column(pn.pane.Markdown("## Agent Execution Trace"), pn.pane.Markdown("Every recommendation is linked to a deterministic agent output and a human approval boundary."), frame_table(trace, 230), pn.pane.Markdown("## Agent Outputs"), pn.Row(pn.pane.Markdown("**Contract Agent**\n\nSchema and completeness controls."), pn.pane.Markdown("**Drift Agent**\n\nSource quality movement."), pn.pane.Markdown("**Anomaly Agent**\n\nExplainable risk signals."), pn.pane.Markdown("**Impact Agent**\n\nBusiness exposure proxy."), pn.pane.Markdown("**Action Agent**\n\nSteward recommendations."), pn.pane.Markdown("**Release Gate**\n\nPublish or hold decision.")))

app = pn.template.FastListTemplate(title="Data Trust Control Tower", header_background="#0f172a", accent_base_color="#2563eb", main=[header, pn.Tabs(("Control Tower", overview), ("Quality Operations", quality_view), ("Exceptions", exceptions), ("Agent Trace", agent_trace))])
app.servable()
