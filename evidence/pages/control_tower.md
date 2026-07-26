# Data Trust Control Tower

This Evidence page is the code-first reporting version of the Excel/Power BI dashboard.

## Release Decision

```sql release_gate
select * from read_csv_auto('../outputs/agent_release_gate.csv')
```

<DataTable data={release_gate} />

## Highest-Impact Actions

```sql action_queue
select priority, customer_name, reasoning, owner, status
from read_csv_auto('../outputs/agent_action_queue.csv')
order by case when priority = 'Critical' then 1 when priority = 'High' then 2 else 3 end
limit 20
```

<DataTable data={action_queue} />

## Source Quality

```sql source_quality
select * from read_csv_auto('../outputs/agent_source_contract_monitor.csv')
```

<DataTable data={source_quality} />
