"""Google TFX/TFDV-compatible validation bridge.

TensorFlow Data Validation is optional because it has a large ML dependency
stack. When installed, this module runs TFDV's CSV statistics and anomaly
validation. The lightweight fallback keeps the portfolio runnable without
TensorFlow while producing the same contract-shaped output.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"


def write_json(name: str, payload: dict) -> None:
    (OUTPUTS / name).write_text(json.dumps(payload, indent=2), encoding="utf-8")


def lightweight_profile() -> dict:
    with (DATA / "raw_customers.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    fields = list(rows[0]) if rows else []
    features = {}
    for field in fields:
        values = [row.get(field, "") for row in rows]
        missing = sum(not value.strip() for value in values)
        features[field] = {
            "type": "string",
            "num_examples": len(values),
            "missing_count": missing,
            "presence_percent": round((1 - missing / len(values)) * 100, 2) if values else 0,
            "unique_values": len(set(values)),
        }
    return {
        "engine": "lightweight_contract_fallback",
        "google_tool_compatible": True,
        "dataset": "raw_customers.csv",
        "num_examples": len(rows),
        "features": features,
        "anomalies": [
            {"feature": field, "reason": "presence below 95%", "severity": "HIGH"}
            for field, profile in features.items()
            if profile["presence_percent"] < 95
        ],
        "next_step": "Install tensorflow-data-validation to run native TFDV statistics and schema validation.",
    }


def main() -> None:
    try:
        import tensorflow_data_validation as tfdv  # type: ignore

        stats = tfdv.generate_statistics_from_csv(data_location=str(DATA / "raw_customers.csv"))
        schema = tfdv.infer_schema(stats)
        anomalies = tfdv.validate_statistics(stats, schema)
        write_json("google_tfdv_profile.json", {
            "engine": "tensorflow_data_validation",
            "google_tool_compatible": True,
            "statistics": str(stats),
            "schema": str(schema),
            "anomalies": str(anomalies),
        })
        print("Native TFDV validation completed")
    except ImportError:
        write_json("google_tfdv_profile.json", lightweight_profile())
        print("TFDV is optional; wrote the lightweight contract-compatible profile")


if __name__ == "__main__":
    main()
