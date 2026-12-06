"""Test whether a model can implement CRC32 given the affine basis and typed input."""
import argparse
import hashlib
from pathlib import Path

import gepa
from gepa.core.adapter import EvaluationBatch
from .run import HERE, crc, save
from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator
from hls_eval_experiments.xls_gepa_idct.run_patch_gepa import BoundedOllama

SEED = "original serial CRC"


class Adapter:
    propose_new_texts = None

    def __init__(self, ev, directory):
        self.ev = ev
        self.directory = directory
        self.records = {}
        self.footer = "\n}\n"
        constants = ", ".join(f"u32:0x{crc(1 << i) ^ crc(0):08x}" for i in range(8))
        self.header = ("fn main(message: u8) -> u32 {\n"
                       f"    let masks = u32[8]:[{constants}];\n"
                       f"    let base = u32:0x{crc(0):08x};\n")

    def evaluate(self, batch, candidate, capture_traces=False):
        body = candidate["body"]
        if body == SEED:
            result = self.ev.evaluate()
        else:
            source = self.header + body + self.footer
            digest = hashlib.sha256(source.encode()).hexdigest()
            (self.directory / f"candidate-{digest}.x").write_text(source)
            result = self.ev.evaluate(source)
        self.records[body] = result
        return EvaluationBatch(outputs=[result]*len(batch), scores=[result["score"]]*len(batch),
                               trajectories=[result]*len(batch) if capture_traces else None)

    def make_reflective_dataset(self, candidate, eval_batch, components_to_update):
        return {"body": [{"Feedback": r["feedback"]} for r in eval_batch.outputs]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--xls-root", type=Path, required=True)
    parser.add_argument("--repair-from", type=Path, help="One follow-up on the recorded failed example")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    templates = {
        "algorithm": "Implement a DSLX for loop that XORs base with masks[i] for each set bit i of message, LSB first.",
        "example": ("Adapt this DSLX pattern. To OR terms over four entries starting from zero, write:\n"
                    "for (i, acc): (u32, u32) in u32:0..u32:4 { acc | table[i] }(u32:0)\n"
                    "For CRC use eight entries, XOR, initial base. Gate each masks[i] by input bit i. "
                    "Use if (((message as u32) >> i) & u32:1) == u32:1 { masks[i] } else { u32:0 }."),
    }
    if args.repair_from:
        import json
        previous = json.loads(args.repair_from.read_text())
        failed, = [(body, rec) for body, rec in previous["candidates"].items() if body != SEED]
        body, record = failed
        if record["score"] != 0:
            raise ValueError("Expected a failed candidate")
        templates = {"repair": ("Repair this proposal. CRC is linear over XOR. Your previous "
                                 "loop incorrectly combined the terms with bitwise OR. "
                                 "Correct the operator. Preserve the valid loop and types.\n"
                                 + body + "\nActual evaluator output:\n" + record["feedback"])}
    for name, hint in templates.items():
        arm = args.output / name
        ev = XLSGepaEvaluator(HERE/"crc32.x", args.xls_root, arm/"evaluation", XLSGepaConfig(top="main"))
        adapter = Adapter(ev, arm)
        lm = BoundedOllama(arm, "http://host.docker.internal:11434", 1)
        prompt = (hint + "\nThe enclosing function already defines message:u8, masks:u32[8], and base:u32. "
                  "Return only the expression that computes the answer inside a single fenced block. "
                  "Do not redeclare inputs or the function.\nCurrent: <curr_param>\n<side_info>")
        try:
            result = gepa.optimize(seed_candidate={"body": SEED}, trainset=[0], valset=[0],
                                   adapter=adapter, reflection_lm=lm, reflection_prompt_template=prompt,
                                   reflection_minibatch_size=1, max_metric_calls=6,
                                   stop_callbacks=[lambda state: lm.calls >= 1], skip_perfect_score=False,
                                   use_merge=False, display_progress_bar=False, seed=20261206, raise_on_exception=True)
            outcome = {"selected": result.best_candidate}
        except Exception as error:
            outcome = {"error": str(error)}
        save(arm/"results.json", {**outcome, "calls":lm.calls, "header":adapter.header,
                                  "candidates":adapter.records})


if __name__ == "__main__":
    main()
