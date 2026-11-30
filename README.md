# HLS-Eval

![Proposed HLS-Eval mark](assets/hls-eval-mark.svg)

HLS-Eval is a benchmark and evaluation framework for LLMs on high-level synthesis (HLS) design tasks, including HLS code generation and HLS code editing. It provides a comprehensive benchmark set of HLS designs with natural language descriptions, testbenches, and reference HLS implementations. HLS-Eval also includes an evaluation framework that can run evaluations across tasks and models in a parallel and efficient manner. The framework is implemented in Python and can be easily extended to support new tasks, benchmark designs, models, and inference methods.

## Install

Using uv:

```bash
uv add git+https://github.com/sharc-lab/hls-eval.git
```

Using pip:

```bash
pip install git+https://github.com/sharc-lab/hls-eval.git
```

If cloning the repository:

```bash
git clone git@github.com:sharc-lab/hls-eval.git
cd hls-eval
uv sync
```

## Project map

| Path | Purpose |
| --- | --- |
| `hls_eval/` | Benchmark loading, prompts, model adapters, and evaluators. |
| `hls_eval_data/` and `hls_eval_data_accel/` | Benchmark designs and their inputs. |
| `hls_eval_experiments/` | Experiment entry points, saved analyses, and plots. |
| `tests/` | Framework checks. |
| `leaderboard/` | Static view of archived aggregate results. |

## Reproduce and extend experiments

The experiment folders contain their own `exp.py` entry point and `analyze.py`
script. For example, the fixed-point zero-shot editing experiment is in
`hls_eval_experiments/hls_edit_zero_shot__fpx/`. Its `exp.py` specifies the
model list, benchmark sets, sampling count, prompt, and output directory.
It requires Vitis HLS and a Together API key in a local `.env` file. The
script reads the key as `TOGETHER_API_KEY`. Running it makes paid model calls
and needs the licensed synthesis tool. Check those settings before running:

```bash
uv run python hls_eval_experiments/hls_edit_zero_shot__fpx/exp.py
```

The matching `analyze.py` reads `output_data_backup/`, not the live
`output_data/` directory. Copy or select the run artifacts you intend to
analyze, then run it to produce `data/pass_rates.csv` and figures. For
existing committed results, inspect the saved CSV without rerunning models.
The static leaderboard can then be regenerated with
`node leaderboard/generate.js`; see [its data notes](leaderboard/README.md).

For a custom Vitis design, use a benchmark directory containing a nonempty
`top.txt`, exactly one `_tb` testbench source, `kernel_description.md`,
`hls_eval_config.toml`, and the kernel sources. The loader is
`hls_eval.data.BenchmarkCase`; `tests/test_design_for_tools/` is a small
example. Add the directory to the set selected in an experiment's `exp.py`,
then choose a model and evaluator there. For a new task, add a prompt in
`hls_eval/prompts.py` and use it with the appropriate evaluator in an
experiment script. Run the relevant tests before launching a full study.

## Licensing

See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES) for
benchmark sources and licenses. The branding mark above is a proposal for
[issue #4](https://github.com/sharc-lab/hls-eval/issues/4), pending maintainer
review.

## Benchmark contracts

Version 2 Vitis results record `benchmark_contract_version = 2`. The revised
fixtures include numerical and output-contract changes. Compare scores within
the same contract version and scored design cohort. A case's `[comparison]`
table selects its trusted self-checking testbench or complete reference-output
comparison. An undeclared policy leaves functional correctness unverified.

The version 2 zero-shot editing task accepts the edited kernel implementation
under its original filename. Preserve the public signature and put fixed-point
conversions inside the kernel. The original headers, testbench and input data
are used for grading. The evaluator also reads legacy three-file responses
and takes only the implementation from them.

## Citation

This work was presented at the ICLAD 2025 conference. If you use HLS-Eval in your research, please cite the following paper:

```text
S. Abi-Karam and C. Hao, "HLS-Eval: A Benchmark and Framework for Evaluating LLMs on High-Level Synthesis Design Tasks," 2025 IEEE International Conference on LLM-Aided Design (ICLAD), Stanford, CA, USA, 2025, pp. 219-226, doi: 10.1109/ICLAD65226.2025.00021.
```

```bibtex
@inproceedings{hlseval,
  author={Abi-Karam, Stefan and Hao, Cong},
  booktitle={2025 IEEE International Conference on LLM-Aided Design (ICLAD)}, 
  title={HLS-Eval: A Benchmark and Framework for Evaluating LLMs on High-Level Synthesis Design Tasks}, 
  year={2025},
  doi={10.1109/ICLAD65226.2025.00021}}
```
