# Transfer to one AES column

We chose forward AES MixColumns before inspecting its timing. We also measured the inverse as a related case. Each top maps one 32-bit column to another. The source generator extracts the original functions and, for the inverse direction, four lookup tables from `xls/modules/aes` at XLS commit `0a7c502ccaaa650cb2da1929c536c4ab100eafda`. The wrapper packs the first byte in the most significant position. The 164 protected vectors include the published `db135345 → 8e4da1bc` example and independent finite-field computations. This experiment measures the column transform alone.

| Source implementation | Forward unit path | Forward ASAP7 (ps) | Inverse unit path | Inverse ASAP7 (ps) |
| --- | ---: | ---: | ---: | ---: |
| Pinned XLS reference | 7 | 198 | 4 | 516 |
| Frozen parity loop from the CRC study | 4 | 170 | 4 | 265 |
| Direct emitter with the same masks | 4 | 170 | 4 | 265 |
| Shared XORs, favor frequently reused pairs | 4 | 158 | 9 | 416 |
| Shared XORs, favor shallow pairs | 4 | 158 | 6 | 306 |
| Manual byte arithmetic | 7 | 188 | 16 | 401 |

The frozen loop lowered forward estimated delay by 14.1% and raised the configured score from 0.125 to 0.2. For the inverse transform it lowered estimated delay by 48.6% while the configured score remained 0.2. The deterministic direct emitter matched both figures. The 158 ps forward result is a deterministic XOR-network control. All timing numbers are single-stage XLS estimates. Source XOR counts describe the generated expression and do not measure hardware area.

## Correctness checks

The standard raw-IR solver proved forward parity equivalence. It reached its 60-second timeout for inverse parity. We also compared the raw circuits with an independent Python interpreter restricted to supported operations. It represents each bit as the XOR of a constant and a set of original input bits, evaluates lookup tables only after checking every entry for affinity when the index varies, and follows the actual function calls and loop iterations. Equal output expressions establish equality for every input under those operation semantics. The checker cross-checked its predicted values with the native XLS IR executable on zero, all ones, all basis vectors and 128 seeded mixed inputs. Both inverse parity implementations and both inverse XOR networks yielded matching expressions. The same procedure also checked the previously reported two-, four- and eight-byte CRC replays. The [certificate files](certificates) record both raw IR hashes, output expressions and execution counts. This is a separate experiment-specific checker.

The initial compiler-operation filter could not recover AES masks automatically. It rejected a constant AND mask in the forward circuit and a constant table in the inverse circuit. The revised filter accepts a two-input AND with a constant operand, and accepts a full constant table only after checking every entry and the width of its index. A repeat then recovered byte-identical candidate sources for both directions. Each direction includes the initial and repeated results.

## Reproduction

Three prompts requested the body of a byte-doubling helper in a fixed arithmetic implementation. Three additional prompts requested the entire helper. Each trial used one local Qwen2.5-Coder 3B call under GEPA with a 256-token output cap and temperature zero. All six fresh proposals were rejected. Replaying the first three responses as complete functions without editing their text produced one valid forward implementation. XLS proved it equivalent, but it scored 0.1 versus the baseline 0.125, with a 213 ps estimate versus 198 ps. The same helper in the inverse scaffold passed the test bench at 435 ps with a raw solver timeout. These replays used zero model calls. The [model records](model) include the prompts, exact outputs, selected seeds and gate feedback.

From the repository root with the original XLS binaries and local GEPA environment:

```bash
export PYTHONPATH=/workspace/vendor/gepa/src
xls=/home/xls-developer/xls
mod=hls_eval_experiments.xls_crc32
python3 -m "$mod.mix_columns" --xls-root "$xls" --output /tmp/mix-ref
python3 -m "$mod.xor_network" --xls-root "$xls" --references /tmp/mix-ref --output /tmp/mix-xor
python3 -m "$mod.mix_tables" --xls-root "$xls" --references /tmp/mix-ref --output /tmp/mix-tables
python3 -m "$mod.mix_search" --xls-root "$xls" --references /tmp/mix-ref --output /tmp/mix-body
python3 -m "$mod.mix_search" --xls-root "$xls" --references /tmp/mix-ref --full-helper --output /tmp/mix-whole
python3 -m "$mod.mix_search" --xls-root "$xls" --references /tmp/mix-ref --replay /tmp/mix-body --output /tmp/mix-replay
for ir in /tmp/mix-ref/inverse/evaluation/candidates/*/raw.ir; do
  python3 -m "$mod.raw_affine" /tmp/mix-ref/inverse/evaluation/baseline/raw.ir "$ir" \
    --xls-root "$xls" --output "$(dirname "$ir")/raw-affine.json"
done
```
