"""LangGraph orchestration layer for the Data Trust Control Tower.

The deterministic control tower remains the source of truth. LangGraph adds
stateful orchestration, explicit checkpoints between agent stages, and a
human-review boundary suitable for a production design.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from agentic_control_tower import OUTPUTS, main as run_control_tower


class TrustState(TypedDict, total=False):
    run_id: str
    completed_nodes: list[str]
    release_decision: str
    quality_score: float
    critical_actions: int
    human_review_required: bool
    next_step: str


def run_quality_agents(state: TrustState) -> TrustState:
    run_control_tower()
    gate_path = OUTPUTS / "agent_release_gate.csv"
    with gate_path.open(encoding="utf-8") as f:
        headers = f.readline().strip().split(",")
        values = f.readline().strip().split(",")
    record = dict(zip(headers, values))
    return {
        **state,
        "run_id": record["run_id"],
        "release_decision": record["decision"],
        "quality_score": float(record["overall_quality_score"]),
        "critical_actions": int(record["critical_actions"]),
        "completed_nodes": ["data_contract", "drift", "anomaly", "impact", "action"],
    }


def route_release_gate(state: TrustState) -> TrustState:
    needs_review = state.get("release_decision") == "HOLD_FOR_REVIEW" or state.get("critical_actions", 0) > 0
    return {
        **state,
        "human_review_required": needs_review,
        "next_step": "human_review" if needs_review else "publish_dashboard",
        "completed_nodes": state.get("completed_nodes", []) + ["release_gate"],
    }


def human_review(state: TrustState) -> TrustState:
    # This node deliberately stops at an approval boundary. No master data or
    # financial decision is changed by the agent workflow.
    return {
        **state,
        "next_step": "await_human_approval",
        "completed_nodes": state.get("completed_nodes", []) + ["human_review"],
    }


def publish_dashboard(state: TrustState) -> TrustState:
    return {**state, "next_step": "publish_dashboard", "completed_nodes": state.get("completed_nodes", []) + ["publish_dashboard"]}


def build_graph():
    graph = StateGraph(TrustState)
    graph.add_node("quality_agents", run_quality_agents)
    graph.add_node("release_gate", route_release_gate)
    graph.add_node("human_review", human_review)
    graph.add_node("publish_dashboard", publish_dashboard)
    graph.add_edge(START, "quality_agents")
    graph.add_edge("quality_agents", "release_gate")
    graph.add_conditional_edges("release_gate", lambda state: state["next_step"], {"human_review": "human_review", "publish_dashboard": "publish_dashboard"})
    graph.add_edge("human_review", END)
    graph.add_edge("publish_dashboard", END)
    return graph.compile()


def main() -> None:
    result = build_graph().invoke({"completed_nodes": []})
    (OUTPUTS / "agent_graph_run_trace.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
