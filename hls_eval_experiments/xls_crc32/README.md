# One-byte CRC32 under fixed XLS settings

The [follow-up AES column experiment](results/aes/README.md) evaluates the frozen loop on another family and includes raw-IR certificates for the wider CRC replays.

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

## Transfer of the frozen loop

Can the same 32-output-bit parity loop shorten a different computation without another model request or a hand-written list of masks? We kept the selected loop body from the one-byte trial byte-for-byte. Given a single-input, 32-output-bit optimized XLS function built entirely from affine bit operations, we evaluated the serial circuit at zero and each one-hot input. These outputs determine its constant offset and every column of its binary matrix. The adapter converted the columns to DSLX masks and supplied the initializer. It reproduced the separately computed zlib-derived candidate files exactly at all three wider CRC sizes.

| Derived design | Unit path, serial → replay | XLS ASAP7 estimate, serial → replay | XLS raw-IR equivalence |
| --- | --- | --- | --- |
| CRC32, 2 bytes | 50 → 5 | 752 → 206 ps | Proven |
| CRC32, 4 bytes | 98 → 5 | 1,536 → 255 ps | 60 s timeout |
| CRC32, 8 bytes | 194 → 5 | 3,104 → 332 ps | 60 s timeout |
| Fixed-tap LFSR, 1 step | 3 → 4 | 94 → 123 ps | Proven |
| Fixed-tap LFSR, 8 steps | 10 → 4 | 752 → 181 ps | Proven |

The CRC references apply the pinned one-byte update in little-endian byte order, starting and ending with the usual complement. The shift-register references instantiate the pinned XLS `lfsr.x` implementation with a 32-bit state and tap mask `0x80200003`. Each row compares implementations of the same function under the same single-stage XLS settings. These are derived cases from two design families. All five replays use one previously generated loop and zero new model calls. One LFSR step was already short enough that the rewrite made both estimates worse.

**Correctness.** On two bytes, XLS executed both optimized circuits against zlib on all 65,536 inputs. At all three CRC widths, the checker restricted each optimized circuit to operations that are affine over GF(2), then executed both against zlib on zero and every one-hot input. Two affine maps that agree on those inputs agree everywhere. The checker rejected an intentionally wrong expected value at each width. The separate raw-IR timeouts remain recorded. A nonlinear control that looks like the identity on every basis input produced a different value at input 3. The opcode check refused to infer a rewrite for it.

The per-design results, generated sources, compiler metrics, and checks are under [widths](results/widths) and [inferred](results/inferred). Only optimized IR in the supported subset is eligible for automatic recovery. XLS timing estimates here do not establish FPGA frequency, area, or throughput.

```bash
export PYTHONPATH=/workspace/vendor/gepa/src
xls=/home/xls-developer/xls
python3 -m hls_eval_experiments.xls_crc32.width_transfer --xls-root "$xls" --output /tmp/crc-widths
python3 -m hls_eval_experiments.xls_crc32.verify_widths --xls-root "$xls" --output /tmp/crc-widths
python3 -m hls_eval_experiments.xls_crc32.infer_masks --xls-root "$xls" --width-results /tmp/crc-widths --output /tmp/crc-inference
python3 -m hls_eval_experiments.xls_crc32.compare_emitter --xls-root "$xls" --width-results /tmp/crc-widths --inference-results /tmp/crc-inference --output /tmp/crc-emitter
```

**Equal-information control.** Given exactly the same inferred masks, a deterministic emitter wrote one parity expression per output bit. It matched the frozen model loop on both delay estimates in all five transfer cases. The evidence attributes the timing gain to the affine reformulation. The study found no incremental timing advantage for the model-written loop over this emitter. A fresh replay of the committed eight-step LFSR source independently reproduced the formal verdict, unit path of 4, and 181 ps estimate. See the [five controls](results/emitter) and [independent replay](results/inferred/lfsr-8/independent.json).

## How much prompt guidance was needed?

Three one-call runs used the same model, temperature, 256-token cap, evaluator, masks, and initializer. Only the prompt varied. The interface-only and algorithm-description responses reached the token limit. The worked example reproduced the original winning loop and passed the exhaustive byte check. Two follow-up prompts added a syntax example for an unrelated sum. Both returned a candidate, and DSLX rejected both at parsing. This small comparison measures behavior under this cap. It cannot estimate general success rates. The five transcripts and evaluator outcomes are under [matched](results/matched).

```bash
for guidance in interface algorithm worked interface-syntax algorithm-syntax; do
  python3 -m hls_eval_experiments.xls_crc32.parity --loop-fragment --fragment-guidance "$guidance" \
    --xls-root "$xls" --output "/tmp/crc-guidance-$guidance"
done
```

Three manual controls used only the input bits on which each output depends. Direct parity gave a unit path of 5 and 161 ps. One-bit array lookups gave 4 and 380 ps. Packed bit lookups gave 4 and 323 ps. Each passed raw-IR equivalence and all 256 zlib checks. The two lookup forms improved the unit score over parity while increasing the technology-based estimate. Reproduce with `python3 -m hls_eval_experiments.xls_crc32.bit_support --xls-root "$xls" --output /tmp/crc-support`. See the [control records](results/support).
