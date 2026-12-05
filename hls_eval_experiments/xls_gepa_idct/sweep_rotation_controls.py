"""Factorial IDCT controls: 15 rotation subsets on rows, columns, or both."""
import argparse
import csv
import itertools
import json
from pathlib import Path

from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator
from .run_patch_gepa import OLD_BLOCK
from .search_rotation_matrices import ROTATIONS, render, replace_once, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "xls-root", "r2-summary", "output-dir"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    out = args.output_dir
    out.mkdir(parents=True, exist_ok=False)
    evaluator = XLSGepaEvaluator(args.source, args.xls_root, out / "evaluation", XLSGepaConfig(top="idct"))
    baseline = evaluator.evaluate()
    write_json(out / "baseline.json", baseline)
    r2 = json.loads(args.r2_summary.read_text())
    if (r2["source_sha256"], r2["seed_patch"]) != (evaluator.source_hash, OLD_BLOCK):
        raise ValueError("Unexpected R2 source or block")
    families = [*ROTATIONS, "r2"]
    best = baseline
    winner = None
    with (out / "controls.csv").open("w", newline="") as table:
        writer = csv.writer(table)
        writer.writerow(["axes", "families", "testbench_passed", "formal_status", "unit_path",
                         "asap7_ps", "score", "optimized_nodes", "source_sha256"])
        for axes in [("row",), ("col",), ("row", "col")]:
            for size in range(1, len(families) + 1):
                for subset in itertools.combinations(families, size):
                    source = evaluator.editable_implementation
                    for axis, family in itertools.product(axes, subset):
                        if family == "r2":
                            old, new = OLD_BLOCK, r2["best_patch"]
                            if axis == "row":
                                old, new = old.replace("y", "x"), new.replace("y", "x")
                            source = replace_once(source, old, new)
                        else:
                            sign1, sign2 = ROTATIONS[family][-2:]
                            source = render(source, family, axis, f"K{sign1}P,K,K,K{sign2}Q")
                    result = evaluator.evaluate(source)
                    metrics = result["metrics"]
                    ps = "secondary_critical_path_estimate_ps"
                    writer.writerow(["+".join(axes), "+".join(subset), result["testbench_passed"],
                                     result["formal_status"], metrics.get("critical_path_unit_delay"),
                                     metrics.get(ps), result["score"], metrics.get("optimized_ir_node_count"),
                                     result["source_sha256"]])
                    table.flush()
                    if result["formal_status"] != "proven_equivalent" or ps not in metrics:
                        continue
                    if (result["score"], -metrics[ps]) > (best["score"], -best["metrics"][ps]):
                        best, winner = result, {"axes": axes, "families": subset}
                        (out / "winner.x").write_text(source)
    write_json(out / "winner.json", {"selection": winner, "result": best})


if __name__ == "__main__":
    main()
