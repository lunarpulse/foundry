# B4 W2-1bb bounded handoff · 2026-12-12

**Disposition: component evidence only.** The ticket fixture now sets O_APPEND on the actual open file description. All 13 unit tests pass. The bounded host wrapper exits 1 here with one pass, one failure and two errors. The parent still needs to run the corrected fd handoff on its host. Issuance remains blocked, all 21 register stimuli remain NOT-RUN, and this slice made zero paid calls.

Worktree `/home/cosmo/worktrees/foundry-w3-integration`, HEAD `d1595162c0ff1dde8b0389a3ec00e1635928d8dd`. The preparation scope is Discord `1580236605610921985` and the bounded resume references are `1581266667768389684` and `1581285233993584641`. C refers to `docs/acceptance/b4/w1-contract.md`. These approvals support this offline handoff only. Parent verification, independent review and graph refresh remain pending.

| Output relative to the worktree | Change in this resume |
|---|---|
| `scripts/b4/tests/host_checks.py` | `test_exec_slots` preserves F_GETFL flags when setting O_APPEND with F_SETFL before fork. The parent scopes both socketpair ends. The exec child checks the inherited descriptors, bounds extraneous fds and scopes its fd 4 socket wrapper. |
| `docs/acceptance/b4/w2/w2-protocol.md` | Candidate chronology, named subject/stop/release inventory, measurement limits, refusal vocabulary and effect accounting. |
| `docs/acceptance/b4/w2/w2-1b-b-report.md` | Results, deviations and handoff prerequisites. |

## Reachability of the existing custody adapter

The five packet actions have a thin client. A valid bare PD cannot select an entry. Without the bound context on fd 6, each exits 2 with `bound_context_required`. With valid argv, arm and service reach the unconditional `require_reader()` refusal before opening a key store, starting a service or admitting an action. No CLI switch supplies a reader. The table distinguishes callable components from the missing authority and witness behind them.

| Path | Present in scripts/b4/custody.py | Required for an actual operation |
|---|---|---|
| arm / service | Strict argv, controller fixture marker parser, peer/birth-aware seqpacket helpers, control request and reply checks, service dispatch and lease checks. | There is no reader-backed session, authenticated preparation-to-PD transition, selector enrollment/nonce store or runnable controller/reader/supervisor launch. Private-terminal owner verification, real parser and single issued-child key handoff are unavailable. |
| validate | Typed entry/receipt/terms/body/config comparisons, checked arithmetic, pin walks, acceptance/history parsing and closed record validators. | Original authenticated acceptance, full A1/annex and certificate validation, independent baseline and effective-head readback. The proposal parser checking a nonempty annex string does not validate each owner answer. |
| issue / G1 | Journal chain and fsync, registry claim before ticket creation, ticket byte-0 OFD lock, CAS, sealed memfd, argv/exec-slot setup, offer/challenge/release and outcome parsing. | An uninterrupted holder, live authorized job, independent KCMP and child-PID lock witnesses, one-use ACK consumption, method/commit counters, before/after totals and readiness. Serve/broker startup is a job callback. No G1 exec or issue was exercised here. |
| execute-once | Issued-to-dispatch CAS helper under campaign lock. Client checks fd 5's binding and body digest and uses explicit-offset os.sendfile on one pinned loopback POST, bounded response and timeout. | Designated client birth, real lock/close ordering, continuous header/body and F handler observations, short-return and alternate-write refusal, witnessed release per fragment. |
| close | Bound service routes close directly to disarm/reconcile, bypassing new-admission gates. Ticket helper can journal closed. | Session must implement irreversible close, preemption of ACK waits, bounded owned-handler drain, verified socket closure, crash accounting and inspection-only reopen under C:74. A standalone close has no service here. |
| export-accounting / verify-offline | Scoped read-only query by grant/run, field validation, totals schema and bound verify dispatch. | Product/audit and batch/cursor reconciliation, anti-joins and certificate vectors are job dependencies. A missing accounting witness refuses. No observed accounting ledger was created. |
| LV01/02/07, GET-E/GET-R | Private CLI templates, lease-backed file inputs, bounded local HTTP requests, scoped response handoff. | Prepared reader, indexed private jobs, original output/receipt handling, identity/lease continuity, before/after records. LV01/LV02 cannot currently enter via a pre-PD service. |
| LV10/12 | Result/grant/approval argv, display of commit/tuple/patch, cost and intent bytes, decision check, approval replay gate and scoped reads. | Independent login lineage, original human intent and owner-channel receipt, per-command bracket and byte comparisons. The replay branch has an approval case and a read case. It does not implement the C:319 stop/exit/rebind interval. |

**D1–D4 (C:31–36,60–74,186–217,431–436,465).** Candidate ancestry is clean controller → reader/subreaper → tracer → custody service → G1/client/F/broker. Only descendants can be followed from birth. The service must be G1's parent. The helper closes the memfd writer after sealing and retains one O_RDONLY description. The reader would receive a KCMP_FILE-identical alias before allocation, and G1/client inherit the same description. The lease helper closes the tmpfs view writer, handles SIGIO before taking the read lease and checks its identity. A production Owner-view lifetime and an interlock on lease break through actual release are unmeasured. G6 retains the same-UID limitation. The registry's service-PID POSIX byte-0 lock and the ticket's continuous OFD byte-0 lock are different. A separate query reports signed l_pid = −1 for the latter, and G1's disjoint byte-1 PID lock identifies the child. The protocol enumerates the candidate syscall, phase, fd, independent operand and release condition for each named stop. The generic parent tracing timings do not qualify any edge deadline.

**D5–D7 (C:23,33–35,74,186,201–203,223,465).** Only an obviously synthetic marker is parsed by the component. The deployment directory, authenticated owner and W3 acceptance are prerequisites to a future private handoff. The LV04 helper sends headers separately and performs its body transfer with the Linux sendfile syscall through os.sendfile. Both endpoints and the handler need independent evidence. The adapter is self-contained under `/usr/bin/python3 -I` with standard-library imports. Tests import the file by explicit path. No runtime code changed on resume.

## Proposed amendment and unresolved contract differences

**Proposal only, 2026-12-12.** Old wording: G3 arm takes PD and a key-store operand (C:33). G4 binds its persistent reader before the first owned process (C:34,197,223). G5 owns the private LV01/LV02 operations (C:35). PM precedes LV01 (C:54,269), but PD includes the sealed LV02 receipt and the affirmative follows that proposal (C:55–56,273). D1 cannot start this whole campaign by invoking G3 with the eventual PD.

**Proposed wording for C:33–35,197,223.** Start the PM/index-bound independent campaign observer before LV01, with no provider key and no authority to allocate, issue or dispatch. Keep the same boot, births, PM/index/root and uninterrupted reader journal through LV02. Only after the LV02 seal and authenticated owner acceptance may the same witnessed campaign bind the actual PD for G3, subject to every existing gate. Preserve the record order at C:54–58 and the LV03 prerequisites at C:156,277. This clarifies the order for LV01–04 and their dependent rows. No live observations are invalidated. The resume approvals give no amendment authority. Adoption requires explicit authorization, dated independent review under C:5, preserved preimages and a separately authorized contract/ledger/manifest update.

**Implementation gaps.** Null PD on two control verbs supplies neither a pre-PD service invocation nor proof of a continuous binding. There is no demonstrated controller transition or qualified pre-seize interpreter window. C:60,465 place the retained body with the supervisor while the helper retains it in the service. C:74,210 require one holder's serialization through actual provider-fragment resume, while the candidate separates service lock ownership from tracer resume. C:199,203 require an independently subscribed kernel stream and typed stopped-task observations. Parent F5 reports the perf stream unavailable. Only C:454–456's named edge substitutes are candidates. No substitute covers the remaining stream here. Independent review must reconcile the holder/tracer roles and demonstrate ordering or keep those edges blocked. No changes were made to the frozen W1 artifacts.

## Verification and reproduction order

Run from the worktree above. The following steps also give the parent's bounded rerun order. Each CLI invocation below used an empty temporary working directory, absolute script path, closed inherited fds and a two-second process timeout.

1. Verify the protected inputs with `sha256sum -c /home/cosmo/foundry/.hermes/evidence/plan-review-20261129/b4-w2-1bb-pre-hashes.txt`. All seven comparisons passed. These are the 1bb preimages, which include already-uncommitted 1b-a work.
2. Run `/usr/bin/python3 -I -X pycache_prefix="$cache" -m py_compile scripts/b4/custody.py scripts/b4/tests/test_custody.py scripts/b4/tests/host_checks.py`. Exit **0**. A 30-second timeout enclosed the compile and a Python TemporaryDirectory under /tmp supplied and removed the cache.
3. Run `/usr/bin/timeout 30s /usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests -v`. Exit **0**, **13/13**. Fixtures cover strict records/hash domains, journal CAS, history and spent slots, no-follow pins, sealed body, lease and SIGIO, signed lock conflict, arithmetic, argv/headers, display, gate reasons and unknown totals.
4. Run `/bin/sh scripts/b4/tests/offline.sh`. Exit **1**, **4 tests, 1 passed, 1 failure, 2 errors** on the final fixture. The wrapper has a 30-second outer limit. The prior parent result (3/4, failure at O_APPEND) is from the earlier fixture. Do not combine results across runs.
5. Invoke `/usr/bin/python3 -I -B /home/cosmo/worktrees/foundry-w3-integration/scripts/b4/custody.py` with each argv below. All **16** processes exited **2**, emitted the expected single refusal object with schema_version 1, and wrote no stderr. The scratch working directory remained empty. PD here is a synthetic string of 64 zero digits.

| Argv suffix (expand each named action separately) | Count | Reason |
|---|---:|---|
| empty | 1 | action_required |
| arm, service, validate, issue, close, export-accounting, verify-offline, each alone | 7 | packet_required |
| arm --packet PD | 1 | key_store_required |
| service --packet PD and arm --packet PD --key-store /synthetic/absent | 2 | reader_required |
| validate, issue, close, export-accounting, verify-offline, each with --packet PD | 5 | bound_context_required |

| Host fixture | Final observation in this sandbox |
|---|---|
| test_exec_slots | The exec child passed fd 3 F_GETFL/O_APPEND, fd 4 socket-inode type, fd 5 exact synthetic pread and the original fd inventory bound. At child line 7 the real socket wrapper for fd 4 raised EPERM before it could check SOCK_SEQPACKET. Child exit 1, wait status 256. The host must pass that assertion. No mock or assumed type. |
| test_credentials_and_rights | EPERM setting SO_PASSCRED on the fixture Unix listener. No post-birth peer/SCM_RIGHTS/KCMP result here. |
| test_real_sendfile | EPERM creating the fixture AF_INET socket before bind/connect. No transfer measured here. |
| test_process_crash_cuts | Passed all 15 subcases (five transition labels × before/torn/after). These are abrupt-process-exit cuts of synthetic journal records. They do not exercise the C:177,438–448 end-to-end ticket/product/send crash matrix. |

## Parent host verification · 2026-12-12

After `B4_W2_1BB_RESUME_EXIT=0`, the parent ran `/usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests -v` (13/13, exit 0), `/bin/sh scripts/b4/tests/offline.sh` (4/4, exit 0), and `git diff --check` (exit 0). The host passed the actual seqpacket type check after exec, peer credentials and SCM_RIGHTS with KCMP identity, the local sendfile body transfer, and the synthetic journal crash cuts. These supersede the earlier host fixture failure, not the sandbox result above. The seven protected preimages matched. No G1 execution, independent stream, integrated crash test, or live row was credited.

## Handoff prerequisites

- **1bc (lane).** Bind PM, index, R, verb, predecessor digests and fresh stimulus nonce to a designated caller birth. Verify exact public argv/receipt schemas, distinct before/after intervals, including human commands, denials and restart. Retain zero/unknown distinctions in per-entry and batch evidence. Keep credential access inside custody and leave the two preparation verbs blocked pending the chronology decision.
- **1c (observer).** Supply the persistent reader/session, owned birth handles, designated jobs and independent journals. Qualify each named stop and ACK shape, stable descriptor/peer joins, typed accessors, correct event phase, separate DB reads, loss cursors, closure and aggregate deadlines. Prove fail-closed on dropped/late/swapped ACK, reader/tracer loss, competing revision, lease break, short sendfile and close against first/later fragments. Establish permitted runtime coverage without changing privilege, argv, image or hardening. An unavailable edge blocks its dependent admission.
- **Parent.** Rerun the four host components on fresh, owned offline fixtures, then independently verify the scoped changes, refusal inventory and protected hashes. Resolve the chronology and holder-role differences before any contract freeze. W3 owner authority, live A2, fixture rehearsal, deployment qualification and W2 acceptance all remain outstanding.

## Scoped integrity checks

The scoped tracked `git --no-optional-locks diff --check -- <six files below>` exited 0. All six package files are untracked in this worktree, so that command alone has no coverage of their contents. For each, `git --no-optional-locks diff --no-index --check -- /dev/null "$file"` produced no whitespace diagnostic and exited 1 for a file present only on the working-tree side. No file was staged. An AST comparison of custody's literal refusal sites, GATES and the CLI I/O fallback against the protocol found all 51 distinct codes, including all 12 wire gates (exit 0).

The count-only shape scan below returned zero for each of the six files (rg exit 1 for no matches). An initial substring scan without the leading word boundary counted two embedded substrings in the existing fixed disclosure label, one in custody.py and one in test_custody.py. Neither was in a changed file. No matched text was printed. The scan covers the listed token and private-key shapes.

```sh
rg --count-matches --include-zero -e '\bsk-[A-Za-z0-9_-]{20,}|(AKIA|ASIA)[A-Z0-9]{16}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{25,}|-----BEGIN ([A-Z0-9 ]+ )?PRIVATE KEY-----|Bearer[[:space:]]+[A-Za-z0-9._~+/=-]{24,}' -- scripts/b4/custody.py scripts/b4/tests/test_custody.py scripts/b4/tests/host_checks.py scripts/b4/tests/offline.sh docs/acceptance/b4/w2/w2-protocol.md docs/acceptance/b4/w2/w2-1b-b-report.md
```

The seven protected comparisons use the parent's `b4-w2-1bb-pre-hashes.txt`. Final `sha256sum -c` exit **0**, seven OK.

| Protected path | Expected and observed SHA-256 |
|---|---|
| crates/foundry/examples/b4-provision.rs | d85020cd9f395f08382af1b82192496f7b866bb9e5c03eceff624a13ff8c4d7d |
| crates/foundry/Cargo.toml | f51c74175d39a93e7ca1f5669644269073f5bfef2fa52a85eb494dafc57fc9b8 |
| Cargo.lock | 9b3c0e0e58ecf3bf9c35dbfaa982fce7325ee3d6e1b2ba1e747551e236e972db |
| crates/foundry/src/main.rs | 42794adfe14c9cbbf92694cd2aaa16f0630d7857e5e939047cfb6577cac0f5ca |
| docs/acceptance/b4/w1-contract.md | c5f438a78f7ef2ffc49fd9d9d6f407d0bfc435e89ff57dd618bdef04a0f2f4b9 |
| docs/acceptance/b4/w1/amendments.md | dceba5447669c842d171e5b5540d371f39c44bcf337ade4d5ba4eddd43412e6d |
| docs/acceptance/b4/w1/manifest.tsv | 35f84de0eaade27f9915d37c11a04b32af8b8a7674254970db835ee8f0218003 |
