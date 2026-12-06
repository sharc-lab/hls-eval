"""Recover parity masks from affine optimized XLS IR and replay a frozen loop."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator
from .run import HERE, save
from .verify_widths import affine_ops
from .width_transfer import render_candidate


XLS_REV = "0a7c502ccaaa650cb2da1929c536c4ab100eafda"


def infer(ir, width, body, root, out):
    operations = affine_ops(ir.read_text(), width)
    inputs = out / "probes.in"
    inputs.write_text("".join(f"bits[{width}]:{x}\n" for x in [0, *(1 << i for i in range(width))]))
    proc = subprocess.run([root / "bazel-bin/xls/tools/eval_ir_main", f"--input_file={inputs}", ir],
                          capture_output=True, text=True, timeout=120, check=True)
    values = []
    for line in proc.stdout.splitlines():
        match = re.fullmatch(r"bits\[32\]:(0x[0-9a-fA-F_]+|[0-9_]+)", line.strip())
        if not match:
            raise ValueError(f"Unexpected XLS value: {line}")
        values.append(int(match[1], 0))
    if len(values) != width + 1:
        raise ValueError("Incomplete XLS response")
    base = values[0]
    columns = [x ^ base for x in values[1:]]
    source = render_candidate(width, base, columns, body)
    return source, {"operations": operations, "base": base, "columns": columns,
                    "optimized_ir_sha256": hashlib.sha256(ir.read_bytes()).hexdigest(),
                    "source_sha256": hashlib.sha256(source.encode()).hexdigest()}


def shift_register(root, steps):
    upstream = subprocess.check_output(["git", "-C", root, "show", f"{XLS_REV}:xls/examples/lfsr.x"])
    header, marker, _ = upstream.decode().partition("// Here are a few maximal LFSRs")
    if not marker:
        raise ValueError("Missing upstream function boundary")
    taps = 0x80200003
    lines = [header, "fn main(message: u32) -> u32 {",
             f"    for (_, state): (u32, u32) in u32:0..u32:{steps} {{",
             f"        lfsr(state, u32:{taps})", "    }(message)", "}", "", "#[test]",
             "fn fixed_taps_reference_vectors() {"]
    examples = [0, 0xffffffff, 0x89abcdef, 0x12345678, *(1 << i for i in range(32))]
    for x in examples:
        state = x
        for _ in range(steps):
            state = ((state << 1) & 0xffffffff) | ((state & taps).bit_count() % 2)
        lines.append(f"    assert_eq(main(u32:{x}), u32:{state});")
    return "\n".join([*lines, "}", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xls-root", type=Path, required=True)
    parser.add_argument("--width-results", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    body = json.loads((HERE / "results/fragment/model.json").read_text())["selected"]["body"]
    for size in (2, 4, 8):
        previous = args.width_results / f"bytes-{size}"
        arm = args.output / f"crc-{size}"
        arm.mkdir()
        source, record = infer(previous / "evaluation/baseline/optimized.ir", size * 8,
                               body, args.xls_root, arm)
        if source.encode() != (previous / "candidate.x").read_bytes():
            raise ValueError("Learned mask replay differs from zlib-derived replay")
        save(arm / "inference.json", {**record, "matches_saved_candidate": True})
    for steps in (1, 8):
        arm = args.output / f"lfsr-{steps}"
        arm.mkdir()
        original = arm / "reference.x"
        original.write_text(shift_register(args.xls_root, steps))
        evaluator = XLSGepaEvaluator(original, args.xls_root, arm / "evaluation", XLSGepaConfig(top="main"))
        baseline = evaluator.evaluate()
        candidate, record = infer(arm / "evaluation/baseline/optimized.ir", 32, body, args.xls_root, arm)
        (arm / "candidate.x").write_text(candidate)
        replayed = evaluator.evaluate(candidate)
        save(arm / "result.json", {"steps": steps, "baseline": baseline, "replayed": replayed,
                                   "inference": record})
    # A nonlinear function that agrees with the identity on every basis probe.
    arm = args.output / "nonlinear"
    arm.mkdir()
    original = arm / "reference.x"
    original.write_text("fn main(message: u32) -> u32 {\n"
                        "    message ^ ((message & (message >> u32:1)) & u32:1)\n}\n"
                        "#[test]\nfn witness() { assert_eq(main(u32:3), u32:2); }\n")
    evaluator = XLSGepaEvaluator(original, args.xls_root, arm / "evaluation", XLSGepaConfig(top="main"))
    if not evaluator.evaluate()["testbench_passed"]:
        raise ValueError("Nonlinear witness failed")
    try:
        infer(arm / "evaluation/baseline/optimized.ir", 32, body, args.xls_root, arm)
    except ValueError as exc:
        if "Unsupported IR node" not in str(exc):
            raise
        save(arm / "result.json", {"refused": True, "reason": str(exc)})
    else:
        raise RuntimeError("Nonlinear circuit incorrectly accepted for inference")


if __name__ == "__main__":
    main()
