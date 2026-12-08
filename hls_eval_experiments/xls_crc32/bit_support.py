"""Evaluate per-output CRC logic using only the input bits each output depends on."""
import argparse
from pathlib import Path

from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator
from .run import HERE, crc, save
from .tables import verify_all


def implementation(style):
    offset = crc(0)
    basis = [crc(1 << bit) ^ offset for bit in range(8)]
    lines = ["fn main(message: u8) -> u32 {"]
    for output in range(32):
        used = [bit for bit, column in enumerate(basis) if column & (1 << output)]
        invert = (offset >> output) & 1
        if not used:
            expr = f"u1:{invert}"
        else:
            packed = " ++ ".join(f"message[{bit}+:u1]" for bit in reversed(used))
            lines.append(f"    let index_{output} = {packed};")
            if style == "parity":
                expr = f"xor_reduce(index_{output}) ^ u1:{invert}"
            else:
                entries = [value.bit_count() % 2 ^ invert for value in range(1 << len(used))]
                if style == "array":
                    table = ", ".join(map(str, entries))
                    lines.append(f"    let table_{output} = u1[{len(entries)}]:[{table}];")
                    expr = f"table_{output}[index_{output}]"
                else:
                    literal = sum(value << i for i, value in enumerate(entries))
                    lines.append(f"    let table_{output} = uN[{len(entries)}]:0x{literal:x};")
                    expr = f"table_{output}[index_{output}+:u1]"
        lines.append(f"    let bit_{output} = {expr};")
    lines.append("    " + " ++ ".join(f"bit_{i}" for i in reversed(range(32))))
    return "\n".join([*lines, "}", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xls-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    for style in ("parity", "array", "packed"):
        arm = args.output / style
        evaluator = XLSGepaEvaluator(HERE / "crc32.x", args.xls_root, arm / "evaluation",
                                     XLSGepaConfig(top="main"))
        source = implementation(style)
        (arm / "control.x").write_text(source)
        result = evaluator.evaluate(source)
        save(arm / "control.json", result)
        if result["formal_status"] == "proven_equivalent":
            verify_all(source, args.xls_root, arm)


if __name__ == "__main__":
    main()
