"""One GEPA reflection per prompt on the forward AES column, with inverse replay."""
import argparse
import json
from pathlib import Path

import gepa

from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator
from hls_eval_experiments.xls_gepa_idct.run_patch_gepa import BoundedOllama
from .body_search import Adapter, SEED
from .run import save


HEADER = "fn twice(x: u8) -> u8 {\n"
MANUAL = "(x << u32:1) ^ (if x >= u8:128 { u8:0x1b } else { u8:0 })"


def footer(inverse):
    lines = ["}", "fn main(message: u32) -> u32 {"]
    for j in range(4):
        lines.append(f"    let a{j} = message[{24-8*j}+:u8];")
    if inverse:
        lines.extend(["    let even = twice(twice(a0 ^ a2));",
                      "    let odd = twice(twice(a1 ^ a3));"])
        for j in range(4):
            term = "odd" if j % 2 else "even"
            lines.append(f"    let a{j} = a{j} ^ {term};")
    lines.append("    let total = (a0 ^ a1) ^ (a2 ^ a3);")
    for j in range(4):
        lines.append(f"    let b{j} = (total ^ a{j}) ^ twice(a{j} ^ a{(j+1)%4});")
    return "\n" + "\n".join([*lines, "    b0 ++ b1 ++ b2 ++ b3", "}", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--references", type=Path, required=True)
    parser.add_argument("--xls-root", type=Path, required=True)
    parser.add_argument("--full-helper", action="store_true",
                        help="Let GEPA write the entire twice function instead of its body")
    parser.add_argument("--replay", type=Path,
                        help="Read previous GEPA proposals and check them as whole helper functions")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    evaluators = {}
    for name in ("forward", "inverse"):
        ev = XLSGepaEvaluator(args.references / name / "reference.x", args.xls_root,
                              args.output / name / "evaluation", XLSGepaConfig(top="main"))
        evaluators[name] = ev
        source = HEADER + MANUAL + footer(name == "inverse")
        (args.output / name / "manual.x").write_text(source)
        save(args.output / name / "manual.json", ev.evaluate(source))
    hints = {
        "operation": "Implement AES xtime (multiply an unsigned byte by 2 in GF(256) modulo 0x11b).",
        "algorithm": ("Shift x left by one and XOR with 0x1b when its original high bit was set. "
                      "Use typed DSLX constants and return an unsigned 8-bit value."),
        "worked": ("Adapt this DSLX expression for a different field: (v << u32:1) ^ "
                   "(if v >= u8:128 { u8:0x1d } else { u8:0 }). Use x as the input "
                   "and 0x1b as the AES reduction byte."),
    }
    for name, hint in hints.items():
        arm = args.output / name
        arm.mkdir()
        adapter = Adapter(evaluators["forward"], arm)
        adapter.header, adapter.footer = HEADER, footer(False)
        if args.full_helper or args.replay:
            adapter.header, adapter.footer = "", footer(False).split("}", 1)[1]
        if args.replay:
            old = json.loads((args.replay/name/"result.json").read_text())
            replayed = {}
            for body in old["forward"]:
                if body == SEED:
                    continue
                replayed[body] = {}
                for direction, evaluator in evaluators.items():
                    source = body + footer(direction == "inverse").split("}", 1)[1]
                    (arm / f"{direction}.x").write_text(source)
                    replayed[body][direction] = evaluator.evaluate(source)
            save(arm / "result.json", {"new_calls": 0, "whole_helper_replay": replayed})
            continue
        model = BoundedOllama(arm, "http://host.docker.internal:11434", 1)
        prompt = (hint + " The function is fn twice(x: u8) -> u8. Return only its body "
                  "in a fenced block. No function or tests.\n<curr_param>\n<side_info>")
        if args.full_helper:
            prompt = (hint + " Return the entire DSLX fn twice(x: u8) -> u8, inside one fenced block. "
                      "Use DSLX typed values.\n<curr_param>\n<side_info>")
        result = gepa.optimize(seed_candidate={"body": SEED}, trainset=[0], valset=[0],
                               adapter=adapter, reflection_lm=model, reflection_prompt_template=prompt,
                               reflection_minibatch_size=1, max_metric_calls=6, seed=20261207,
                               stop_callbacks=[lambda state: model.calls >= 1], skip_perfect_score=False,
                               use_merge=False, display_progress_bar=False, raise_on_exception=True)
        inverse = {}
        for body, record in adapter.records.items():
            if body != SEED and record["formal_status"] == "proven_equivalent":
                source = body + footer(True).split("}", 1)[1] if args.full_helper else HEADER + body + footer(True)
                (arm / "inverse.x").write_text(source)
                inverse[body] = evaluators["inverse"].evaluate(source)
        save(arm / "result.json", {"calls": model.calls, "selected": result.best_candidate,
                                   "forward": adapter.records, "inverse": inverse})


if __name__ == "__main__":
    main()
