# B4 W2 stage 1a · 2026-12-10

The G1 example and D1 amendment are implemented. The development binary selects the worktree fixture registry. The custody handoff, durable product effect and independent reader counts still need a host fixture. No allocation, product provisioning call, provider contact or spend occurred in this stage. All 21 register rows retain NOT-RUN.

Starting worktree `w3-integration` at `d1595162c0ff1dde8b0389a3ec00e1635928d8dd` was clean. The executable baseline is `b284442d52fa68d12ec6a4a5f3cfe7144480deba`. Comparing those commits for the foundry and ledger source directories and package manifest produced an empty diff. In this report X means `crates/foundry/examples/b4-provision.rs`. C and the other source aliases follow C:5 and D:7.

| Item | Status | Implementation and evidence |
|---|---|---|
| D1 · selection and registry pin | DONE | Package manifest lines 12–17, X:20–85, C:23. Explicit selection with the feature disabled fails in Cargo. Missing and lexically noncanonical pins fail const evaluation. X:223 and X:1346 check physical identity and canonical spelling at execution. A symlink in a lexically clean path requires the runtime check. |
| D2 · custody ABI | DONE | X:18–58, 817–1088. Descriptors, lock ranges, deadline, encodings and witness obligations below. |
| D3 · local tests | DONE | X:1455 onward. Same example target, existing dependencies, serial tests. Cargo will also run this test target if someone explicitly enables its feature in an unfiltered test run. |
| D4 · four inputs | DONE | X:115–180, 1212–1230. Exactly one of each long option. Values must be absolute literal paths and agree with the selected entry. The child uses the registry's B3 profile, product IDs and terms. Custody supplies a clean child environment. |
| C:50–64 · registry, tickets and operands | DONE for the child | X:190–300, 428–457, 502–816. Checks each prefix, complete typed proposal/acceptance mapping, current eligibility, claim uniqueness, named root/DB and raw terms/POST/receipt digests. The claim precedes ticket creation. The handoff pins one born child and the provisioning prefix. Authenticated-channel provenance, independent checkpoints, historical totals, liability reconciliation and issuer serialization belong to custody and the reader. |
| C:31,60,64 · product call and result | DONE for the child | X:1117–1438. Existing-only B3 open, enforced scope, separate read-only session view, digest resolution, LV02 receipt actor, current order/source and original AuthorizeTask grant revision. The only method call is at X:1329. X:1406 appends the outcome and syncs the ticket and directory while the gate is held. |
| C:431–434 · lock and admission measurements | PARTIAL | X:841,851,909,974,1019,1054,1382. File-lock tests exercise the local OFD discriminator, POSIX campaign conflict and acquisition of the PID witness. Independent exec identity, SCM exchange, cross-process ticket FD equality, witness PID and method-path SQLite entry/commit count are NOT-RUN. |
| Independent amendment adjudication | NOT-RUN | C:5, amendment ledger line 396. Standing authority covers implementation. C:5 requires a separate reviewer. |

## Files

Created X and this report (`docs/acceptance/b4/w2/w2-1a-report.md`). Modified `crates/foundry/Cargo.toml`, `docs/acceptance/b4/w1-contract.md`, `docs/acceptance/b4/w1/amendments.md` and `docs/acceptance/b4/w1/manifest.tsv`. No repository files deleted. Only the two changed W1 members have refreshed manifest rows. The manifest has no self-row. Build artifacts and development logs are under the ignored worktree target. The working changes are uncommitted.

## D1 amendment and source corrections

## W2-1a-D1 · 2026-12-10 · Select the pinned provisioning example explicitly

**Old (C:23)** The example uses a separate W2 tree/target and `cargo build --locked --offline -j 1 -p foundry --features product-pack-pins --example b4-provision`.

**New (C:23)** The example uses a separate W2 tree/target and `cargo build --locked --offline -j 1 -p foundry --features product-pack-pins,b4-provision --example b4-provision`.

**Rationale** Unfiltered package tests build examples. The separate required feature lets the existing regression lane compile its selected targets without a campaign registry pin. Selecting G1 requires the build-time pin.

**Authority** Parent D1 under Discord 1580236605610921985 (“권고대로 a b”). Independent review pending under C:5. Affected rows: none. Invalidated observations: none. The preimage and its manifest are retained in commit d1595162c0ff1dde8b0389a3ec00e1635928d8dd.

Cargo's installed `share/man/man1/cargo-test.1` lines 129–159 lists examples among default compiled targets and explains `test = true`. At baseline the two precedent targets are `[[test]]`, at package manifest lines 17–20 and 26–29. They demonstrate `required-features`. The package had no explicit example stanza. Keeping both commands on just `product-pack-pins` would also select the pinned example in the required pin-free `cargo check --examples`. The separate feature distinguishes those builds. Plan:45 still describes the pre-amendment command. The pristine F build in C:23 has its own provenance.

D:7 assigns P to `foundry-ledger/src/product.rs` and M to the CLI's `main.rs` (paths relative to `crates/` here). P:3589–3617 resolves the internal digest. M:669–686 bounds the CLI's private-file read, M:2138 hashes the bytes and SR:561–575 uses that hash in task authorization. M:3589–3617 is unrelated reporting/doctor code. `product/code_change/model.rs` is 453 lines at baseline. ModelGrant is at lines 5–19 and its product-side checks at 42–85. The cited `crates/foundry/src/product/coordinator.rs` does not exist in the baseline tree. B3 profile selection and existing-only routing are at M:691–720. The existing-only store entry is B:543. The task receipt type is CC:215–242. CC:603–610 performs actor equality on the later paid path. G1 reopens the exact sealed SR task output from C:54,273 and checks it against the live principal and scoped product projections (P:2510,2561,2849,3589). CC:908–927 exposes a fresh task-receipt lookup to a DriveReview service. A direct owner-only DB task-receipt reread is unavailable there. Custody/reader must independently verify the DB receipt against the LV02 seal. G1 uses neither a service credential nor a task-authorization replay. No product edit was needed for the child comparison.

## Custody wire and journals

1. Reserve the registry at the compile-time absolute path, record every ancestor and inode independently, and bind them to the campaign and authenticated owner channel. For each Pin use the literal UTF-8 absolute path and `chain`. Chain is lowercase SHA-256 of compact UTF-8 JSON for the ordered array of identities from `/` through the leaf, inclusive. Each identity has unsigned decimal `dev,ino,uid,gid,mode`, in that order. Use native `st_mode` including type bits. X:190–300 opens components relative to their parent descriptors. Final regular files must be owned, single-link and 0400 or 0600. The registry, DB and ticket must be 0600, and selected root/ticket directories 0700. A Blob carries a Pin and `sha256` of the complete original bytes. The source session identity uses metadata alone.
2. Use the closed record types at X:303–428. A journal row is a UTF-8 object with `schema_version,seq,previous,prefix_len,campaign,data` and exactly one terminating LF. Sequence begins at 1. Seed the predecessor with SHA-256 of zero bytes and prefix length 0. Subsequent digests include every prior LF. The child bounds each journal at 16 MiB, each public document at 1 MiB, the POST at 8192 bytes and the bearer at 1024. Hashing preserves the original byte encoding. The B3 framed receipt digest is a different domain.
3. Publish original `proposal.json` and `acceptance.json` in the registry directory. Put each revision pair under its immutable `revisions/<revision>/`. The proposal includes typed mapping/terms/grant, LV02 seal hash, certificate hashes and the complete owner-readable terms and annex exhibit. The acceptance repeats the complete mapping, PM, predecessor and M and binds the proposal Blob, deployment account, product actor, authenticated channel/message/UTC and registry chain. Custody verifies all owner-approved fields, policy, exhibit, source evidence and authenticated affirmatives before appending `publish.records`. A single publication lists all simultaneously presented competing successors. Only a direct authenticated resolution listing the full competing set can resolve that tie. A delayed off-branch publication cannot advance the head. Preserve all predecessors and all claims.
4. Under the campaign publication lock append `operands` with exact root, DB, TERMS, original POST, manifest, LV02 receipt, session source/view and ticket-directory pins. Create a distinct private tmpfs regular session view at the pinned path with stable single-link identity. Bind it read-only or seal against write/grow/shrink. Exclude writable aliases independently, also for the pinned POST. Then append and sync `claim`, binding the operands-prefix digest and winner birth/fd. The earliest claim consumes the index. Create `tickets/<index>.json` exclusively, take the ticket lock, append/sync `allocated` and `provisioning` under the serialized gate. Each ticket row carries the Binding at X:646. Its claim reference is the registry prefix through the claim LF. Sync containing directories. A crash, orphan, torn record or lost winner leaves the claim consumed.
5. The ticket must be open **O_RDWR | O_APPEND**. The winner holds an `F_OFD_SETLK` exclusive write lock on exactly byte 0. Pass that open description on **fd 3** to the designated exec only. The child does `F_GETLK` on a separate, no-follow open (write conflict, PID −1), `F_OFD_GETLK` on fd 3 (no conflict with itself), then process-associated `F_SETLK` on exactly byte 1 via fd 3. Keep every relevant descriptor stable. Closing another child FD for this inode can release its POSIX lock. The independent reader must see the child's live PID on byte 1. Use a **POSIX** exclusive write lock on exactly byte 0 of the **registry** for the campaign lock. This lets G1 verify the winner PID on a separate open. The process holding this lock must retain its registry FDs. Hold through durable product result and child journal outcome. The ticket OFD alone cannot serialize two users of that description.
6. Fork a designated child held at a birth rendezvous. Establish a fresh private AF_UNIX **SOCK_SEQPACKET** connection after that birth (for example, private post-fork connect/accept before exec). Enable **SO_PASSCRED on both ends before sending**. Install the child endpoint on **fd 4**. Pin winner/child PIDs, boot ID, start ticks, executable path/dev/inode/hash and FD lineage. Append/sync `handoff` with claim prefix, ticket Pin, provisioning-prefix digest, child PID/start and random nonce. Use the ASCII campaign identifier in both journals. Recheck the authenticated head, selected mapping, both independent checkpoints, all prior liabilities, scope, endpoint identities and deadlines under the campaign lock. The direct parent of PROVISION must be the recorded winner. The child arms a parent-death signal and verifies parentage and birth times.
7. Every channel packet is **one compact UTF-8 JSON Frame**, maximum 4096 bytes, exact field order below, no whitespace or trailing LF. Encode the ASCII strings as JSON strings and the integers as unsigned decimal or positive PID/fd integers as applicable. For these ASCII operands Python's `json.dumps(frame, separators=(",", ":"), ensure_ascii=False).encode("utf-8")` produces the wire bytes when keys have the specified insertion order. Transport one kernel SCM_CREDENTIALS record with each packet. Reject truncation, extra ancillary data, wrong PID/UID/GID, wrong start identity, unexpected data/EOF and deadline expiry.

```text
version,kind,campaign,index,winner_pid,winner_start,boot,child_pid,child_start,
winner_fd,ticket_fd,ticket_dev,ticket_ino,registry_chain,registry_prefix,
ticket_prefix,nonce,challenge,proof,deadline_ns
```

   `version=1`. Start fields are Linux proc stat field 22 in clock ticks. `boot` is the kernel boot UUID. `winner_fd` is the holder's actual ticket fd, `ticket_fd=3`. Dev/inode identify the ticket. `registry_prefix` includes the designated handoff. `ticket_prefix` includes the provisioning CAS. `deadline_ns` is absolute CLOCK_MONOTONIC nanoseconds, at most 2000 ms from the start of this handshake and within the earlier applicable C:200 limits.

   - Winner sends `kind="offer"`, fresh random 32-byte `nonce` as 64 lowercase hex characters, empty `challenge` and `proof`.
   - Child checks registry, ticket and locks, attempts KCMP_FILE, then echoes all bindings with `kind="response"` and a fresh random 32-byte lowercase-hex challenge. `proof` stays empty. Winner authenticates this actual per-message sender, birth and descriptor. The reader independently proves continuous ownership, successful stable KCMP_FILE equality of both live descriptors, conflicting byte-0 OFD and byte-1 PID locks, peer identities and designated exec. A child-side EPERM/EACCES still requires the reader's successful comparison. Any other failing comparison refuses.
   - Before sending `kind="release"`, consume and fsync the right once, bind the response and the reader's separately persisted proof, acquire/retain the serialized child append slot and install the fail-closed method/loss barrier. Echo every response field except kind and `proof`. Proof is the nonzero lowercase SHA-256 of the reader's exact fsynced confirmation. This authenticated release attests **all** the preceding observations, including live winner, reader coverage, current authority and held campaign lock. Retain the actual proof for independent verification. A self-generated digest cannot qualify it. Keep the connection live until exit. No queued release, timeout recovery, second release or new exec may reuse a claim.

8. Exec exactly `"$PROVISION" --root "$R" --db "$DB" --session-file "$OWNER_SESSION" --record "$TERMS"` with a clean runtime environment. Supply the sealed view path for OWNER_SESSION. The compile-time pin must be absent from that environment. On valid admission the child rechecks the live campaign lock, both exact prefixes, channel liveness and deadline immediately before the one product method call. The supervisor must deny entry on endpoint loss at the held call boundary, including loss after the child's final poll. Hold close and competing writers through the durable outcome. On pre-ACK refusal the child has no authorized append slot. The uninterrupted supervisor closes or records unknown under its gate. On loss after release, retain any durable product receipt and reconcile the consumed prefix. A lost append slot forbids a late child transition.
9. Stdout is one compact UTF-8 object in order `state,receipt_digest,method_calls,method_transactions,refusal_reason` followed by LF. `provisioned` has one call, one transaction implied by success, B3 framed digest over serde's compact OperatorRecord, and null reason. Before method entry a refusal has zero calls/transactions and null digest. A method error has one call and null transaction count. Failed outcome persistence reports `unknown` and retains what the method returned. Exit 0 requires successful outcome, durable append and successful output. A signal/absent or truncated output is unknown. Use only the independently bracketed RESERVED_BYTE witness for C:434 credit. For an authorized journal append, the third ticket row's data is the binding plus those output fields. Subsequent supervisor registry `checkpoint` rows bind the claim, durable ticket prefix, immutable totals snapshot Blob and closure status. Custody owns later ticket CASes and the liability history.

## Sandbox verification

Ran from the worktree root, one Cargo process at a time. Immediately before **each** Cargo invocation, `grep -c PARENT_F_BUILD_DONE /home/cosmo/foundry-b4/build/f-build.log` printed `1` and exited 0. The common setup and exact final invocations follow. Each row in the table corresponds to the command on the same numbered line below, starting with the positive build. Intermediate development also ran the positive build and the same test/check commands. The first test run returned 101 with 13/14 passing. Linux returned `unrelated_description` for a reopened fd in the lock test. The test had expected the earlier `lock_owner` refusal. The final test checks the actual discriminator and separately demonstrates the unlocked refusal and inherited success.

```bash
export PATH="$HOME/.cargo/bin:$PATH" CARGO_NET_OFFLINE=true CARGO_INCREMENTAL=0
unset CARGO_TARGET_DIR
pin=/home/cosmo/worktrees/foundry-w3-integration/target/b4-selftest/registry.json
build=(cargo build --locked --offline -j 1 -p foundry --features product-pack-pins,b4-provision --example b4-provision)

env B4_REGISTRY_PATH="$pin" "${build[@]}"
env -u B4_REGISTRY_PATH "${build[@]}"
env B4_REGISTRY_PATH=relative/registry.json "${build[@]}"
env B4_REGISTRY_PATH=/home/cosmo/foundry-b4/campaign/E/W3/../W3/registry.json "${build[@]}"
env B4_REGISTRY_PATH="$pin" cargo build --locked --offline -j 1 -p foundry --features product-pack-pins --example b4-provision
env B4_REGISTRY_PATH="$pin" cargo test --locked --offline -j 1 -p foundry --features product-pack-pins,b4-provision --example b4-provision -- --test-threads=1
env B4_REGISTRY_PATH= cargo check --locked --offline -j 1 -p foundry --features p2-test-support,product-pack-pins --examples
```

| Command | Status | Exit | Final output |
|---|---|---:|---|
| 1 · positive | DONE | 0 | Finished dev profile in 4.73s |
| 2 · missing | DONE | 101 | E0080, `B4_REGISTRY_PATH required at compile time` |
| 3 · relative | DONE | 101 | E0080, `B4_REGISTRY_PATH must be a canonical absolute file path` |
| 4 · traversal | DONE | 101 | Same E0080 canonical-path diagnostic |
| 5 · feature disabled | DONE | 101 | Cargo reported target `b4-provision` requires the feature `b4-provision` |
| 6 · example tests | DONE | 0 | 16 passed, 0 failed, 0 ignored, 0 filtered out, 0.02s |
| 7 · regression target selection | DONE | 0 | Finished dev profile in 0.40s. Existing examples selected with the pin empty. This measures the requested examples check in the sandbox. The full host regression suite was NOT-RUN. |

Final Cargo logs are `target/b4-selftest/{positive,missing,relative,traversal,selection,tests,lane}.log`. The lock tests use disposable regular files under the fixture root. The following are the 16 names reported by the Rust harness.

```text
bearer_bounds_and_bytes
competing_successors_require_resolution
complete_registry_handoff_and_changed_anchor
consumed_index_survives_successor
different_ticket_inode
environment_overrides
fixture_registry_lock_conflict
four_arguments_only
journal_prefix_and_predecessor
lexical_pin
missing_inherited_descriptor
produce_rejects_injected_limits_and_service
six_exact_terms
stale_digest_and_delayed_off_branch
torn_or_replayed_ticket
unlocked_and_reopened_ticket
```

A direct smoke invocation used Python `subprocess.run` with `env={}`, `close_fds=True`, captured output, and just the four options pointing into `target/b4-selftest`. It exited 1 with empty stderr and the following stdout followed by LF. The refusal occurred before opening a fixture operand.

```json
{"state":"refused","receipt_digest":null,"method_calls":0,"method_transactions":0,"refusal_reason":"missing_descriptor"}
```

`rustc -V` reported `rustc 1.97.0 (2d8144b78 2026-07-07)`. Parent-supplied Cargo version is `1.97.0 (c980f4866 2026-06-30)`. The final fixture binary's dev/inode, uid, mode and size from `stat` were 2049/2405093, 1000, 0755 and 52658944. Its compiled path is the literal fixture pin above. The parent reported the reserved campaign registry at `/home/cosmo/foundry-b4/campaign/E/W3/registry.json`, dev/inode 2049/2403817, uid/gid 1000/1000, mode 0600, size 0 and nlink 1 at reservation. This stage neither opened that inode nor built the campaign binary.

| Artifact | Command | SHA-256 |
|---|---|---|
| Original contract before edit | `sha256sum docs/acceptance/b4/w1-contract.md` in clean starting tree | `9050dc85fbd99e4d994739390369da5eb8bc383f2213cb2d432d18777145dc8c` |
| Amended contract | `sha256sum docs/acceptance/b4/w1-contract.md` | `d2d75011a7aee47f28be6daea971d2d2a4127373fe1d2cbc8252fa33d88a82fb` |
| Amended ledger | `sha256sum docs/acceptance/b4/w1/amendments.md` | `df780e256654f769b5ade676f716752d991463a783e613603bca49740d626bf4` |
| Refreshed manifest | `sha256sum docs/acceptance/b4/w1/manifest.tsv` | `56b3e4e60aa323a563d68cded05a227e3cbeeae93d2224a743be5fc1f05af1b2` |
| Dependency lock | `sha256sum Cargo.lock` before and after | `9b3c0e0e58ecf3bf9c35dbfaa982fce7325ee3d6e1b2ba1e747551e236e972db` |
| Example source | `sha256sum crates/foundry/examples/b4-provision.rs` | `bd589c065c9502d32916c3d72456f88a88298fa573b80500c40fc982a2455157` |
| Fixture executable | `sha256sum target/debug/examples/b4-provision` | `91e08a309eab733d6e384c48fa1e7349f62237633d949429a99f923f565baf97` |

A local check recomputed SHA-256, `git hash-object`, byte count and LF count for all five W1 members before and after the amendment. All comparisons matched. `git status --porcelain=v1 --untracked-files=all` exited 0 with the four modified and two new paths listed above. `git diff --stat -- Cargo.lock crates/foundry/Cargo.toml docs/acceptance/b4/register.tsv` exited 0 with only `crates/foundry/Cargo.toml | 6 ++++++`. `git diff --exit-code -- Cargo.lock docs/acceptance/b4/register.tsv` and `git diff --check` both exited 0 without output.

## Needs parent measurement

Use the later **fixture-only** lane's exact command for each row below. Set `FIXTURE_PREP_MANIFEST` to its independently checkpointed absolute manifest and `INDEX` to the disposable entry selected for that case. The command is C:32's rehearsal entry point. The parent must first supply the later custody, supervisor, reader and rehearsal implementations and a fixture-pinned PROVISION. The current tree has no executable rehearsal selector. A direct shell launch cannot supply the independent witnesses.

```bash
python3 -I scripts/b4/lane.py "$FIXTURE_PREP_MANIFEST" "$INDEX" rehearse
```

| Requirement | Status | Cases the parent command must exercise |
|---|---|---|
| C:21,35,50,60 · pin and private views | NOT-RUN on host | Replaced registry/ancestor, symlink, changed inode/metadata or alias, same-byte copied ticket and substituted body. Bind distinct private tmpfs session source/view identities, prove immutable backing and absence of writable aliases for view/body, keep the original source unread by the example. Exercise a valid view and a changed view. |
| C:31 · actual existing-only G1 | NOT-RUN | New fixture B3 store with genuine synthetic original task product receipt. Positive owner and byte-exact terms through one child. Try stale/revoked/invalid session, different valid owner, service credential, wrong store/root/I/D_ID/lifecycle, wrong receipt and changed raw U with equal effective cap. Read scoped store back independently after each attempt. |
| C:64,431–433 · authenticated handoff | NOT-RUN on host | Pinned child from birth, post-birth channel with credentials in both directions, real child PID lock and independent stable KCMP_FILE=0. Swapped PID/start/fd/inode, stale nonce/prefix, second use, wrong sender, endpoint loss before and after ACK, deadline expiry and reacquired lock after holder loss must all refuse. Observe consumption even with no product effect. |
| C:64,434 · method entry, outcome and loss | NOT-RUN | Bracket the store-open immediate transaction separately. Stop the child at the actual method boundary, recheck peer/holder/reader continuity, classify every DB acquisition, and independently count the one RESERVED_BYTE write lock and committed receipt. Exercise busy/early failure, uncertain commit, torn append, supervisor death, child death, late outcome and parent-held close. A public method error cannot distinguish every internal transaction outcome. |
| C:62,463,499–507 · publication, consumption and withdrawal | NOT-RUN on host | Simultaneous successors, delayed older branch, explicit resolution and genuine successor with unused/consumed indices. Race withdrawal before admission and after commit, and publication against held durable refusal. Verify zero new method entries on a losing admission, retained claims/receipts and continuous batch history. A sandbox history test supplies no race measurement. |

For the separate **campaign build**, after independent D1 review and parent identity verification, the parent command in its W2 build tree is:

```bash
if grep -c PARENT_F_BUILD_DONE /home/cosmo/foundry-b4/build/f-build.log; then
    PATH="$HOME/.cargo/bin:$PATH" CARGO_NET_OFFLINE=true CARGO_INCREMENTAL=0 \
    B4_REGISTRY_PATH=/home/cosmo/foundry-b4/campaign/E/W3/registry.json \
    cargo build --locked --offline -j 1 -p foundry --features product-pack-pins,b4-provision --example b4-provision
fi
```

Record that tree, binary, compiled path and trusted ancestor identities independently. The fixture digest above belongs only to the development build.

**Next stage.** Implement the journal and three-message protocol above in `custody.py`. Preserve the one uninterrupted winner, its serialized gate and the separate reader's affirmative, prefix, lock and loss records. Authenticate each child message and consume the release before sending it. Keep campaign publication locked until the child outcome is durable. Use a separate fixture campaign to qualify host access and deadline headroom. With the parent-reported Yama setting, an unrelated unprivileged reader cannot establish the required cross-process comparison. Demonstrate a permitted witness arrangement on the actual host or keep method admission blocked. No live evidence or issuance follows from this sandbox result.
