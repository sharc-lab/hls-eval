// Generate the static leaderboard from committed experiment summaries.
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const experiments = [
  ['hls_edit_zero_shot__fpx', 'Zero-shot edit: fixed-point translation'],
  ['hls_edit_zero_shot__dataflow', 'Zero-shot edit: dataflow'],
  ['hls_edit_zero_shot__label', 'Zero-shot edit: loop labeling'],
  ['hls_edit_zero_shot__loop_tile', 'Zero-shot edit: loop tiling'],
  ['hls_gen_zero_shot__main', 'Zero-shot generation'],
  ['hls_gen_agent_miniswe', 'Agent generation: mini-swe-agent'],
  ['hls_gen_agent_pi', 'Agent generation: Pi'],
];
const metricNames = ['pass_parse', 'pass_compile', 'pass_tb', 'pass_synth', 'pass_tb_and_synth'];

function parseCsv(source) {
  const rows = [];
  let row = [];
  let field = '';
  let quoted = false;
  for (let i = 0; i < source.length; i++) {
    const ch = source[i];
    if (ch === '"') {
      if (quoted && source[i + 1] === '"') { field += '"'; i++; }
      else quoted = !quoted;
    } else if (ch === ',' && !quoted) {
      row.push(field); field = '';
    } else if ((ch === '\n' || ch === '\r') && !quoted) {
      if (ch === '\r' && source[i + 1] === '\n') i++;
      row.push(field); field = '';
      if (row.some(Boolean)) rows.push(row);
      row = [];
    } else {
      field += ch;
    }
  }
  if (quoted) throw new Error('Unclosed CSV quote');
  if (field || row.length) { row.push(field); rows.push(row); }
  const header = rows.shift();
  const columns = header?.join(',');
  const legacy = 'model_name,metric_name,k,pass_rate';
  if (columns !== legacy && columns !== legacy + ',verified_designs,eligible_designs') {
    throw new Error('Unexpected pass_rates.csv columns');
  }
  return rows.map((values) => Object.fromEntries(header.map((key, i) => [key, values[i]])));
}

function build() {
  const models = new Set();
  const results = [];
  const sources = [];
  for (const [id, label] of experiments) {
    const source = `hls_eval_experiments/${id}/data/pass_rates.csv`;
    const rows = parseCsv(fs.readFileSync(path.join(root, source), 'utf8'));
    const grouped = new Map();
    for (const row of rows) {
      const current = row.verified_designs !== undefined;
      const rate = row.pass_rate === "" ? null : Number(row.pass_rate);
      const k = Number(row.k);
      if (!metricNames.includes(row.metric_name) || (rate === null ? !current : !Number.isFinite(rate) || rate < 0 || rate > 1) || !Number.isInteger(k) || k < 1 || !row.model_name) {
        throw new Error(`Invalid value in ${source}`);
      }
      models.add(row.model_name);
      const key = `${row.model_name}\u0000${k}`;
      if (!grouped.has(key)) grouped.set(key, { model_id: row.model_name, model_label: row.model_name, k, breakdown: {} });
      const result = grouped.get(key);
      if (Object.hasOwn(result.breakdown, row.metric_name)) throw new Error(`Duplicate metric in ${source}`);
      result.breakdown[row.metric_name] = rate;
      if (current) {
        const verified = Number(row.verified_designs);
        const eligible = Number(row.eligible_designs);
        if (!/^\d+$/.test(row.verified_designs) || !/^\d+$/.test(row.eligible_designs) || verified > eligible) {
          throw new Error(`Invalid coverage in ${source}`);
        }
        (result.coverage ??= {})[row.metric_name] = { verified, eligible };
      }
    }
    const ks = [...new Set([...grouped.values()].map((row) => row.k))].sort((a, b) => a - b);
    results.push({
      task_id: id,
      legacy_execution: rows[0]?.verified_designs === undefined,
      metrics: [{ metric_id: 'pass_rate', k_values: ks.map((k) => ({
        k,
        runs: [...grouped.values()].filter((row) => row.k === k).sort((a, b) => a.model_label.localeCompare(b.model_label)).map(({ k: unused, ...row }) => row),
      })) }],
    });
    sources.push(source);
  }
  return {
    schema_version: '0.2.0',
    source: { kind: 'committed_analysis_csv', files: sources, note: 'Archived experiment summaries; this generator does not run evaluations or refresh models.' },
    metrics: [{ id: 'pass_rate', label: 'Pass rate across benchmarks' }],
    tasks: experiments.map(([id, label]) => ({ id, label })),
    models: [...models].sort().map((name) => ({ id: name, label: name })),
    results,
  };
}

if (require.main === module) {
  const output = path.join(__dirname, 'data', 'leaderboard.json');
  fs.writeFileSync(output, `${JSON.stringify(build(), null, 2)}\n`);
  console.log(`Wrote ${output}`);
}

module.exports = { build, parseCsv };
