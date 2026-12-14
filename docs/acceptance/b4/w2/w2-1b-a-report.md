# B4 W2 stage 1b-a · 2026-12-10

**Decision.** The feature-on B1 CLI fixture expects a fresh approval without the collection evidence required since B2. Its refusal is the intended product behavior. The G1 amendment is implemented. The campaign-pinned example built, all 23 example tests passed, and all four negative builds refused. No B4 live row ran, no paid call occurred and all 21 register rows retain NOT-RUN.

Worktree `w3-integration` at `d1595162c0ff1dde8b0389a3ec00e1635928d8dd`, with the six W2-1a working files present on entry. Product baseline `b284442d52fa68d12ec6a4a5f3cfe7144480deba`. Below, X = `crates/foundry/examples/b4-provision.rs`, C = `docs/acceptance/b4/w1-contract.md`, P = `crates/foundry-ledger/src/product.rs`, CC = `crates/foundry-ledger/src/product/code_change.rs`, M = `crates/foundry/src/main.rs`. Parent evidence filenames refer to `/home/cosmo/foundry/.hermes/evidence/plan-review-20261129/`.

## Task 0 · B1 approval failure

**Exact error.** `prepare_approval` succeeds. `approve_product` returns `ProductError::Database` carrying SQLite `SQLITE_ERROR` (1), `no such table: product_code_tasks_v1`. This diagnosis combines the frozen error conversion, the durable fixture state and a read-only replay of the failing SELECT. The CLI deliberately prints only `product approval unavailable` and exits 1 at M:1102–1125.

- The bounded selection reproduced the parent failure at `crates/foundry/tests/b1_approve_cli.rs:363`. The test finalizes a local review result at line 232, then supplies that result's run, generation, commit and tuple to a fresh CLI at line 349. Its shared fixture admits a synthetic `dep-bump` at `crates/foundry-line/tests/support/product_result_fixture.rs:804–851` and uses a fixed review host at line 1178. This fixture never authorizes and collects a code-change task.
- After the failing process exited, read-only queries against **this run's own synthetic database** found schema 4, one finalized result at lifecycle/attempt/run/generation 1/1/7/0, order head `waiting`, one `prepared` operation, one `reserved` grant, zero outcomes and zero approval/result side bindings. The operations insert and transaction commit at P:4298–4308 establish which half of the chained CLI call succeeded.
- After the strict local-result check at P:4537, the feature-on fresh-write path calls `require_approval_collection` at P:4554. CC:956–965 applies it to schema 4 or 5. The calls are `collected → load_task → task_evidence` at CC:879,319,280. The SELECT at CC:284 starts from `product_code_tasks_v1` and also requires an acknowledged `github-issue` and its original snapshot. The schema contained none of `product_code_tasks_v1`, `product_producers_v1`, `product_issue_first_v1`. Preparing the source SELECT inside a read-only `SELECT 1 FROM (...)` on that database returned the exact SQLite error above, before any rows could be read. The query's `?` and P:252–261 propagate the database error. CLI stderr itself does not expose the Rust variant.
- **Classification: stale positive test under these features.** B2 explicitly requires original producer collection for every fresh v4 approval, including earlier readable local results, and provisions the producer-side tables at authorization. Its E03 fixture distinguishes intact and missing collection. See `docs/acceptance/w2/acceptance.md:24–30` and `docs/acceptance/w2/hunk-provenance.md:10`. Recommended regression disposition is to keep B1's original success coverage on its intended profile and use a genuinely collected code-change fixture for a feature-on success expectation. The B3 lane commands at `docs/acceptance/b3/w5-implementation-report.md:59–86` omit this test. Parent control, rerun1, rerun2 and nocapture logs reproduce the same CLI refusal with and without the W2-1a Cargo change. The broad feature-on lane therefore still has a known failure.
- **Can this same missing-table condition affect a contract-valid B4 LV10? No. LV12 completed replay? No.** LV02 requires the authorized task, LV04 its producer, and C:301,305 require the collected and finalized result before the human approval. Schema 5 enforces the same fresh-write gate. A store lacking that evidence cannot qualify for LV10. C:317–320 requires the original completed operation for LV12. P:4211 and P:4423–4491 reacquire and revalidate its persisted outcome and return before the fresh collection check. The parent reported 4/0 for `b3_evaluation` in `b4-w2-1a-parent-selftest-summary.txt`. Its collection/finalization and successful approval at `crates/foundry/tests/b3_evaluation.rs:174,196,318,995` use the same methods through `crates/foundry-serve/src/approval_service.rs:135`. This is method-path corroboration. The real B4 CLI, actors, lease validity and byte replay await LV10/LV12.

## Task 1 · Child ABI and checks

The fixed descriptor table is at X:18–27. `custody.py` must mirror it. G1 takes ownership of all three slots before opening the registry or any path operand at X:1440–1449.

| FD | Inherited object | Required use |
|---:|---|---|
| 3 | Locked ticket description | O_RDWR and O_APPEND, uninterrupted exclusive OFD lock on byte 0 and child's PID witness on byte 1 |
| 4 | Private child acknowledgement channel | Existing credential-checked SOCK_SEQPACKET offer, challenge and release |
| 5 | Authorized LV04 POST description | O_RDONLY instance of the sealed memfd, retained across G1 and dispatch by custody |

**Body predicate and records.** X:391,399,690 define the required `body_description` object on registry `operands.pins` and each ticket `binding`. Its exact keys are `dev` (u64), `ino` (u64), `len` (u64 bytes) and `seals` (nonnegative i32 kernel mask), expressed as JSON integers. All four are required, duplicate and unknown fields refuse. Digests retain their 64 lowercase hex encoding. The existing `post = {pin:{path,chain},sha256}` still binds the original private path and authorized bytes. No descriptor number or path override is accepted from the caller. The operands record precedes the claim. X:738 validates the length and required seal bits, X:774 copies the recorded identity into the claim's expected ticket binding, and X:866 checks it against both durable ticket rows. The outcome row repeats that binding.

At X:1226, G1 requires successful F_GET_SEALS containing SEAL, WRITE, GROW and SHRINK, read-only access, regular type, nlink 0, euid owner, mode exactly 0600, fstatfs tmpfs, and exact equality of dev, ino, length and the **full actual seal mask** to the pin. The length must be ≤8192. G1 uses positional reads starting at zero and compares SHA-256 of the exact bytes to the authorized digest before decoding the POST. These reads preserve the shared description offset. X:1349 opens the original path only by its checked O_PATH metadata. C:60's read-only open is realized by custody acquiring the surviving O_RDONLY description after sealing and closing the creating writer before allocation. G1's inode checks complement the reader's KCMP_FILE proof at dispatch.

**Owner-session predicate, applied by G1.** The path chain passes the no-follow ancestor walk. The original session opens with O_PATH. The pinned view has a different (dev, ino) from the source. Its O_RDONLY|O_NOFOLLOW open at the checked parent matches the pinned identity. Then `sealed_view` requires **fstatfs = TMPFS_MAGIC, regular file, nlink = 1, uid = geteuid(), mode & 07777 = 0400**, and an **openat on that same parent and leaf with O_WRONLY|O_NONBLOCK|O_CLOEXEC|O_NOFOLLOW returning −1 with EACCES or EAGAIN**. Success closes the probe fd immediately and returns `writable_view`. Every other write-open errno returns `view_write_errno`. A final AT_SYMLINK_NOFOLLOW stat must match the read fd's dev, ino, mode, uid and nlink. Only then does G1 read the bounded private bearer. See X:221,227,288,291,1253,1352,1370. The custody-held read lease is a separate lifetime obligation. An EACCES observation alone proves only that open was refused.

**Amendments and fixtures.** C:31,57–60,64 specify the three descriptors, record identity and rehash. C:35 specifies the leased CLI view and same-UID limitation. `docs/acceptance/b4/w1/amendments.md:406,414,422` record A1, A2 and A3, with A4's retained boundaries in the last entry. `docs/acceptance/b4/w1/manifest.tsv:2,5` update the contract and amendment identities. The W2-1a feature selection remains at `crates/foundry/Cargo.toml:12–17`. Ticket locking, ACK framing, campaign serialization and CAS semantics follow W2-1a. The sole change to their inputs is the new binding.

X:1811,1876 exercise the changed registry and ticket bindings. X:1930 discovers an actually writable tmpfs in the prescribed order, creates a unique mode-0700 subdirectory and uses the fixture's drop cleanup. All candidates failing is a hard test failure. X:1957,1982,2001,2040,2050 cover sealed success, unsealed and partial seal sets, different pre-seal bytes, wrong dev/ino/length/mask, 8192 and 8193 bytes, closed JSON shape, a closed fd 5 and an actual fd 3/5 swap in an owned fork child. X:2094,2123,2146 cover O_PATH, substitution/symlink/source alias, write-open success, unexpected errno, changed leaf identity, mode 0400 refusal and the read lease with SIGIO ignored. These tests use synthetic data.

## Commands and results

All Cargo commands ran from the worktree with the following environment. The campaign path was a compile-time string only. A private subdirectory created with `mktemp -d "$TMPDIR/b4-triage-XXXXXXXX"` supplied TMPDIR for the B1 run. Its path was used to identify only that run's fixture for the read-only queries. The temporary fixtures and logs were removed after recording results.

```bash
export CARGO_NET_OFFLINE=true CARGO_INCREMENTAL=0
unset CARGO_TARGET_DIR
pin=/home/cosmo/foundry-b4/campaign/E/W3/registry.json
build=(timeout 600 cargo build --locked --offline -j 1 -p foundry --features product-pack-pins,b4-provision --example b4-provision)

timeout 300 cargo test --locked --offline -j 1 -p foundry --features p2-test-support,product-pack-pins --test b1_approve_cli -- --nocapture --test-threads=1
env B4_REGISTRY_PATH="$pin" "${build[@]}"
env B4_REGISTRY_PATH="$pin" timeout 600 cargo test --locked --offline -j 1 -p foundry --features product-pack-pins,b4-provision --example b4-provision -- --test-threads=1
env -u B4_REGISTRY_PATH "${build[@]}"
env B4_REGISTRY_PATH=relative/registry.json "${build[@]}"
env B4_REGISTRY_PATH=/home/cosmo/foundry-b4/campaign/E/W3/../W3/registry.json "${build[@]}"
env B4_REGISTRY_PATH="$pin" timeout 600 cargo build --locked --offline -j 1 -p foundry --features product-pack-pins --example b4-provision
```

| Selection | Exit | Result |
|---|---:|---|
| B1 CLI, two tests | 101 | `test result: FAILED. 1 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 29.55s` |
| Campaign-pinned example | 0 | Finished dev profile in 4.08s |
| Campaign-pinned example tests | 0 | `test result: ok. 23 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.02s` |
| Missing pin | 101 | E0080, `B4_REGISTRY_PATH required at compile time` |
| Relative pin | 101 | E0080, `B4_REGISTRY_PATH must be a canonical absolute file path` |
| Noncanonical pin with `..` | 101 | Same E0080 canonical-path diagnostic |
| Explicit example with feature off | 101 | Cargo reports target `b4-provision` requires the feature `b4-provision` |

The intermediate positive build exited 0, and the first example test invocation exited 0 with `test result: ok. 21 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.02s`. Builds emit no test-result line. X:65,71 implement the lexical compile-time check. Physical canonicalization and path identity are execution checks at X:1457 and X:227. No campaign registry was opened.

The allowlisted fixture queries used Python sqlite3 URI `mode=ro` and selected schema version, task kind, phase, grant-state counts, result coordinates, head state, outcome/binding counts and presence of the three public schema names above. Both inspection commands exited 0. `git diff --exit-code b284442d52fa68d12ec6a4a5f3cfe7144480deba -- crates/foundry/src crates/foundry-ledger crates/foundry-line crates/foundry-serve crates/foundry-exec deploy Cargo.lock` exited 0 with empty output. Cargo.lock SHA-256 on entry and at completion was `9b3c0e0e58ecf3bf9c35dbfaa982fce7325ee3d6e1b2ba1e747551e236e972db`. The final rustfmt check, manifest verification of all five rows and git diff whitespace check each exited 0.

## Parent qualification and next-stage questions

- **1b-b · custody.py and lane.py.** How will custody retain the same read-only body description from preallocation through dispatch, exclude writable aliases and mappings, keep all three exec slots distinct, and close unintended copies in other children? The writer seals before publishing operands. The reader and client need the stable read-only description before allocation. G1 and the LV04 client receive it only for their designated operations. Preserve the byte-0 OFD lock across selectors and the byte-1 PID witness. Carry forward the W2-1a frame, authenticated endpoints, deadline and serial append obligations. Under `/usr/bin/python3 -I` use a pinned import strategy for any shared definitions. The script directory is absent from the isolated import search path.
- **1b-b · CLI view lifetime.** How will custody pin the production tmpfs directory and view inode, close writers, install SIGIO handling before F_SETLEASE(F_RDLCK), verify F_GETLEASE and handle a break or lost holder through child exit? Probe 8 establishes the memfd seals and proc magic-link behavior. M:669 and probes 9/9c establish the need for, and feasibility of, the named view. Probes 2/6/7 supply the unprivileged mount refusals. The kernel refusal and unit tests supply no proof against same-UID chmod (G6).
- **1c · observe.py.** How will the reader remain an ancestor through custody loss, independently compare ticket and body open descriptions, correlate the PID/OFD lock evidence, and apply the loss oracle whenever a kernel interval is unavailable? Probe 1 phases 3–4 support PR_SET_CHILD_SUBREAPER before spawning the tree. Probes 1/10 supply the lock and descendant-comparison evidence. Probe 10 prints a conflicting decoded PID of 0 even though the raw PID bytes are all ones. Probe 1 explicitly decodes the byte-0 conflict as −1. Use the target ABI for the fixture's independent lock decoding. A scoped syscall sample and a KCMP comparison cannot fill gaps in an independent event stream. With perf unavailable, C:197–203 and the reader-loss dispositions govern whether any release qualifies.
- **Unverified in this sandbox.** Production-path view and lease continuity, actual custody exec/ACK, reader KCMP_FILE and loss handling, independently counted SQLite method entry/commit, live CLI and byte replay, dispatch and deployment qualification need the parent's later stages. No namespace, mount or ptrace probe was repeated. The full B3 register and target-less package regression are parent-owned. Independent amendment adjudication is pending under C:5.

## Correction after amendment review R1

2026-12-13 · Implementer record under owner continuation 1581637348616048862. Independent review R1 withheld acceptance. The corrected source built. Of the 23 serial example tests, 21 passed and two reached the required hard failure for lack of a permitted writable tmpfs. The parent still needs to exercise successful view creation, use and cleanup on the host and measure confinement. All 21 B4 rows retain NOT-RUN, with zero paid product calls.

| R1 finding | Implementer verification and change |
|---|---|
| D1 accepted | The ledger's old and new sentences match C:23 in their respective sources. The original D1 entry is byte-identical to the entry on arrival. |
| A1, C:5 form | Confirmed. The original entry summarized five edits. W2-1b-a-A1-R1 quotes the complete old and new lines at C:31, 57, 58, 60 and 64. |
| A2, C:5 form and LV07 | Confirmed. The original entry quoted a fragment of C:35 and omitted LV07. C:228 defines the service-file argument and C:252–253 uses it for status. In `scripts/b4/custody.py`, line 594 expands the `SA` defined at line 569 with `$SERVICE_VIEW`. W2-1b-a-A2-R1 quotes both C:35 lines and includes LV07. |
| A3, C:5 form and confinement | Confirmed. On entry, `Scratch::view_tmpfs` took `TMPDIR` from the environment, opened each candidate before testing for tmpfs and created the child by path. Its destructor used recursive pathname deletion. Exhaustion already panicked. The old code supports the finding without establishing any historical access to a protected target. W2-1b-a-A3-R1 quotes the previous and corrected implementations. A3 changes no W1 contract line. C:5 sets the record and review requirements. No express contract clause grants an implementation-only amendment. Parent A3 and the owner continuation supply the implementation authority. |

The contract quotations use `git show d1595162c0ff1dde8b0389a3ec00e1635928d8dd:docs/acceptance/b4/w1-contract.md` for old text and the working copy of the same file for new text (SHA-256 `c5f438a78f7ef2ffc49fd9d9d6f407d0bfc435e89ff57dd618bdef04a0f2f4b9`). The 12 quoted lines matched their sources byte for byte, including LF. The A3 preimage is the example on arrival (SHA-256 `d85020cd9f395f08382af1b82192496f7b866bb9e5c03eceff624a13ff8c4d7d`). Its two quoted blocks and the three corrected blocks matched their respective source files. The 394 frozen ledger lines match the Git preimage. Removing the three new pointers from the historical entries reproduced the entire ledger on arrival. Only the ledger member changed in this correction's W1 manifest. All five SHA-256, Git blob, byte and LF counts matched before and after refresh.

**Fixture rule.** The test considers only `/run/user/<euid>` and then `/dev/shm`. Before opening a candidate it checks canonical spelling and uses its device and the calling process's mount table to exclude bind aliases. The mount check matters because a bind mount can retain a canonical pathname. A single `openat2` with `RESOLVE_NO_SYMLINKS` and directory/no-follow/close-on-exec flags opens the candidate. The descriptor must match the pre-open device/inode and identify tmpfs. The runtime directory must belong to the effective UID and have no group/other access. Shared memory must belong to UID 0 and have its sticky bit set.

A successful `mkdirat` on that descriptor establishes writability. A relative directory open disallows symlinks and mount crossings, and the child descriptor must identify an effective-UID-owned directory with mode exactly 0700. Both tests create and read their fixture files through this descriptor. Cleanup compares the named child's device/inode with the recorded pair before removing known leaf names relative to the child and again immediately before `unlinkat(AT_REMOVEDIR)` relative to the parent. An identity mismatch fails the test. Exhausting the candidates also fails the test. Ordinary worktree scratch retains its separate destructor.

**Local commands and outcomes.** These seven Cargo invocations ran serially from the worktree. No Cargo build or check executed a test.

```bash
export CARGO_NET_OFFLINE=true CARGO_INCREMENTAL=0
unset CARGO_TARGET_DIR
pin=/home/cosmo/foundry-b4/campaign/E/W3/registry.json
build=(timeout 600 cargo build --locked --offline -j 1 -p foundry --features product-pack-pins,b4-provision --example b4-provision)

env B4_REGISTRY_PATH="$pin" "${build[@]}"
env B4_REGISTRY_PATH="$pin" timeout 600 cargo test --locked --offline -j 1 -p foundry --features product-pack-pins,b4-provision --example b4-provision -- --test-threads=1
env -u B4_REGISTRY_PATH "${build[@]}"
env B4_REGISTRY_PATH=relative/registry.json "${build[@]}"
env B4_REGISTRY_PATH=/home/cosmo/foundry-b4/campaign/E/W3/../W3/registry.json "${build[@]}"
env B4_REGISTRY_PATH="$pin" timeout 600 cargo build --locked --offline -j 1 -p foundry --features product-pack-pins --example b4-provision
env B4_REGISTRY_PATH= timeout 600 cargo check --locked --offline -j 1 -p foundry --features p2-test-support,product-pack-pins --examples
```

| Invocation | Exit | Observation |
|---|---:|---|
| Pinned build | 0 | Built the example |
| Pinned serial suite | 101 | 23 ran, 21 passed, 2 failed, 0 ignored, 0 measured, 0 filtered out |
| Missing pin | 101 | E0080, compile-time pin required |
| Relative pin | 101 | E0080, canonical absolute file path required |
| Pin containing `..` | 101 | E0080, canonical absolute file path required |
| Example with feature off | 101 | Cargo required the `b4-provision` feature |
| All examples check with empty pin and the specified features | 0 | Check completed |

Both `session_view_kernel_refusal` and `session_view_lease_requires_private_read_mode` stopped in `Scratch::view_tmpfs` with “session-view tests require a permitted writable tmpfs at /run/user/<euid> or /dev/shm”. Here `/run/user/1000` was a read-only mount and `/dev/shm` had UID 1000 and mode 0755. Their subsequent assertions and successful cleanup need the host run. The production source prefix and all 23 original test names matched the preimage. Local checks included `rustfmt --edition 2024 --check crates/foundry/examples/b4-provision.rs`, `git diff --check`, `git status --porcelain=v1 --untracked-files=all` and `sha256sum crates/foundry/examples/b4-provision.rs docs/acceptance/b4/w1/amendments.md docs/acceptance/b4/w1/manifest.tsv docs/acceptance/b4/w2/w2-1b-a-report.md`.

**Parent host measurement (pending).** Run the following in Bash from the integration worktree as its unprivileged fixture owner with a permitted writable tmpfs. The first run identifies the exact test harness selected by Cargo. The second traces that harness and its descendants. Keep the output in the private measurement directory. This sandbox blocks ptrace.

```bash
set -euo pipefail
unset CARGO_TARGET_DIR
export CARGO_NET_OFFLINE=true CARGO_INCREMENTAL=0
pin=/home/cosmo/foundry-b4/campaign/E/W3/registry.json
measurement=$(mktemp -d /tmp/b4-r1-host-XXXXXXXX)
env B4_REGISTRY_PATH="$pin" timeout 600 cargo test --locked --offline -j 1 -p foundry --features product-pack-pins,b4-provision --example b4-provision -- --test-threads=1 2>&1 | tee "$measurement/cargo.log"
harness=$(sed -nE 's@^ *Running unittests examples/b4-provision\.rs \((target/debug/examples/b4_provision-[[:xdigit:]]+)\)$@\1@p' "$measurement/cargo.log")
test -x "$harness"
env TMPDIR="$measurement/unused-tmpdir" timeout 120 strace -f -yy -s 4096 -e trace=%file,fstatfs,bind,connect,kill,tkill,tgkill,pidfd_open,pidfd_send_signal -o "$measurement/syscalls.log" "$harness" --test-threads=1 | tee "$measurement/tests.log"
for summary in "$measurement/cargo.log" "$measurement/tests.log"; do
    rg -F '23 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out' "$summary"
done
rg 'b4-view-|mkdirat\(|unlinkat\(' "$measurement/syscalls.log"
```

Check both test summaries and inspect the decoded dirfds in the full trace. For both view fixtures, establish creation under an approved parent, operations through the same child and final removal at the retained parent. Check successful and failed calls for the unused TMPDIR, campaign pin, HIST, provider directory, excluded worktrees, `target/w31`, excluded PID and port 17723. Record the counts, trace identity and any gap for independent review. The R1 verdict remains WITHHELD pending re-adjudication.

## Correction after amendment review R2

**2026-12-13 · Implementer record.** The independent R2 verdict at `b4-w2-amendment-review-r2.log`, lines 4567–4613, is **WITHHELD**. This correction implements the remaining part of MUST 1 under continuation `1581637348616048862`. The four working files matched all four supplied SHA-256 values and their corresponding files in `/home/cosmo/foundry/.hermes/evidence/plan-review-20261129/b4-w2-amd-corr2-pre/` before editing.

| R2 finding | Source check and disposition |
|---|---|
| A3 lookup traversal | Confirmed at preimage line 1965. Computing the canonical path follows symlinks before comparing the result. The corrected mount and component lookups disable symlink traversal in the kernel. |
| A3 mount identity | Confirmed at preimage lines 1968–2007. The old code inspected the path and mount table, then opened the absolute candidate with mount crossings enabled. Its inode check came after the open. The corrected code acquires a mount descriptor, validates it, confines descent to that mount, and authorizes creation on the final descriptor itself. |
| A3 final removal | Confirmed at preimage lines 2072–2082. Two separate name lookups allowed replacement between the check and removal. Cleanup now claims the name, verifies the claimed entry and uses the retained descriptors. The final name race is described below. |
| A3 hard failure and ledger wording | Confirmed. Both view tests share the constructor and both reached its exhaustion panic locally. R1's sentence about child opens was too broad. Descriptor-relative fixture helper opens use both resolution restrictions. The production write probe at line 1260 uses `openat` with `O_NOFOLLOW` and has no mount-crossing restriction. A3-R2 supplies the narrower sentence and A3-R1 points to it. |
| Closed R1 findings and authority | D1's sentences match their respective C:23 texts and Cargo enforces the feature and pin. The ten A1 and two A2 line quotations match their sources. C:228/253 and the custody status template confirm LV07 consumes the service view. The A3-R1 implementation record remains recoverable byte for byte. R2 closed its C:5 form and recorded the lack of an express implementation-only clause as a qualification under Parent A3 and the continuation. |
| Forced-run evidence index (SHOULD 1) | R2 reports 475 trace lines against 477 in the index and distinguishes the loaded scratch-path shim from the evidence-directory binary. That host evidence was outside the four correction files. Its verification and index correction remain with the parent. |

**Fixture search and cleanup.** Only `/run/user/<euid>` and then `/dev/shm` are candidates. The mount table must show a whole tmpfs covering the candidate, with no intervening or stacked mount at its path and no second presentation of that directory on the device. The absolute mount-point open uses `O_PATH|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC` and `RESOLVE_NO_SYMLINKS`. The metadata-only descriptor permits empty-path `statx`, `fstatfs` and relative lookup. It must report a supported and set mount-root bit, the selected mount ID and device, and tmpfs. Each remaining component opens from the preceding descriptor with `RESOLVE_NO_SYMLINKS|RESOLVE_NO_XDEV`. The final descriptor must identify the same tmpfs mount and satisfy the ownership and mode rule (effective UID and no group/other access for runtime, UID 0 and sticky for shared memory). Its mount ID selects the entry for the fresh device, location and single-presentation check. The subsequent `mkdirat` uses that very descriptor. Failure to obtain a permitted writable parent still fails the test.

Cleanup verifies the original name, claims it with `renameat2(RENAME_NOREPLACE)` and verifies the tombstone before removing either known leaf relative to the retained child. It verifies the tombstone again before `unlinkat(AT_REMOVEDIR)` relative to the retained parent. A claim error or identity failure stops further removal and fails the test. Replacement at the original name after the claim is outside this removal. A same-UID process can still replace the tombstone after the last check. Directory removal succeeds only on an empty directory and refuses a mount point. Under the stated fixture layout these tmpfs parents hold no protected path as an empty directory. The mount checks concern this namespace at the time of inspection. Initial lookup can acquire and reject a metadata-only descriptor for a substituted mount. An additional presentation could appear after the final inspection. Retaining the verified descriptors pins the objects used for fixture operations.

**Exact text and integrity.** W2-1b-a-A3-R2 quotes three old/new Rust block pairs. The old text is from the preserved `b4-provision.rs` above (SHA-256 `a1c8406c282bacc5539e0111c01e4718b72528e1fc17f47339b2062b0c0fbd5d`). The new text is from `crates/foundry/examples/b4-provision.rs` (SHA-256 `bb5458d60b06024224598dce7432095b7401570165b859b5c51269e67845e23b`). Substituting exactly the three blocks, including their terminating LFs, reproduces the complete working example. The first 1548 Rust lines and the bodies of all 23 tests retain their preimage bytes. Removing the single A3-R1 pointer and new entry reproduces the starting ledger. Its first 394 lines match the frozen Git source at `d1595162c0ff1dde8b0389a3ec00e1635928d8dd`. Recomputing SHA-256, Git blob SHA-1, bytes and LF counts for the five W1 members changed only the ledger row. Affected rows and invalidated B4 observations are both **none**.

**Local commands and results.** Seven Cargo commands ran serially. The pin was a compile-time string. The commands below show the executed invocations with the environment and Bash array used by the local log wrapper.

```bash
export CARGO_NET_OFFLINE=true CARGO_INCREMENTAL=0
unset CARGO_TARGET_DIR
pin=/home/cosmo/foundry-b4/campaign/E/W3/registry.json
build=(timeout 600 cargo build --locked --offline -j 1 -p foundry --features product-pack-pins,b4-provision --example b4-provision)

env B4_REGISTRY_PATH="$pin" "${build[@]}"
env B4_REGISTRY_PATH="$pin" timeout 600 cargo test --locked --offline -j 1 -p foundry --features product-pack-pins,b4-provision --example b4-provision -- --test-threads=1
env -u B4_REGISTRY_PATH "${build[@]}"
env B4_REGISTRY_PATH=relative/registry.json "${build[@]}"
env B4_REGISTRY_PATH=/home/cosmo/foundry-b4/campaign/E/W3/../W3/registry.json "${build[@]}"
env B4_REGISTRY_PATH="$pin" timeout 600 cargo build --locked --offline -j 1 -p foundry --features product-pack-pins --example b4-provision
env B4_REGISTRY_PATH= timeout 600 cargo check --locked --offline -j 1 -p foundry --features p2-test-support,product-pack-pins --examples
```

| Invocation | Exit | Observed result |
|---|---:|---|
| Pinned build | 0 | Built the example |
| Pinned serial suite | 101 | 23 ran, 21 passed, 2 failed, 0 ignored, 0 measured, 0 filtered out |
| Missing pin | 101 | E0080, B4_REGISTRY_PATH required at compile time |
| Relative pin | 101 | E0080, canonical absolute file path required |
| Pin containing `..` | 101 | E0080, canonical absolute file path required |
| Missing example feature | 101 | Cargo required the b4-provision feature |
| Examples check with empty pin | 0 | Completed |

Both failures, `session_view_kernel_refusal` and `session_view_lease_requires_private_read_mode`, reported “session-view tests require a permitted writable tmpfs at /run/user/<euid> or /dev/shm”. Neither reached successful fixture creation or cleanup. Single-file formatting and final worktree checks used the following commands. The initial format check found one line to wrap. The repeated check passed.

```bash
rustfmt --edition 2024 --check crates/foundry/examples/b4-provision.rs
rustfmt --edition 2024 crates/foundry/examples/b4-provision.rs
rustfmt --edition 2024 --check crates/foundry/examples/b4-provision.rs
git diff --check
git status --porcelain=v1 --untracked-files=all
sha256sum crates/foundry/examples/b4-provision.rs docs/acceptance/b4/w1/amendments.md docs/acceptance/b4/w1/manifest.tsv docs/acceptance/b4/w2/w2-1b-a-report.md
```

**Parent host measurement pending.** The parent owns the untraced suite on permitted writable tmpfs, the traced suite and the forced second-candidate run. The earlier forced run exercised canonicalization failure. The corrected selector has no canonicalization call, so the new trace needs to establish refusal of the first candidate and both fixtures' creation, claim and removal on the second. This sandbox blocks ptrace. Successful cleanup, the host traces and an independent decision on the corrected implementation remain outstanding.

## Correction after amendment review R3

**2026-12-13 · Implementer record.** The independent decision is **WITHHELD** in `/home/cosmo/foundry/.hermes/evidence/plan-review-20261129/b4-w2-amendment-review-r3.log`, lines 4293–4332. This task addresses the remaining part of MUST 1 under owner continuation `1581637348616048862`. All four working inputs matched the supplied SHA-256 values and the corresponding bytes in the sibling `b4-w2-amd-corr3-pre/` directory before editing.

| Finding | Confirmation against the R3 preimage | Change in the example |
|---|---|---|
| Visibility before opening | Lines 1978 and 2000 dropped the parent ID and missed a covering mount at a strict ancestor. The mount-ID check at line 2030 ran after the absolute open. | Retain parent IDs and prove visibility from mountinfo before opening a candidate. |
| Descriptor and spelling | Lines 2036–2039 descended from the mount root. A same-mount rename during descent could separate the descriptor from the spelling checked at line 2057. | Accept only an exact mount point and keep its verified descriptor through creation. |
| Rename side effect | Lines 2115–2130 checked the source before claiming it. A replacement could be moved before the next check because the rename flag protected only the destination. | Eliminate the rename and tombstone. Check the original name before leaf cleanup and immediately before final removal. |

**Fixture selection.** Try `/run/user/<euid>` followed by `/dev/shm`. Before lookup, require the exact mount point of a whole tmpfs, refuse any stack at that point or second presentation of its filesystem root on the same device, and follow its mount-parent IDs to a mount at `/`. Every strict mount-point prefix of the candidate must occur in that chain. Refusing even a lower stack preserves the prior stack restriction and avoids using table order as proof of visibility. A runtime directory inside another mount is skipped before opening it, so that host tries shared memory. One absolute `openat2` with `RESOLVE_NO_SYMLINKS` supplies the descriptor for the mount-root, mount-ID, device, tmpfs, owner and mode checks. Runtime requires effective-UID ownership with no group or other access. Shared memory requires UID 0 and sticky mode. The descriptor's mount ID selects the fresh table entry for the device, spelling, visibility and alias recheck. Creation uses `mkdirat` on the same descriptor.

**Cleanup and limits.** Cleanup compares the original name under the retained parent with the retained child's device and inode, unlinks the two known leaves through the retained child, and repeats the original-name check immediately before parent-relative `unlinkat(AT_REMOVEDIR)`. A mismatch stops further cleanup. A same-UID process can still replace that entry between the last check and removal. This kernel offers neither an expected-inode condition nor removal by directory fd. The call removes only an empty directory and refuses a mount point. A topology change after inspection can expose another mount to the metadata open or add an alias after the fresh table check. Actual host opens, successful creation and removal, and fixture residue need measurement. The sandbox run did not reach successful session-view setup or cleanup.

**Text and integrity.** W2-1b-a-A3-R3 quotes three LF-terminated old/new block pairs from `b4-w2-amd-corr3-pre/b4-provision.rs` (SHA-256 `bb5458d60b06024224598dce7432095b7401570165b859b5c51269e67845e23b`) and `crates/foundry/examples/b4-provision.rs` (SHA-256 `405e53f64918afb8cb693d8efe2c95e699db62b7c39c5529babe9215d7a9ebc9`). Reading the quotations back from the ledger and applying all three substitutions reproduced the complete working file. Lines 1–1548 and all 23 test bodies match the preimage. Removing the A3-R2 pointer and appended A3-R3 entry recovers the prior ledger. Its first 394 lines match commit `d1595162c0ff1dde8b0389a3ec00e1635928d8dd`. Recomputing SHA-256, Git blob SHA-1, bytes and LF counts for all five W1 members changed only manifest row 5, for the ledger. Affected register rows and invalidated observations are both **none**.

**Sandbox commands and counts.** These seven Cargo invocations ran serially in Bash. Each used the worktree's default target directory, one job and a 600-second timeout.

```bash
export CARGO_NET_OFFLINE=true CARGO_INCREMENTAL=0
unset CARGO_TARGET_DIR
pin=/home/cosmo/foundry-b4/campaign/E/W3/registry.json
build=(timeout 600 cargo build --locked --offline -j 1 -p foundry --features product-pack-pins,b4-provision --example b4-provision)

env B4_REGISTRY_PATH="$pin" "${build[@]}"
env B4_REGISTRY_PATH="$pin" timeout 600 cargo test --locked --offline -j 1 -p foundry --features product-pack-pins,b4-provision --example b4-provision -- --test-threads=1
env -u B4_REGISTRY_PATH "${build[@]}"
env B4_REGISTRY_PATH=relative/registry.json "${build[@]}"
env B4_REGISTRY_PATH=/home/cosmo/foundry-b4/campaign/E/W3/../W3/registry.json "${build[@]}"
env B4_REGISTRY_PATH="$pin" timeout 600 cargo build --locked --offline -j 1 -p foundry --features product-pack-pins --example b4-provision
env B4_REGISTRY_PATH= timeout 600 cargo check --locked --offline -j 1 -p foundry --features p2-test-support,product-pack-pins --examples
```

| Invocation | Exit | Observed result |
|---|---:|---|
| Pinned build | 0 | Built the example |
| Pinned serial suite | 101 | 23 ran, 21 passed, 2 failed, 0 ignored, 0 measured, 0 filtered out |
| Missing pin | 101 | E0080, `B4_REGISTRY_PATH required at compile time` |
| Relative pin | 101 | E0080, `B4_REGISTRY_PATH must be a canonical absolute file path` |
| Pin containing `..` | 101 | E0080, same canonical-path diagnostic |
| Missing feature | 101 | Cargo required the `b4-provision` feature |
| Examples check with empty pin | 0 | Completed |

Both `session_view_kernel_refusal` and `session_view_lease_requires_private_read_mode` failed with “session-view tests require a permitted writable tmpfs at /run/user/<euid> or /dev/shm”. The single-file formatting checks passed. The final worktree checks include pre-existing changes.

```bash
rustfmt --edition 2024 --check crates/foundry/examples/b4-provision.rs
git diff --check
git status --porcelain=v1 --untracked-files=all
sha256sum crates/foundry/examples/b4-provision.rs docs/acceptance/b4/w1/amendments.md docs/acceptance/b4/w1/manifest.tsv docs/acceptance/b4/w2/w2-1b-a-report.md
```

**Parent measurement pending.** The parent owns four host measurements for this revision: the untraced suite on permitted writable tmpfs, the traced suite, forced use of the second candidate, and forced exhaustion. This sandbox blocks ptrace. Earlier host results concern the previous implementation. Independent adjudication of this correction remains pending.

## Correction after amendment review R4

R4 withheld A3 acceptance. I confirmed its remaining MUST 1 finding against the preserved example. At line 1977, a carriage return or form feed in the filesystem root could split field 4. Line 1986 could then take the suffix as the mount point. Lines 2019–2023 could miss the real covering prefix before the open at line 2048. The mismatch check at line 2058 came too late for the pre-open requirement. One detail in the implementation request was incorrect. A local Rust probe confirmed that `split_ascii_whitespace()` splits on carriage return, form feed and horizontal tab, and preserves vertical tab. The carriage-return case establishes the defect.

The test-only `fixture_mounts` parser now uses the literal ASCII space that separates mountinfo fields before `" - "`. The new `fixture_mounts_preserves_carriage_return_in_root` test parses one synthetic record and checks the complete root containing the carriage return and the mount point following the next space. It passed. Lines 1–1548 and the original 23 tests match the preserved example byte for byte.

I also confirmed R4's two qualifications. The universal prefix check can refuse a visible candidate when an older, already hidden mount has a strict-prefix point outside its parent chain. This can force fallback or exhaustion. Cleanup checks the directory's device and inode, then unlinks each leaf by name through the retained child. It does not re-check either leaf's identity. The ledger records both facts and the windows for topology changes and replacement before final removal. The change adds no register-row result and invalidates no observations. Independent acceptance remains pending.

**Text sources and integrity.** The adjudication is `/home/cosmo/foundry/.hermes/evidence/plan-review-20261129/b4-w2-amendment-review-r4.log`, lines 5077–5128. All four starting files matched the supplied hashes and the corresponding files in the sibling `b4-w2-amd-corr4-pre/` directory. Ledger entry W2-1b-a-A3-R4 quotes the old Rust from that directory's `b4-provision.rs` and the new Rust from `crates/foundry/examples/b4-provision.rs`. Applying the quoted replacement and insertion reproduces the full working example. Removing the R3 pointer and appended R4 entry recovers the prior ledger, including the frozen 394-line prefix. Recomputing the five manifest members changed only the ledger row.

**Sandbox results.** Seven Cargo commands ran serially, each under `timeout 600`, with `--locked --offline -j 1`, `CARGO_NET_OFFLINE=true`, `CARGO_INCREMENTAL=0` and `CARGO_TARGET_DIR` unset. The pinned commands used `/home/cosmo/foundry-b4/campaign/E/W3/registry.json`.

| Invocation | Exit | R4 observation |
|---|---:|---|
| Pinned example build | 0 | Built successfully |
| Pinned example suite, one test thread | 101 | 24 ran, 22 passed, 2 failed, 0 ignored, 0 measured, 0 filtered out |
| Pin unset | 101 | E0080, compile-time pin required |
| Relative pin | 101 | E0080, canonical absolute file path required |
| Pin containing `..` | 101 | E0080, canonical absolute file path required |
| Missing `b4-provision` feature | 101 | Cargo refused the example target |
| Examples check, empty pin | 0 | Completed |

Both `session_view_kernel_refusal` and `session_view_lease_requires_private_read_mode` stopped with “session-view tests require a permitted writable tmpfs at /run/user/<euid> or /dev/shm”. The sandbox provided no permitted writable tmpfs for those tests.

**Parent measurement pending.** The parent owns the untraced host suite on permitted writable tmpfs, the traced suite, forced selection of the second candidate, forced exhaustion and the parent's synthetic mount-table scenarios. Host syscall operands, successful creation and cleanup, and residue remain to be measured for R4.
