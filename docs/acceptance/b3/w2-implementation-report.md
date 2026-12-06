# B3 W2 implementation and verification

The candidate is uncommitted on `721d16c2b412d0874a91b377f965b3b20956b838`. Ordinary dispatch and redrive charge the same durable `product_review_budget_v1.used` counter, with a limit of 10,000. The selected W23 inspection pack contains zero redrive nodes. The first B3 producer consumes one distinct run. A controller or process restart supplies no new allowance. [Frozen B05 disposition](w1-contract.md#b05-shared-allowance-disposition-2026-12-06) · [Owner provisioning and custody decision](w1-contract.md#owner-provisioning-decision-2026-12-06)

Explicit bootstrap creates schema 5 once under the private root. Subsequent B3 opens check the pinned installation, database and inode, inherited schema, and B3 catalog. Owner-authenticated provisioning records the raw ceiling and attempt maximum before admission; the producer pins the effective terms in its reservation transaction. The paid listener uses the same verified database binding when reserving, settling a four-key attempt and recording delivery. [Storage and owner channel](../../../crates/foundry-ledger/src/product/b3.rs) · [Producer reservation](../../../crates/foundry-ledger/src/product/code_change.rs) · [Paid exchanges](../../../crates/foundry/src/isolation/paid_exchange.rs)

## Acceptance rows

| Row and Rust selector | Disposition | Measured boundary |
|---|---|---|
| B01 · `b3_budget::b01` | Controller, broker pipe and ledger. Parent measured HTTP collection and semantic replay. | While the first 116,384 µUSD is held, replay rejects stored raw 400,000 against pinned raw 300,000 even though both yield C=250,000. Restoring 300,000 returns the original producer. The replay adds zero frames or product changes. Two distinct attempts then settle 2,453 and 2,523. Two POSTs and two acknowledgements yield S=4,976, H=0 and 245,024 available. One consumed triple survives offline inspection and reopen. |
| B02 · `b3_budget::b02` | Two-handle reservation race, producer replay and broker pipe. | One caller reserves 128. The hold loser and duplicate create no stop. Replay with stored raw 129 against pinned 128 fails before a send. Replay with 128 succeeds. The winner settles 3 on one POST. The next fresh request records `money_limit` with 125 available and one slot left. Replaying the spent key adds zero sends. |
| B03 · `b3_budget::b03` | PASS for the process and broker cut points exercised over pipes. Kernel transport cuts pending. | A pre-commit reservation cut leaves one consumed triple, zero attempts and zero frames. After reservation the full 128 survives loss before frame, after POST and after broker actual. A settlement COMMIT cut returns `SQLITE_READONLY_ROLLBACK` on read-only inspection. The qualified writer performs one metadata probe and validates again. Product actual stays NULL and delivery zero, including when the broker has recorded 3. |
| B04 · `b3_budget::b04` | PASS for ledger, broker and controller cases. Socket delivery and loss pending. | Wrong values for each CAS key, negative/over-reserve amounts, malformed/duplicate/mixed usage, expiry, policy, stale fence and late reply have independent stimuli. The post-COMMIT/pre-delivery cut preserves actual=3 and delivery=0. Exact settlement replay is idempotent. A conflicting valid amount preserves 3 and records the first `settlement_conflict`. |
| B05 · `b3_budget::b05` and the two new `b05_` selectors below | Ledger, producer admission and fixture engine. | Exact run replay, distinct-run refusal, `run_limit`, last paid slot, subsequent `call_limit`, none/0 and independently authorized inspection. Competing money-limit and settlement-conflict transactions preserve one matching reason and request across reopen. A second approved order in the same database reserves and settles against its own cap while the first remains stopped. |
| C01 · `b3_storage::c01_storage` and `b3_budget::c01_offline_status_requires_consumed_run` | Storage under the single-UID disposition and the actual offline CLI. | A paid producer reservation with a pinned grant and budget yields CLI exit 1 and empty stdout before consumption. After consumption, the same command returns exit 0 and the original reserved producer. Each status call preserves every product row. The storage selector covers the archived writer, format refusals, immutable keys, bootstrap cuts, damaged-schema restart and legacy GETs. W3 owns receipt evidence. |

B01–B04 use the existing production reservation/settlement authorities and Python broker with a private in-memory HTTP peer. A frame, fixture POST and controller delivery acknowledgement are distinct observations. The fixture supplies the acknowledgement on the successful pipe path. The parent exercised the HTTP execution route separately. The socket-instruction delivery-loss cut still needs a host fault harness. [Budget tests](../../../crates/foundry/tests/b3_budget.rs) · [Controller](../../../crates/foundry/src/isolation/paid_exchange.rs) · [Broker peer](../../../crates/foundry/tests/support/b3/broker_fixture.py)

The B01 and B02 fixtures first exercise the owner provisioning refusal. Each then replaces the stored operator receipt and its matching digest through a disposable SQLite connection with triggers disabled on that connection. A fresh production handle decodes that operand and runs the same pinned comparison used by producer admission replay. Restoring the original raw operand reproduces the original producer status and all rows. The public owner API keeps its immutable receipt.

### Correction selectors

- `b05_competing_stop_causes_keep_first_reason_and_request` released two qualified writer handles at a barrier. In this run, the fresh reservation recorded `money_limit` for request `fresh`. The competing settlement of 4 against the original 3 returned the same reason. Reopening and replaying both preserved the sole stop row and actual 3.
- `b05_stopped_order_leaves_other_order_eligible_to_spend` stopped the first order at C=128 and S=3, then admitted a second paid order on the same database. The second order reused request ID `first` under its own grant and run, reserved 128 and settled 7 under C=200. Each order retained one consumed triple.
- `c01_offline_status_requires_consumed_run` ran the same authenticated `product-producer --action status` command on the same paid reservation before and after the production attempt ledger consumed `(fixture-order, 1, 1)`. Only the second invocation returned the producer.

The existing `b01` and `b02` selectors contain the stored-operand retry assertions. [Correction selectors](../../../crates/foundry/tests/b3_budget.rs) · [Retained per-order observations](</home/cosmo/.hermes/cache/scratch/b3-w2-correction-wWR6Kq3X/order-observations.json>)

### B05 accounting and restart evidence

The numeric specimens exercise signed INTEGER overflow while summing two settled costs and while adding S+H, a SQLite REAL outside the signed INTEGER range, a token-price product too large for i64, and a two-axis price sum too large for u64. A proposed overflowing grant rolls back before admission. Once eligible order, claim, grant, run and request identities have matched, invalid persisted accounting records the first `invalid_accounting` with the request ID. Each case checks the original attempt rows, one consumed triple, zero frames/POSTs and rejection from a fresh handle. The negative-actual case remains in the selector. [Reservation and checked sums](../../../crates/foundry-ledger/src/product/code_change/model.rs) · [Numeric specimens](../../../crates/foundry/tests/b3_budget.rs#L1037)

Each gate specimen has C=256, S=3, H=128, one earlier frame and POST, two paid slots used and no delivery or paid-work stop. The fixture takes a logical snapshot of every product table before denial, reopens the configured B3 writer and reconstructs the pack engine at the saved boundary. It checks all rows after each stimulus, including triple identity, paid attempts, host acceptances, stage rows, counters, ceilings and stops. An independent callback counts further stage calls. Recovery also reloads the post-denial engine state and tries automatic execution again.

- **Activation.** The admitted W23 activation is 1. Activation 2 fails selected admission. The fixture pack receives zero remaining steps at its finite activation boundary.
- **Dispatch.** From 9,999, a real redrive charge consumes the last shared slot. A dispatch through the product stage gate then fails at 10,000.
- **Redrive.** From 9,999, a real ordinary stage start consumes the last slot. The full fixture pack resumes its `fixdie` redrive and the product redrive charge fails at the same 10,000. The W23 zero-redrive profile is separately asserted on its selected snapshot.
- **Timeout.** Separate specimens expire the persisted producer/claim lease and the persisted grant. In each case the other deadline remains live. A test clock supplied after the full existing-only open reaches equality with the earlier deadline. On restart the fixture re-reads the two original deadlines, checks product stage denial and exercises the pack timeout hold. A human-authorized new attempt has different timeout semantics in the frozen pack.

These are product-store and fixture-engine observations. The step budget belongs to the pack invocation, and the fixture supplies its restart checkpoint. The live W23 producer constructs activation 1 directly. [Pack gates](../../../crates/foundry-pack/src/executor.rs) · [Product stage and redrive charges](../../../crates/foundry-ledger/src/product/review.rs) · [W23 producer and inspector](../../../crates/foundry/src/isolation/dispatch.rs)

### C01 storage and custody evidence

- The archived `target/w31/debug/foundry`, SHA-256 `965777c209e770f980659192d67e33bfd718f05b3fdd59686505a78d250576fe`, initialized the writable v4 control. A second archived bootstrap held that v4 inode open across v5 creation, observed through its process descriptors while a fixture transaction held the legacy write lock. Once released, the archive refused duplicate owner initialization. The v4 database and journal/WAL/SHM hashes matched their preimages.
- Under UID/GID 1000, the fixture temporarily removed directory traversal on its own disposable v5 root and observed EACCES and archived CLI rejection. After restoring private mode, the archive rejected a readable private v5 copy with the format error and unchanged hashes. Both processes run as `cosmo`. This demonstrates mode/path and format refusal within the accepted single-UID limit. Deployment isolation by distinct identity and backup custody require deployment evidence.
- The B3 writer rejected genuine v3 and v4, including copies written into **already pinned inodes**. The CLI and store reopen refused partial/missing tables, damaged inherited parents, missing immutable trigger, changed cutoff, mixed fixture/migration markers, wrong installation/database IDs and future schema. Negative opens preserved the damaged preimage. The legacy writer and pin-store opener refused 5.
- All seven frozen PK and UNIQUE keys were exercised with plain INSERT and INSERT OR REPLACE. The matrix requires SQLite's trigger constraint result and immutable-row message for each collision, including independent evaluation operation and order/lifecycle collisions. Update, delete, wrong FK and cross-order evidence were separately checked. An otherwise FK-valid cross-order evaluation prevented writer reopen.
- Cuts at database sync and journal unlink interrupted the bootstrap process. The real CLI retried the same path, inode and provisioning record. Before commit the retry refused the rolled-back empty schema. After commit it reopened the complete v5 schema and initialized exactly one owner with zero budgets. A separate dropped-table specimen was rejected by a restarted CLI.
- Both legacy GETs ran through the product Axum router in process on private v3 and v4 fixtures. A scoped fixture owner got exactly `503 {"error":"store_unavailable"}`, a valid ungranted session got opaque 404, and an invalid bearer got 401. Database and all SQLite side-file hashes were checked after each of the 12 requests. The schema probe uses a dedicated read-only connection and one legacy scope/session snapshot. [Storage test](../../../crates/foundry/tests/b3_storage.rs) · [Legacy routes](../../../crates/foundry-serve/src/legacy_b3.rs) · [Bootstrap, custody and reopen](../../../crates/foundry-ledger/src/product/b3.rs)

## Correction verification

**45 passed, 0 failed, 0 ignored.** The W23 exact selector filtered five other tests. All five commands ran serially with `cargo test --locked --offline`, `--test-threads=1`, `CARGO_BUILD_JOBS=1`, `CARGO_INCREMENTAL=0` and a mode-0700 `TMPDIR` at `/home/cosmo/.hermes/cache/scratch/b3-w2-correction-wWR6Kq3X/tmp`. The run reused the earlier build target, debug profile settings and genuine v3 preimage. [Exact commands and environment](</home/cosmo/.hermes/cache/scratch/b3-w2-correction-wWR6Kq3X/verify.sh>)

| Target | Passed | Filtered | Log |
|---|---:|---:|---|
| Full `b3_budget` | 8 | 0 | [Budget](</home/cosmo/.hermes/cache/scratch/b3-w2-correction-wWR6Kq3X/budget.log>) |
| Full `b3_storage` | 1 | 0 | [Storage](</home/cosmo/.hermes/cache/scratch/b3-w2-correction-wWR6Kq3X/storage.log>) |
| `holds_attempt_budget` | 6 | 0 | [Engine](</home/cosmo/.hermes/cache/scratch/b3-w2-correction-wWR6Kq3X/engine.log>) |
| `lifecycle` | 21 | 0 | [Engine](</home/cosmo/.hermes/cache/scratch/b3-w2-correction-wWR6Kq3X/engine.log>) |
| `golden_executor` | 8 | 0 | [Pack](</home/cosmo/.hermes/cache/scratch/b3-w2-correction-wWR6Kq3X/pack.log>) |
| `w2` exact `w23_grant_is_first_admission_scoped_and_loss_survives_reopen` | 1 | 5 | [W23](</home/cosmo/.hermes/cache/scratch/b3-w2-correction-wWR6Kq3X/w23.log>) |

## Earlier W2 verification

Ran serially with `CARGO_BUILD_JOBS=1 CARGO_INCREMENTAL=0 CARGO_PROFILE_TEST_DEBUG=0 CARGO_PROFILE_DEV_DEBUG=0`. The private TMPDIR was `/home/cosmo/.hermes/cache/scratch/b3-w2-finish-rz2t00XN/tmp`. Cargo reused the previous private target directory. C01 consumed the earlier pins-OFF preimage at `/home/cosmo/.hermes/cache/scratch/b3-w2-Ucqq6smm/evidence/final-v3.sqlite`. No provider credentials, external network or Docker were used. The first budget invocation also prepared a parent HTTP input using a synthetic image ID. [Earlier genuine-v3 OFF/ON evidence and commands](</home/cosmo/.hermes/cache/scratch/b3-w2-Ucqq6smm/evidence/commands.json>)

| Exact command | Passed | Failed | Ignored | Filtered |
|---|---:|---:|---:|---:|
| `cargo test --locked --offline -p foundry --features product-pack-pins,p2-test-support --test b3_storage c01_storage -- --exact --test-threads=1` | 1 | 0 | 0 | 0 |
| `cargo test --locked --offline -p foundry --features product-pack-pins,p2-test-support --test b3_budget -- --test-threads=1` | 5 | 0 | 0 | 0 |
| `cargo test --locked --offline -p foundry-exec --test holds_attempt_budget --test lifecycle` | 6 + 21 | 0 | 0 | 0 |
| `cargo test --locked --offline -p foundry-pack --test golden_executor` | 8 | 0 | 0 | 0 |
| `cargo test --locked --offline -p foundry --features product-pack-pins,p2-test-support --test w2 w23_grant_is_first_admission_scoped_and_loss_survives_reopen -- --exact` | 1 | 0 | 0 | 5 |

**Earlier total: 42 passed, 0 failed, 0 ignored, 5 filtered.** The engine command produced separate target summaries, 6 for `holds_attempt_budget` and 21 for `lifecycle`. Every final command exited 0. [Budget](</home/cosmo/.hermes/cache/scratch/b3-w2-finish-rz2t00XN/budget-corrected.log>) · [Engine](</home/cosmo/.hermes/cache/scratch/b3-w2-finish-rz2t00XN/final-engine.log>) · [Pack](</home/cosmo/.hermes/cache/scratch/b3-w2-finish-rz2t00XN/final-pack.log>) · [W23](</home/cosmo/.hermes/cache/scratch/b3-w2-finish-rz2t00XN/final-w23.log>)

The first completion budget invocation passed B01–B04 and the five new numeric specimens. Its B05 lease fixture then attempted to update the immutable deadline of a sealed producer. SQLite rejected that update with extended code 1811. The correction uses separately provisioned 5- and 15-minute grant lifetimes around the original 10-minute producer lease, and sets the test clock to the earlier deadline on each qualified reopen. [Retained first budget run](</home/cosmo/.hermes/cache/scratch/b3-w2-finish-rz2t00XN/final-budget.log>)

The earlier W2 checkpoint retained two related development failures: the embedded binary's import paths in the genuine-v3 pins-ON integration target, and a storage fixture supplying 22 values for 23 evaluation columns. Both were corrected before this completion pass. The W41 historical pins-ON/v3 compile failure remains a separate observation. [Original import log](</home/cosmo/.hermes/cache/scratch/b3-w2-Ucqq6smm/evidence/v3on.log>) · [Original storage-fixture log](</home/cosmo/.hermes/cache/scratch/b3-w2-Ucqq6smm/evidence/final-storage.log>)

That budget run contained `b01`, `b02`, `b03`, `b04` and `b05`. The crash subprocesses intentionally exit inside SQLite COMMIT and count within their parent tests. The overlapping pack/W23 requests count once each. The earlier pins-OFF v3 (3), pins-OFF fixed hold (1), pins-ON genuine-v3 fixed hold (1) and supplemental B1 shared-counter check (1) are historical controls outside this rerun total. W41 was not rerun. [C01 log](</home/cosmo/.hermes/cache/scratch/b3-w2-finish-rz2t00XN/storage-confirmed.log>)

The final command logs span 01:09:54–01:18:38 UTC on December 6, 2026. C01 was confirmed again after the clock fixture change. The retained budget evidence labels the corrected run separately and includes 28 private databases, with five distinct post-denial engine checkpoints. In both shared-bound specimens the row stayed at 10,000. The redrive specimen retained its one earlier accepted stage; the dispatch specimen retained zero. Both retained exactly one producer triple and zero new stage calls. The fixture clock and saved engine checkpoint are test inputs. [Per-store money, counters and contacts](</home/cosmo/.hermes/cache/scratch/b3-w2-finish-rz2t00XN/budget-observations.json>) · [Storage identities, modes and preimage hashes](</home/cosmo/.hermes/cache/scratch/b3-w2-finish-rz2t00XN/storage-observations.json>) · [Candidate file hashes](</home/cosmo/.hermes/cache/scratch/b3-w2-finish-rz2t00XN/candidate-sha256.json>)

## Parent host measurements

The sandbox previously returned EPERM on pathname Unix bind. An in-process router response and a pipe exchange establish the tested storage and controller effects. The parent later exercised the serve configurations and observed HTTP collection and replay. Its positive harness compared decoded JSON and counted spend. Raw response byte equality and direct HTTP-lane observation of both ceilings remain unverified. In the host loss run the producer replay returned 409 `reserved` and the model attempt remained uncertain. The tarpit observed a socket accept. Loss after a provider POST was exercised over the pipe. The retained post-deadline log contains no HTTP response. Ambiguous human-approval COMMIT/receipt comparison belongs to W3. [Independent adjudication, findings 1–2](</home/cosmo/foundry/.hermes/evidence/plan-review-20261129/b3-w2-adjudication.log>) [Bind observation](</home/cosmo/.hermes/cache/scratch/b3-w2-Ucqq6smm/evidence/environment.json>)

Run from the candidate checkout. Set `TMPDIR` to an absolute private **short** directory on the parent host (Unix socket path limit), `CARGO_TARGET_DIR` to its private target, and `IMAGE` to the existing owned, pinned W23 image ID. Use a fresh private root for each independent fault specimen. The first command below is the existing pathname listener control. The second prepares a fresh, unreserved paid B3 order for the subsequent HTTP lane and prints `B3_HTTP_ROOT=...`. It also runs the normal pipe assertions. Preserve that path in `R`. The prepared grant expires after 30 minutes. [Existing listener control](../../../crates/foundry/src/isolation/listener.rs) · [Parent fixture generator](../../../crates/foundry/tests/support/b3/http_fixture.rs)

```bash
export CARGO_BUILD_JOBS=1 CARGO_INCREMENTAL=0
cargo test --locked --offline -p foundry --features product-pack-pins --bin foundry isolation::listener::tests::authenticated_listener_uses_bound_test_upstream -- --exact
B3_PARENT_IMAGE="$IMAGE" cargo test --locked --offline -p foundry --features product-pack-pins,p2-test-support --test b3_budget b01 -- --exact --test-threads=1 --show-output
cargo build --locked --offline -p foundry --features product-pack-pins --bin foundry
```

The generator provisions a live fixture owner, scoped service, approved zero-redrive verify pack, local Git crate with Cargo.lock, raw ceiling 300,000, two-call grant, execution request and deterministic two-turn transcript. Its `owner` and `service` files are temporary fixture identities. Run the following in a **fixture-only host environment** where the controller's fixed `/run/foundry/providers/broker.sock` resolves to this specimen's `$R/broker.sock`. The production binary uses that fixed path. In a fresh, controller-owned fixture mount at `/run/foundry/providers`, create the mapping with `ln -sT -- "$R/broker.sock" /run/foundry/providers/broker.sock` before launching the execution-enabled server. This command requires an unused destination. The test-only broker override applies only in a Rust unit-test binary. The existing witness serves the real broker handler with a loopback-only fake HTTP upstream and records separate frame/POST counts. Keep its stdin open while testing. [Controlled broker and observer](../../../docs/acceptance/w3/w23cand/model_counters.py) · [Pinned production socket](../../../crates/foundry/src/isolation.rs)

```bash
export FOUNDRY_PRODUCT_PROFILE=b3 FOUNDRY_B3_ROOT="$R"
export FOUNDRY_INSTALLATION_ID=b2-w1-runtime-install FOUNDRY_DATABASE_ID=b2-w1-runtime-database
export FOUNDRY_PRODUCT_ARTIFACT_ROOT="$R/artifacts" FOUNDRY_PRODUCT_SESSION_ROOT="$R/sessions" FOUNDRY_PRODUCT_CLAIM_ROOT="$R/claims"
export FOUNDRY_SOURCE_COMMIT="$(git rev-parse HEAD)"
BIN="$CARGO_TARGET_DIR/debug/foundry"
# In a terminal dedicated to the custodian. Wait for "ready".
python3 -IB docs/acceptance/w3/w23cand/model_counters.py serve "$R" "$R/w32-transport"

# In a separate terminal with the same exports. Use one server at a time.
env -u FOUNDRY_W3_IMAGE -u FOUNDRY_REVIEW_PACK -u FOUNDRY_DIE_BINARY "$BIN" serve --product --db "$R/product.sqlite" --bind 127.0.0.1:38105
# After testing the API-only instance, stop it and start the execution-enabled one.
env -u FOUNDRY_DIE_BINARY -u FOUNDRY_REVIEW_PACK_REGISTRY FOUNDRY_W3_IMAGE="$IMAGE" FOUNDRY_REVIEW_PACK="$R/verify-pack" FOUNDRY_REPO_PATH="$R/repo" FOUNDRY_PRODUCT_REVIEW_SOURCE=b2-w1-source "$BIN" serve --product --db "$R/product.sqlite" --bind 127.0.0.1:38105
```

From a client terminal, confirm the fixture owner session on each server. Send the execution request on the execution-enabled one, restart that server on the same root, and replay the exact request. This client keeps fixture bearer values out of the process argument list.

```bash
python3 - "$R" <<'PY'
import http.client, pathlib, sys
r = pathlib.Path(sys.argv[1])
c = http.client.HTTPConnection("127.0.0.1", 38105)
c.request("GET", "/api/product/session", headers={"Authorization": "Bearer " + (r/"owner").read_text()})
res = c.getresponse()
assert res.status == 200
print(res.read().decode())
PY

python3 - "$R" 200 collected <<'PY'
import http.client, json, pathlib, sys
r = pathlib.Path(sys.argv[1])
c = http.client.HTTPConnection("127.0.0.1", 38105, timeout=610)
c.request("POST", "/api/product/execution", (r/"request.json").read_bytes(),
          {"Content-Type":"application/json", "Authorization":"Bearer " + (r/"owner").read_text(),
           "x-foundry-service":(r/"service").read_text()})
res = c.getresponse()
body = res.read()
assert (res.status, json.loads(body)["state"]) == (int(sys.argv[2]), sys.argv[3]), (res.status, body)
record = r/"first-http-response.json"
if record.exists():
    assert json.loads(record.read_bytes()) == json.loads(body)
else:
    record.write_bytes(body)
print(body.decode())
PY

python3 - "$R" <<'PY'
import json, pathlib, runpy, sys
observe = runpy.run_path("docs/acceptance/w3/w23cand/model_counters.py")["observe"]
s = observe(pathlib.Path(sys.argv[1]))
assert (s["broker_requests"], s["first_requests"], s["ledger"]["delivered"]) == (2, 2, 2)
assert (s["ledger"]["charged"], s["ledger"]["uncertain_hold"]) == (4976, 0)
print(json.dumps(s, sort_keys=True))
PY
```

Compare the first and replay responses, exact grant/run/request/attempt joins, product triple and unchanged observer counts. For the separate loss-after-POST control, prepare another fresh root with the same B01 generator and run `mkdir -m 700 "$R/w32-loss"` followed by `python3 -IB docs/acceptance/w3/w23cand/model_counters.py serve "$R" "$R/w32-loss"` in the custodian terminal. Use the same execution-enabled server and POST commands on that root. For this negative POST use `python3 - "$R" 409 uncertain` with the same client body. Repeat after process restart. The observer must report one frame/POST, H=116,384, actual NULL, zero deliveries and no increment on replay. Other cut positions in B03/B04 have the private pipe/SQLite selectors above. The automatic observation of a child-side delivery loss at a specific socket instruction still needs a parent fault harness. The stock pathname listener control exercises an inert one-frame path. Full integrated-row adjudication still requires the ordinary product execution evidence.

## Changed-file inventory

All paths are relative to the repository root. The inventory covers the preserved candidate plus this completion.

| Area | Files |
|---|---|
| Ledger under `crates/foundry-ledger/src/` | `product.rs`, `product/b3.rs`, `product/b3/schema.sql`, `product/code_change.rs`, `product/code_change/model.rs`, `product/result.rs`, `product/review.rs` |
| Controller under `crates/foundry/src/` | `main.rs`, `selected_review.rs`, `isolation.rs`, `isolation/dispatch.rs`, `isolation/listener.rs`, `isolation/paid_exchange.rs`, `isolation/phases.rs`, `isolation/w31_test.rs` (host fixture) |
| Serving under `crates/foundry-serve/src/` | `lib.rs`, `http.rs`, `auth_http.rs`, `legacy_b3.rs` |
| Tests under `crates/foundry/tests/` | `b3_budget.rs`, `b3_storage.rs`, `w2.rs`, `support/b2_w1.rs`, `support/w2_fixture.rs`, `support/b3/mod.rs`, `support/b3/broker_fixture.py`, `support/b3/commit_cut.c`, `support/b3/http_fixture.rs` |
| Report | `docs/acceptance/b3/w2-implementation-report.md` |

This correction cycle changed only `crates/foundry-ledger/src/product/code_change.rs`, `crates/foundry/tests/b3_budget.rs` and this report.

The pre-existing `graphify-out/GRAPH_REPORT.md` and `graphify-out/graph.json` changes are outside W2. The frozen contract is unchanged. No commit or push was made.

## Parent host HTTP measurement (2026-12-06)

The parent ran both production HTTP lanes on the host against the real serve binary, the real sealed W23 container image and the witness broker. No provider credentials and no real network were used; all model traffic terminated at the fixture witness.

**Image correction.** The instruction above to take `IMAGE` from `docker inspect foundry-product` resolves to the stale tagged `foundry-product:w3b5` (built 2026-11-26, pre-W23-acceptance sources: its `/opt/foundry/die` is the old rustain adapter and its `worker.py`/`model-client` predate `5174225a`). The compiled candidate verifies image files against the current `deploy/` digests and correctly rejected that image (launcher `ValueError`, order marked uncertain, fail-closed). The qualified pinned W23 image is the untagged `sha256:a2aa7a524ce8295890acaeaadeb6abc60cee9600cad38d70bac0cc5d7c85a407` (run.4 pin, built 2026-12-01); its `/opt/foundry/die`, `worker.py` and `model-client` byte-match the current `deploy/` sources. All lanes below used that image. [Positive lane runs](b3-w2-parent-positive4.log) · [Qualified image digest check](/home/cosmo/.hermes/cache/scratch/b3-w2-parent/tmp/b2-w1-runtime-847047-1-1796561870559676761/artifacts/w3-producers/w3-1fa2bc643f3824f1d932e41d94e9ab094b9459fbd4edc63ab2221384d28168c3/runtime-stage.json) (the successful producer's runtime receipt stores the pinned image digest `sha256:a2aa7a52…` in its `image` field; its three `image_files_sha256` values match the current `deploy/` files, and `render_sha256` is the separate rendered-receipt digest)

**Positive lane.** Fresh generator root, witness broker, API-only session check, then the execution-enabled server. POST `/api/product/execution` returned **200 `collected`** with `exit_code:0` and a sealed `artifact_sha256`. Process restart and byte-identical replay POST returned the same 200 `collected` body. The observer reported `broker_accepts=2`, `first_requests=2`, `redirect_requests=0`, two audited frames both HTTP 200, and ledger **S=4976 µUSD (2453+2523), H=0, delivered=2, zero broker errors**. The 400,000 µUSD above-ceiling retry denial and the pinned budget row `operator_ceiling_microusd=300000 / ceiling_microusd=250000` were already covered by B01 pipe assertions; the HTTP lane observed the same budget row. [Evidence](b3-w2-parent-positive5.log)

**Loss contrast lane.** Fresh root; the provider socket was mapped to a deterministic tarpit (accept-and-hold, never replies) so the first broker frame cannot complete. The reservation commits first: the parent observed the `product_model_attempts_v2` row appear as `(epoch=1, fence=1, reserved=116384, actual=NULL, state=uncertain, delivered=0)`, then killed the server with SIGKILL before any settlement could commit. After restart the replay POST returned **409** with `result_commit=null`, `artifact_sha256=null`, the live work-claim deadline, and no second model attempt: exactly one consumed `(order, attempt, run)` triple, ledger **H=116,384 µUSD held, S=0, actual NULL, zero deliveries, budget row unchanged (300000/250000)**. **Post-deadline correction (withdrawn claim).** The dedicated post-deadline script could not start its server (retained log shows `SERVE4 NOT LISTENING` only; [log](b3-w2-parent-loss-postdeadline.log)). In this run the 10-minute claim lease expired at **07:20:23 UTC** and the grant at **07:40:12 UTC**, so roughly 20 minutes were available to observe a post-lease replay, but no server was listening during that window; the interactive retry ran only at 11:58 UTC, after the grant had already expired, and its apparent 403 was not retained in an evidence log, so that claim is withdrawn. No post-lease replay was retained from this first run; the correction-cycle re-measurement below supplies the retained post-expiry observation. The B05 pipe lane covers the deadline-restart boundary. [Evidence](b3-w2-parent-loss1.log) · [Tarpit log](b3-w2-parent-tarpit-lossrun1.log)

**Residual gap.** The automatic observation of a child-side delivery loss at a specific socket instruction still needs a parent fault harness (unchanged from above). Everything else the W1 contract routes to W2 parent measurement — production HTTP positive delivery, restart replay, budget joins and the uncertain-hold loss contrast — is now measured on the host.

## Parent host HTTP re-measurement (2026-12-06, correction cycle)

Re-measurement after the W2 adjudication (verdict WITHHELD, 5 MUST findings) closed the two parent-side findings (1: replay-state characterization and post-deadline evidence; 2: byte-level replay equality and fixed budget-row HTTP observation). Both lanes were re-run end-to-end on fresh generator roots with the rebuilt candidate binary (post-implementer-correction) and the pinned image `sha256:a2aa7a52…`. The lane scripts live in the parent scratch (`b3-w2-parent-positive-v4.sh`, `b3-w2-parent-loss-v2.sh`); each run writes one self-contained evidence log.

**Positive lane v4 (root `…847047-1-1796561870559676761`).** API-only session check 200, then execution-enabled serve: POST `/api/product/execution` returned 200 `collected` (`exit_code:0`, sealed `artifact_sha256:352ec5f4…`). **Strict byte-level replay equality:** after a full serve restart, the replay POST response bytes were asserted equal to the original response bytes — `REPLAY_OK exact bytes equal (len=1253)` (the earlier lane compared semantic equality only). **Fixed budget-row HTTP observation:** `product_exec_budget_v1` read from the lane's own product DB after execution — `BUDGET_ROW_OK [[300000, 250000, "fixture-grant", 1]]` (ceiling 300000, pinned 250000, one row). Observer: `broker_accepts=2`, `first_requests=2`, both audited frames HTTP 200, `broker_errors=[]`; ledger **S=4976 µUSD (2453+2523), H=0, delivered=2, uncertain_hold=0**. [Evidence](b3-w2-parent-positive8.log)

**Loss contrast lane v2 (root `…849499-1-1796561948487295527`).** Same tarpit design, made self-contained and single-log: reservation row committed `(epoch=1, fence=1, reserved=116384, actual=NULL, delivered=0)`; server SIGKILLed before first-frame settlement; post-kill replay returned **409 with `state:"reserved"` and the live claim-lease deadline** (REPLAY1, 12:59:39 UTC). The script then **waited inside the run for the 10-minute claim-lease expiry** (`LEASE_DEADLINE 2026-12-06T13:09:35Z … waiting 610.7s → LEASE_EXPIRED`) and re-observed over HTTP **while the grant window was still open**: REPLAY2 (13:09:50) again **409 with `state:"reserved"`**, `result_commit=null`, `artifact_sha256=null`, no second model attempt. Final ledger: exactly one consumed `(order, attempt, run)` triple, **H=116,384 µUSD held, S=0, actual NULL, delivered=0**, budget row unchanged `[300000, 250000]`, `stops=[]`. State characterization (recorded, not a transition): the `product_model_attempts_v2` row read `state=uncertain` already at the reservation observation (12:59:35 UTC, before SIGKILL) and read the same `state=uncertain` at the final ledger query — no database-layer state transition was observed between those two sampled reads. The literal string `reserved` appears only in the HTTP replay response body (REPLAY1 and REPLAY2 both report `state:"reserved"` with the claim-lease deadline), which does not change at lease expiry; this payload/body split is recorded as the lane's stated characterization rather than a defect. [Evidence](b3-w2-parent-loss2.log)

Both lanes exited 0 (`POSITIVE_LANE_RC=0`, `LOSS_LANE_RC=0`). Findings 3, 4 and 5 were closed on the implementer side (see the correction section above): admission-replay raw-stimulus comparison, first-stop race and order isolation tests, and the offline-`status` triple requirement now enforced in `code_change.rs` with `c01_offline_status_requires_consumed_run`.
