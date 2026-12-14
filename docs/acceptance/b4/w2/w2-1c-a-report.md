# B4 W2-1c-a · non-releasing observer handoff · 2026-12-12

**Component verification passed.** The scoped compile exited **0** and unit discovery exited **0**, with **45/45** tests passing. Every public G4 action, including `arm`, exits 2 before manifest access. The only successful ACK comparison consumes an in-memory test slot and returns `None`. Release ACKs emitted **0**. Paid product calls **0**. All **21** LV/DQ rows retain **NOT-RUN** and earned zero integration credit. W2 acceptance and issuance remain blocked.

Worktree `/home/cosmo/worktrees/foundry-w3-integration`, base `d1595162` with existing W2 edits. Owner continuation `1581294780544061441` under `1580236605610921985`. The independent PROCEED-BOUNDED review covers retained reader comparisons, refusals and synthetic fixtures. C denotes the frozen W1 contract and P the 2026-12-12 W2 protocol candidate. Parent verification and graph refresh are pending.

## What the tests measured

| Check | Result |
|---|---|
| Closed CLI (C:34,223, P:7,71–75) | Exactly five operands after the script name. The parser checks a literal absolute campaign manifest path, canonical uint32 index, one of the four actions, matching row ID and stimulus. The tests compare all 21 row/verb pairs against the retained lane and exercise the seven explicitly named P:73 subintervals. Other interval names depend on a future independently pinned PM enumeration. Each well-formed combination returned `reader_required`. Extra operands, unknown actions or phases, mismatched rows, bad paths and bad indices refused. |
| Journal (C:184–186,199–203,427, P:21,73–77) | The fixture starts at sequence 1 with SHA-256(empty). Each proof hashes the original single UTF-8 object **including its LF**. Each successor names the digest of the preceding complete record. Interleaving two TIDs produced global sequences 1,2,3,4 and subject sequences 1,1,2,2. Substituting the digest of the whole preceding prefix for the third record's digest refused. Tests cover missing LF, CR, trailing bytes, duplicate or extra keys, wrong types, and re-encoded bytes against the old pin. |
| Identity and coverage | Each fixture interval has a distinct nonce. Both cuts bind the same campaign, PM/PD state, index, boot, observer and subject births, TID, executable pin, namespace, row, stimulus, edge, phase, syscall, fd identity, source and counter. The independent fixture input supplies the ordered LF byte pins, scoped source identity, cursor ranges, loss counters, measured count, covered monotonic window and fsync time. Contiguous source coverage requires matching time and cursor endpoints and an unchanged loss counter. Changed, omitted or reordered operands cannot establish a measurement. |
| Candidate ACK (C:186,199,201, P:77) | A separately held expected stop binds the complete P:77 compact packet without LF. The proposed packet must also match the retained final event and its proof. The independent receipt and check times must follow the durable sample and both precede the bound deadline. One outstanding fixture slot consumes once. Replays, two outstanding tuples, a failed take, wrong birth/boot/time/digest/phase/fd/nonce, missing data and late receipts refused. A coherently re-chained second subject could not satisfy the first subject's registration. |
| Measured counts and unknowns (C:219,427,488–495) | In the synthetic fragment interval the counts were **3 → 5**, delta **2**, ending at cursor **56**. Dropping the candidate ACK preserved that measurement. Cutting coverage after cursor **52** retained count **3**, its exact proof and cursor, and returned unknown for the missing delta. A separately covered thread measured delta **0**. A later torn append preserved earlier complete intervals. A durable sample arriving at its deadline preserved the covered count and refused the ACK. |
| Public entry and base components | A Python audit hook observed zero events during the valid and malformed in-process CLI checks, with the fixture validators guarded against entry. Separate executions of the public script with empty environment, closed inherited fds and cwd `/` both exited **2**, with one compact refusal plus LF and empty stderr. The valid LV05 arm returned `reader_required`; appending a sixth operand returned `argument`. Six retained base script/test hashes matched, as did the ten protected parent preimages before editing and at handoff. |

The internal event layout is a closed **synthetic projection**. It covers a single session from genesis and one cumulative event counter per named interval. A source cursor steps through events, with each counted occurrence requiring coverage by a cursor step. The test dependencies stand in for a reader's separately retained pins and measurements and the receiver's prior registration. They have no CLI operand, enrollment path or host implementation. The test slot models serial one-use comparison only. The observer has no file, fd, socket, process, credential or product access path. It issues neither a public success receipt nor a release. Host clocks, actual fsync, authenticated receipt, loss detection and disarm were unmeasured.

## Outstanding W1 dependencies

| Boundary | Required independent evidence |
|---|---|
| Chronology (C:5,33–35,54–58,186,197,223,269–277, P:13–17) | G4 needs its clean reader, birth and first durable PM/index checkpoint before LV01. LV02's original receipt and seal precede the proposal, authenticated acceptance and PD. G3 arm requires PD. The candidate pre-PD preparation and later campaign binding still require authorized, dated independent review and a continuity/loss demonstration through both boundaries. These fixture sessions keep PD state fixed. |
| Holder and supervisor (C:60–74,197–203,431–436,465, P:11,43–47,83,113) | Resolve ownership of the immutable description and uninterrupted ticket OFD. W1 assigns the description to the supervisor while the candidate service retains it and parents G1. Demonstrate birth coverage including the initial fork prefix, child peer and lock identity, KCMP_FILE and lease continuity, exclusion of competing writers, sealed body lineage through the client and reader rehash through shutdown. |
| Release serialization (C:74,186,199–201,210,438–448,495, P:77,85,104,113) | Qualify the actual holder's single non-reentrant gate from independent stopped-tuple verification through durable consumption and actual TID resume. Order close against dispatch, first write and every later fragment. Exercise a crash after consuming the first right and before resuming. Observe rights consumed, resumes, completed writes and peer receipts separately. Qualify fsync/ACK inside the earliest certificate, lease, stage, handler, request and assurance deadlines, including aggregate headroom for both turns. |
| Independent host (C:184–193,197–217,427,450–457,488–495) | Require separately controlled protected journal storage and authenticated private ACK channel, independent scoped kernel events with birth/exit, per-thread sequence, fd/peer identity, start/end cursors and loss through shutdown, stopped-task verification, pinned typed accessors, short fresh product and custody reads, synchronized UTC/monotonic mapping, and real tracer-loss and daemon pre-start enforcement. Exercise missing/late/swapped events, dropped ACK, reader death, losing selectors and inspection-only restart on the specified confined fixture. Record each covered prefix and any uncovered interval separately. Reopen actual liabilities, preserve settled x or outstanding H, report the possible-dispatch lower bound and measure controlled upstream complete receipts separately. |
| Edge-specific alternatives (C:450–457) | Only C:454 permits the qualified sealed bridge witness for the stock peer/full loopback reply/bridge ACK edge. F's matched receipt and delivery bit require their own reader. C:455 permits the qualified daemon/runtime reader for the births, identity and phase boundaries it covers. Output writes still require their specified witness. C:456 permits the authenticated private-login lineage for LV10 with the display, receipt and contemporaneous owner-channel attestation. Each requires its W1 controls and timed qualification. C:457 governs every remaining edge. This component implements zero substitute witnesses. |

## Verification record

From the worktree root, the exact scoped compile and discovery commands were

```sh
/usr/bin/python3 -I -B -c 'from pathlib import Path
for name in ("scripts/b4/observe.py", "scripts/b4/tests/test_observe.py"):
    compile(Path(name).read_bytes(), name, "exec")'
/usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests -v
```

Compile **0**. Discovery **0**, **45/45** (13 custody, 17 lane, 15 observer). The public-script subprocess checks were ordinary Python refusal invocations. The parent previously verified **30/30** base units and **4/4** host components. The host component run belongs to the parent. This handoff used no tracer, supervisor, runtime, deployment or paid service.

```sh
sha256sum -c /home/cosmo/foundry/.hermes/evidence/plan-review-20261129/b4-w2-1bc-pre-hashes.txt
sha256sum -c /home/cosmo/foundry/.hermes/evidence/plan-review-20261129/b4-w2-1bb-pre-hashes.txt
```

Protected checks exited **0** (3/3) and **0** (7/7). Handoff SHA-256 for `scripts/b4/observe.py` is `bca91d5183b79e8ce8680cbcb28a01da64f07906910cfd72bf1dd0ff5d6a04b6`. For `scripts/b4/tests/test_observe.py` it is `a9777c2619ffde32a668fcae7d5802ec7c4732a9396045df84137318a75ba423`.
