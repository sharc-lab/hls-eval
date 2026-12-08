"""Compare three fixed prompts on the upstream one-byte CRC32 benchmark."""
import argparse
import json
import shutil
import zlib
from pathlib import Path

from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator
from hls_eval_experiments.xls_gepa_idct.run_patch_gepa import BoundedOllama

HERE = Path(__file__).resolve().parent


def crc(byte):
    return zlib.crc32(bytes([byte]))


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--xls-root", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    base = crc(0)
    basis = [crc(1 << i) ^ base for i in range(8)]
    for byte in range(256):
        value = base
        for i, mask in enumerate(basis):
            if byte & (1 << i):
                value ^= mask
        if value != crc(byte):
            raise ValueError(f"CRC basis mismatch at {byte}")
    constants = ", ".join(f"u32:0x{x:08x}" for x in basis)
    common = ("Return only the complete DSLX implementation of fn main(message: u8) -> u32 "
              "in a fenced block. Do not include imports, tests, or unused declarations.\n"
              "Original candidate:\n<curr_param>\nEvaluation:\n<side_info>")
    prompts = {
        "timing": "Reduce the critical path of this fixed single-byte CRC32.\n",
        "basis": (f"The checksum is affine over XOR. Start at u32:0x{base:08x} and XOR "
                  f"each constant whose corresponding input bit is set, LSB first: {constants}. "
                  "Use independent masked terms to shorten the critical path.\n"),
        "worked": (f"Use let masks = u32[8]:[{constants}]; inside main. Return a DSLX for "
                   "loop over u32:0..u32:8 with (i, acc): (u32,u32). The term to XOR "
                   "is masks[i] & -(((message as u32) >> i) & u32:1). "
                   f"Initialize the accumulator to u32:0x{base:08x}.\n"),
    }
    for name, prefix in prompts.items():
        arm = args.output / name
        ev = XLSGepaEvaluator(HERE / "crc32.x", args.xls_root, arm / "evaluation",
                              XLSGepaConfig(top="main", max_model_calls=1))
        lm = BoundedOllama(arm, "http://host.docker.internal:11434", 1)
        try:
            report = ev.run_gepa(lm, prompt=prefix + common)
        except Exception as error:
            report = {"error": str(error), "model_calls": lm.calls}
        save(arm / "summary.json", report)
        for result in sorted((arm/"evaluation"/"candidates").glob("*/result.json")):
            entry = json.loads(result.read_text())
            prefix_path = arm / entry["source_sha256"]
            shutil.copyfile(result, prefix_path.with_suffix(".json"))
            shutil.copyfile(result.parent/"candidate.x", prefix_path.with_suffix(".x"))
    check = XLSGepaEvaluator(HERE / "crc32.x", args.xls_root, args.output/"control"/"evaluation",
                             XLSGepaConfig(top="main"))
    terms = [f"(u32:0x{mask:08x} & -(((message as u32) >> u32:{i}) & u32:1))"
             for i, mask in enumerate(basis)] + [f"u32:0x{base:08x}"]
    while len(terms) > 1:
        terms = [f"({terms[i]} ^ {terms[i+1]})" if i+1 < len(terms) else terms[i]
                 for i in range(0, len(terms), 2)]
    control = "fn main(message: u8) -> u32 {\n    " + terms[0] + "\n}\n"
    (args.output/"control"/"manual.x").write_text(control)
    save(args.output/"control"/"result.json", check.evaluate(control))


if __name__ == "__main__":
    main()
