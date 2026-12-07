# B3 W3 evaluation recording

## Assertions frozen before implementation and execution

| Row / first owner | Exact positive assertion and observation layer | Negative case | Restart case | Status / anchor |
|---|---|---|---|---|
| E01 / W3 | Product collection, selected inspector, existing finalizer, read route and separate authenticated human action. In one commit obtain one evaluation and collection receipt, exact op/triple, task/pack/head, verified patch bytes/hash and cost snapshot. Observe pending review/unavailable decision → passed/finalized/pending_human → approved with original receipt hash. | Read before decision adds zero bindings. Paid-but-undelivered contributes known cost even with delivery=0. Noncollected uncertain producer has no evaluation. | New reader reproduces snapshot and final/decision IDs, normal result and approval replay byte-identically. | **NOT-RUN** · D:42–54,77; P:31–37. |
| E02 / W3 | Product + read route. Separate held, failed, missing verify, and valid pending human cases. Missing verify gives null findings; only matching completed evidence supplies fields. | Substitute order/session/lifecycle, pack, result, tuple or actor, revoke read scope. Deny or return authorized invalid evidence with no positive disclosure. Denied approval adds zero bindings. Compare pre/post rows and bytes per case. | Reopen and retry forged, revoked and denied cases. Original evaluation/decision remains, no elevated response or new binding. | **NOT-RUN** · D:51–54,78; P:33–35; result.rs:1316–1359. |
| E03 / W3 | Ledger unit + ordinary collection/inspector/finalizer/decision and read routes. Kill before/after collection commit, after host acceptance, before/after finalization and before/after human commit (including lost response). | Observe either neither collection/evaluation or both. Missing row on already collected, conflicting immutable operand or orphan decision gives integrity error, no repair. At most one exact approval. | From new process repeat collect, finalize, read, human retry at each cut. Keep original snapshot/receipt bytes and operation ID. No model/inspector re-dispatch for completed effects. | **NOT-RUN** · D:42–54,79; P:33–37; product.rs:4545–4609. |

## Verification boundary

The candidate is uncommitted on `w3-integration` at base `22967f14372c89852ef13720e0536a21fc29f4cc`. The selectors use a real private schema-5 SQLite store, ordinary task authorization, producer reservation, engine attempt consumption, Git seal and product collection. The selected pack host and finalizer use their product persistence paths. A deterministic local stage executor reads the fixture Git commit. The fixture supplies its producer operation key. Paid attempts use the ledger reservation and settlement APIs. The tests send authenticated requests through the Axum product router in process. The approver has a separate account, session, scoped capability and one-use grant.

The process fixture calls direct collection on every recovery, then uses the completed-host shortcut when the host result already exists. Its counter records entries into the fixture inspector. Its model observations are committed attempt rows. The isolated execution POST, container launcher, upstream transport, and deployment-level no-redispatch are **NOT-RUN** by these selectors. There is no live-provider or live W23 qualification claim.

## Outcomes by subcase

| Selector | Measured boundary | Final candidate |
|---|---|---|
| E01 · collection | Compare the single snapshot against the producer, admission, independently generated Git patch bytes and the collected S1 receipt. Check the complete wire field allowlist. | PASS |
| E01 · accounting and pre-decision read | A settled 3 µUSD attempt has zero deliveries at collection. Record a later delivery and repeat the GET. Mark a separate paid producer uncertain and check zero evaluations and the scoped unavailable response. | PASS |
| E01 · human boundary | Read pending/unavailable, then passed/finalized/pending_human. Compare all rows around the read. Approve through a separate human POST. Hash the stored outcome receipt bytes and compare the returned operation/sequence. Reopen and compare result GET, approval POST and evaluation. | PASS |
| E02 · positive states | Read held and directly failed pack variants, then resolve the held run with human CommitFail. Read a lens-only variant before finalization, including a damaged stage that claims verify. Check the ordinary valid pending-human result. A fixture mutation also removes completed verify status for a finalized run. | PASS |
| E02 · scope and integrity | Read two real collected orders with their respective keys and cross the keys in both directions. Exercise an unknown order, an unassigned well-formed key, invalid session, valid actor without ReadArtifact, wrong lifecycle, pack, host digest, tuple, inspected commit and decision actor. Try invalid UTF-8, query and body. Repeat forged GETs and denied human operations on reopened handles. Revoke ReadArtifact after one valid approval. Compare all logical rows and database bytes around each read/denial. | PASS |
| E03 · process cuts | Terminate only the child operating on the fixture database. Precommit exits at database sync with the rollback journal intact. Postcommit exits immediately after journal unlink and before a response. The host acceptance hook arms the latter cut before its admission commit. Each recovery calls direct collection and checks its outcome against the durable claim state. | PASS · 7 attempted, 3 succeeded, 4 rejected on completed claims |
| E03 · conflict and replay | Retry with a fresh product handle/process. Compare surviving evaluation, finalizer binding and approval outcome rows including their stored bytes, the original operation ID, paid attempts and inspector-call count. Damage isolated fixture operands with triggers disabled only on the fixture connection. Reject a false collection-time delivery count on GET and direct collection replay after a real late delivery. Reject a conflicting result commit at collection retry, a missing snapshot on a collected producer, and a decision without its exact side binding. | PASS |
| C01 · receipt control | Compare archived and candidate CLI stdout for the same real v4 result. Reopen and replay the ordinary result GET and human POST against the same fixture, comparing wire bytes and all logical rows. | PASS |

The first E01-only build required two compilation fixes in the new snapshot code. E01 then passed. The first combined development run passed E01 and all seven E03 cuts. Its E02 held fixture failed the host's nonempty resume-target check. Adding a resume target to the disposable pack fixed the fixture. The next run passed E01, E02, E03 and C01 receipts. Before adjudication, the candidate also covered the intact lens-only case, late delivery, malformed input, an independent missing-row specimen and additional binding checks.

## Correction

Independent adjudication withheld W3 on five findings. The dispositions below record the implementer's correction run.

| Finding | Correction | Measurement |
|---|---|---|
| 1 · E02 findings authority | At collection, load the registered pack and verify its digest against the authorized task. Record the dispatch stage IDs that have an unambiguous verify role in the hashed B3 collection intent. The projection requires both membership and a completed output declaring verify. | **PASS**. E02.1 changed only the completed lens output's role to verify with zero finalized bindings. The full GET still matched the intact lens-only response, including null findings. |
| 2 · E02 resolved failure | Map a resolved host result with no hold and exit code 1 to failed. The fixture uses the scoped human acceptance and host continuation paths. | **PASS**. E02.2 observed held, accepted CommitFail, continued the host, and received HTTP 200 with failed, exit 1, findings false, decision unavailable and null result and approval IDs. |
| 3 · E03 immutable accounting | Bind all five accounting values into the hashed collection intent in the same transaction. Read and collection replay require exact equality with the evaluation row. Continue checking the live attempts for consistency with later settlement and delivery. | **PASS**. E03.3 measured 0 deliveries at collection and 1 live after delivery. Changing only the stored count to 1 produced HTTP 409 and an integrity error on direct replay, with identical rows and bytes around each rejection. Restoring 0 allowed replay and reproduced the original evaluation. A separate producer delivered before collection retained 1 through recovery. |
| 4 · E03 direct collection retry | Every fresh recovery process calls direct collection, checks the exact outcome against the work claim, and continues through the ordinary finalizer, GET and human retry. The parent checks the outcome returned by each child. | **PASS for the seven retry attempts**. One collected, two replayed, and four returned SQLite QueryReturnedNoRows with a completed work claim. All seven completed recovery with one stage call and one approval. See the cut table below. |
| 5 · E02 order substitution | Admit, provision, reserve, seal and collect a second real order under a distinct key and grant. Use the same reader session for the two valid pairings and both crossed pairings. | **PASS**. E02.5 observed both authorized records and the same opaque 404 body in both crossed directions, twice on reopened handles. Logical rows and database bytes matched before and after each denial. |

The correction changes one production call site outside `evaluation.rs`. The sealed-to-collected branch in `product/code_change.rs` supplies the B3 evidence when it appends the collection transition. This is the last point at which the receipt can attest the accounting before a later settlement or delivery. First collection uses the selected pack registry. Subsequent reads and replays verify the retained evidence against the receipt. A collection receipt from the earlier uncommitted W3 candidate lacks this evidence and fails validation. Recovery never synthesizes history.

### Process cut observations

| Child boundary | Collection receipts / evaluations | Finalized binding | Human binding | Direct collection in first recovery |
|---|---:|---:|---:|---|
| Before collection commit | 0 / 0 | 0 | 0 | Collected the sealed producer |
| After collection commit | 1 / 1 | 0 | 0 | Replayed the collected producer |
| After host acceptance commit | 1 / 1 | 0 | 0 | Replayed the collected producer |
| Before finalizer commit | 1 / 1 | 0 | 0 | Rejected, completed claim |
| After finalizer commit | 1 / 1 | 1 | 0 | Rejected, completed claim |
| Before approval commit | 1 / 1 | 1 | 0 | Rejected, completed claim |
| After approval commit, response lost | 1 / 1 | 1 | 1 | Rejected, completed claim |

The corrected candidate reproduced all seven rows in fresh subprocesses. Direct collection succeeded at the three live-claim cuts. At both finalizer and both approval cuts, direct collection ran and rejected the completed claim. Recovery used the existing host result to finish or replay finalization and approval. At the host cut there was one acceptance and zero stage rows. Each recovered specimen ended with one fixture stage call and one approval. A second new-process recovery reproduced the complete logical database snapshot.

E01 returned exactly 36 fields. The paid attempt's live delivery changed from zero to one after collection, while the complete decoded evaluation retained the original zero. E02 returned 401 for the invalid session, identical 404 bodies for out-of-scope actor/order/key and revoked reads, 400 for the three malformed requests, and 409 invalid evidence for the forged stored bindings. Wrong actor and wrong tuple approval retries left the binding count at zero. After the valid human commit and read revocation it remained one.

## Correction round 2

Round 2 adjudication closed the five earlier findings and found one new MUST in offline first collection. The CLI reopened the B3 store without its configured pack registry. The W3 writer therefore rejected a sealed producer when looking up the admitted pack digest. Before the fix, E01 ran the actual `foundry product-producer --action collect` with the selected pack configured and observed the CLI error `product review request rejected`.

**Fix.** The W2-owned `crates/foundry/src/selected_review.rs` is the integration point because the CLI resolves the operator's pack configuration and owns the reopened handle. Its B3 collect branch attaches the registry returned by the existing resolver before calling the W3 collection writer. The ledger still requires a matching pack for first collection and validates the retained receipt for replay.

**E01 CLI first collection passed.** The existing fixture admitted an order, consumed its execution attempt, settled a model attempt locally and sealed the Git change. E01 invoked the Cargo-built `foundry` binary in a fresh process for each of the following calls.

| Call on the same producer | Observation |
|---|---|
| Collect without a configured pack | Exit 1. The sealed fixture had zero evaluations and all logical rows matched after rejection. |
| Collect with the admitted pack in `FOUNDRY_REVIEW_PACK` | Exit 0. The JSON status identified the expected order and operation key as collected. A fresh database reader counted one evaluation. E01 matched its collection sequence and hash to the stored collection receipt and checked the pack, Git head, patch and accounting. |
| Collect again with the pack configuration removed and the claim still live | Exit 0. Stdout matched the first success byte for byte and all logical rows matched across replay. |

The round 2 inventory adds one production path, `crates/foundry/src/selected_review.rs`. The test change extends `e01` in the existing `crates/foundry/tests/b3_evaluation.rs` target. The other round 2 paths are this report and the generated `graphify-out/GRAPH_REPORT.md` and `graphify-out/graph.json`.

| Round 2 target | Passed | Failed / ignored / filtered | Test time |
|---|---:|---:|---:|
| `b3_evaluation` (includes the CLI check and seven E03 cut subcases) | 4 | 0 / 0 / 0 | 309.48 s |
| `b3_budget` | 8 | 0 / 0 / 0 | 398.63 s |
| `b3_storage` | 1 | 0 / 0 / 0 | 90.53 s |

**Round 2 total: 13 passed, 0 failed.** All three complete targets used the locked, offline, single-job commands in Reproduction. Storage used the same `W1_V3_PREIMAGE`, SHA-256 `2ea31decdbb19bf6ae939554dccf5eaefb7f3a9a5723dae6187f2b2b5b5888a5`. The pre-fix E01 output and the three full runs are in `/home/cosmo/.hermes/cache/scratch/b3-w3/correction2-{prefix-e01,evaluation,budget,storage}.log`. The frozen contract diff against `22967f14` was empty. The CLI measurement covers local offline collection with the fixture's admitted pack. Deployment qualification and independent re-adjudication remain outside this run.

## Round 1 regression results

The correction reran all three requested targets with the offline, single-job commands below. All three Cargo processes exited 0. The evaluation executable also ran the E03 children.

| Target | Passed | Failed / ignored / filtered | Test time | Executable SHA-256 |
|---|---:|---:|---:|---|
| `b3_evaluation` | 4 | 0 / 0 / 0 | 303.97 s | `b84de326a4c9a05b68bd2e162a6dc4dfcfa7943932321ac28fe759383400f746` |
| `b3_budget` | 8 | 0 / 0 / 0 | 398.58 s | `374c4924fe73a3f42ca80722d25442d113efe7f3d56733c2491c04f773699bd5` |
| `b3_storage` | 1 | 0 / 0 / 0 | 91.04 s | `8457c10e5901d5e93b9950be077a25df45a4fda774fc8c262d0eaf7518b25c0b` |

Correction total **13 passed, 0 failed**. Full output is in `/home/cosmo/.hermes/cache/scratch/b3-w3/correction-{evaluation,budget,storage}.log`. Storage used the supplied `final-v3.sqlite`, SHA-256 `2ea31decdbb19bf6ae939554dccf5eaefb7f3a9a5723dae6187f2b2b5b5888a5`. R01 totals below belong to the earlier candidate. Independent re-adjudication is pending.

### Earlier candidate

Before adjudication, the W3 evaluation target completed in 308.90 s with **4 passed, 0 failed, 0 ignored, 0 filtered**. W2 budget completed in 397.79 s with **8 passed, 0 failed**, including the joined B01 control. W2 storage completed in 91.24 s with **1 passed, 0 failed** on the supplied v3 preimage. All three targets had zero ignored or filtered tests.

The R01 preparation produced one default-feature ledger lib-test executable, SHA-256 `d534c1b958b34f3e570c040f5531cbae061a4143cd82a8c46fbf6b96dff7856d`, at `/home/cosmo/.hermes/cache/scratch/b3-w2-Ucqq6smm/target/debug/deps/foundry_ledger-7ee4926c39f9f98e`. Preparation is build-only.

| R01 lane | Passed by target | Total passed | Failed |
|---|---|---:|---:|
| Ledger | Atomic 15, product results 6, scope 4, service authority 4 | 29 | 0 |
| Line | Restore 14, service review 9 | 23 | 0 |
| Result and processes | Product results 34, result processes 10 | 44 | 0 |
| HTTP | Auth 3, scope 1, review hold 3 | 7 | 0 |

The pre-correction candidate passed **116 tests across 14 targets**, with zero failed, ignored or filtered. This includes the three W3 selectors, one C01 receipt control, nine W2 regression tests and 103 R01 tests. The seven E03 process cuts count as subcases within one selector.

Before adjudication, the AST-only graph update completed with 8,992 nodes and 21,698 edges. Graphify reported a missing optional SQL extractor and skipped unsupported file types. The W2 SQL schema was not edited. The AST refresh used zero model tokens.

## Changed-file inventory

| File | Change |
|---|---|
| `crates/foundry-ledger/src/product/b3/evaluation.rs` | Collection insert and immutable replay checks, pinned read-only scoped projection, review/verify/finalizer/human joins and wire allowlist. |
| `crates/foundry-ledger/src/product/b3.rs` | Register the evaluation module. |
| `crates/foundry-ledger/src/product.rs` | Public read outcome, feature-off interface, shared capability lookup with a scoped S1 verifier for B3 reads. |
| `crates/foundry-ledger/src/product/code_change.rs` | Call the writer inside the original collection transaction. Validate the snapshot on collected replay and expose the validated historical operands separately from live execution authorization. |
| `crates/foundry-ledger/src/product/code_change/model.rs` | Share the existing checked accounting and reservation-price functions inside the product module. |
| `crates/foundry-ledger/src/product/result.rs` | Share the existing metadata, tuple and confined artifact-byte validator with an already scoped read transaction. |
| `crates/foundry-serve/src/{auth_http,http,legacy_b3}.rs` | Mount the evaluation GET on a B3 store and map its allowlisted responses. |
| `crates/foundry/src/selected_review.rs` | Supply the operator-configured pack registry to the B3 CLI collect writer. |
| `crates/foundry/tests/b3_evaluation.rs` | E01/E02/E03 selectors, including first collection through the CLI, C01 receipt comparator and subprocess fixture. |
| `crates/foundry/tests/support/b3/commit_cut.c` | Use the private arming file for journal-unlink cuts as well as database-sync cuts. |
| `graphify-out/{GRAPH_REPORT.md,graph.json}` | Regenerated code graph. |
| `docs/acceptance/b3/w3-implementation-report.md` | Frozen assertions, execution record, evidence limits and reproduction commands. |

## Reproduction

Run from `/home/cosmo/worktrees/foundry-w3-integration`. The W2 build directory and existing v3 preimage are reused. All Cargo test commands use the offline lockfile and one build job. The scratch formatting adapter runs rustfmt on edited Rust lines and new files, preserving existing formatting elsewhere. Its exact source and per-run stdout/stderr are in `/home/cosmo/.hermes/cache/scratch/b3-w3/`.

```bash
umask 077
export TMPDIR=/home/cosmo/.hermes/cache/scratch/b3-w3/tmp
export CARGO_BUILD_JOBS=1 CARGO_INCREMENTAL=0 CARGO_NET_OFFLINE=true
export CARGO_PROFILE_TEST_DEBUG=0 CARGO_PROFILE_DEV_DEBUG=0
export CARGO_TARGET_DIR=/home/cosmo/.hermes/cache/scratch/b3-w2-Ucqq6smm/target
export W1_V3_PREIMAGE=/home/cosmo/.hermes/cache/scratch/b3-w2-Ucqq6smm/evidence/final-v3.sqlite
mkdir -p "$TMPDIR"
chmod 700 "$TMPDIR"
RUSTFMT=/home/cosmo/.hermes/cache/scratch/b3-w3/fmt.py cargo fmt -p foundry
git diff --check

cargo test --locked --offline -j 1 -p foundry --features product-pack-pins,p2-test-support --test b3_evaluation -- --test-threads=1 --nocapture
cargo test --locked --offline -j 1 -p foundry --features product-pack-pins,p2-test-support --test b3_budget -- --test-threads=1
cargo test --locked --offline -j 1 -p foundry --features product-pack-pins,p2-test-support --test b3_storage -- --test-threads=1
```

The initial E01 invocation appended `e01 -- --exact --test-threads=1` after `--test b3_evaluation`. The first combined run used `-- --test-threads=1 --show-output`. Subsequent combined runs used the W3 command above. The C01 comparator uses `target/w31/debug/foundry` from this checkout, SHA-256 `965777c209e770f980659192d67e33bfd718f05b3fdd59686505a78d250576fe`.

```bash
scratch=/home/cosmo/.hermes/cache/scratch/b3-w3
cargo test --locked --offline -j 1 -p foundry-ledger --lib --no-run --message-format=json > "$scratch/child.jsonl"
B1_LEDGER_TEST_EXE=$(python3 - "$scratch/child.jsonl" <<'PYTHON'
import json, sys
events = [json.loads(line) for line in open(sys.argv[1]) if line.startswith("{")]
paths = [e["executable"] for e in events if e.get("reason") == "compiler-artifact"
         and e["target"]["name"] == "foundry_ledger" and e.get("executable")]
assert len(paths) == 1
print(paths[0])
PYTHON
)
export B1_LEDGER_TEST_EXE
sha256sum "$B1_LEDGER_TEST_EXE"
cargo test --locked --offline -j 1 -p foundry-ledger --test b1_product_atomic --test b1_product_results --test b1_scope --test b1_service_authority -- --test-threads=1
cargo test --locked --offline -j 1 -p foundry-line --test b1_product_restore --test b1_service_review -- --test-threads=1
cargo test --locked --offline -j 1 -p foundry-line --features p2-test-support --test b1_product_results --test b1_product_result_processes -- --test-threads=1
cargo test --locked --offline -j 1 -p foundry-serve --features p2-test-support --test b1_auth_http --test b1_scope_http --test review_hold_http -- --test-threads=1
graphify update .
git diff --check
```
