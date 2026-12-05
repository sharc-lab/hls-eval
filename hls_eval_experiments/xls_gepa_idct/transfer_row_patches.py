"""Replay accepted column patches on corresponding row blocks and verify each subset."""
import argparse
import json
import re
from pathlib import Path

from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator
from .search_rotation_matrices import replace_once, write_json


def to_row(block):
    # The pinned row transform uses the same linear maps without rounding or shift.
    # Check the translated block against the pinned row source before replacing it.
    row = re.sub(r"\by([45678])\b", r"x\1", block)
    row = re.sub(r"= \((.+) \+ s32:4\) >> u32:3;", r"= \1;", row)
    row = row.replace(" + s32:4;", ";")
    row = re.sub(r"= \((.+)\) >> u32:3;", r"= \1;", row)
    if "s32:4" in row or ">>" in row:
        raise ValueError("Unexpected column arithmetic")
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("source", "xls-root", "evidence", "output-dir"):
        parser.add_argument("--" + flag, type=Path, required=True)
    args = parser.parse_args()
    out = args.output_dir
    out.mkdir(parents=True, exist_ok=False)
    ev = XLSGepaEvaluator(args.source, args.xls_root, out / "evaluation", XLSGepaConfig(top="idct"))
    parent, = (args.evidence / "w3-matched").glob("candidate-*.x")
    start = parent.read_text()
    results = {"parent": ev.evaluate(start)}
    if results["parent"]["formal_status"] != "proven_equivalent":
        raise ValueError("Unverified parent")
    patches = {}
    for label, folder in [("w7", "example"), ("w3", "w3-matched")]:
        summary = json.loads((args.evidence / folder / "summary.json").read_text())
        if summary["source_sha256"] != ev.source_hash or summary["best_patch"] == summary["seed_patch"]:
            raise ValueError("Unexpected patch provenance")
        patches[label] = to_row(summary["seed_patch"]), to_row(summary["best_patch"])
    for labels in [("w7",), ("w3",), ("w7", "w3")]:
        candidate = start
        for name in labels:
            candidate = replace_once(candidate, *patches[name])
        label = "-".join(labels)
        results[label] = ev.evaluate(candidate)
        (out / (label + ".x")).write_text(candidate)
    write_json(out / "results.json", results)


if __name__ == "__main__":
    main()
