"""Explore fixed-point IDCT rotations with GEPA choosing symbolic coefficients.

A proposal specifies a 2x2 linear map. The renderer preserves local bindings,
rounding and shifts. Compare every candidate to the original protected source.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

import gepa
from gepa.core.adapter import EvaluationBatch
from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator
from .run_patch_gepa import BoundedOllama, OLD_BLOCK

# Each row identifies the original butterfly and signs in the two updates.
ROTATIONS = {
    "w7": ("W7", "w1mw7", "w1pw7", 4, 5, 8, "+", "-"),
    "w3": ("W3", "w3mw5", "w3pw5", 6, 7, 8, "-", "-"),
    "w6": ("W6", "w2pw6", "w2mw6", 2, 3, 1, "-", "+"),
}
SEED = "original"
PROMPT = """Convert the following two-output arithmetic into a 2-by-2 matrix.
Inputs are x and y. Constants are K, P, Q. Let t=K*(x+y).
First output: t SIGN1 P*x. Second output: t SIGN2 Q*y.
What are the four coefficients in row-major order? Answer as four comma-separated
expressions in a single triple-backtick block, and nothing else. Valid expressions
are K, P, Q, or a sum or difference of two of these symbols. Do not use x or y
in the answer. Rounding after the linear map is handled by the caller.

Current representation: <curr_param>
<side_info>
"""


CHOICE_PROMPT = """Select the equivalent matrix from the four options below. Return the
chosen line verbatim in a fenced code block. No prose. Original equations:
first = K*(x+y) SIGN1 P*x, second = K*(x+y) SIGN2 Q*y.
The first pair of coefficients multiplies x and y to produce first. The second
pair multiplies x and y to produce second.
OPTIONS
<curr_param>
<side_info>
"""


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError("Expected exactly one occurrence of the pinned block")
    return source.replace(old, new, 1)


def render(source, family, axis, proposal):
    k, p, q, i, j, tmp, sign1, sign2 = ROTATIONS[family]
    pre = {"row": "x", "col": "y"}[axis]
    a, b, t = (pre + str(n) for n in (i, j, tmp))
    first, second = (b, a) if family == "w6" else (a, b)
    bias = " + s32:4" if axis == "col" else ""
    def shift(expr):
        return f"({expr}) >> u32:3" if axis == "col" else expr
    old = "\n".join([f"  let {t} = {k} * ({first} + {second}){bias};",
                     f"  let {a} = {shift(f'{t} {sign1} {p} * {a}')};",
                     f"  let {b} = {shift(f'{t} {sign2} {q} * {b}')};"])
    parts = [expr.strip().replace(" ", "") for expr in proposal.strip().split(",")]
    if len(parts) != 4 or any(not re.fullmatch(r"[KPQ](?:[+-][KPQ])?", v) for v in parts):
        raise ValueError("Expected four symbolic coefficients")
    names = {"K": k, "P": p, "Q": q}
    coeffs = ["(" + "".join(names.get(ch, ch) for ch in expr) + ")" for expr in parts]
    lines = [f"  let a = {a};", f"  let b = {b};"]
    for output, left, right in [(a, *coeffs[:2]), (b, *coeffs[2:])]:
        lines.append(f"  let {output} = {shift(f'{left} * a + {right} * b{bias}')};")
    return replace_once(source, old, "\n".join(lines))


class MatrixAdapter:
    propose_new_texts = None

    def __init__(self, evaluator, family):
        self.evaluator = evaluator
        self.family = family
        self.records = {}

    def evaluate(self, batch, candidate, capture_traces=False):
        proposal = candidate["matrix"]
        if proposal == SEED:
            rec = self.evaluator.evaluate()
        else:
            try:
                src = render(self.evaluator.editable_implementation, self.family, "col", proposal)
            except ValueError as exc:
                rec = {"score": 0.0, "formal_status": "not_run", "feedback": str(exc)}
            else:
                rec = self.evaluator.evaluate(src)
        self.records[proposal] = rec
        return EvaluationBatch(outputs=[rec]*len(batch), scores=[rec["score"]]*len(batch),
                               trajectories=[rec]*len(batch) if capture_traces else None)

    def make_reflective_dataset(self, candidate, eval_batch, components_to_update):
        return {"matrix": [{"Feedback": r["feedback"]} for r in eval_batch.outputs]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--xls-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--r2-summary", type=Path, required=True)
    parser.add_argument("--choices", action="store_true", help="Supply four sign-pattern choices per rotation")
    args = parser.parse_args()
    out = args.output_dir
    out.mkdir(parents=True, exist_ok=False)
    evaluator = XLSGepaEvaluator(args.source, args.xls_root, out/"evaluation", XLSGepaConfig(top="idct"))
    baseline = evaluator.evaluate()
    if not baseline["testbench_passed"]:
        raise RuntimeError(baseline["feedback"])
    r2 = json.loads(args.r2_summary.read_text())
    if r2["source_sha256"] != evaluator.source_hash or r2["seed_patch"] != OLD_BLOCK:
        raise ValueError("R2 provenance mismatch")
    ops = {}
    for family, spec in ROTATIONS.items():
        directory = out/family
        directory.mkdir()
        model = BoundedOllama(directory, "http://host.docker.internal:11434", 1)
        adapter = MatrixAdapter(evaluator, family)
        prompt = PROMPT.replace("SIGN1", spec[-2]).replace("SIGN2", spec[-1])
        if args.choices:
            # Rotate the ordering by family so a fixed-position answer cannot win all three.
            choices = ["K+P,K,K,K+Q", "K-P,K,K,K-Q", "K+P,K,K,K-Q", "K-P,K,K,K+Q"]
            offset = list(ROTATIONS).index(family)
            prompt = CHOICE_PROMPT.replace("SIGN1", spec[-2]).replace("SIGN2", spec[-1])
            prompt = prompt.replace("OPTIONS", "\n".join(choices[offset:]+choices[:offset]))
        res = gepa.optimize(seed_candidate={"matrix": SEED}, trainset=[family], valset=[family],
                            adapter=adapter, reflection_lm=model, reflection_prompt_template=prompt,
                            reflection_minibatch_size=1, max_metric_calls=6, seed=20261205,
                            stop_callbacks=[lambda state: model.calls >= 1], skip_perfect_score=False,
                            use_merge=False, display_progress_bar=False, raise_on_exception=True)
        write_json(directory/"results.json", {"calls":model.calls, "best":res.best_candidate,
                                             "candidates":adapter.records})
        for proposal, record in adapter.records.items():
            if proposal != SEED and record["formal_status"] == "proven_equivalent":
                for axis in ("row", "col"):
                    ops[f"{family}-{axis}"] = (family, axis, proposal)
    ops["r2-col"] = None
    if args.choices:
        ops["r2-row"] = None
    # Greedy forward selection. Verify each singleton, then test adding each
    # remaining operator to the current winner. Stop on a unit-score plateau.
    source = evaluator.editable_implementation
    history = []
    chosen = []
    def key(rec):
        return (rec["score"], -rec["metrics"]["secondary_critical_path_estimate_ps"])
    best = baseline
    while len(chosen) < len(ops):
        options = []
        for name in ops:
            if name in chosen:
                continue
            if name.startswith("r2-"):
                old, new = OLD_BLOCK, r2["best_patch"]
                if name == "r2-row":
                    old, new = old.replace("y", "x"), new.replace("y", "x")
                candidate = replace_once(source, old, new)
            else:
                candidate = render(source, *ops[name])
            result = evaluator.evaluate(candidate)
            history.append({"edits":chosen+[name], "result":result})
            write_json(out/"search.json", history)
            if result["formal_status"] == "proven_equivalent" and result["score"] > best["score"]:
                options.append((key(result), name, candidate, result))
        if not options:
            break
        _, name, source, best = max(options, key=lambda opt: opt[0])
        chosen.append(name)
    (out/"selected.x").write_text(source)
    write_json(out/"selected.json", {"baseline":baseline, "edits":chosen, "result":best,
                                    "rendered_sha256":hashlib.sha256(source.encode()).hexdigest(),
                                    "pinned_sha256":evaluator.source_hash,
                                    "r2_summary_sha256":hashlib.sha256(args.r2_summary.read_bytes()).hexdigest()})
    print("Selected", chosen, best["feedback"], flush=True)


if __name__ == "__main__":
    main()
