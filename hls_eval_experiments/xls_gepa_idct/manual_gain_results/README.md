# Manual IDCT optimization control

This is a **manual** DSLX rewrite of the pinned Chen IDCT. It is a positive
control for the fixed XLS/GEPA evaluator: an equivalent implementation can
receive a better score. It was not produced by GEPA or Ollama, and it does not
establish that either search system can find this rewrite.

The first candidate rewrites stage-one constant-product sums in both the row
and column transforms so their products can run in parallel. It also
distributes the R2 product across two operands. The second candidate moves
the R2 products ahead of the next butterfly, reducing another dependency
chain. All arithmetic retains the
original signed 32-bit wraparound behavior and rounding positions. The
candidate contains implementation text only; the original five DSLX tests,
imports, top signature, XLS settings, and scoring function remain protected.
The source carries its upstream Apache-2.0 notice.

| Metric | Pinned baseline | First candidate | Second candidate |
| --- | ---: | ---: | ---: |
| Protected DSLX tests | 5 pass | 5 pass | 5 pass |
| Formal equivalence | not run | proven | proven |
| Unit-model critical path | 40 | 36 | **35** |
| Configured score, `1/(1+path)` | 0.0243902439 | 0.0270270270 | **0.0277777778** |
| ASAP7 delay estimate | 8488 ps | 7781 ps | **7771 ps** |
| Optimized IR nodes | 1883 | **1712** | 1760 |
| `umul` nodes | 176 | 224 | 256 |

For the second candidate, the unit path is 12.5% shorter than baseline and
the configured score increases by about 13.9%. The secondary ASAP7 estimate
falls by about 8.4%, and the optimized IR has about 6.5% fewer nodes. These
are XLS estimates from one fixed toolchain, not placed-and-routed FPGA or
ASIC results. The second candidate uses more multipliers than both baseline
and the first candidate, so the scores and node totals do not imply a lower
hardware area. Formal equivalence covers the top function's inputs; the
protected tests alone would not.

The pinned source SHA256 is
`1166b8a58483a166550de600e1d910c3b12c253682ba0fc5156ae17e637cbced`.
The first candidate SHA256 is
`745f64ed5a9abbe9af58d849b54ed622917231935349822bd2050d58363c6b26`.
The second candidate SHA256 is
`583a4c201d17f7f94fd35b46878048a0a6224a28966ed0a3113e793a21e086d3`.
The XLS checkout was `0a7c502ccaaa650cb2da1929c536c4ab100eafda`.
`config.json` records the six XLS binary hashes and fixed evaluator settings.
`baseline.json`, `candidate.json`, and `candidate-pre-r2.json` were produced
with the evaluator on `main` at `abb96f8`. Separate fresh runs with the same
evaluator gave the same path, score, ASAP7 estimate, node count, and formal
result for each candidate; see `independent-rerun.json` and
`independent-pre-r2.json`. No model call was made for these candidates.

To reproduce with the existing `xls-gepa-work` container, place
`hls_eval/eval_xls_gepa.py`,
`hls_eval_experiments/xls_gepa_idct/run_xls_gepa.py`, the pinned source, and
`parallel_products_pre_r2.x` in the corresponding directories under a fresh
container scratch root. Then run:

```bash
cd /tmp/xls-idct-manual-review
PYTHONPATH=/workspace/vendor/gepa/src python3 -m hls_eval_experiments.xls_gepa_idct.run_xls_gepa \
  --source hls_eval_data/xls/idct_chen/idct_chen.x \
  --top idct --xls-root /home/xls-developer/xls \
  --work-dir /tmp/xls-idct-manual-review-rerun \
  --candidate hls_eval_data/xls/idct_chen/parallel_products_pre_r2.x
```

Use a new work directory for each rerun. The candidate in this folder should
be copied to the indicated candidate path in the scratch root.
