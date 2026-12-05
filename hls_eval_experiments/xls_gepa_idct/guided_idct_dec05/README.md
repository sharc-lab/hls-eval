# Guided IDCT rewrite study, December 5

Three guided Qwen2.5-Coder 3B proposals accepted in successive GEPA runs reduced the pinned IDCT unit path from 40 to 36. The search used a human-selected local block and worked algebraic examples, and preserved each accepted patch verbatim. A fresh XLS run of the final saved source passed five original protected tests, generated RTL, and proved equivalence against the original raw IR.

| Implementation | Unit path | Score gain | ASAP7 estimate (ps) |
| --- | ---: | ---: | ---: |
| Original | 40 | 0% | 8488 |
| First column butterfly | 38 | 5.13% | 8146 |
| Add column R2 | 37 | 7.89% | 8132 |
| Add second column butterfly | 36 | 10.81% | 8132 |
| Deterministically transfer both butterflies to rows | 35 | 13.89% | 7792 |

Score is 1/(1+unit path). All measurements use the fixed XLS configuration. The primary guided result reduces the unit path by 10% and the secondary estimate by 4.19%. Each percentage compares to the original. Hardware frequency, physical area and routed timing remain unmeasured.

## What made the difference

The first attempt specified the required four bindings but left the algebra to the model. It referenced an undefined intermediate. Three symbolic-matrix calls also returned unusable expressions. Giving four explicit choices yielded one formally correct W3 rotation in three calls, with unchanged standalone score. Worked algebraic examples helped the model generate the two stage-one edits. Both signs, rounding and shift placement matter. The same W3 rewrite that has zero standalone score gain gave an additional unit of improvement after the W7 and R2 edits.

There were 13 experiment model requests, each capped at one call per trial, plus one separate Ollama health request. Seven trials requested DSLX and six requested coefficient matrices. Three DSLX trials yielded accepted improvements. Two row-pair calls and the first column-W3 continuation reproduced existing arithmetic. Results include all these attempts. Trials were adaptive, deterministic and all on one design. They establish feasibility on this input. They do not estimate a general success probability or establish superiority over another optimizer.

## What the controls show

The 45-case control sweep evaluated all 15 nonempty subsets of four rotation families on rows, columns, and both. All 45 passed the protected tests and formal check. The best primary score matches the earlier manual path-35 result. A separate replay translated the two model-written column butterflies into their corresponding row forms by deterministic variable and fixed-point substitutions. On the path-36 parent, row W7 alone gave 36 and 8068 ps, row W3 alone gave 36 and 8132 ps, and both together gave 35 and 7792 ps. A search requiring immediate score improvement would discard either singleton. This is evidence for testing paired edits. The transfer used no extra model calls.

## Evidence and reproduction

The accepted lineage is in `example`, `step2`, and `w3-matched`. Each contains a request/response, evaluated patch, source hash, score and candidate file. `verification` includes the independent result, formal output and XLS binary hashes. `controls/controls.csv` holds the full control sweep. `transfer/results.json` holds the row ablation. Other trial directories preserve unsuccessful proposals.

Run from the repository root in the preserved XLS container, with its GEPA checkout on PYTHONPATH and the recorded XLS binaries. Pick unused output directories. To verify the winning candidate without any model calls:

```bash
export PYTHONPATH=/workspace/vendor/gepa/src
exp=hls_eval_experiments/xls_gepa_idct
src=hls_eval_data/xls/idct_chen/idct_chen.x
xls=/home/xls-developer/xls
python3 -m hls_eval_experiments.xls_gepa_idct.run_xls_gepa \
  --source "$src" --xls-root "$xls" --top idct \
  --candidate "$exp"/guided_idct_dec05/w3-matched/candidate-*.x \
  --work-dir /tmp/idct-independent-reproduction
```

For the three accepted model calls, use `python3 -m hls_eval_experiments.xls_gepa_idct.run_patch_gepa` with `--source "$src" --xls-root "$xls" --max-model-calls 1`, a fresh output directory per call, and the settings below. The prompts are in `patch_gepa_results/`. The separate sessions were deliberately initialized from the previously accepted parent. Every session checked against the same original file.

| Call | --block | --prompt-file basename | --parent |
| --- | --- | --- | --- |
| 1 | column-stage1 | worked_example.txt | omit |
| 2 | r2 | factor_prompt.txt | call 1 candidate file |
| 3 | column-w3 | w3_matched_example.txt | call 2 candidate file |

To repeat the controls run `python3 -m hls_eval_experiments.xls_gepa_idct.sweep_rotation_controls` with `--source "$src" --xls-root "$xls" --r2-summary "$exp/patch_gepa_results/guided/summary.json" --output-dir /tmp/idct-control-reproduction`. For the four-way row ablation use `python3 -m hls_eval_experiments.xls_gepa_idct.transfer_row_patches --source "$src" --xls-root "$xls" --evidence "$exp/guided_idct_dec05" --output-dir /tmp/idct-transfer-reproduction`.
