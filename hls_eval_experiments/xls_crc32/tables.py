"""Measure lookup-table CRC implementations and test a guided GEPA lookup expression."""
import argparse
import subprocess
from pathlib import Path

import gepa
from .body_search import Adapter, SEED
from .run import HERE, crc, save
from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator
from hls_eval_experiments.xls_gepa_idct.run_patch_gepa import BoundedOllama


def table_source(width):
    definitions = []
    terms = []
    for offset in range(0, 8, width):
        bits = min(width, 8 - offset)
        entries = [crc(i << offset) ^ (crc(0) if offset else 0) for i in range(1 << bits)]
        values = ", ".join(f"u32:0x{x:08x}" for x in entries)
        name = f"t{offset}"
        definitions.append(f"    let {name} = u32[{len(entries)}]:[{values}];")
        terms.append(f"{name}[message[{offset}+:u{bits}]]")
    return "fn main(message: u8) -> u32 {\n" + "\n".join(definitions) + "\n", terms


def verify_all(source, root, out):
    checks = [f"    assert_eq(main(u8:{i}), u32:0x{crc(i):08x});" for i in range(256)]
    path = out / "all_bytes.x"
    path.write_text(source + "\n#[test]\nfn all_bytes() {\n" + "\n".join(checks) + "\n}\n")
    proc = subprocess.run([root/"bazel-bin/xls/dslx/interpreter_main",
                           f"--dslx_stdlib_path={root}/xls/dslx/stdlib",path],
                          capture_output=True, text=True, timeout=120, check=True)
    (out/"all_bytes.log").write_text(proc.stdout + proc.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xls-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    for width in range(1, 9):
        arm = args.output / f"width-{width}"
        ev = XLSGepaEvaluator(HERE/"crc32.x", args.xls_root, arm/"evaluation", XLSGepaConfig(top="main"))
        header, terms = table_source(width)
        control = header + "    " + " ^ ".join(terms) + "\n}\n"
        (arm/"control.x").write_text(control)
        result = ev.evaluate(control)
        save(arm/"control.json", result)
        if result["formal_status"] == "proven_equivalent":
            verify_all(control, args.xls_root, arm)
        if width not in (4, 8):
            continue
        adapter = Adapter(ev, arm)
        adapter.header = header
        model = BoundedOllama(arm, "http://host.docker.internal:11434", 1)
        hint = ("Two precomputed tables t0 and t4 each have 16 u32 entries. XOR the lookup for "
                "the low nibble of message in t0 with the lookup for the high nibble in t4. "
                "DSLX slice syntax: value[start+:u4]." if width == 4 else
                "The function already contains t0, a u32[256] constant holding the CRC of each "
                "possible input byte in ascending order. Return the lookup indexed by message.")
        prompt = (hint + " Return only the DSLX return expression in one fenced code block. "
                  "No function or declarations. message is u8.\n<curr_param>\n<side_info>")
        try:
            res = gepa.optimize(seed_candidate={"body": SEED}, trainset=[0], valset=[0],
                                adapter=adapter, reflection_lm=model, reflection_prompt_template=prompt,
                                reflection_minibatch_size=1, max_metric_calls=6,
                                stop_callbacks=[lambda state: model.calls >= 1], skip_perfect_score=False,
                                use_merge=False, display_progress_bar=False, seed=20261206, raise_on_exception=True)
            output = {"selected": res.best_candidate}
        except Exception as error:
            output = {"error": str(error)}
        save(arm/"model.json", {**output, "model_calls":model.calls, "records":adapter.records})
        for body, rec in adapter.records.items():
            if body != SEED and rec["formal_status"] == "proven_equivalent":
                target = arm / "model-verification"
                target.mkdir()
                verify_all(header + body + "\n}\n", args.xls_root, target)


if __name__ == "__main__":
    main()
