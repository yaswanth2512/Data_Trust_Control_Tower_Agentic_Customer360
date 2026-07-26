import fs from 'node:fs/promises';
import { SpreadsheetFile, Workbook } from '@oai/artifact-tool';

const root = decodeURIComponent(new URL('..', import.meta.url).pathname).replace(/^\//, '').replaceAll('/', '\\');
const outputDir = `${root}outputs`;

async function csvRows(name) {
  const text = await fs.readFile(`${root}outputs\\${name}`, 'utf8');
  const lines = text.trim().split(/\r?\n/);
  const parse = (line) => {
    const values = [];
    let value = '', quoted = false;
    for (let i = 0; i < line.length; i += 1) {
      const ch = line[i];
      if (ch === '"' && line[i + 1] === '"' && quoted) { value += '"'; i += 1; continue; }
      if (ch === '"') { quoted = !quoted; continue; }
      if (ch === ',' && !quoted) { values.push(value); value = ''; continue; }
      value += ch;
    }
    values.push(value);
    return values;
  };
  const headers = parse(lines[0]);
  return lines.slice(1).map((line) => {
    const values = parse(line);
    return Object.fromEntries(headers.map((h, i) => [h, values[i] ?? '']));
  });
}

const data = {};
for (const file of [
  'data_quality_scorecard.csv', 'segment_summary.csv', 'monthly_revenue_trend.csv',
  'exception_priority_queue.csv', 'process_intelligence_summary.csv',
  'agent_source_contract_monitor.csv', 'agent_drift_monitor.csv',
  'agent_anomaly_register.csv', 'agent_business_impact.csv',
  'agent_action_queue.csv', 'agent_release_gate.csv', 'agent_graph_run_trace.csv', 'google_tfdv_quality_summary.csv', 'challenge_coverage_matrix.csv', 'data_classification_inventory.csv', 'product_metrics.csv', 'hidden_gems_tooling.csv',
]) data[file] = await csvRows(file);

const wb = Workbook.create();
const colors = { navy: '#17324D', blue: '#2563EB', teal: '#0F766E', green: '#15803D', amber: '#D97706', red: '#B91C1C', ink: '#17202A', pale: '#F4F7FB', line: '#D7DEE8', white: '#FFFFFF' };
const text = (s, a, b) => s.getRange(`${a}:${b}`);
function styleHeader(range, fill = colors.navy) { range.format = { fill, font: { bold: true, color: colors.white }, horizontalAlignment: 'center', verticalAlignment: 'center', wrapText: true }; }
function styleTitle(sheet, title, subtitle, end = 'N') {
  sheet.mergeCells(`A1:${end}1`); sheet.getRange('A1').values = [[title]]; sheet.getRange(`A1:${end}1`).format = { fill: colors.navy, font: { bold: true, color: colors.white, size: 18 }, verticalAlignment: 'center' }; sheet.getRange(`A1:${end}1`).format.rowHeight = 32;
  sheet.mergeCells(`A2:${end}2`); sheet.getRange('A2').values = [[subtitle]]; sheet.getRange(`A2:${end}2`).format = { fill: colors.pale, font: { color: colors.ink, italic: true }, wrapText: true }; sheet.getRange(`A2:${end}2`).format.rowHeight = 30;
  sheet.showGridLines = false;
}
function addTableSheet(name, title, subtitle, headers, rows, widths) {
  const s = wb.worksheets.add(name); styleTitle(s, title, subtitle, String.fromCharCode(64 + Math.min(headers.length, 14)));
  s.getRangeByIndexes(3, 0, 1, headers.length).values = [headers]; styleHeader(s.getRangeByIndexes(3, 0, 1, headers.length));
  s.getRangeByIndexes(4, 0, rows.length, headers.length).values = rows.map(r => headers.map(h => r[h] ?? ''));
  s.getRangeByIndexes(3, 0, rows.length + 1, headers.length).format.borders = { preset: 'inside', style: 'thin', color: colors.line };
  widths.forEach((w, i) => s.getRangeByIndexes(0, i, Math.max(rows.length + 4, 8), 1).format.columnWidth = w);
  s.freezePanes.freezeRows(4); return s;
}

const dashboard = wb.worksheets.add('Control Tower'); styleTitle(dashboard, 'DATA TRUST CONTROL TOWER', 'Agentic customer 360 | Release decision before executive BI refresh | Human approval required for every high-impact action', 'N');
dashboard.getRange('A4:N4').values = [['Executive decision', 'Release status', 'Overall quality', 'High-impact actions', 'Anomaly records', 'Source drift flags', 'Golden customers', 'Revenue analyzed', '', '', '', '', '', '']]; styleHeader(dashboard.getRange('A4:H4'), colors.teal);
dashboard.getRange('A5:H5').values = [['Run gate', data['agent_release_gate.csv'][0].decision, `${data['agent_release_gate.csv'][0].overall_quality_score}%`, data['agent_release_gate.csv'][0].critical_actions, data['agent_release_gate.csv'][0].anomaly_records, data['agent_release_gate.csv'][0].source_drift_flags, 500, 36553225]];
dashboard.getRange('A5:H5').format = { fill: colors.pale, font: { bold: true, color: colors.ink }, horizontalAlignment: 'center', verticalAlignment: 'center' }; dashboard.getRange('C5').format.numberFormat = '0.0%'; dashboard.getRange('H5').format.numberFormat = '"INR" #,##0'; dashboard.getRange('A5:H5').format.rowHeight = 28;
dashboard.getRange('A7:F7').values = [['What the agents found', 'Decision logic', 'Recommended next move', '', '', '']]; styleHeader(dashboard.getRange('A7:F7'), colors.blue);
dashboard.mergeCells('A8:F9'); dashboard.getRange('A8').values = [[data['agent_release_gate.csv'][0].decision_explanation + '. Review the prioritized action queue before the next BI refresh. The system exposes evidence and an owner for every recommendation.']]; dashboard.getRange('A8:F9').format = { fill: '#EFF6FF', font: { color: colors.ink }, wrapText: true, verticalAlignment: 'center' };
dashboard.getRange('A11:F11').values = [['Quality by control', 'Score', 'Issue count', 'Owner', '', '']]; styleHeader(dashboard.getRange('A11:D11'), colors.teal);
dashboard.getRange(`A12:D${11 + data['data_quality_scorecard.csv'].length}`).values = data['data_quality_scorecard.csv'].map(r => [r.dimension + ' | ' + r.metric, Number(r.quality_score) / 100, Number(r.record_count), r.owner]); dashboard.getRange(`B12:B${11 + data['data_quality_scorecard.csv'].length}`).format.numberFormat = '0.0%';
dashboard.getRange('H7:N7').values = [['Impact-ranked work queue', '', '', '', '', '', '']]; styleHeader(dashboard.getRange('H7:N7'), colors.amber);
dashboard.getRange('H8:N8').values = [['Priority', 'Customer', 'Impact proxy', 'Action', 'Owner', 'Approval', 'Status']]; styleHeader(dashboard.getRange('H8:N8'), colors.amber);
dashboard.getRange(`H9:N${8 + Math.min(10, data['agent_action_queue.csv'].length)}`).values = data['agent_action_queue.csv'].slice(0, 10).map(r => [r.priority, r.customer_name, Number(r.reasoning.match(/INR ([0-9,]+)/)?.[1].replaceAll(',', '') || 0), r.recommended_action, r.owner, r.human_approval, r.status]); dashboard.getRange('J9:J18').format.numberFormat = '"INR" #,##0';
dashboard.getRange('A21:F21').values = [['Agent health', 'Contracts', 'Drift', 'Anomalies', 'Impact', 'Release gate']]; styleHeader(dashboard.getRange('A21:F21'), colors.navy);
dashboard.getRange('A22:F22').values = [['Completed', 'Observed', 'Observed', 'Observed', 'Observed', 'Human review']]; dashboard.getRange('A22:F22').format = { fill: colors.pale, font: { bold: true }, horizontalAlignment: 'center' };
dashboard.getRange('A24:H24').values = [['Monthly revenue trend', 'Revenue', '', '', 'Segment performance', 'Revenue', 'Exceptions', '']]; styleHeader(dashboard.getRange('A24:H24'), colors.blue);
dashboard.getRange(`A25:B${24 + data['monthly_revenue_trend.csv'].length}`).values = data['monthly_revenue_trend.csv'].map(r => [r.month, Number(r.completed_revenue)]); dashboard.getRange(`B25:B${24 + data['monthly_revenue_trend.csv'].length}`).format.numberFormat = '"INR" #,##0';
dashboard.getRange(`E25:G${24 + data['segment_summary.csv'].length}`).values = data['segment_summary.csv'].map(r => [r.segment, Number(r.total_revenue), Number(r.critical_high_exceptions)]); dashboard.getRange(`F25:F${24 + data['segment_summary.csv'].length}`).format.numberFormat = '"INR" #,##0';
dashboard.getRange('A4:N25').format.borders = { insideHorizontal: { style: 'thin', color: colors.line }, insideVertical: { style: 'thin', color: colors.line } };
for (const [i, w] of [18, 20, 16, 20, 16, 16, 16, 18, 18, 17, 28, 18, 16, 16].entries()) dashboard.getRangeByIndexes(0, i, 30, 1).format.columnWidth = w;
dashboard.getRange('A12:A17').format.wrapText = true; dashboard.freezePanes.freezeRows(4);
const c1 = dashboard.charts.add('bar', dashboard.getRange(`E24:G${24 + data['segment_summary.csv'].length}`)); c1.title = 'Revenue and high-impact exceptions by segment'; c1.setPosition('H21', 'N34'); c1.hasLegend = true; c1.yAxis = { numberFormatCode: '"INR" #,##0' };
const c2 = dashboard.charts.add('line', dashboard.getRange(`A24:B${24 + data['monthly_revenue_trend.csv'].length}`)); c2.title = 'Completed revenue trend'; c2.setPosition('A27', 'G40'); c2.hasLegend = false; c2.yAxis = { numberFormatCode: '"INR" #,##0' };

addTableSheet('Agent Contracts', 'AGENT 1 | SOURCE CONTRACTS', 'Schema, required fields, completeness and freshness readiness.', ['source_system','records_received','required_fields','schema_status','missing_columns','completeness_score','freshness_sla','control_owner'], data['agent_source_contract_monitor.csv'], [18, 16, 14, 15, 30, 18, 16, 18]);
addTableSheet('Agent Drift', 'AGENT 2 | DRIFT MONITOR', 'Source-system quality profile compared with portfolio baseline.', ['source_system','baseline_email_issue_rate','observed_missing_email_rate','observed_invalid_email_rate','drift_gap','drift_status','explanation'], data['agent_drift_monitor.csv'], [18, 22, 24, 25, 14, 16, 34]);
addTableSheet('Agent Anomalies', 'AGENT 3 | EXPLAINABLE ANOMALIES', 'Business-value, quality and SLA signals with evidence for analyst review.', ['golden_customer_id','customer_name','segment','city','revenue','quality_score','city_revenue_zscore','anomaly_score','signals','explainability'], data['agent_anomaly_register.csv'], [18, 22, 14, 16, 16, 14, 20, 14, 34, 45]);
addTableSheet('Agent Impact', 'AGENT 4 | BUSINESS IMPACT', 'Prioritization proxy to focus analyst effort; validate with business owners before financial use.', ['golden_customer_id','customer_name','segment','revenue_at_risk_proxy','driver_quality_gap','driver_open_tickets','driver_duplicate_records','impact_band','disclaimer'], data['agent_business_impact.csv'], [18, 22, 14, 22, 18, 18, 22, 16, 50]);
addTableSheet('Agent Actions', 'AGENT 5 | HUMAN-IN-THE-LOOP ACTION QUEUE', 'Recommendations are explainable, owned and queued for approval; agents do not mutate master data.', ['decision_id','golden_customer_id','customer_name','priority','recommended_action','reasoning','human_approval','owner','status','next_review'], data['agent_action_queue.csv'], [14, 18, 22, 14, 34, 50, 18, 20, 14, 22]);
addTableSheet('Release Gate', 'AGENT 6 | EXECUTIVE BI RELEASE GATE', 'The publication decision with thresholds, run ID and explicit human approval boundary.', ['gate','run_id','overall_quality_score','source_drift_flags','critical_actions','anomaly_records','decision','decision_explanation','approved_by'], data['agent_release_gate.csv'], [25, 20, 20, 18, 18, 18, 22, 52, 24]);
addTableSheet('Graph Trace', 'LANGGRAPH | RUN TRACE', 'Stateful orchestration path with a human-review boundary.', ['run_id','release_decision','quality_score','critical_actions','human_review_required','next_step','completed_nodes'], data['agent_graph_run_trace.csv'], [20, 22, 16, 18, 22, 24, 68]);
addTableSheet('Google Quality', 'GOOGLE TFDV | DATA PROFILE', 'TFDV-compatible feature profile and presence checks. Native TFDV can replace the fallback when installed.', ['engine','feature','num_examples','missing_count','presence_percent','unique_values','status'], data['google_tfdv_quality_summary.csv'], [30, 22, 16, 16, 20, 16, 16]);
addTableSheet('Challenge Coverage', 'BUSINESS CHALLENGE COVERAGE', 'Ten common analytics challenges mapped to implemented controls and measurable outcomes.', ['challenge_id','challenge','control','artifact','success_metric','owner','status'], data['challenge_coverage_matrix.csv'], [14, 24, 44, 42, 34, 22, 16]);
addTableSheet('Data Classification', 'DATA CLASSIFICATION', 'Sensitivity, access roles and handling rules for governed analytics sharing.', ['field','classification','contains_pii','allowed_roles','handling_rule'], data['data_classification_inventory.csv'], [24, 18, 16, 42, 42]);
addTableSheet('Product Metrics', 'PRODUCT OKRS AND KPIS', 'North-star metric, targets, owners and operating cadence.', ['metric','definition','target','owner','cadence'], data['product_metrics.csv'], [18, 34, 42, 22, 18]);
addTableSheet('Open Source Stack', 'OPEN-SOURCE DATA STACK', 'Specialized tools mapped to real bottlenecks; engine column records what actually ran.', ['tool','engine','status','business_role','sample_result'], data['hidden_gems_tooling.csv'], [24, 28, 56, 42, 18]);
addTableSheet('Quality Scorecard', 'QUALITY SCORECARD', 'Formula-ready control metrics by dimension and owner.', ['dimension','metric','record_count','total_records','percent','quality_score','owner'], data['data_quality_scorecard.csv'], [18, 28, 16, 16, 14, 16, 22]);
addTableSheet('Segment Summary', 'SEGMENT PERFORMANCE', 'Revenue, customers, support load and high-impact exceptions.', ['segment','golden_customers','total_revenue','avg_revenue_per_customer','open_tickets','critical_high_exceptions'], data['segment_summary.csv'], [18, 18, 18, 24, 16, 24]);
addTableSheet('Process Intelligence', 'PROCESS INTELLIGENCE', 'Delivery controls from ingestion through BI publishing.', ['process_step','status','control','business_value'], data['process_intelligence_summary.csv'], [24, 16, 46, 42]);

const preview = await wb.render({ sheetName: 'Control Tower', autoCrop: 'all', scale: 1, format: 'png' });
await fs.writeFile(`${outputDir}\\control_tower_preview.png`, new Uint8Array(await preview.arrayBuffer()));
const errors = await wb.inspect({ kind: 'match', searchTerm: '#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A', options: { useRegex: true, maxResults: 100 }, summary: 'formula error scan' });
console.log(errors.ndjson);
const xlsx = await SpreadsheetFile.exportXlsx(wb); await xlsx.save(`${outputDir}\\Data_Trust_Control_Tower_Dashboard.xlsx`);






