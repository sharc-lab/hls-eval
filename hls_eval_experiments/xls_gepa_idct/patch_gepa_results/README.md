# Bounded IDCT patch GEPA probes

## Guided follow-up

One local Qwen call generated a two-line R2 rewrite that GEPA accepted. The
prompt explicitly described which products to compute and how to combine them.
The candidate passed all five protected tests and formal equivalence. A fresh
evaluation of the saved source reproduced unit path 39 (baseline 40), score
0.025 (baseline 0.0243902439, a 2.5% gain), and ASAP7 estimate 8474 ps
(baseline 8488 ps). This single trial demonstrates guided reproduction of a
known transformation. Independent discovery and generalization remain open.
The transcript, exact implementation and GEPA summary are under `guided/`.
To run this arm, add `--prompt-file hls_eval_experiments/xls_gepa_idct/patch_gepa_results/factor_prompt.txt`
to the one-call command below and choose a fresh output directory.

## Earlier probes

These are exploratory runs against the pinned Chen IDCT. GEPA could change only
the two R2 statements in the column transform. The original protected tests,
top function, XLS configuration, and source stayed fixed. The runner is
`../run_patch_gepa.py`. Each arm used local `qwen2.5-coder:3b`, temperature 0,
at most one model call, a 256-token response cap, and a 60-second request
timeout. No XLS rebuild was needed.

| Arm | Model calls | Response | Best unit path | Best score |
| --- | ---: | --- | ---: | ---: |
| v1 | 1 | Returned the original R2 block | 40 | 0.0243902439 |
| v2 | 1 | Added saved bindings, but did not distribute R2 over either expression | 40 | 0.0243902439 |
| manual replay control | **0** | Supplied the known equivalent R2 patch | **39** | **0.025** |

Both calls returned within 15 seconds. Neither produced a score improvement.
The v2 prompt explicitly supplied the distributive-law transformation, so
even a successful response from this arm would be a guided reproduction, not
evidence of independent discovery. These runs must not be presented as a GEPA
optimization result. The manually constructed positive controls and their
formal checks are recorded separately in draft PR #17.

The deterministic manual replay is a pipeline control. GEPA accepted its
supplied patch as a better candidate. It passed all five protected tests and
XLS formal equivalence; unit path fell from 40 to 39 and the configured score
rose from 0.0243902439 to 0.025. This shows the adapter and evaluator can
select a valid improvement when given one. It is **not a model-generated
result** and made no Ollama request. The candidate's secondary ASAP7 estimate
was 8474 ps versus 8488 ps baseline; these are XLS estimates.
This control was reproduced with the evaluator from `main` at `abb96f8`
(SHA-256 `3b7f74448fc64f9ab0bcdfa6e39bbac9b3ff7895a9733e27eeb17d8d0380bce4`)
and pinned source SHA-256
`1166b8a58483a166550de600e1d910c3b12c253682ba0fc5156ae17e637cbced`.
The focused main suite passed all 12 tests in the existing XLS container.

Re-run the current v2 prompt in the preserved XLS container with `PYTHONPATH`
pointing to the GEPA checkout and a fresh output directory. The earlier v1
prompt is preserved in `v1/config.json`; the runner's current constant is v2.
Model responses may differ on another run, even with temperature 0.

```bash
PYTHONPATH=/workspace/vendor/gepa/src python3 -m hls_eval_experiments.xls_gepa_idct.run_patch_gepa \
  --source hls_eval_data/xls/idct_chen/idct_chen.x \
  --xls-root /home/xls-developer/xls \
  --output-dir /tmp/xls-gepa-r2-patch-new \
  --max-model-calls 1
```

The saved records are `config.json`, `model-call-1.json`, and
`summary.json` for each arm. Generated XLS intermediates remain in the
preserved container and are not needed to interpret the saved outcomes.
The control's saved `manual_replay/summary.json` and
`manual_replay/replay-call-1.json` distinguish replay from a model response.
To reproduce the control, append
`--replay-response-file hls_eval_experiments/xls_gepa_idct/patch_gepa_results/manual-control-response.txt`
to the command above and choose another fresh output directory.

## Transfer trial on the first column stage

With --block column-stage1 and --prompt-file pointing to stage1_prompt.txt, one call received the timing objective and constant definitions. The response reproduced the original arithmetic with different indentation. Five protected tests passed and formal equivalence was proven. The unit path remained 40 and score remained 0.0243902439. The source block and prompt both changed relative to the successful R2 run. This single trial cannot isolate their individual effects. See stage1/ for the exact request and results.

## Same-block comparison and manual extension

One additional Qwen call on the first column stage used the previous timing prompt plus a coefficient-collection hint. The original timing-only trial repeated the input. The hinted proposal dropped rounding and failed three of five tests (score zero, formal check skipped). Separately, a manual extension of the saved guided R2 candidate preserved rounding and collected the stage-one coefficients. An initial expression left two unused DSLX bindings and was rejected. The corrected extension passed all five tests and formal equivalence. Unit path fell from 40 (baseline) to 39 (guided R2) to 37 (combined). Scores were 0.02439024, 0.025 and 0.02631579, respectively. The combined ASAP7 estimate was 8132 ps versus 8488 ps baseline. The model-only gain remains 2.5%. See stage1_guided/ for the two outcomes. Reproduce the model call with the stage1 command above and stage1_guided_prompt.txt; evaluate manual-combined.x against the pinned IDCT using run_xls_gepa --candidate.

## Contribution of each edit

| Edit | Unit path | Score gain vs baseline | ASAP7 estimate |
| --- | ---: | ---: | ---: |
| Original | 40 | 0% | 8488 ps |
| Guided model R2 only | 39 | 2.50% | 8474 ps |
| Manual stage one only | 38 | 5.13% | 8146 ps |
| Both | 37 | 7.89% | 8132 ps |

All three edited candidates passed five protected tests and formal equivalence. On this IDCT, the two path reductions add to three units. Estimates use the fixed XLS configuration. A separate single-call stage-one trial supplied both coefficient pairs. Qwen redeclared two existing constants, leaving their original bindings unused. XLS rejected the proposal before formal checking. Reproduction uses the previous column-stage1 command with stage1_coefficients.txt. The manual-stage1-only.x control uses the original R2 block and can be evaluated with run_xls_gepa --candidate.
