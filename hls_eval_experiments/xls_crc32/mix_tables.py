"""Measure balanced XORs of nibble or byte lookup tables for one AES column."""
import argparse
import json
from pathlib import Path

from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator
from .infer_masks import infer
from .run import HERE, save


def implementation(columns, size):
    lines = ["fn main(message: u32) -> u32 {"]
    terms = []
    for start in range(0, 32, size):
        values = [0]
        for column in columns[start:start+size]:
            values += [x ^ column for x in values]
        contents = ", ".join(f"u32:0x{x:08x}" for x in values)
        lines.append(f"    let t{start} = u32[{len(values)}]:[{contents}];")
        terms.append(f"t{start}[message[{start}+:u{size}]]")
    while len(terms) > 1:
        terms = [f"({a} ^ {b})" for a, b in zip(terms[::2], terms[1::2], strict=True)]
    return "\n".join([*lines, "    " + terms[0], "}", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--references", type=Path, required=True)
    parser.add_argument("--xls-root", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    body = json.loads((HERE / "results/fragment/model.json").read_text())["selected"]["body"]
    for name in ("inverse", "forward"):
        arm = args.output / name
        ev = XLSGepaEvaluator(args.references / name / "reference.x", args.xls_root,
                              arm / "evaluation", XLSGepaConfig(top="main"))
        baseline = ev.evaluate()
        _, basis = infer(arm/"evaluation/baseline/optimized.ir", 32, body, args.xls_root, arm)
        if basis["base"] != 0:
            raise ValueError("Expected linear AES column")
        for size in (4, 8):
            source = implementation(basis["columns"], size)
            (arm/f"table-{size}.x").write_text(source)
            candidate = ev.evaluate(source)
            save(arm/f"table-{size}.json", {"baseline": baseline, "candidate": candidate})


if __name__ == "__main__":
    main()
