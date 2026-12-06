# One-byte CRC32 under fixed XLS settings

The upstream design performs eight dependent CRC updates. For an eight-bit input the function is affine over XOR. We derived the offset and basis constants from Python zlib and checked the construction on all 256 bytes. The successful GEPA trial asked Qwen2.5-Coder 3B to write a DSLX loop using parity masks. The adapter supplied the masks and loop initializer. The prompt supplied a worked loop pattern and the parity expression. The accepted response is preserved verbatim in results/fragment/model-call-1.json.

| Implementation | Unit path | Configured score | ASAP7 estimate |
| --- | ---: | ---: | ---: |
| Pinned serial baseline | 25 | 0.03846 | 360 ps |
| Guided GEPA parity loop | 5 | 0.16667 | 161 ps |
| Manual balanced XOR | 5 | 0.16667 | 160 ps |
| Manual two 16-entry lookups | 5 | 0.16667 | 310 ps |
| Manual 256-entry lookup | 1 | 0.50000 | 422 ps |

The generated candidate passed the original protected test, generated RTL, and passed raw-IR formal equivalence against the original. The DSLX interpreter checked all 256 possible inputs against zlib. Independent evaluation in a fresh directory reproduced the score, both estimates, and the formal verdict. Timing figures come from XLS with one pipeline stage. The full-table control shows why unit score alone can favor an implementation with a worse technology-based delay estimate.

## Search history

There were 14 local model requests across adaptive experiments. The initial fixed comparison used one call per prompt (timing only, basis hints, worked full-function prompt). All three failed. The follow-up trials narrowed the part of the function the model could edit. Thirteen requests across the study produced no accepted improvement. The final request produced the verified loop. The row-level IDCT work motivated the use of a bounded edit, while the CRC algebra and scaffold were supplied specifically for this benchmark. This study demonstrates a guided implementation on one-byte CRC32. It does not estimate an unguided success rate.

The tables experiment sweeps all eight chunk widths. The checked directory records three retrospective syntax repairs to model outputs separately from model-generated successes. Adding the missing loop initializer to the original parity proposal also reproduced the final result. The positive trial measured whether a new request could supply the complete fragment once the adapter owned that initializer.

## Reproduce

Run from the repo root with Python 3.10, the preserved GEPA checkout on PYTHONPATH, the existing XLS binaries, and the repository evaluator. The saved evaluator and tool fingerprints are in results/settings.json. The source is xls/examples/crc32/crc32.x from google/xls revision 0a7c502ccaaa650cb2da1929c536c4ab100eafda. The saved source preserves the container checkout's CRLF line endings. Its SHA-256 is 28060b7f3243a3f2bf632d4299d495bdfd3183b2183299655efad9d4c0f6146f. The upstream license is included in results/XLS-LICENSE.

```bash
export PYTHONPATH=/workspace/vendor/gepa/src
exp=hls_eval_experiments/xls_crc32
xls=/home/xls-developer/xls
python3 -m hls_eval_experiments.xls_gepa_idct.run_xls_gepa \
  --source "$exp/crc32.x" --top main --xls-root "$xls" \
  --candidate "$exp"/results/fragment/candidate-*.x --work-dir /tmp/crc32-replay
python3 -m hls_eval_experiments.xls_crc32.parity --loop-fragment \
  --xls-root "$xls" --output /tmp/crc32-new-fragment
```

The first command rechecks the submitted source without model calls. The second makes one new local request and runs exhaustive verification on a formally equivalent proposal. Use fresh output directories. The other entry points (run.py, body_search.py, tables.py, check_repairs.py) expose their arguments through --help.
