"""Bounded GEPA search over one implementation-only IDCT DSLX block."""

import argparse
import hashlib
import json
import re
import time
import urllib.request
from pathlib import Path

import gepa
from gepa.core.adapter import EvaluationBatch
from gepa.utils.stop_condition import TimeoutStopCondition

from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator


OLD_BLOCK = (
    "  let y2 = (R2 * (y4 + y5) + s32:128) >> u32:8;\n"
    "  let y4 = (R2 * (y4 - y5) + s32:128) >> u32:8;"
)
PROMPT = """Rewrite only this DSLX block in the column transform of an 8x8 IDCT.
The current block scored 0.02439; returning it unchanged cannot improve it.
Apply distributivity to move R2 inside BOTH the sum and difference:
K*(a+b) becomes K*a+K*b, and K*(a-b) becomes K*a-K*b.
Because DSLX let bindings shadow names, first save y4 and y5 into local
y4_old and y5_old bindings; use those saved values for both outputs.
Keep signed 32-bit arithmetic, the +s32:128 rounding constant, and each
>> u32:8 shift in its original position. Return only complete replacement
DSLX statements inside triple backticks, with no explanation.

Current block:
<curr_param>

Evaluation feedback:
<side_info>
"""


COLUMN_STAGE1 = (
    "  let y8 = W7 * (y4 + y5) + s32:4;\n"
    "  let y4 = (y8 + w1mw7 * y4) >> u32:3;\n"
    "  let y5 = (y8 - w1pw7 * y5) >> u32:3;"
)


def valid_patch(patch: str, outputs=("y2", "y4")) -> bool:
    """A patch can contain only a few local statements, never a new test or top."""
    lines = [line.strip() for line in patch.strip().splitlines() if line.strip()]
    return (
        2 <= len(lines) <= 8
        and len(patch) <= 900
        and all(re.fullmatch(r"let [A-Za-z_][A-Za-z_0-9]* = [^;{}#]+;", line)
                for line in lines)
        and all(sum(line.startswith(f"let {name} = ") for line in lines) == 1
                for name in outputs)
        and not re.search(r"\b(import|proc|fn|test|fail)\b", patch)
    )


class PatchAdapter:
    propose_new_texts = None

    def __init__(self, evaluator: XLSGepaEvaluator, output_dir: Path, block=OLD_BLOCK, parent=None, outputs=None):
        self.evaluator = evaluator
        self.output_dir = output_dir
        self.parent = parent
        self.original = parent if parent is not None else evaluator.editable_implementation
        self.block = block
        self.outputs = outputs or (("y4", "y5") if block == COLUMN_STAGE1 else ("y2", "y4"))
        if self.original.count(block) != 1:
            raise ValueError("Pinned IDCT does not contain exactly one target block")
        self.seen = {}

    def evaluate(self, batch, candidate, capture_traces=False):
        patch = candidate["patch"]
        if patch == self.block:
            result = self.evaluator.evaluate(self.parent)
        elif not valid_patch(patch, self.outputs):
            result = {"correctness_status": "rejected", "formal_status": "not_run",
                      "score": 0.0, "metrics": {}, "feedback": "Invalid bounded DSLX patch"}
        else:
            implementation = self.original.replace(self.block, patch, 1)
            result = self.evaluator.evaluate(implementation)
            digest = hashlib.sha256(implementation.encode()).hexdigest()
            (self.output_dir / f"candidate-{digest}.x").write_text(implementation)
        self.seen[hashlib.sha256(patch.encode()).hexdigest()] = {
            "patch": patch, "result": result
        }
        outputs = [result for _ in batch]
        return EvaluationBatch(
            outputs=outputs, scores=[result["score"] for _ in batch],
            trajectories=outputs if capture_traces else None)

    def make_reflective_dataset(self, candidate, eval_batch, components_to_update):
        return {"patch": [{"Inputs": "Only the supplied column block is editable",
                           "Generated Outputs": {"score": record["score"],
                                                 "metrics": record.get("metrics", {})},
                           "Feedback": record["feedback"]}
                          for record in eval_batch.outputs]}


class BoundedOllama:
    model = "qwen2.5-coder:3b"

    def __init__(self, output_dir: Path, url: str, max_calls: int):
        self.output_dir = output_dir
        self.url = url.rstrip("/") + "/api/chat"
        self.max_calls = max_calls
        self.calls = 0

    def __call__(self, prompt):
        if self.calls >= self.max_calls:
            raise RuntimeError("Model-call cap reached")
        self.calls += 1
        messages = [{"role": "user", "content": prompt}] if isinstance(prompt, str) else prompt
        request_json = {"model": self.model, "messages": messages, "stream": False,
                        "options": {"num_predict": 256, "temperature": 0}}
        record = {"call": self.calls, "request": request_json, "timeout_seconds": 60}
        path = self.output_dir / f"model-call-{self.calls}.json"
        path.write_text(json.dumps(record, indent=2) + "\n")
        started = time.monotonic()
        try:
            request = urllib.request.Request(
                self.url, data=json.dumps(request_json).encode(),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(request, timeout=60) as response:
                payload = json.load(response)
            record["response"] = payload.get("message", {}).get("content", "")
            record["done_reason"] = payload.get("done_reason")
            record["usage"] = {key: payload.get(key) for key in
                               ("prompt_eval_count", "eval_count", "total_duration")}
            if not record["response"] or record["done_reason"] == "length":
                raise RuntimeError("Empty or truncated Ollama response")
            return record["response"]
        except Exception as error:
            record["error"] = {"type": type(error).__name__, "message": str(error)}
            raise
        finally:
            record["elapsed_seconds"] = time.monotonic() - started
            path.write_text(json.dumps(record, indent=2) + "\n")


class ReplayResponse:
    """Deterministic manual control; no model request is made."""

    def __init__(self, output_dir: Path, response_file: Path, max_calls: int):
        self.output_dir = output_dir
        self.response_file = response_file
        self.max_calls = max_calls
        self.calls = 0

    def __call__(self, prompt):
        if self.calls >= self.max_calls:
            raise RuntimeError("Replay-call cap reached")
        self.calls += 1
        response = self.response_file.read_text()
        (self.output_dir / f"replay-call-{self.calls}.json").write_text(
            json.dumps({"kind": "manual_control_replay", "call": self.calls,
                        "response": response}, indent=2) + "\n")
        return response


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--xls-root", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--ollama-url", default="http://host.docker.internal:11434")
    parser.add_argument("--max-model-calls", type=int, default=2)
    parser.add_argument("--replay-response-file", type=Path,
                        help="Use a saved manual response without any Ollama request")
    parser.add_argument("--prompt-file", type=Path, help="Use a saved GEPA reflection prompt")
    parser.add_argument("--block", choices=("r2", "column-stage1", "row-r2", "row-stage1", "column-w3", "row-pair"), default="r2")
    parser.add_argument("--parent", type=Path, help="Start from a verified implementation while keeping the original oracle")
    args = parser.parse_args()
    if args.block != "r2" and not args.prompt_file:
        parser.error("This target requires a block-specific --prompt-file")
    block = OLD_BLOCK if args.block == "r2" else COLUMN_STAGE1
    outputs = ("y2", "y4") if args.block == "r2" else ("y4", "y5")
    if args.block == "row-r2":
        block, outputs = OLD_BLOCK.replace("y", "x"), ("x2", "x4")
    elif args.block == "row-stage1":
        block = ("  let x8 = W7 * (x4 + x5);\n"
                 "  let x4 = x8 + w1mw7 * x4;\n"
                 "  let x5 = x8 - w1pw7 * x5;")
        outputs = ("x4", "x5")
    elif args.block == "column-w3":
        block = ("  let y8 = W3 * (y6 + y7) + s32:4;\n"
                 "  let y6 = (y8 - w3mw5 * y6) >> u32:3;\n"
                 "  let y7 = (y8 - w3pw5 * y7) >> u32:3;")
        outputs = ("y6", "y7")
    elif args.block == "row-pair":
        block = ("  let x8 = W7 * (x4 + x5);\n"
                 "  let x4 = x8 + w1mw7 * x4;\n"
                 "  let x5 = x8 - w1pw7 * x5;\n"
                 "  let x8 = W3 * (x6 + x7);\n"
                 "  let x6 = x8 - w3mw5 * x6;\n"
                 "  let x7 = x8 - w3pw5 * x7;")
        outputs = ("x4", "x5", "x6", "x7")
    prompt_template = args.prompt_file.read_text() if args.prompt_file else PROMPT
    if not 1 <= args.max_model_calls <= 2:
        parser.error("max-model-calls must be 1 or 2")
    args.output_dir.mkdir(parents=True, exist_ok=False)
    evaluator = XLSGepaEvaluator(
        args.source, args.xls_root, args.output_dir / "evaluation",
        XLSGepaConfig(top="idct", max_model_calls=args.max_model_calls))
    parent = args.parent.read_text() if args.parent else None
    if parent is not None:
        check = evaluator.evaluate(parent)
        if not check["testbench_passed"] or check["formal_status"] != "proven_equivalent":
            raise ValueError("Parent failed verification against pinned original")
    adapter = PatchAdapter(evaluator, args.output_dir, block, parent, outputs)
    model = (ReplayResponse(args.output_dir, args.replay_response_file,
                            args.max_model_calls) if args.replay_response_file
             else BoundedOllama(args.output_dir, args.ollama_url,
                                args.max_model_calls))
    summary = {"kind": ("manual replay control" if args.replay_response_file
                        else "guided GEPA patch search"), "seed_patch": block,
               "source_sha256": evaluator.source_hash, "model_call_cap": args.max_model_calls,
               "prompt_template": prompt_template, "block": args.block,
               "parent_sha256": hashlib.sha256(parent.encode()).hexdigest() if parent is not None else None}
    (args.output_dir / "config.json").write_text(json.dumps(summary, indent=2) + "\n")
    try:
        result = gepa.optimize(
            seed_candidate={"patch": block}, trainset=[{"design": evaluator.source_hash}],
            valset=[{"design": evaluator.source_hash}], adapter=adapter,
            reflection_lm=model, reflection_prompt_template=prompt_template,
            reflection_minibatch_size=1, max_metric_calls=8,
            stop_callbacks=[TimeoutStopCondition(180),
                            lambda state: model.calls >= args.max_model_calls],
            skip_perfect_score=False, use_merge=False, seed=20261202,
            run_dir=str(args.output_dir / "gepa"), cache_evaluation=False,
            display_progress_bar=False, raise_on_exception=True)
        summary["best_patch"] = result.best_candidate["patch"]
        summary["best_score"] = result.val_aggregate_scores[result.best_idx]
        summary["gepa_result"] = result.to_dict()
    except Exception as error:
        summary["error"] = {"type": type(error).__name__, "message": str(error)}
    summary["model_calls"] = 0 if args.replay_response_file else model.calls
    summary["reflection_calls"] = model.calls
    summary["candidates"] = adapter.seen
    (args.output_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "gepa_result"}, indent=2))


if __name__ == "__main__":
    main()
