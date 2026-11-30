# Static leaderboard

This page reads `data/leaderboard.json` from the same directory. The committed
JSON is generated from the repository's archived `pass_rates.csv` files; it is
not a new evaluation and it does not imply that the listed models are current.
Each task is shown separately because the benchmark cohorts and evaluation
methods differ. Compare models within a task and pass@k setting.

Regenerate the JSON after an experiment's `analyze.py` has updated its
`data/pass_rates.csv`:

```bash
node leaderboard/generate.js
```

The generator validates rates, metric names, and duplicates. It fails if a
configured summary is missing. To include a new task, add its experiment
directory and display label to `experiments` in `generate.js`, then regenerate
and review the diff. Running the generator makes no model calls.

Serve the repository root over HTTP, for example with
`python -m http.server 8000`, and open `/leaderboard/`. Browsers often block
`fetch()` when opening `index.html` directly as a local file.

The source CSVs contain aggregate rates, not individual run records. The site
therefore shows the saved rates and their source paths but cannot verify the
underlying sample counts or refresh results. New model results require an
actual evaluation, analysis, and review before regeneration.

Legacy testbench columns record successful execution. Current summaries carry
functional verdicts and design coverage counts. Blank current rates display as unavailable.
