"""Make one capped IDCT edit request, then evaluate a usable response."""

import argparse
import hashlib
import json
import time
import urllib.request
from pathlib import Path

from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator


OLD = "  let x8 = W7 * (x4 + x5);"
PROMPT = (
    "For the pinned XLS DSLX 8x8 IDCT, suggest one small equivalent implementation "
    "edit to this exact line: `let x8 = W7 * (x4 + x5);`. Preserve s32 "
    "fixed-width behavior. Reply only as JSON with keys old and new, each a "
    "complete DSLX line. Keep old exactly as shown. No explanation."
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--xls-root", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--url", default="http://host.docker.internal:11434/api/chat")
    parser.add_argument("--model", default="qwen2.5-coder:3b")
    parser.add_argument("--prompt", default=PROMPT)
    parser.add_argument("--num-predict", type=int, default=256)
    parser.add_argument("--timeout-seconds", type=int, default=120)
    parser.add_argument("--replay", action="store_true",
                        help="Evaluate the saved response without a model call")
    args = parser.parse_args()
    if not 1 <= args.num_predict <= 256 or not 1 <= args.timeout_seconds <= 120:
        parser.error("num-predict and timeout-seconds must be positive and within 256 tokens / 120 seconds")
    if args.replay:
        if not (args.output_dir / "model-record.json").is_file():
            parser.error("--replay requires an existing model-record.json")
    else:
        args.output_dir.mkdir(parents=True, exist_ok=False)
    settings = {"model": args.model, "stream": False, "options": {"num_predict": args.num_predict,
                 "temperature": 0}, "messages": [{"role": "user", "content": args.prompt}]}
    record = {"prompt": args.prompt, "settings": settings, "request_timeout_seconds": args.timeout_seconds,
              "source_sha256": hashlib.sha256(args.source.read_bytes()).hexdigest()}
    output = args.output_dir / "model-record.json"
    if args.replay:
        record = json.loads(output.read_text())
    else:
        output.write_text(json.dumps(record, indent=2) + "\n")
        started = time.monotonic()
        try:
            request = urllib.request.Request(args.url, data=json.dumps(settings).encode(),
                                             headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(request, timeout=args.timeout_seconds) as response:
                payload = json.load(response)
            record["response"] = payload.get("message", {}).get("content", "")
            record["done_reason"] = payload.get("done_reason")
            record["usage"] = {key: payload.get(key) for key in
                               ("prompt_eval_count", "eval_count", "total_duration")}
        except Exception as error:
            record["error"] = {"type": type(error).__name__, "message": str(error)}
        finally:
            record["elapsed_seconds"] = time.monotonic() - started
        output.write_text(json.dumps(record, indent=2) + "\n")
    if "error" in record:
        print(json.dumps(record["error"]))
        return
    try:
        response_text = record["response"].strip()
        if response_text.startswith("```json") and response_text.endswith("```"):
            response_text = response_text[7:-3].strip()
        proposal = json.loads(response_text)
        old, new = proposal["old"].strip(), proposal["new"].strip()
        if old != OLD.strip() or not new.startswith("let x8 = ") or not new.endswith(";"):
            raise ValueError("Response did not contain the requested exact DSLX line edit")
        if new == old:
            raise ValueError("Model returned the original line unchanged; no candidate edit")
        evaluator = XLSGepaEvaluator(args.source, args.xls_root, args.output_dir / "evaluation",
                                      XLSGepaConfig(top="idct"))
        implementation = evaluator.editable_implementation
        if implementation.count(OLD) != 1:
            raise ValueError("Pinned implementation does not contain exactly one target line")
        candidate = implementation.replace(OLD, "  " + new, 1)
        (args.output_dir / "generated-candidate.x").write_text(candidate)
        result = evaluator.evaluate(candidate)
        (args.output_dir / "candidate-result.json").write_text(
            json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2))
        record.pop("parse_error", None)
        output.write_text(json.dumps(record, indent=2) + "\n")
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as error:
        record["parse_error"] = {"type": type(error).__name__, "message": str(error)}
        output.write_text(json.dumps(record, indent=2) + "\n")
        print(json.dumps(record["parse_error"]))


if __name__ == "__main__":
    main()
