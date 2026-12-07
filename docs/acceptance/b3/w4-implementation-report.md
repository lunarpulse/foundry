# B3 W4 read-only retrospective

## Assertions frozen before implementation and execution

| Row | Initial state | Assertions |
| --- | --- | --- |
| L01 | NOT-RUN | The authenticated product route returns three terminal authorized producers, two collected/evaluated and one uncertain with unavailable evaluation. Independently aggregate typed attempts first. Five calls, four deliveries, 12498 µUSD confirmed (4976 + 5083 + 2439), zero held. The settled undelivered call contributes 2439. Distinct keys with verified equal task/base/pack and patch yield two producers. Two finalized results and one completed human approval yield [1,2]. Compare full bytes, digest, operands and denominator after reopening. |
| L02 | NOT-RUN | An additional NULL actual with 128 held leaves confirmed spend unchanged, adds one uncertain call and yields null final pack cost. Exclude a visible active producer and its spend. Return zero eligible runs in the empty window and null approval rate at zero denominator. Separate packs and different tasks with the same patch. Verify inclusive from, exclusive to, exactly 31 days and exactly 1000 eligible keys, reject either overflow without partial totals. Joins cannot multiply spend. Reopen at fixed bounds and compare typed census, exclusions, separate cohorts and nulls. |
| L03 | NOT-RUN | Repeated identical queries return byte-identical reports and hashes. Race a decision commit against a read and require one of the two exact snapshots. Visible change changes digest. Reject forbidden source, lost ReadArtifact, unknown queries/filters, cursor and SQL without partial disclosure. Hidden orders cannot affect any output or overflow threshold. Compare all logical rows including policy, grants, limits, receipts and evaluations and frozen evidence manifests across supported and rejected reads. Zero writes, sends or decisions by reads. Repeat after reopen, revocation and actual settlement, with exactly one digest transition per visible change. |

## Measured outcomes

**W4 implementation result. L01, L02 and L03 each passed one top-level selector, with zero failures or ignored tests.** The full W4 target ran from 09:54:38 to 10:03:53 UTC on 2026-12-07, exit 0. The original NOT-RUN entries above preserve the assertions recorded before implementation.

| Row and subcase | Status | Final observation |
| --- | --- | --- |
| L01 census and accounting | PASS | Three eligible runs, two collected/evaluated, one uncertain with null collection snapshot, unavailable review and unavailable decision. Five typed calls, four delivered. Order A contributed 4976, B 5083 and C 2439 µUSD. C had zero deliveries. Confirmed and final cost both equaled 12498, with zero held. |
| L01 cohorts and human decision | PASS | Two distinct operation keys supplied patch `0f814fe1d98112eddcecef676c8202038c2b45564dede044fe5921e1bf093217` for the same verified task, base and pack. The decision binding table had one row and the result binding table had two. Both report denominators were 2 and both rates were `[1,2]`. |
| L01 replay and input digest | PASS | Reopening reproduced the complete 2376-byte response. A separate census over typed attempts and the two W3 GET records reproduced all 6155 bytes of the canonical operands and SHA-256 `2e71ba69d1d586a5e23990ad63cc113b208f9e57119d332c828d46b76fca2ec7`. |
| L02 exposure and exclusion | PASS | The new terminal producer had one uncertain attempt, actual NULL, reserved 128 and delivered 0. Four terminal runs gave six calls, four deliveries, 12498 known, 128 held, one uncertain call, null final pack cost and approval `[1,2]`. One active producer with 97 settled was excluded. The control join of terminal attempts to all producer events summed to 35055. The report retained 12498. |
| L02 membership and cohorts | PASS | The 1 ns window starting at the exposed reservation included that producer. The adjacent window ending at its reservation was empty. Both had denominator 0 and null rate. Exactly 31 days succeeded and an additional nanosecond returned HTTP 422. With the two extra collected specimens, the report had six eligible runs, one active exclusion and two packs. Original-pack task samples were 2 and 1 for the same patch. The other pack had a sample of 1. Its pack filter excluded the original active producer. Reopen reproduced the full 4612 bytes, including nulls. |
| L02 cardinality and L03 hidden threshold | PASS | Exactly 1000 matching terminal keys returned 1000 run entries. The 1001st yielded only HTTP 422 and `{"error":"query_limit"}`. Revoking access to that source left the other source’s one-run report equal to its original value. |
| L03 snapshot and settlement | PASS | Repetition and reopen preserved exact bytes. In the full run the racing GET equaled the 2615-byte pre-decision response. A separate witnessed L03 run returned the exact post-decision response in its race. The authorized human commit changed approval from `[0,2]` to `[1,2]`. Settling the 128 hold at 77 changed confirmed spend to 12575 and held to 0. Each change produced a different input digest stable on reread. |
| L03 authorization, errors and custody | PASS | An enabled ReadArtifact-only grant produced the same report as the fixture owner. The authorized empty source returned the independently hashed empty input. Unknown sources and the revoked second-source grant returned the same 404 body. The second source had one run at 119 when granted. Invalid accounting there yielded 409 for that source while the first report remained byte-identical. Invalid session returned 401. Unknown query/filter, cursor, SQL parameter or body, duplicate query ID and malformed escapes returned only the 400 error. Relocating the pinned file yielded 503, preserved its hash and left its path absent. Restoring it reproduced the original bytes. |
| L03 side effects | PASS | Supported and rejected GETs preserved the quiescent database bytes, all application rows and file manifests. The race added one decision binding from the deliberate approval action, with unchanged checked accounting, policy, evaluation and result rows and file manifests. The Linux witness observed its one positive control and zero intercepted socket operations during GETs. |

The private evidence root is `/home/cosmo/.hermes/cache/scratch/b3-w4-dPIMoDHA`. Its `final/` directory contains the original response bytes, SHA-256 index, canonical operands, independent audit, command logs and exit records. The independent audit checked the exhaustive response field tree, canonical UTF-8 encoding, sorted unique run keys, pack totals and distinct producer counts. It also hashed the actual operand bytes and compared the race artifact against both complete snapshots. [Artifact index](/home/cosmo/.hermes/cache/scratch/b3-w4-dPIMoDHA/final/artifact-index.json) · [Independent audit](/home/cosmo/.hermes/cache/scratch/b3-w4-dPIMoDHA/final/audit.py)

| Full-run L03 state | SHA-256 of canonical authorized inputs |
| --- | --- |
| Pre-decision and racing read | `c93b2aad01eeacb6f292c0c9b95837d5b62a37a9c05ff0c808df55ee125c40bd` |
| Post-decision | `cd3309636209325d73a7d2c38f7a95017bad475cd82a86836cda05345339678a` |
| After settlement | `75a23c5110840e81aab96e4ef4b380a4a532c780b8748c8c56013651abd28da3` |

## Verification totals

| Final command | Passed | Failed | Ignored | Filtered | UTC start → end |
| --- | ---: | ---: | ---: | ---: | --- |
| L01 exact operand control | 1 | 0 | 0 | 2 | 09:54:13Z → 09:54:38Z |
| b3_retrospective | 3 | 0 | 0 | 0 | 09:54:38Z → 10:03:53Z |
| E02 exact scope control | 1 | 0 | 0 | 3 | 10:03:53Z → 10:05:19Z |
| b3_evaluation | 4 | 0 | 0 | 0 | 10:05:19Z → 10:10:31Z |
| b3_budget | 8 | 0 | 0 | 0 | 10:10:31Z → 10:17:12Z |
| b3_storage | 1 | 0 | 0 | 0 | 10:17:12Z → 10:18:43Z |

The four complete targets passed **16/16** distinct top-level tests. The two additional exact controls passed **2/2** repeat invocations. The L03 witness subprocess is part of its parent selector. The four-target total counts it once. The genuine v3 preimage SHA-256 was `2ea31decdbb19bf6ae939554dccf5eaefb7f3a9a5723dae6187f2b2b5b5888a5`. Comparison against the base yielded an empty diff for the protected contract, Cargo manifests and lockfile, deployment files, historical W1–W4 acceptance trees and original fixture pack. [Executable hashes](/home/cosmo/.hermes/cache/scratch/b3-w4-dPIMoDHA/final/executables.sha256) · [Candidate source hashes](/home/cosmo/.hermes/cache/scratch/b3-w4-dPIMoDHA/final/candidate-sources.sha256)

**Outside these measurements.** Independent W4 adjudication and the W5 integrated deployment lane are NOT-RUN here. The scope of prior acceptance is unchanged.

## Measurement boundary

The fixtures use a fresh private schema-5 ProductStore, authenticated Axum requests through the product router, retained local Git changes, the selected pack host, the production finalizer and a completed human approval through the regular approval endpoint. The local fixture stage executor inspects the Git blob. The fixture supplies model settlements and delivery acknowledgements directly to the controller. These runs measure ledger accounting and the product read surface. Live provider billing and broker delivery are outside this measurement.

The 1,001-key fixture uses normal product admission, task and pack authorization, producer reservation and terminalization. For its 1,000 additional none/0 producers the fixture directly inserts the consumed execution triple. Its cap measurement exercises the real query and all per-order scope checks. Engine consumption is exercised through the regular adapter for the paid specimens. The second source is a separately configured generation on the same repository, with a distinct ReadArtifact grant.

The exposure specimen uses a fourth terminal producer with a 128 µUSD grant hold. This preserves the fixed reservation terms of the three calibration producers.

Each quiescent read compares the logical rows of every application table, the SQLite file bytes and the evidence manifest. The manifest includes the fixture artifacts and selected pack, retained historical hash manifests and image IDs, the W23 candidate inputs, the W33 run-5 evidence, the frozen contract and the deployed broker source. The decision race has one deliberate writer. The test separately records the race response, compares the money and policy rows across that decision and checks the number of new human decision bindings.

## Changed-file inventory

| Files | Purpose |
| --- | --- |
| `crates/foundry-ledger/src/product.rs`, `product/b3.rs`, `product/b3/retrospective.rs` | Narrow read capability, exact v5 custody and schema checks, scoped snapshot query, typed attempt inputs, canonical digest and grouped response. Paths beginning with `product/` here and below are relative to `crates/foundry-ledger/src/`. |
| `product/b3/evaluation.rs`, `product/code_change.rs`, `product/code_change/model.rs` | Share W3 scoped chain and evaluation verification, accounting, producer decoding and consumed-run validation with the reader. |
| `crates/foundry-serve/src/{auth_http,http,legacy_b3}.rs` | Capture read capability when mounting the v5 product router, reuse the fixed wire grammar and return canonical JSON or opaque errors. |
| `crates/foundry/tests/b3_retrospective.rs`, `crates/foundry/tests/support/b3/read_socket_witness.c` | Three row selectors, independent operands, private evidence and a Linux socket observation fixture. |
| `docs/acceptance/b3/w4-implementation-report.md` | Frozen assertions and measurements. |
| `graphify-out/{GRAPH_REPORT.md,graph.json}` | AST refresh completed with 9103 nodes, 22018 edges and 502 communities. Graphify reported one SQL file without extracted nodes because the optional tree_sitter_sql parser is unavailable. |

## Reproduction

The starting branch was `w3-integration` at `6b598623`. Run in that worktree with the accepted W2 private target and genuine v3 preimage available. The retained `final/verify.sh` runs the final commands serially and records UTC start/end times, logs and exit codes.

```bash
cd /home/cosmo/worktrees/foundry-w3-integration
umask 077
export TMPDIR=/home/cosmo/.hermes/cache/scratch/b3-w3/tmp
export CARGO_BUILD_JOBS=1 CARGO_INCREMENTAL=0 CARGO_NET_OFFLINE=true
export CARGO_PROFILE_TEST_DEBUG=0 CARGO_PROFILE_DEV_DEBUG=0
export CARGO_TARGET_DIR=/home/cosmo/.hermes/cache/scratch/b3-w2-Ucqq6smm/target
export W1_V3_PREIMAGE=/home/cosmo/.hermes/cache/scratch/b3-w2-Ucqq6smm/evidence/final-v3.sqlite
RUSTFMT=/home/cosmo/.hermes/cache/scratch/b3-w3/fmt.py cargo fmt -p foundry
git diff --check

cargo test --locked --offline -j 1 -p foundry --features product-pack-pins,p2-test-support --test b3_retrospective l01 -- --exact --test-threads=1 --nocapture
cargo test --locked --offline -j 1 -p foundry --features product-pack-pins,p2-test-support --test b3_retrospective -- --test-threads=1 --nocapture
cargo test --locked --offline -j 1 -p foundry --features product-pack-pins,p2-test-support --test b3_evaluation e02 -- --exact --test-threads=1
cargo test --locked --offline -j 1 -p foundry --features product-pack-pins,p2-test-support --test b3_evaluation -- --test-threads=1
cargo test --locked --offline -j 1 -p foundry --features product-pack-pins,p2-test-support --test b3_budget -- --test-threads=1
cargo test --locked --offline -j 1 -p foundry --features product-pack-pins,p2-test-support --test b3_storage -- --test-threads=1
python3 /home/cosmo/.hermes/cache/scratch/b3-w4-dPIMoDHA/final/audit.py
graphify update .
git diff --check
```

During development, exact L01, L02 and L03 selections used the same Cargo command as the first lane, substituting the respective selector. The first complete W4 run passed L01 and L03. L02 stopped while selecting an alternate test pack because the fixture lens lacked its required final LF. The corrected fixture copies the frozen pack with the existing lens-variant helper. Its exact L02 run passed, including both key-cap boundaries. In a subsequent complete run L02 and L03 passed and the new L01 independent operand reader held a SQLite cursor across a fixture writer reopen. The test received SQLITE_BUSY. The corrected reader finishes its typed census before requesting the two evaluations. Its exact selector then reproduced the digest. A verification run was interrupted to carry the completed L01 approval into L02 and explicitly assert the unchanged rate. The final command block includes that assertion. A scratch `strace` capability probe against `/usr/bin/true` was denied by the sandbox. The Linux test instead observes process-local libc socket operations with a preload witness.

## Correction round 1

### Assertions frozen before correction and execution

| Finding | Expected result |
| --- | --- |
| MUST 1 | With verified admission and a current read grant, corrupt one post-admission predecessor. The in-window GET returns exactly HTTP 409 and `{"error":"invalid_evidence"}`. The same database queried outside that reservation returns the original byte-identical empty HTTP 200 report. |
| MUST 2 | At 1,001 authorized matching terminal keys, both a clean ledger and a ledger with an invalid actual on an early sorted key return exactly HTTP 422 and `{"error":"query_limit"}`. At 1,000 the clean census succeeds. |
| MUST 3 | Two valid same-pack terminal orders whose combined amount exceeds the signed 64-bit maximum yield an exact integer pack total. Add a third to cross the unsigned 64-bit maximum. Verify exact held exposure and null final cost, then settle and verify exact confirmed and final cost on the wire. |
| MUST 4 | Every quiescent supported and rejected L03 request hashes both `docs/acceptance/w1/evidence.json` and `docs/acceptance/w4/w41-run/w1-v3-preimage.manifest` before and after. Compare both across the deliberate race as well. |

### Implementation

Paths beginning with `product/` are relative to `crates/foundry-ledger/src/`. Test line references are in `crates/foundry/tests/b3_retrospective.rs`.

| Finding | Change | Measurement |
| --- | --- | --- |
| MUST 1 | `product.rs:6346` resolves the current grant and verified admission. Existing scope callers still verify the chain immediately at `product.rs:6331`. The retrospective verifies the reservation row hash and applies the half-open window at `product/b3/retrospective.rs:125`. It replays the full chain for matching members at line 180 and classifies an inconsistent predecessor as invalid evidence. | L03 at test line 1104 changes one reservation receipt’s predecessor in the private fixture after recording the empty-window control. Both requests use the same mounted reader and damaged database. |
| MUST 2 | `product/b3/retrospective.rs:165` counts matching terminal keys and checks the cap. Only a successful census reaches per-order accounting, typed attempts and evaluation starting at line 293, in that order. Both passes use the same read transaction and operation-key ordering. | L02 at test lines 1200 and 1216 checks the clean boundary, independently counts distinct terminal keys, verifies the paid producer sorts first and changes its settled actual from 119 to −1. |
| MUST 3 | `product/b3/retrospective.rs:201` and line 371 use signed 128-bit integers for grouped money. A pack can contain at most 1,000 nonnegative signed 64-bit per-order amounts, so its exact sum is below 2⁷³ µUSD. Line 350 serializes the typed report directly to canonical JSON bytes, which `crates/foundry-serve/src/legacy_b3.rs:246` serves as application/json. | L02 at test line 699 reserves one valid `i64::MAX` hold per order through the producer and model APIs. It parses the HTTP bytes into typed 128-bit integer fields, checks the two- and three-producer totals, then settles all three through the controller. |
| MUST 4 | Test line 376 names both frozen files explicitly. Each snapshot reads both files and hashes their complete contents. A missing file fails the test. | L03 uses the expanded manifest in the per-request comparison at test line 422, the decision race at line 963 and the pinned-file relocation at line 1094. |

### Measured correction outcomes

| Finding | Status | Observed result |
| --- | --- | --- |
| MUST 1 | PASS, L03 | One post-admission predecessor changed. The authorized in-window response was HTTP 409 with exactly `{"error":"invalid_evidence"}`. The same GET with an earlier empty window returned HTTP 200, zero eligible runs and no packs. Its complete bytes, including the digest, matched the pre-damage control. |
| MUST 2 | PASS, L02 | The clean 1,000-key report contained 1,000 runs. The 1,001-key set returned exactly HTTP 422 and `{"error":"query_limit"}` before and after the first key’s actual changed to −1. Revocation left the separate authorized source’s one-run report equal to its control. |
| MUST 3 | PASS, L02 | Two producers each held 9,223,372,036,854,775,807 µUSD. HTTP 200 reported exactly 18,446,744,073,709,551,614 µUSD held. Three producers reported 27,670,116,110,564,327,421 µUSD held. Both reports had zero confirmed and null final cost. After settlement, HTTP 200 reported that same three-producer total as both confirmed and final cost, with zero held. |
| MUST 4 | PASS, L03 | The supported and rejected reads preserved both file hashes, including across the decision race and relocation control. W1 evidence SHA-256 was `432d5e43b6bdd8f72ad88c7743fcc66262e5de1fda67ba4a6b4ac6b6403b5c41`. The W41 preimage manifest was `153ee01da1de63fc7412a040b37f1d26185bf8b232ca79f311b44ac234896c92`. The race matched the full pre-decision response. Quiescent reads preserved database bytes and typed rows. The socket witness observed one positive control and zero socket operations during GETs. |

The round-1 adjudication withheld acceptance of the earlier candidate. These results are implementer measurements on the corrected candidate. L01 again reconciled 12,498 µUSD, approval 1/2 and the 6,155-byte canonical input. Its 2,376-byte response matched canonical JSON and replayed on reopen. L02 retained its window, cohort, exclusion and multiplied-join controls. L03 retained its authorization, revocation, settlement and read-only controls.

`graphify update .` completed with 9,117 nodes, 22,040 edges and 513 communities. It reported 7,139 unclassified files and one SQL file without extracted nodes because the optional SQL parser was unavailable.

### Verification on the corrected candidate

| Full target | Passed | Failed | Ignored | Test time | UTC start → end, 2026-12-07 |
| --- | ---: | ---: | ---: | ---: | --- |
| [b3_retrospective](/home/cosmo/.hermes/cache/scratch/b3-w4-r1-XGndhXje/b3_retrospective.log) | 3 | 0 | 0 | 535.83 s | 10:56:40Z → 11:06:18Z |
| [b3_evaluation](/home/cosmo/.hermes/cache/scratch/b3-w4-r1-XGndhXje/b3_evaluation.log) | 4 | 0 | 0 | 313.79 s | 11:06:18Z → 11:11:35Z |
| [b3_budget](/home/cosmo/.hermes/cache/scratch/b3-w4-r1-XGndhXje/b3_budget.log) | 8 | 0 | 0 | 399.00 s | 11:11:35Z → 11:18:18Z |
| [b3_storage](/home/cosmo/.hermes/cache/scratch/b3-w4-r1-XGndhXje/b3_storage.log) | 1 | 0 | 0 | 90.49 s | 11:18:18Z → 11:19:50Z |

**16/16 distinct top-level tests passed.** Each full target had zero filtered tests. L03 includes its witnessed child process once. All four commands used the offline, locked, single-job environment and both features from the reproduction block above, with `--test-threads=1 --nocapture`. The storage run used the specified genuine v3 preimage, SHA-256 `2ea31decdbb19bf6ae939554dccf5eaefb7f3a9a5723dae6187f2b2b5b5888a5`.

Scoped Cargo formatting and the initial whitespace check passed before the test commands. The final whitespace check passed after the graph refresh. Compared with the original candidate source index, only the ledger scope helper and reader trait, retrospective implementation, serving adapter and retrospective tests changed. The frozen contract still has Git blob `fb83ba84a6a350920b35b833ca0350ccbfb1901f`. The broker, Cargo manifests and lockfile, and historical W1–W4 evidence trees match the base.

Independent re-adjudication of the corrected candidate and the W5 deployment and live-provider lanes remain pending. The verification used local fixtures and controlled settlements. [Correction command logs and exit records](/home/cosmo/.hermes/cache/scratch/b3-w4-r1-XGndhXje)
