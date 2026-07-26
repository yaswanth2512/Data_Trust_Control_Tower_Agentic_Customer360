import csv
from pathlib import Path

from agentic_control_tower import main as run_control_tower


def test_agentic_control_tower_writes_release_gate_and_action_queue():
    run_control_tower()
    root = Path(__file__).resolve().parents[1]
    outputs = root / "outputs"

    with (outputs / "agent_release_gate.csv").open(encoding="utf-8") as handle:
        gate = next(csv.DictReader(handle))
    with (outputs / "agent_action_queue.csv").open(encoding="utf-8") as handle:
        actions = list(csv.DictReader(handle))

    assert gate["decision"] in {"HOLD_FOR_REVIEW", "CONDITIONAL_RELEASE"}
    assert float(gate["overall_quality_score"]) >= 0
    assert actions
    assert {"decision_id", "priority", "reasoning", "human_approval"}.issubset(actions[0])
