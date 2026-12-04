# W41 command accounting — actual results

Campaign proc_6428847748e9, run 2026-12-04T14:52:25Z–15:52Z UTC (recorded 2026-12-05T01:12–01:52 local AEST; the local window was initially mislabeled as UTC — corrected 2026-12-05, W42 flagged it) on the freeze commit
`d1a857431bd6b21e705736aba24bbe6c7f56f8ea` (release-candidate base
`6ac87462…`; the only post-5174225 source delta is `deploy/broker.py`).
Execution parameters exactly as frozen: `--locked --offline`,
`CARGO_BUILD_JOBS=1`, `CARGO_INCREMENTAL=0`, private 0700 `TMPDIR`,
per-lane argv/exit/count/duration recording. Raw evidence in
`w41-run/` (argv, logs, summary.tsv, `B1_LEDGER_TEST_EXE` hash,
W1 v3 preimage).

## Actual results versus the frozen expected inventory

| Lane | argv (frozen, verbatim) | Expected · P/F/I | Actual exit · P/F/I |
|---|---|---|---|
| R01 ledger | `cargo test … -p foundry-ledger --test b1_product_atomic --test b1_product_results --test b1_scope --test b1_service_authority` | 0 · 15/6/4/4 | **0 · 15/0/0, 6/0/0, 4/0/0, 4/0/0** |
| R01 line (default) | `cargo test … -p foundry-line --test b1_product_restore --test b1_service_review` | 0 · 14/9 | **0 · 14/0/0, 9/0/0** |
| R01 line (p2) | `cargo test … -p foundry-line --features p2-test-support --test b1_product_results --test b1_product_result_processes -- --test-threads=1` | 0 · 34/10 | **0 · 34/0/0, 10/0/0** (1338 s, B1_LEDGER_TEST_EXE `0e65ff5e…` supplied) |
| R01 serve | `cargo test … -p foundry-serve --features p2-test-support --test b1_auth_http --test b1_scope_http --test review_hold_http` | 0 · 3/1/3 | **0 · 3/0/0, 1/0/0, 3/0/0** |
| B1_LEDGER_TEST_EXE prep | `cargo test … -p foundry-ledger --lib --no-run --message-format=json` | 0 · n/a | **0 · n/a** (executable `foundry_ledger-4c998367f41e2398`, sha256 `0e65ff5e701f4a2a…`) |
| R02 pack bytes | `git diff --exit-code 9712407… HEAD -- skills/bmad-review-full/v1 skills/plain-cr-review/v1 crates/foundry-pack/tests/fixtures/golden_trace_v1.json` | 0 · n/a | **0 · n/a** (empty diff) |
| R02 golden executor | `cargo test … -p foundry-pack --test golden_executor` | 0 · 8 | **0 · 8/0/0** |
| R02 legacy receipt | same invocation as R01 line (p2) | same parent | **0 · 10/0/0 process target** (recorded with its parent, once) |
| R02 genuine v3 open (OFF) | `cargo test … -p foundry-ledger --no-default-features --test b2_w1_product_open` | 0 · 3 | **0 · 3/0/0** (preimage retained) |
| R02 fixed-pack hold (OFF) | `cargo test … -p foundry --no-default-features --features p2-test-support --test b2_w1_runtime r1_resume_… -- --exact` | 0 · 1 | **0 · 1/0/0** (19 filtered) |
| **R02 existing v3 under ON** | `cargo test … -p foundry --features product-pack-pins,p2-test-support --test b2_w1_runtime product_pin::feature_on_genuine_v3_resumes_accepted_fixed_pack_hold -- --exact` | 0 · 1 | **101 · 0 tests run — compile failure** (see below) |
| R02 selected-pack CLI | `cargo test … -p foundry --features product-pack-pins --test selected_review_cli` | 0 · 1 | **0 · 1/0/0** |
| R02 B1 CLI pins OFF | `cargo test … -p foundry --no-default-features --test b1_scope_cli real_scope_… -- --exact` | 0 · 1 | **0 · 1/0/0** (4 filtered) |
| M9 1 | `cargo test … -p foundry-pack --test plain_pack` | 0 · 1 | **0 · 1/0/0** |
| M9 2 | `cargo test … -p foundry-line --test die_executor --test review_host_live --test review_evidence` | 0 · 12/56/1 | **0 · 12/0/0, 56/0/0, 1/0/0** |
| M9 3 | `cargo test … -p foundry-harness-cli` | 0 · 17 | **0 · 17/0/0** |
| M9 4 | `cargo test … -p foundry-exec -p foundry-workflow -p foundry-orch` | 0 · 268 | **0 · 268/0/0** across all targets |
| M9 5 | `docker compose -f deploy/compose.yaml config` with `FOUNDRY_W3_IMAGE`/`FOUNDRY_W3_SOCKET` | 0 · n/a | **0 · n/a** (rendered) |
| M9 6 | `python3 scripts/check-deploy.py` | 2 predicted as written | **2** (argparse usage: `--image`, `--socket` required) — interface gap as recorded |
| M9 7 | `cargo test … -p foundry-watch --test t56w_docker_mandatory` | NOT-RUN | **NOT-RUN** (original fixed-name Docker command preserved; owned-resource substitute evidence is W31/W32/W33) |

Aggregate: 472 passed, 0 failed, 0 ignored across every compiled lane
(R01 103, R02 additional 14, M9 commands 1–4 355, with the shared R02
receipt target counted once under R01; the originally reported 429 was
an addition error, corrected 2026-12-05 after the W42 recount).
One lane (R02 existing v3 under ON) failed to compile.

## The single failing lane — R02 existing v3 under ON

Exit 101, zero tests run. The failure is a compile failure in the
test-inclusion path, not in the product binary:

- `crates/foundry/tests/b2_w1_runtime.rs:2–4` embeds the whole binary
  source via `#[path = "../src/main.rs"] mod application;`.
- `crates/foundry/src/main.rs:41–42` declares
  `#[cfg(feature = "product-pack-pins")] mod selected_review;`, and the
  isolation/dispatch module is likewise feature-gated.
- Under `product-pack-pins,p2-test-support` both modules compile inside
  the test include, and their cross-module `crate::` paths
  (`src/isolation/dispatch.rs:4 use crate::selected_review::…` and
  `src/selected_review.rs:470 crate::isolation::dispatch::inspector_host`)
  resolve against the test-crate root, where neither module exists:
  E0432 at `dispatch.rs:4`, E0433 at `selected_review.rs:470`.
- Under pins OFF the gated modules are not compiled and the same test
  target builds and passes; under pins ON alone
  (`selected_review_cli`) the product binary compiles the gated modules
  at their real crate root and passes.

`git diff 5174225 HEAD -- crates/` is empty, so this failure is
pre-existing in the inspected source revision and is not introduced by
the W23/W33 acceptance chain. The product binary itself compiles and
passes under both feature combinations. The frozen argv therefore
cannot produce the expected `1/0/0` on this candidate: a genuine W41
recorded gap for W42 adjudication — the "feature_on_genuine_v3_resumes
_accepted_fixed_pack_hold" assertion is unexercised by this exact
invocation on the candidate.
