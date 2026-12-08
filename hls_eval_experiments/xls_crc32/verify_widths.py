"""Check optimized CRC IR using XLS execution and the affine basis criterion."""
import argparse
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

from .run import save
from .width_transfer import oracle


# Over GF(2), these operations copy, permute, complement, or XOR bits.
# Reject every other opcode, even when a particular use might be affine.
AFFINE_OPS = {"bit_slice", "concat", "literal", "not", "sign_ext", "xor", "xor_reduce", "zero_ext"}


def affine_ops(ir, width):
    lines = ir.splitlines()
    start, = [i for i, line in enumerate(lines) if line.startswith("top fn ")]
    if not re.fullmatch(rf"top fn \w+\(message: bits\[{width}\] id=\d+\) -> bits\[32\] \{{", lines[start]):
        raise ValueError("Unexpected top signature")
    counts = Counter()
    constants = set()
    widths = {"message": width}
    tables = {}
    returned = False
    for line in lines[start + 1:]:
        if line == "}":
            if not returned:
                raise ValueError("Missing return")
            return dict(sorted(counts.items()))
        node = re.fullmatch(r"  (ret )?([\w.]+): bits\[(\d+)\](?:\[(\d+)\])? = (\w+)\((.*)\)", line)
        if returned or not node:
            raise ValueError(f"Unsupported IR node: {line}")
        _, name, bits, size, op, args = node.groups()
        if size:
            literal = re.fullmatch(r"value=\[([0-9, ]+)\], id=.*", args)
            if op != "literal" or not literal:
                raise ValueError(f"Unsupported IR node: {line}")
            values = [int(v) for v in literal[1].split(",")]
            n = len(values)
            if n != int(size) or n < 2 or n & (n - 1):
                raise ValueError("Expected a full power-of-two lookup table")
            # Each coefficient is determined by a basis entry. Validate every
            # other entry through the recurrence obtained by clearing its low bit.
            if any(values[i] != values[i & (i - 1)] ^ values[i & -i] ^ values[0]
                   for i in range(1, n)):
                raise ValueError(f"Non-affine table: {name}")
            tables[name] = n
        elif op == "array_index":
            index = re.fullmatch(r"([\w.]+), indices=\[([\w.]+)\], (?:assumed_in_bounds=(?:true|false), )?id=.*", args)
            if not index or index[1] not in tables or widths.get(index[2]) != tables[index[1]].bit_length()-1:
                raise ValueError(f"Unsupported IR node: {line}")
        elif op == "and":
            operands = args.split(", id=", 1)[0].split(", ")
            if len(operands) != 2 or not constants.intersection(operands):
                raise ValueError(f"Unsupported IR node: {line}")
        elif op not in AFFINE_OPS:
            raise ValueError(f"Unsupported IR node: {line}")
        if not size:
            widths[name] = int(bits)
            if op == "literal":
                constants.add(name)
        counts[op] += 1
        returned = bool(node[1])
    raise ValueError("Unterminated function")


def check(root, arm, size):
    width = size * 8
    result = json.loads((arm / "result.json").read_text())
    ir_dirs = {"baseline": arm / "evaluation/baseline",
               "replayed": arm / "evaluation/candidates" / result["replayed"]["source_sha256"]}
    runner = root / "bazel-bin/xls/tools/eval_ir_main"
    report = {"input_width": width, "eval_ir_sha256": hashlib.sha256(runner.read_bytes()).hexdigest()}
    values = [0, *(1 << i for i in range(width))]
    batches = {"basis": values}
    if size == 2:
        batches["exhaustive"] = range(1 << width)
    for name, directory in ir_dirs.items():
        path = directory / "optimized.ir"
        audit = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                 "operations": affine_ops(path.read_text(), width)}
        for label, messages in batches.items():
            inputs, expected = arm / f"{label}.in", arm / f"{label}.expected"
            inputs.write_text("".join(f"bits[{width}]:{x}\n" for x in messages))
            expected.write_text("".join(f"bits[32]:{oracle(x, size)}\n" for x in messages))
            subprocess.run([runner, f"--input_file={inputs}", f"--expected_file={expected}", path],
                           check=True, timeout=180, stdout=subprocess.DEVNULL)
            audit[label + "_passed"] = len(messages)
        report[name] = audit
    # Require XLS to detect a wrong expected value in this same execution path.
    mismatch = subprocess.run([runner, f"--input=bits[{width}]:0",
                               f"--expected=bits[32]:{oracle(0, size) ^ 1}",
                               ir_dirs["replayed"] / "optimized.ir"], capture_output=True, text=True,
                              timeout=120)
    if mismatch.returncode == 0 or "miscompare" not in (mismatch.stdout + mismatch.stderr).lower():
        raise RuntimeError(f"Expected an explicit XLS miscompare, got {mismatch.stderr[-500:]}")
    report["incorrect_expected_value_rejected"] = True
    save(arm / "affine-check.json", report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xls-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="Existing width_transfer output")
    args = parser.parse_args()
    for size in (2, 4, 8):
        check(args.xls_root, args.output / f"bytes-{size}", size)


if __name__ == "__main__":
    main()
