const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const { build } = require('./generate');

test('published leaderboard matches the committed experiment summaries', () => {
  const published = JSON.parse(fs.readFileSync(path.join(__dirname, 'data', 'leaderboard.json'), 'utf8'));
  assert.deepEqual(published, build());
  assert.equal(published.source.kind, 'committed_analysis_csv');
  assert.equal(published.tasks.length, 7);
  const fpx = published.results.find((task) => task.task_id === 'hls_edit_zero_shot__fpx');
  const qwen = fpx.metrics[0].k_values.find((entry) => entry.k === 1).runs.find((run) => run.model_id === 'Qwen/Qwen2.5-Coder-32B-Instruct');
  assert.equal(qwen.breakdown.pass_compile, 0.6754716981132075);
});

require('node:test')('current summaries retain unknown rates and coverage', (t) => {
  const fs = require('node:fs');
  t.mock.method(fs, 'readFileSync', () =>
    'model_name,metric_name,k,pass_rate,verified_designs,eligible_designs\n' +
    'model,pass_tb,1,,0,2\nmodel,pass_compile,1,0,2,2\n'
  );
  const task = require('./generate').build().results[0];
  const row = task.metrics[0].k_values[0].runs[0];
  require('node:assert/strict').deepEqual(row.breakdown, { pass_tb: null, pass_compile: 0 });
  require('node:assert/strict').deepEqual(row.coverage.pass_tb, { verified: 0, eligible: 2 });
  require('node:assert/strict').equal(task.legacy_execution, false);
});
