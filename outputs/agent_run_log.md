# Agent Run Log

Run ID: RUN-20260726-2347

This project uses transparent, deterministic agent roles so a recruiter or stakeholder can trace every recommendation back to data evidence. A production implementation could swap in an LLM planner, but the control rules, thresholds, and human approval boundary remain auditable.

| Agent | Responsibility | Output |
|---|---|---|
| Data Contract Agent | Schema, required fields, completeness, freshness | agent_source_contract_monitor.csv |
| Drift Agent | Source-system quality profile vs portfolio baseline | agent_drift_monitor.csv |
| Anomaly Agent | Revenue, quality, and SLA signals with explanation | agent_anomaly_register.csv |
| Impact Agent | Prioritization proxy for business exposure | agent_business_impact.csv |
| Action Agent | Human-in-the-loop recommended next action | agent_action_queue.csv |
| Release Gate Agent | Publish/hold decision for executive BI | agent_release_gate.csv |

Release decision: **HOLD_FOR_REVIEW**

Guardrail: agents recommend and explain; they do not change customer master records or approve financial decisions without a human steward.