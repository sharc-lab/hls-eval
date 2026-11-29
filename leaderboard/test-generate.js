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
