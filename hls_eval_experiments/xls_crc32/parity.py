"""Transpose the CRC32 basis to independent output parities."""
import argparse
from pathlib import Path

import gepa
from .body_search import Adapter, SEED
from .run import HERE, crc, save
from .tables import verify_all
from hls_eval.eval_xls_gepa import XLSGepaConfig, XLSGepaEvaluator
from hls_eval_experiments.xls_gepa_idct.run_patch_gepa import BoundedOllama


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xls-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expression-only", action="store_true")
    parser.add_argument("--repair", type=Path, help="Start from the recorded failed loop")
    parser.add_argument("--example-expression", action="store_true", help="Provide a worked DSLX expression in the fixed loop")
    parser.add_argument("--named-inputs", action="store_true", help="Bind operands explicitly in the parity loop")
    parser.add_argument("--loop-fragment", action="store_true", help="Supply the initializer after a generated loop")
    parser.add_argument("--fragment-guidance",
                        choices=("worked", "algorithm", "interface", "algorithm-syntax", "interface-syntax"),
                        default="worked")
    args = parser.parse_args()
    if args.fragment_guidance != "worked" and not args.loop_fragment:
        parser.error("--fragment-guidance requires --loop-fragment")
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    ev = XLSGepaEvaluator(HERE/"crc32.x", args.xls_root, out/"evaluation", XLSGepaConfig(top="main"))
    base = crc(0)
    masks = [sum(1 << i for i in range(8) if (crc(1 << i) ^ base) & (1 << j)) for j in range(32)]
    for i in range(256):
        expected = base ^ sum(((mask & i).bit_count() % 2) << j for j, mask in enumerate(masks))
        if crc(i) != expected:
            raise ValueError("Incorrect parity construction")
    # The scalar control explicitly wires the 32 bits in decreasing significance.
    bits = [f"xor_reduce(message & u8:{mask})" for mask in reversed(masks)]
    manual = "fn main(message: u8) -> u32 {\n    (" + " ++ ".join(bits) + f") ^ u32:{base}\n}}\n"
    (out/"manual.x").write_text(manual)
    save(out/"manual.json", ev.evaluate(manual))
    verify_all(manual, args.xls_root, out)
    adapter = Adapter(ev, out)
    adapter.header = ("fn main(message: u8) -> u32 {\n    let masks = u8[32]:["
                      + ", ".join(f"u8:{m}" for m in masks) + f"];\n    let base = u32:{base};\n")
    model = BoundedOllama(out, "http://host.docker.internal:11434", 1)
    prompt = ("Build a 32-bit CRC from independent parities. The function already supplies "
              "message (u8), masks (u8[32]), and base (u32). Each output bit j equals base[j] XOR "
              "the parity of message AND masks[j]. Use the following DSLX pattern to pack "
              "independent single-bit flags into a word: for (j, word): (u32, u32) in "
              "u32:0..u32:32 { word ^ ((flag as u32) << j) }(base). Replace flag by "
              "the DSLX expression for parity, xor_reduce(message & masks[j]). Return only the "
              "final loop expression inside one fenced block.\n<curr_param>\n<side_info>")
    if args.expression_only or args.example_expression:
        adapter.header += "    for (j, word): (u32, u32) in u32:0..u32:32 {\n        "
        adapter.footer = "\n    }(base)\n}\n"
        prompt = ("Write just the DSLX expression for the loop body. word is a u32 accumulator, "
                  "j is a u32 bit position, masks[j] and message are u8. XOR word with the "
                  "parity of message AND masks[j] at position j. DSLX xor_reduce returns u1, "
                  "so widen it to u32 before shifting. Return only a fenced expression. "
                  "Omit declarations, return keyword, loop, and semicolon.\n<curr_param>\n<side_info>")
    if args.example_expression:
        prompt = ("Translate this DSLX expression to the names and types in the target loop. "
                  "Example: out_word ^ ((xor_reduce(input_bits & selector) as u32) << position). "
                  "Target: out_word is word, input_bits is message, selector is masks[j], "
                  "position is j. Return just the resulting expression between triple backticks. "
                  "Do not include a semicolon.\n<curr_param>\n<side_info>")
    if args.named_inputs:
        adapter.header += ("    for (position, out_word): (u32, u32) in u32:0..u32:32 {\n"
                           "        let input_bits = message;\n        let selector = masks[position];\n")
        adapter.footer = "\n    }(base)\n}\n"
        prompt = ("Complete this hardware expression using the in-scope DSLX variables: out_word:u32, "
                  "position:u32, input_bits:u8, selector:u8. Compute parity using xor_reduce on the "
                  "bitwise intersection of input_bits and selector. Cast the resulting bit to u32, "
                  "shift it left by position, and XOR into out_word. Write one line of DSLX inside "
                  "triple backticks. Supply only the result expression.\n<curr_param>\n<side_info>")
    if args.loop_fragment:
        adapter.footer = "(base)\n}\n"
        prompt = ("Build a 32-bit CRC from independent parities. The function already supplies "
                  "message (u8), masks (u8[32]), and base (u32). Each output bit j equals base[j] XOR "
                  "the parity of message AND masks[j]. Use the following DSLX pattern to pack "
                  "independent single-bit flags into a word: for (j, word): (u32, u32) in "
                  "u32:0..u32:32 { word ^ ((flag as u32) << j) }. Replace flag by "
                  "the DSLX expression for parity, xor_reduce(message & masks[j]). Return only the "
                  "loop through its closing brace inside one fenced block. The caller appends (base). "
                  "\n<curr_param>\n<side_info>")
        if args.fragment_guidance != "worked":
            instructions = ("The function supplies message:u8, masks:u8[32], and base:u32. "
                            "Return a DSLX for loop through its closing brace in one fenced block. "
                            "The caller appends the initializer (base). ")
            if args.fragment_guidance.startswith("algorithm"):
                instructions += ("For each j, take the parity of message AND masks[j], widen the "
                                 "bit, shift it into position j, and XOR it into the accumulator. ")
            else:
                instructions += ("Implement the one-byte CRC32 update. Each masks[j] selects the "
                                 "input bits contributing to output bit j. ")
            if args.fragment_guidance.endswith("-syntax"):
                instructions += ("For syntax only, a different task sums four array elements using "
                                 "for (k, acc): (u32, u32) in u32:0..u32:4 { acc + data[k] }. "
                                 "Use the variables supplied for CRC. Output the fragment only. ")
            prompt = instructions + "\n<curr_param>\n<side_info>"
    seed = SEED
    if args.repair:
        import json
        records = json.loads(args.repair.read_text())["records"]
        seed, = [body for body, record in records.items() if body != SEED and record["score"] == 0]
        if args.expression_only or args.example_expression:
            parser.error("Loop repair requires the full loop representation")
        prompt = ("Your previous DSLX for loop has the correct body, but is incomplete. "
                  "A DSLX for-expression supplies its initial accumulator after the closing brace. "
                  "For example: for (k, sum): (u32,u32) in u32:0..u32:4 { sum + k }(start). "
                  "The available initial accumulator here is named base. Return the complete "
                  "corrected expression in one fenced block. No extra text.\nPrevious loop:\n"
                  "<curr_param>\nActual compiler feedback:\n<side_info>")
    try:
        res = gepa.optimize(seed_candidate={"body":seed}, trainset=[0], valset=[0], adapter=adapter,
                            reflection_lm=model, reflection_prompt_template=prompt,
                            reflection_minibatch_size=1, max_metric_calls=6,
                            stop_callbacks=[lambda state:model.calls >= 1], skip_perfect_score=False,
                            use_merge=False, display_progress_bar=False, seed=20261206, raise_on_exception=True)
        outcome = {"selected":res.best_candidate}
    except Exception as exc:
        outcome = {"error":str(exc)}
    save(out/"model.json", {**outcome, "model_calls":model.calls, "records":adapter.records})
    for body, rec in adapter.records.items():
        if body != SEED and rec["formal_status"] == "proven_equivalent":
            target = out/"model-verification"
            target.mkdir()
            verify_all(adapter.header + body + adapter.footer, args.xls_root, target)


if __name__ == "__main__":
    main()
