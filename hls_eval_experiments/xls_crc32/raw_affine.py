"""Symbolically evaluate a restricted subset of raw XLS IR as exact affine bit forms."""
import argparse
import hashlib
import operator
import random
import re
import subprocess
import tempfile
from functools import reduce
from pathlib import Path

from .run import save


# LSB first. Each integer names a GF(2) linear combination: bit zero
# denotes the constant 1; bit i+1 denotes the original input bit i.
def literal(value, width):
    return tuple((value >> i) & 1 for i in range(width))


def integer(bits):
    if any(b not in (0, 1) for b in bits):
        raise ValueError("Expected constant operand")
    return sum(b << i for i, b in enumerate(bits))


def conjunction(a, b):
    if a == 0 or b == 0:
        return 0
    if a == 1 or a == b:
        return b
    if b == 1:
        return a
    if a ^ b == 1:
        return 0
    raise ValueError("Nonlinear AND")


def lookup(table, index):
    if all(b in (0, 1) for b in index):
        return table[integer(index)]
    if len(table) != 1 << len(index):
        raise ValueError("Lookup outside supported domain")
    values = [integer(v) for v in table]
    base = values[0]
    columns = [values[1 << j] ^ base for j in range(len(index))]
    if any(values[x] != (values[x & (x-1)] ^ columns[(x & -x).bit_length()-1])
           for x in range(1, len(values))):
        raise ValueError("Nonlinear lookup")
    return tuple(reduce(operator.xor, (b for b, column in zip(index, columns)
                                       if column >> i & 1), base >> i & 1)
                 for i in range(len(table[0])))


def symbolic(path):
    functions = {}
    top = None
    for match in re.finditer(r"^(top )?fn (\w+)\(([^)]*)\) -> [^\n]+ \{\n(.*?)^\}", path.read_text(), re.M | re.S):
        params = [re.fullmatch(r"(\w+): bits\[(\d+)\](?:\[\d+\])? id=\d+", p)
                  for p in match[3].split(", ")]
        if not all(params):
            raise ValueError("Unsupported raw parameter")
        functions[match[2]] = ([(p[1], int(p[2])) for p in params], match[4].splitlines())
        if match[1]:
            top = match[2]

    def call(name, arguments):
        params, nodes = functions[name]
        env = dict(zip((p[0] for p in params), arguments, strict=True))
        for line in nodes:
            node = re.fullmatch(r"  (ret )?([\w.]+): bits\[(\d+)\](?:\[(\d+)\])? = (\w+)\((.*)\)", line)
            if not node:
                raise ValueError(line)
            ret, var, width, size, op, args = node.groups()
            width = int(width)
            args = re.sub(r"(?:, )?id=\d+(?:, pos=.*)?$", "", args)
            items = re.findall(r"(?:\[[^\]]*\]|[^,\[])+", args)
            pos, kw = [], {}
            for item in items:
                item = item.strip()
                if "=" in item:
                    k, v = item.split("=", 1)
                    kw[k] = v
                elif item:
                    pos.append(env[item])
            if op == "literal":
                if size:
                    value = tuple(literal(int(s, 0), width) for s in kw["value"][1:-1].split(","))
                else:
                    value = literal(int(kw["value"], 0), width)
            elif op == "array":
                value = tuple(pos)
            elif op == "invoke":
                value = call(kw["to_apply"], pos)
            elif op == "counted_for":
                value, = pos
                body = kw["body"]
                invariants = [env[k.strip()] for k in kw["invariant_args"][1:-1].split(",") if k.strip()]
                for j in range(int(kw["trip_count"])):
                    counter = literal(j * int(kw["stride"]), functions[body][0][0][1])
                    value = call(body, [counter, value, *invariants])
            elif op == "array_index":
                index, = kw["indices"][1:-1].split(",")
                value = lookup(pos[0], env[index])
            elif op == "xor":
                value = tuple(reduce(operator.xor, v) for v in zip(*pos, strict=True))
            elif op == "xor_reduce":
                value = (reduce(operator.xor, pos[0]),)
            elif op == "and":
                value = tuple(reduce(conjunction, v) for v in zip(*pos, strict=True))
            elif op == "concat":
                value = sum(reversed(pos), ())
            elif op in ("zero_ext", "dynamic_bit_slice", "shrl", "shll", "bit_slice"):
                shift = (int(kw["start"]) if op == "bit_slice" else
                         integer(pos[1]) if len(pos) == 2 else 0)
                if op == "shll":
                    shift = min(shift, width)
                    value = ((0,) * shift + pos[0])[:width]
                else:
                    value = (pos[0][shift:] + (0,) * width)[:width]
            elif op == "add":
                value = literal(sum(integer(v) for v in pos), width)
            elif op == "neg" and all(b == 0 for b in pos[0][1:]):
                value = (pos[0][0],) * width
            else:
                raise ValueError(f"Unsupported raw operation: {op}")
            if len(value) != (int(size) if size else width):
                raise ValueError(f"Width mismatch at {var}")
            env[var] = value
            if ret:
                return value
        raise ValueError("Missing return")

    (_, width), = functions[top][0]
    forms = call(top, [tuple(1 << (i+1) for i in range(width))])
    return {"input_width": width, "forms": forms, "raw_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--xls-root", required=True, type=Path)
    args = parser.parse_args()
    baseline, candidate = (symbolic(p) for p in (args.baseline, args.candidate))
    if (baseline["input_width"], baseline["forms"]) != (candidate["input_width"], candidate["forms"]):
        raise ValueError("Affine maps differ")
    # Cross-check bit order, constant handling and raw-IR interpretation against
    # the actual XLS executable on probes plus reproducible mixed inputs.
    width = baseline["input_width"]
    rng = random.Random(20261207)
    words = [0, (1 << width)-1, *(1 << j for j in range(width)), *(rng.getrandbits(width) for _ in range(128))]
    runner = args.xls_root / "bazel-bin/xls/tools/eval_ir_main"
    with tempfile.TemporaryDirectory() as tmp:
        inputs, expected = Path(tmp)/"inputs", Path(tmp)/"expected"
        inputs.write_text("".join(f"bits[{width}]:{x}\n" for x in words))
        forms = baseline["forms"]
        def predict(word):
            vector = (word << 1) | 1
            return sum(((form & vector).bit_count() % 2) << j for j, form in enumerate(forms))
        expected.write_text("".join(f"bits[{len(forms)}]:{predict(x)}\n" for x in words))
        for ir in (args.baseline, args.candidate):
            subprocess.run([runner, f"--input_file={inputs}", f"--expected_file={expected}", ir],
                           check=True, timeout=120, stdout=subprocess.DEVNULL)
    save(args.output, {"baseline": baseline, "candidate": candidate, "raw_affine_equivalent": True,
                       "xls_execution_vectors_per_circuit": len(words)})


if __name__ == "__main__":
    main()
