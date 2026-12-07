"""Compare the frozen model loop with a straight-line emitter given identical masks."""
import argparse
import hashlib
import json
from pathlib import Path

from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator
from .infer_masks import infer
from .run import HERE, save


def straight_line(width, columns, base):
    lines = [f"fn main(message: u{width}) -> u32 {{"]
    for output in range(32):
        mask = sum(((column >> output) & 1) << i for i, column in enumerate(columns))
        lines.append(f"    let bit_{output} = xor_reduce(message & u{width}:{mask});")
    bits = " ++ ".join(f"bit_{j}" for j in reversed(range(32)))
    return "\n".join([*lines, f"    ({bits}) ^ u32:{base}", "}", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xls-root", type=Path, required=True)
    parser.add_argument("--width-results", type=Path, required=True)
    parser.add_argument("--inference-results", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    loop = json.loads((HERE / "results/fragment/model.json").read_text())["selected"]["body"]
    cases = [(f"crc-{n}", 8*n, args.width_results / f"bytes-{n}") for n in (2, 4, 8)]
    cases.extend((f"lfsr-{n}", 32, args.inference_results / f"lfsr-{n}") for n in (1, 8))
    for name, width, previous in cases:
        arm = args.output / name
        arm.mkdir()
        results = json.loads((previous / "result.json").read_text())
        recovered, info = infer(previous / "evaluation/baseline/optimized.ir", width, loop,
                                args.xls_root, arm)
        if hashlib.sha256(recovered.encode()).hexdigest() != results["replayed"]["source_sha256"]:
            raise ValueError("Input matrix does not reproduce the frozen loop candidate")
        source = straight_line(width, info["columns"], info["base"])
        (arm / "manual.x").write_text(source)
        evaluator = XLSGepaEvaluator(previous / "reference.x", args.xls_root, arm / "evaluation",
                                     XLSGepaConfig(top="main"))
        control = evaluator.evaluate(source)
        directory = arm / "evaluation/candidates" / control["source_sha256"]
        _, recovered_control = infer(directory / "optimized.ir", width, loop, args.xls_root, arm)
        if (info["base"], info["columns"]) != (recovered_control["base"], recovered_control["columns"]):
            raise ValueError("Straight-line control differs from the reference affine map")
        save(arm / "result.json", {"straight_line": control, "loop_sha256": info["source_sha256"],
                                   "same_affine_map": True, "optimized_control": recovered_control})


if __name__ == "__main__":
    main()
