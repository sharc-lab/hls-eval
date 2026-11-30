# Licensing and source attribution

The repository root `LICENSE` contains GNU AGPL version 3. The project
maintainers describe this as the default for HLS-Eval's own framework, data,
results, and figures in [issue #7](https://github.com/sharc-lab/hls-eval/issues/7).
Imported benchmark designs may retain distinct upstream terms and notices;
the root license does not replace those notices.

## Verified XLS imports

The following copied DSLX designs include an Apache License 2.0 header from
the XLS authors. Their local provenance records identify the pinned
HLSFactory source commit, path, and SHA-256 of the imported file:

| Design | Local source | Provenance |
| --- | --- | --- |
| IDCT Chen | `hls_eval_data/xls/idct_chen/idct_chen.x` | `hls_eval_data/xls/idct_chen/PROVENANCE.json` |
| Adler32 | `hls_eval_data/xls/adler32/adler32.x` | `hls_eval_data/xls/adler32/PROVENANCE.json` |
| Prefix sum | `hls_eval_data/xls/prefix_sum/prefix_sum.x` | `hls_eval_data/xls/prefix_sum/README.md` |

The [Apache License 2.0 text](licensing/Apache-2.0.txt) is included in this
repository. Keep the original source headers when copying or modifying these
designs. The [XLS attribution record](licensing/README.md) links each pinned
source and records its Git-blob checksum.

## Attribution work still needed

The other design families under `hls_eval_data/` (`c2hlsc`, `chstone`,
`flowgnn`, `gnnbuilder`, `hls_polybench__fixed__small`, `machsuite`,
`polybench`, `pp4fpga`, and `rosetta`) and `hls_eval_data_accel/`
(`athena_crypto`, `hls_polybench__fixed__small`, `llm4pqc_benchmarks`,
`rodinia_clean`, `rodinia_clean_float`, and `stream_hls`) do not yet have a
complete per-design license and attribution inventory here. Their upstream
repositories, versions, notices, and any required license copies need
verification by the maintainers before issue #7 can be considered fully
resolved. This document does not assign a license to any design whose terms
have not been verified.
