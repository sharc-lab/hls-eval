# Two capped IDCT line-edit probes (2026-12-02)

These are direct local Ollama requests, **not GEPA iterations**. They use the
pinned IDCT source (SHA-256
`1166b8a58483a166550de600e1d910c3b12c253682ba0fc5156ae17e637cbced`),
`qwen2.5-coder:3b`, temperature 0, a 64-token output cap, and a 30-second
client timeout. Each prompt, response, token count, and duration is in its
`model-record.json`. There were exactly two new model calls.

| Request | Prompt | Model response | Protected tests | Formal | Unit path | ASAP7 estimate | Score |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| 1 | Asked specifically for distributivity | `let x8 = W7 * x4 + W7 * x5;` | 5 pass | proven equivalent | 40 | 8488 ps | 0.0243902439 |
| 2 | Asked generally for a small equivalent edit | Original line unchanged | Not a candidate | not run for a candidate | — | — | — |

Request 1 completed in 8.55 seconds. The evaluator ran XLS codegen and formal
equivalence and saved `candidate-result.json`; its candidate SHA-256 is
`dd4f73e5d4d63546efcf6d97018b45bf0cd26eebc2c4ad037b113bb5e140bb8e`.
This is the same distributive implementation as an earlier human-written
control. It demonstrates that a short, guided prompt can produce an equivalent
edit; it does not demonstrate a new optimization. The unchanged baseline score
is `0.0243902439`. The saved source retains its original final blank line to
preserve the recorded hash; the local `.gitattributes` keeps its bytes in LF
form on Windows checkouts.

Request 2 completed in 4.31 seconds and returned its input line verbatim. An
initial evaluation of that text passed because it was the original behavior,
but it is **not a generated edit**. The probe now rejects an unchanged line
before candidate evaluation. Replaying the saved response with the corrected
probe returned `Model returned the original line unchanged; no candidate edit`.
Only the raw model record is retained for this request, to avoid presenting its
initial evaluation as a valid candidate.

Reproduction in the existing XLS container, from the synced repository root:

```bash
PYTHONPATH=/workspace/vendor/gepa/src python3 -m unittest tests.test_eval_xls_gepa -q
PYTHONPATH=/workspace/vendor/gepa/src python3 -m hls_eval_experiments.xls_gepa_idct.probe_short_ollama --source hls_eval_data/xls/idct_chen/idct_chen.x --xls-root /home/xls-developer/xls --output-dir /tmp/new-idct-probe --num-predict 64 --timeout-seconds 30 --prompt 'For XLS DSLX IDCT, rewrite the line let x8 = W7 * (x4 + x5); using distributivity while preserving s32 semantics. Return only compact JSON with old and new keys. Each value must be a complete DSLX line; old must exactly match the given line.'
```

Use a fresh output directory for a new model call. These two observations are
too small to estimate a general candidate-validity rate, and neither shows a
GEPA-generated score improvement.
