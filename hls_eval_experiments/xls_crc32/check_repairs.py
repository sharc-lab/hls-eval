"""Replay three explicit DSLX syntax repairs against the pinned reference."""
import argparse
import json
from pathlib import Path

from .run import HERE, save
from .tables import verify_all
from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("tables", "parity", "xls-root", "output"):
        parser.add_argument("--" + flag, required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    fixes = [
        ("width-4", args.tables/"width-4", "let result = t0[low_nibble] ^ t4[high_nibble];",
         "t0[low_nibble] ^ t4[high_nibble]"),
        ("width-8", args.tables/"width-8", "return t0[message];", "t0[message]"),
        ("parity", args.parity, "\n}\n}\n", "\n}(base)\n}\n"),
    ]
    for name, directory, old, new in fixes:
        original, = directory.glob("candidate-*.x")
        source = original.read_text()
        if source.count(old) != 1:
            raise ValueError(f"Expected one edit in {original.name}")
        arm = args.output / name
        ev = XLSGepaEvaluator(HERE/"crc32.x", args.xls_root, arm/"evaluation", XLSGepaConfig(top="main"))
        before = ev.evaluate(source)
        revised = source.replace(old, new)
        after = ev.evaluate(revised)
        (arm/"repaired.x").write_text(revised)
        save(arm/"result.json", {"before":before, "after":after, "remove":old, "insert":new})
        if after["formal_status"] == "proven_equivalent":
            verify_all(revised, args.xls_root, arm)


if __name__ == "__main__":
    main()
