# Licensing and source attribution

The repository root `LICENSE` contains GNU AGPL version 3. The project
maintainers describe this as the default for HLS-Eval's own framework, data,
results, and figures in [issue #7](https://github.com/sharc-lab/hls-eval/issues/7).
Imported benchmark designs may retain distinct upstream terms and notices;
the root license does not replace those notices.

## Verified XLS imports

The following copied DSLX designs include an Apache License 2.0 header from
the XLS authors. Their `PROVENANCE.json` files record the exact HLSFactory
source commit, path, and SHA-256 of the imported file:

| Design | Local source | Provenance |
| --- | --- | --- |
| IDCT Chen | `hls_eval_data/xls/idct_chen/idct_chen.x` | `hls_eval_data/xls/idct_chen/PROVENANCE.json` |
| Adler32 | `hls_eval_data/xls/adler32/adler32.x` | `hls_eval_data/xls/adler32/PROVENANCE.json` |

Apache License 2.0 is available at
<https://www.apache.org/licenses/LICENSE-2.0>. Keep the original source
headers when copying or modifying these designs.

## Attribution work still needed

The remaining design families under `hls_eval_data/` and
`hls_eval_data_accel/` do not yet have a complete per-design license and
attribution inventory here. Their upstream repositories, versions, notices,
and any required license copies need verification by the maintainers before
issue #7 can be considered fully resolved. This document does not assign a
license to any design whose terms have not been verified.
