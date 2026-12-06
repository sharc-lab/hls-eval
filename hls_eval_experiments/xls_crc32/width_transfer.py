"""Replay the saved CRC parity loop for fixed two-, four-, and eight-byte messages."""
import argparse
import json
import random
import zlib
from pathlib import Path

from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator
from .run import HERE, save


def oracle(message, size):
    return zlib.crc32(message.to_bytes(size, "little"))


def reference(size):
    width = size * 8
    helper, marker, _ = (HERE / "crc32.x").read_text().partition("fn main(")
    if not marker:
        raise ValueError("Missing upstream CRC helper")
    lines = [helper + f"fn main(message: u{width}) -> u32 {{", "    let state = U32_MAX;"]
    for offset in range(0, width, 8):
        lines.append(f"    let state = crc32_one_byte(message[{offset}+:u8], u32:0xEDB88320, state);")
    lines.extend(["    state ^ U32_MAX", "}", "", "#[test]", "fn against_zlib() {"])
    rng = random.Random(20261206)
    examples = {0, (1 << width) - 1, int.from_bytes(bytes(range(size)), "little")}
    examples.update(1 << bit for bit in range(width))
    examples.update(rng.getrandbits(width) for _ in range(64))
    for message in sorted(examples):
        lines.append(f"    assert_eq(main(u{width}:{message}), u32:{oracle(message, size)});")
    return "\n".join([*lines, "}", ""]), len(examples)


def replay(size, body):
    width = size * 8
    base = oracle(0, size)
    basis = [oracle(1 << i, size) ^ base for i in range(width)]
    return render_candidate(width, base, basis, body)


def render_candidate(width, base, basis, body):
    masks = [sum(((column >> j) & 1) << i for i, column in enumerate(basis)) for j in range(32)]
    constants = ", ".join(f"u{width}:{mask}" for mask in masks)
    return (f"fn main(message: u{width}) -> u32 {{\n"
            f"    let masks = u{width}[32]:[{constants}];\n    let base = u32:{base};\n"
            + body + "(base)\n}\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xls-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    body = json.loads((HERE / "results/fragment/model.json").read_text())["selected"]["body"]
    for size in (2, 4, 8):
        arm = args.output / f"bytes-{size}"
        arm.mkdir()
        original, num_vectors = reference(size)
        reference_file = arm / "reference.x"
        reference_file.write_text(original)
        candidate = replay(size, body)
        (arm / "candidate.x").write_text(candidate)
        evaluator = XLSGepaEvaluator(reference_file, args.xls_root, arm / "evaluation",
                                     XLSGepaConfig(top="main"))
        save(arm / "result.json", {"bytes": size, "zlib_vectors": num_vectors,
                                   "baseline": evaluator.evaluate(),
                                   "replayed": evaluator.evaluate(candidate)})


if __name__ == "__main__":
    main()
