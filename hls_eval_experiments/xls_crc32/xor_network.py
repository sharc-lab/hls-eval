"""Compare shared XOR networks with parity reduction for the same AES matrices."""
import argparse
import json
from collections import Counter
from itertools import combinations
from pathlib import Path

from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator
from .infer_masks import infer
from .run import HERE, save


def network(columns, strategy):
    rows = [{i for i, column in enumerate(columns) if column >> bit & 1} for bit in range(32)]
    depth = [0] * 32
    lines = ["fn main(message: u32) -> u32 {"]
    lines.extend(f"    let b{i} = message[{i}+:u1];" for i in range(32))
    while any(len(row) > 1 for row in rows):
        counts = Counter(pair for row in rows for pair in combinations(sorted(row), 2))
        def rank(pair):
            height = max(depth[pair[0]], depth[pair[1]])
            if strategy == "fanout":
                return -counts[pair], height, pair
            return height, -counts[pair], pair
        a, b = min(counts, key=rank)
        index = len(depth)
        lines.append(f"    let b{index} = b{a} ^ b{b};")
        depth.append(max(depth[a], depth[b]) + 1)
        for row in rows:
            if a in row and b in row:
                row.difference_update((a, b))
                row.add(index)
    outputs = [f"b{next(iter(row))}" if row else "u1:0" for row in reversed(rows)]
    return "\n".join([*lines, "    " + " ++ ".join(outputs), "}", ""]), len(depth)-32


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--references", type=Path, required=True)
    parser.add_argument("--xls-root", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    body = json.loads((HERE / "results/fragment/model.json").read_text())["selected"]["body"]
    for name in ("forward", "inverse"):
        arm = args.output / name
        evaluator = XLSGepaEvaluator(args.references / name / "reference.x", args.xls_root,
                                     arm / "evaluation", XLSGepaConfig(top="main"))
        baseline = evaluator.evaluate()
        _, basis = infer(arm / "evaluation/baseline/optimized.ir", 32, body, args.xls_root, arm)
        if basis["base"] != 0:
            raise ValueError("Expected a linear column transform")
        for strategy in ("fanout", "depth"):
            source, gates = network(basis["columns"], strategy)
            (arm / f"{strategy}.x").write_text(source)
            result = evaluator.evaluate(source)
            ir = arm / "evaluation/candidates" / result["source_sha256"] / "optimized.ir"
            _, check = infer(ir, 32, body, args.xls_root, arm)
            if (check["columns"], check["base"]) != (basis["columns"], basis["base"]):
                raise ValueError("Optimized output differs from reference")
            save(arm / f"{strategy}.json", {"baseline": baseline, "candidate": result,
                                            "source_xors": gates, "baseline_map": basis,
                                            "candidate_map": check})


if __name__ == "__main__":
    main()
