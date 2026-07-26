# Power BI DAX Measures

Use these measures after importing the generated CSV outputs. The names are intentionally simple so a recruiter can review the model quickly.

```DAX
Total Revenue = SUM(customer_360_reporting_view[total_revenue])
Golden Customers = DISTINCTCOUNT(customer_360_reporting_view[golden_customer_id])
Average Customer Quality Score = AVERAGE(customer_360_reporting_view[customer_quality_score])
Open Support Tickets = SUM(customer_360_reporting_view[open_tickets])
High Priority Tickets = SUM(customer_360_reporting_view[high_priority_tickets])
Revenue Per Customer = DIVIDE([Total Revenue], [Golden Customers])
Data Quality Issue Count = SUM(data_quality_scorecard[record_count])
Average Data Quality Score = AVERAGE(data_quality_scorecard[quality_score])
High Impact Actions = CALCULATE(COUNTROWS(agent_action_queue), agent_action_queue[priority] IN {"Critical", "High"})
Anomaly Records = COUNTROWS(agent_anomaly_register)
Source Drift Flags = CALCULATE(COUNTROWS(agent_drift_monitor), agent_drift_monitor[drift_status] = "Investigate")
Impact Proxy = SUM(agent_business_impact[revenue_at_risk_proxy])
Queued Actions = CALCULATE(COUNTROWS(agent_action_queue), agent_action_queue[status] = "Queued")

Release Decision =
VAR Quality = [Average Data Quality Score]
VAR Drift = [Source Drift Flags]
VAR Critical = CALCULATE(COUNTROWS(agent_action_queue), agent_action_queue[priority] = "Critical")
RETURN
    IF(Quality < 80 || Drift > 1 || Critical > 0, "HOLD_FOR_REVIEW", "CONDITIONAL_RELEASE")
```

The `Impact Proxy` measure must be labelled as a prioritization aid, not a financial forecast. Keep the release decision visible and place human approval status beside every recommendation.
