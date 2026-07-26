"""Integrate Splink, Apache DataFusion, and Evidence into the portfolio.

Splink and DataFusion are optional packages. The script records which engine
actually ran so the project never overclaims framework usage.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"
EVIDENCE = ROOT / "evidence"


def write_csv(name: str, rows: list[dict[str, object]]) -> None:
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with (OUTPUTS / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def entity_resolution_adapter() -> dict[str, object]:
    try:
        import splink  # type: ignore

        return {"tool": "Splink", "engine": getattr(splink, "__version__", "installed"), "status": "Available; configure probabilistic linkage model", "business_role": "Probabilistic entity resolution for MDM"}
    except ImportError:
        return {"tool": "Splink", "engine": "current MDM fallback", "status": "Optional package not installed; deterministic survivorship executed", "business_role": "Probabilistic entity resolution for MDM"}


def query_engine_adapter() -> dict[str, object]:
    try:
        from datafusion import SessionContext  # type: ignore

        ctx = SessionContext()
        ctx.register_csv("customers", str(DATA / "raw_customers.csv"))
        result = ctx.sql("SELECT COUNT(*) AS customer_rows FROM customers").to_pydict()
        return {"tool": "Apache DataFusion", "engine": "datafusion-python", "status": "Executed", "business_role": "Fast local SQL over source files", "sample_result": result["customer_rows"][0]}
    except ImportError:
        import duckdb

        result = duckdb.sql(f"SELECT COUNT(*) AS customer_rows FROM read_csv_auto('{DATA / 'raw_customers.csv'}')").fetchone()[0]
        return {"tool": "Apache DataFusion", "engine": "DuckDB fallback", "status": "Executed with fallback; install datafusion for native Arrow SQL", "business_role": "Fast local SQL over source files", "sample_result": result}


def build_evidence_project() -> dict[str, object]:
    (EVIDENCE / "pages").mkdir(parents=True, exist_ok=True)
    (EVIDENCE / "pages" / "control_tower.md").write_text(
        """# Data Trust Control Tower\n\nThis Evidence page is the code-first reporting version of the Excel/Power BI dashboard.\n\n## Release Decision\n\n```sql release_gate\nselect * from read_csv_auto('../outputs/agent_release_gate.csv')\n```\n\n<DataTable data={release_gate} />\n\n## Highest-Impact Actions\n\n```sql action_queue\nselect priority, customer_name, reasoning, owner, status\nfrom read_csv_auto('../outputs/agent_action_queue.csv')\norder by case when priority = 'Critical' then 1 when priority = 'High' then 2 else 3 end\nlimit 20\n```\n\n<DataTable data={action_queue} />\n\n## Source Quality\n\n```sql source_quality\nselect * from read_csv_auto('../outputs/agent_source_contract_monitor.csv')\n```\n\n<DataTable data={source_quality} />\n""",
        encoding="utf-8",
    )
    (EVIDENCE / "README.md").write_text(
        """# Evidence Reporting Layer\n\nThis folder is an Evidence-compatible, code-first reporting surface. Install Evidence separately, point it at the generated CSV outputs, and run the page from `pages/control_tower.md`.\n\nThe same business logic feeds Excel/Power BI and Evidence, so reports remain reproducible and version-controlled.\n""",
        encoding="utf-8",
    )
    return {"tool": "Evidence", "engine": "SQL + Markdown project scaffold", "status": "Generated", "business_role": "Git-friendly executive reporting"}


def entity_resolution_adapter_native() -> dict[str, object]:
    try:
        import pandas as pd
        from splink import DuckDBAPI, Linker, SettingsCreator, block_on
        from splink import comparison_library as cl
        df = pd.read_csv(DATA / "raw_customers.csv")
        df["unique_id"] = df["source_customer_id"]
        df["source_dataset"] = "customers"
        settings = SettingsCreator(link_type="dedupe_only", comparisons=[cl.NameComparison("full_name"), cl.EmailComparison("email"), cl.ExactMatch("phone"), cl.ExactMatch("city")], blocking_rules_to_generate_predictions=[block_on("city")])
        linker = Linker(df, settings, db_api=DuckDBAPI())
        matches = linker.inference.predict(threshold_match_probability=0.90).as_record_dict(limit=10000)
        if matches:
            write_csv("splink_match_evidence.csv", matches)
        return {"tool": "Splink", "engine": "4.0.16", "status": "Executed", "business_role": "Probabilistic entity resolution for MDM", "sample_result": len(matches), "evidence_file": "splink_match_evidence.csv"}
    except Exception as exc:
        return {"tool": "Splink", "engine": "deterministic MDM fallback", "status": f"Native run unavailable: {type(exc).__name__}", "business_role": "Probabilistic entity resolution for MDM"}
def main() -> None:
    rows = [entity_resolution_adapter_native(), query_engine_adapter(), build_evidence_project()]
    write_csv("hidden_gems_tooling.csv", rows)
    (OUTPUTS / "hidden_gems_tooling.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()






