"""Compare the frozen parity rewrite with pinned forward and inverse AES MixColumns."""
import argparse
import json
import random
import re
import subprocess
from pathlib import Path

from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator
from .compare_emitter import straight_line
from .infer_masks import XLS_REV, infer
from .run import HERE, save
from .width_transfer import render_candidate


def multiply(x, coefficient):
    product = 0
    while coefficient:
        if coefficient & 1:
            product ^= x
        coefficient >>= 1
        x = ((x << 1) & 255) ^ (0x1b if x & 128 else 0)
    return product


def transform(word, coefficients):
    data = word.to_bytes(4, "big")
    result = []
    for i in range(4):
        total = 0
        for j, coefficient in enumerate(coefficients):
            total ^= multiply(data[(i + j) % 4], coefficient)
        result.append(total)
    return int.from_bytes(bytes(result), "big")


def reference(root, inverse, vectors):
    def upstream(name):
        return subprocess.check_output(["git", "-C", root, "show",
                                        f"{XLS_REV}:xls/modules/aes/{name}.x"], text=True)
    common = upstream("aes_common")
    pieces = [common.splitlines()[:13]]
    function = "inv_mix_column" if inverse else "mix_column"
    factors = [9, 11, 13, 14] if inverse else [2, 3]
    if inverse:
        tables = upstream("constants")
        for k in factors:
            block, = re.findall(rf"^pub const GF_MUL_{k}_TBL = .*?\];", tables, re.M | re.S)
            pieces.append([block])
    for name in [*(f"gfmul{k}" for k in factors), function]:
        block, = re.findall(rf"^(?:pub )?fn {name}\(.*?^\}}", common, re.M | re.S)
        pieces.append([block.replace("constants::", "")])
    pieces.append(["fn main(message: u32) -> u32 {",
                   f"    let col = {function}(u8[4]:[message[24+:u8], message[16+:u8],",
                   "                               message[8+:u8], message[0+:u8]]);",
                   "    col[0] ++ col[1] ++ col[2] ++ col[3]", "}", "#[test]",
                   "fn reference_vectors() {"])
    pieces.append([f"    assert_eq(main(u32:{word}), u32:{expected});" for word, expected in vectors])
    return "\n".join(line for piece in pieces for line in piece) + "\n}\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xls-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    loop = json.loads((HERE / "results/fragment/model.json").read_text())["selected"]["body"]
    rng = random.Random(20261207)
    words = [0, 0xffffffff, 0xdb135345, 0x8e4da1bc, *(1 << i for i in range(32)),
             *(rng.getrandbits(32) for _ in range(128))]
    for name, factors in [("forward", (2, 3, 1, 1)), ("inverse", (14, 11, 13, 9))]:
        arm = args.output / name
        arm.mkdir()
        known = (0xdb135345, 0x8e4da1bc)
        x, y = reversed(known) if name == "inverse" else known
        if transform(x, factors) != y:
            raise ValueError("Published column vector mismatch")
        vectors = [(x, transform(x, factors)) for x in words]
        original = arm / "reference.x"
        original.write_text(reference(args.xls_root, name == "inverse", vectors))
        ev = XLSGepaEvaluator(original, args.xls_root, arm / "evaluation", XLSGepaConfig(top="main"))
        baseline = ev.evaluate()
        if not baseline["score"]:
            raise RuntimeError(baseline["feedback"])
        basis = [transform(1 << i, factors) for i in range(32)]
        candidate = render_candidate(32, 0, basis, loop)
        try:
            recovered, _ = infer(arm / "evaluation/baseline/optimized.ir", 32, loop, args.xls_root, arm)
            if recovered != candidate:
                raise RuntimeError("Inferred and reference-derived masks differ")
            inference = "recovered identical source"
        except ValueError as exc:
            if "Unsupported IR node" not in str(exc):
                raise
            inference = str(exc)
        report = {"reference_vectors": len(vectors), "automatic_inference": inference, "baseline": baseline}
        for label, source in [("replay", candidate), ("direct", straight_line(32, basis, 0))]:
            (arm / f"{label}.x").write_text(source)
            report[label] = ev.evaluate(source)
        save(arm / "result.json", report)


if __name__ == "__main__":
    main()
