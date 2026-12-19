# B4 W3 · G4 reader binding for the LV01 interval · design acceptance record

Parent record, 2026-12-19T16:52Z. Branch `w3-integration`, HEAD before this record `b88e23fb`.

## Accepted design

- File: `docs/acceptance/b4/w3/g4-bind-design.md`, the verbatim final message of the authoring round
  `E/b4-w3-g4-bind-design-v2.log`. 324 lines, 75,438 bytes, SHA-256
  `c5ad50baf1b621b14f5bd6bea5be066d2843dd29a2d07db761e048c9e6d1e9cd`.
- Author: `gpt-6.2-astra` through `codex exec --sandbox read-only`, reasoning effort high.
  v1 round 16:12:58–16:20:57Z (138,506 tokens); v2 round 16:36:11–16:42:32Z (68,864 tokens).
  v1 (`44c6613ce2917e99aaaee38ad98328dbad8be3bb7fd39e9445fbd020766b8f6d`, 276 lines) is kept in
  the private evidence root; the v1→v2 diff is 8 hunks, all inside the amendment record.
- Authority: owner "do as recommended", message `1583876411083460674`
  (`E/b4-w3-g4-bind-authorization.md`). No proposal digest is authenticated by it. It grants no
  credential handling, no listener start on the campaign socket, no root, no provider call, no money.

## Independent reviews (other model family, read-only tools)

| Round | Reviewer | Window (UTC) | Verdict | Body SHA-256 |
|---|---|---|---|---|
| r1 on v1 | `deepseek/deepseek-v4-pro`, thinking high | 16:27:50–16:32:45 | WITHHELD, MUST 2, SHOULD 0 | `d27c8430c76da8a419a605652439b19c2b165265707c0ed88c620dedd1c9a257` |
| r2 on v2 | `deepseek/deepseek-v4-pro`, thinking high | 16:43:43–16:49:44 | ACCEPTED, MUST 0, SHOULD 1 | `19162b6ca07ff9fcb5730740d4b7cd4179738742491bcb228e3409ef4fbc7b02` |

Rubric DR-1 to DR-11 was frozen in the task before v1 and not edited. r1 scored DR-1 and DR-7 FALSE
(MUST-1: the first launch helper is forked then seized, so its first instructions precede
`PTRACE_SEIZE`; MUST-2: the P:71 transport is a post-birth connection to a listening private socket).
Both were the design's own declared gaps. r2 scored all eleven TRUE, found the amendment record
complete and no new mechanism, and left one SHOULD.

## Parent readings the acceptance relies on (owner may veto)

`g4-bind-design-record.md` carries both notes verbatim. In one line each:

- **DR-1 scope.** An owned LV01/LV02 process is every process at or below the holder's birth, traced
  from its first instruction. The bootstrap principals (controller, reader, first helper) cannot be
  traced from their own birth by construction (C:197 calls the reader "separately controlled"); they
  are covered by B-1 clean launch, B-2 independent birth records, B-3 interrupted before any effect,
  B-4 no second chance, each a frozen L2 assertion with fixture controls A01–A11.
- **DR-7 "listener".** The prohibition is the campaign listener (`/run/foundry/providers/broker.sock`,
  port 17723; `readiness.md:23`, C:17, C:21). A private Unix seqpacket socket inside the fixture's
  0700 root, mode 0600, authenticated per P:71, unlinked before exit, is within the J2 precedent and
  carries controls S01–S13. No step starts or reaches the campaign listener.

If the owner vetoes either reading, this acceptance is withdrawn and the stricter reading returns as
a MUST against the design.

## Open SHOULD carried forward

SHOULD-1 (r2): the §7 citation for the campaign listener should read C:17 (fixed broker path), C:21
(port `127.0.0.1:17723`) and `readiness.md:23`; C:12 names neither. Not corrected in the accepted
bytes; round B (protocol and types) must carry the corrected citation. Non-blocking.

## What acceptance does not change

- The live `reader_required` refusal stays. `custody.py:884` refuses until L1–L9 of design §9 are
  independently satisfied; LV01, LV02 and the other register rows remain NOT-RUN.
- The accepted packet (chain 28 bytes), the W1 pins, the D3(a) sources and both spent journals are
  untouched; the four SHA-256 set pins of design §10 were recomputed by the parent before r1 and
  matched.
- Two owner inputs stay at their gates: the disposable interval, scoped access and independent
  operator for the continuity/loss fixture (requested by the parent at the W-level report), and
  verifiable original-channel access for both principals at the post-LV02 proposal gate.

## Order of the record file

1. This record. 2. Review r1 verdict (verbatim). 3. Review r2 verdict (verbatim).
4. Parent interpretation of DR-1 and DR-7 (verbatim). 5. Parent rulings on the four gaps (verbatim).

Decision: WITHHELD
MUST count: 2   SHOULD count: 0

Mechanism-growth note: Observation mechanisms beyond D3(a) are added in §3 (per-child registration, subreaper/delta waits), §4 (versioned B binding, two-verb pre-PD facade), §5 (live session facade + allowlist), §6 (multi-process row/step evidence, live schema), §8 (93-case continuity/loss fixture). Each is required by a cited clause: B and null-PD carriage (C:34/D5, C:188, C:199, DR-4), two-verb facade and zero-authority pre-PD path (C:34/D5, DR-3), selector/per-child registration (C:32, P:71), row/step evidence and loss/reconcile (C:184–203, C:74, DR-6), dual post-seal bind (C:55–58, DR-5), verifier + frozen inventory (C:148–156, C:269/273, DR-10). No new kernel event source or private owner-auth channel is asserted (§12) — correct, none of the "Mechanisms added" items duplicates a D3(a) primitive.

Rubric:
DR-1 FALSE — design §3 "First launch helper" row ("Its own first instructions precede PTRACE_SEIZE. It fails the literal all-owned-process DR-1"), "Blocked by a gap 1", self-check §14 "Unsatisfied". Enforced by the frozen DR-1 text; P:83 ("A pipe or first register sample cannot prove that this was its entire history … This proof is missing"); D3(a) design.txt §2.3 (helper fork-then-seize; only the helper's child is auto-traced before first instruction); reader.c:52/reader_create_helper (ordinary fork, not a born tracee).

DR-2 TRUE — §5 "Reader-channel field allowlist" (listed nonsecret fields; observer gets no credential-bearing fd, source bytes, private output, input body, auth digest, pathname, env, argv) + §3 reader exclusions + §5 interface ("None crosses the reader channel"; "must never marshal value to the reader"). Consistent with custody.py `thin_client`/`checked_reply`/`service_request` (no secret fields in control) and observe.py decoders (COMMON/ACK only public fields).

DR-3 TRUE — §4 `control_schema` "Null PD iff an admitted preparation request in the preparation phase. Reject non-null PD on either preparation verb"; `serve_bound`/`gate` "constructs only two typed jobs … No registry mutation, allocation, G1, broker, HTTP, paid key or dispatch object." Verified against custody.py:894 `if msg["pd"] is None: require(msg["action"] in ("prepare-store","admit-local"), "packet_required")`; §8 "Absent PD outside preparation" (13 cases).

DR-4 TRUE — §4 B set {campaign, PM, index, root, boot, controller/reader/holder births, initial journal cursor} "established at arm", "Every preparation context, sample and private ACK carries B, pd:null, allocation:null"; §6 arm "Persist B … at prep.arm before the first workload release." Verified against C:188 (packet state) and C:199 (common identity) and the D5 amendment wording. (The design's "live establishment remains blocked" is the DR-1 gap, not an independent DR-4 defect — no second MUST.)

DR-5 TRUE — §4 state sequence (reader and custody each reopen proposal/seal/original receipt, authenticate affirmative, compare PM/PD/acceptance digest/campaign/mapping/predecessor/M, append dual bind records); §5 read_acceptance semantics; §8 Seal-and-decision (14), Phase/false-authority (10), Backfill/order/ACK (10). Original-acceptance access is declared an owner decision (gap 4), not a missing design check.

DR-6 TRUE — §5 "Loss semantics" (EXITKILL on tracees; holder death revokes; SIGIO/lease/identity change latches veto; missing stop/changed TracerPid/gap/overrun disarms; "no re-arm, replacement reader, new service or resumed private job"); §8 Loss group (12 cases at 3 cuts); §7 lease/EXITKILL admission limits. No fail-open path specified.

DR-7 FALSE — §7 seqpacket row ("The no-listener limitation is material"), "Blocked by a gap 2" ("the fixture ACK and current custody control route … both depend on a fresh post-birth connected peer and the measured server calls listen … No compliant, measured listener-free replacement is identified"), self-check §14 "Literal no-listener positive transport unresolved." Enforced by DR-7's "no … listener … dependency"; P:71 (control is "a fresh post-birth seqpacket connection to the pinned socket"; P:6/J2 holder uses bind/listen/accept4).

DR-8 TRUE — §12 reuse table covers every D3(a) primitive (clean principals/CLONE_PARENT, descendant ptrace + /proc, subreaper/pidfds/registration, journal/cursor/loss/hash-chain/one-use consume, private ACK, A-1 frame, A-2 exit-only continuation, A-3 reconciliation, A-4 refusal controls) with stated reuse/adapt/replace deltas; "Mechanisms added" enumerates only genuinely new items. Verified against design.txt §1–6 and reader.c:52/launcher.c:46.

DR-9 TRUE — §11 pins each change to file/line at HEAD and a clause (anchors verified in custody.py 203/235/259/517/533/539/566/666/669–671/884/890–894/917/947/964/1170/1273/1312/1374/1384/1442/1459/1483/2079; observe.py 48/63/78/127/198/218/294/311; lane.py 127/139/165/174/222/235/287/349/382/415/452/786/801/826/996/1012); §10 four SHA-256 set pins lock the accepted-packet, W1 and D3(a) spent files. No packet file, W1 pin or spent journal is an edit target.

DR-10 TRUE — §9 L1–L9 frozen booleans, §8 83+10=93 counted cases, §9 D6 owner-only inputs and ordering; §13 explicitly disclaims LV04–LV08 witness points, the five HELD points, container/daemon-created birth, product behaviour, release qualification and financial zero.

DR-11 TRUE — §10 rounds A–G, one artifact type per round, per-round permitted files and exit criteria, four set pins lock out-of-scope files, "No implementation round runs a measurement."

MUST-1: The literal DR-1 requirement (every owned LV01/LV02 process traced from its first instruction, no late-attach window) is unsatisfiable under the measured primitives: the first launch helper is forked then seized, so its initial instructions precede PTRACE_SEIZE, and the external controller/reader cannot trace their own birth; design §3 + "Blocked by a gap 1" + §14; enforced by DR-1 frozen text and P:83 / D3(a) design.txt §2.3.

MUST-2: The literal DR-7 "no listener dependency" is unmet: the measured P:71 control/ACK transport is a post-birth seqpacket connection whose server calls bind/listen/accept4, and no listener-free replacement is identified; design §7 + "Blocked by a gap 2" + §14; enforced by DR-7 frozen text and P:71.

Outside the rubric:
- Gap 3 (independent loss veto and private-edge evidence unqualified: real lease break, holder-death-vs-resume ordering, scoped DB visibility) and gap 4 (original-acceptance access missing) are honestly declared owner-decision/qualification inputs and are placed in the ladder (L4, L6, L9); they are not design omissions and do not violate DR-5/DR-6.
- §13 same-UID limitation (modes/writers protect against accidents, not a hostile same-UID process) is correctly stated and not a rubric item.
- The d3a/* anchor rows in §11 are labelled "references, not edit targets"; the g4/ reader/holder is a new-file adaptation, so the frozen D3(a) sources stay byte-identical (round C).

What I could not verify:
- The four SHA-256 set pins in §10 (parent recomputed; I cannot hash read-only).
- The exact host recheck values (boot 2a392984, ptrace_scope=1, uid 1000 only, no listener on 17723) — accepted from the task and corroborated by design.txt §1 "Host limits".
- The spent-fixture recap in §2 (301.58 ms held interval, result SHA 720d2d5e…, R10 accepted 2026-12-18) — accepted as historical; I did not open `E/b4-w3-d3a-fixture-2/review/result.json`.
- Exact content of the d3a reference anchors reader.c:100,597,670,2014,2265 / holder.c:1590,1623,2095,2235,3071,3592 / parent.py:2005,2992,7117 — only that the files extend past those lines; they are references, not edit targets.

Not run: everything — no file created, modified or deleted; no git change; no execution of repository code, fixture, test, build, measurement, listener, provider or network operation.

Decision: ACCEPTED
MUST count: 0   SHOULD count: 1

Round-1 findings closed:
MUST-1 closed — v2 adopts the parent scope (C:197/P:11): coverage starts at the holder's first instruction, the three bootstrap principals move to a separate "not owned" ancestry table, and B-1–B-4 become four separate frozen L2 assertions each carrying fixture cases A01–A11 (v2 §3, §9, §8).
MUST-2 closed — v2 adopts the campaign-listener reading: the private seqpacket endpoint gets path/mode/auth/transport/teardown controls, the campaign listener is declared unreachable and never started, with negative cases S01–S13 (v2 §7, §8).

Amendment record: complete — none. Every diff hunk maps to a MUST-1/MUST-2/Gap-3/Gap-4 row or the "Other textual changes" paragraph (title/basis, §15 v1-vs-amendment split, case-count/cross-reference updates in §10/§12/§14). Round-1 TRUE passages (§4, §5, §6, §11, and the owned-process rows of §3) are byte-preserved; the only §3 edits are the MUST-1 scope rewrite and the removal of "It fails the literal all-owned-process DR-1".

Mechanism-growth note: no new mechanism. The v1 "Mechanisms added" list is unchanged except the case count 93→117 and the added sentence "MUST-1 and MUST-2 add assertions and fixture controls to the existing mechanisms". B-1–B-4 and the socket controls are assertions/fixture controls layered on the two pre-existing rows ("Clean principals … gated helper" and "Post-birth credential-checked private ACK"); required by MUST-1 (DR-1) and MUST-2 (DR-7) under the parent interpretations. §12 reuse table changed exactly those two rows, as the amendment task permits.

Rubric:
DR-1 TRUE — §3 scope statement + "Bootstrap principals, not owned LV01 or LV02 processes" table + B-1–B-4 paragraph; §9 L2 B-1–B-4; §8 A01–A11. Scope matches C:197 ("separately controlled reader … The supervisor launches the traced subjects from birth and follows fork, vfork, exec and clone"), P:11 (controller starts a clean reader, reader sets subreaper before creating the supervisor), and J2 facts in d3a-fixture-report.md round twenty (helper seized/interrupted before first clone; reader.c:57/100/110/2265 = reader_create_helper/fork, reader_seize PTRACE_SEIZE, reader_interrupt, reader_protocol; launcher.c `_start`/`launcher_gate_read`/`launcher_clone`).
DR-2 TRUE — §5 reader-channel field allowlist + §3 per-role exclusions (unchanged from v1; round-1 TRUE).
DR-3 TRUE — §4 control_schema "Null PD iff an admitted preparation request"; serve_bound/gate construct only two typed jobs (unchanged).
DR-4 TRUE — §4 B set {campaign, PM, index, root, boot, births, initial cursor} established at arm, carried with pd:null/allocation:null; §6 arm persists B before first workload release (unchanged).
DR-5 TRUE — §4 state sequence with two durable linked originals + dual bind records; post-LV02 original-channel access reworded as owner input 4 at §9/§13 (unchanged §4/§5 substance).
DR-6 TRUE — §5 loss semantics (EXITKILL, holder-death revoke, lease/identity latches, disarm, no fail-open) + §8 loss group (unchanged).
DR-7 TRUE — §7 private seqpacket row (path inside 0700 root, mode 0600, P:71 fresh-post-birth SO_PEERCRED/SCM_CREDENTIALS both ways, no IP transport, close/unlink before exit) + campaign-listener paragraph; §8 S01–S13. P:71 reads as quoted (verified); preparatory-authorization.md:23 and g4-bind-authorization.md:30 both read "any listener start on the campaign socket" (verified); holder.c:2254 `serve_peer` calls bind/listen/accept4 with accept_peer at 2273 (verified). No step starts or reaches the campaign listener: §6 lists only prep.arm/tree/custody.view/cli.before/cli.after/campaign.bind-after-seal as reachable edges and states "No owner.handoff, service/broker listener, claim or dispatch edge is reachable"; S03/S11 test refusal.
DR-8 TRUE — §12 reuse table covers each D3(a) primitive; the two amended rows state their deltas; "Mechanisms added" names only genuinely new items.
DR-9 TRUE — §10 four set pins + §11 file/line anchors (unchanged; parent re-verified the four set pins and spot-checked the anchors at b88e23fb).
DR-10 TRUE — §9 L1–L9 frozen booleans (now including the four separate L2 B-1–B-4 rows), §8 93 retained + 24 amendment = 107/117 with stable IDs and separate count, D6 owner inputs, §13 disclaimers.
DR-11 TRUE — §10 rounds A–G, one artifact type per round, per-round allowlists and exit criteria, "No implementation round runs a measurement" (unchanged).

MUST-1: none. MUST-2: none.

SHOULD-1: Correct the campaign-listener citation in §7 — the fixed broker socket path `/run/foundry/providers/broker.sock` is at C:17 and readiness.md:23, and the literal port `127.0.0.1:17723` is at C:21; C:12 is the "Parent on B4 host … local loopback listener" row, which names neither the path nor the port. Design §7 "The campaign listener comprises … (C:12,17, readiness.md:25, owner-decision.md:16–17)". The substance is correct (path + port are real at C:17/C:21); only the anchors C:12 and the port's omission are imprecise.

Outside the rubric:
- Gap 3 and Gap 4 are reworded from "Blocked by a gap" to "Owner inputs at their gates" with each gate named (§13); round 1 already accepted them as honest owner-decision inputs, not design omissions, so this is not a rubric change.
- The §13 same-UID limitation (modes/writers protect against accidents, not a hostile same-UID process) is unchanged and correctly stated.
- The d3a/* anchors in §11 remain labelled "references, not edit targets"; the frozen D3(a) sources stay byte-identical (round C), consistent with round 1.

What I could not verify:
- The four SHA-256 set pins in §10 (cannot hash read-only; parent recomputed, all four match per parent-verified facts).
- The exact content of the remaining §11 d3a reference anchors (reader.c:597,670,2014,2617; holder.c:1590,1623,2095,2235,3071,3592,4162; parent.py:2005,2992,7117,7274) — I confirmed only that the files extend past those lines and spot-checked reader.c:52/57/100/110/2265, launcher.c:46/`_start`/`launcher_gate_read`/`launcher_clone`, holder.c:2254; they are references, not edit targets, and unchanged from v1.
- J2 design.txt §2.3 exact wording (private evidence) — the B-3 claim is independently corroborated by d3a-fixture-report.md round twenty and the C sources I read.
- The host-recheck values and spent-fixture recap in §2 (boot 2a392984, 301.58 ms, result SHA 720d2d5e…, R10 accepted 18 Dec) — accepted as historical per the task and parent-verified facts.

Not run: everything — no file created, modified or deleted; no git change; no execution of repository code, fixture, test, build, measurement, listener, provider or network operation.

# B4 W3 · G4 reader binding · parent interpretation note on DR-1 and DR-7 (before review r2)

Written by the parent 2026-12-19T16:33Z, after design review r1 (`WITHHELD — MUST 2, SHOULD 0`;
`b4-w3-g4-bind-design-review-r1.md`, SHA-256 `d27c8430c76da8a419a605652439b19c2b165265707c0ed88c620dedd1c9a257`).
Private evidence file, mode 0600.

Status: **the rubric text DR-1 to DR-11 stays frozen.** This note records how the parent reads two
of its words, with the contract basis, so that design v2 and review r2 work from the same reading.
The owner may overturn either reading at the W-level report. If the owner does, v2 is withdrawn and
the stricter reading returns as a MUST.

## Why a note is needed

Review r1 scored DR-1 and DR-7 FALSE exactly as instructed and found nothing else. Both findings
are cases where the frozen rubric text and the frozen contract pull in different directions:

- **DR-1** asks that every owned LV01/LV02 process be traced "from its first instruction by the
  reader". No process can trace its own birth. C:197 therefore requires birth-tracing for the
  subjects the supervisor launches and calls the reader "separately controlled". The reviewer wrote
  that the literal requirement "is unsatisfiable under the measured primitives". A rubric item that
  cannot be TRUE for any design cannot gate a design; it has to be read with a stated scope.
- **DR-7** says "no root, listener, provider or network dependency". P:71, which the same design
  must honor, defines control as "a fresh post-birth seqpacket connection to the pinned socket …
  Never authenticate a child by SO_PEERCRED on a pre-fork socketpair". A fresh post-birth connection
  requires a bound, listening, accepting socket on the other side. P:71 mandates a private listening
  socket, so "listener" in DR-7 cannot mean every `listen(2)` call without contradicting P:71.

The parent wrote both rubric lines. The looseness is the parent's, not the author's or the
reviewer's.

## Reading of DR-1 ("owned process of LV01 and LV02")

An owned process of LV01 or LV02 is every process at or below the holder's birth, the holder
included, and every thread and child they create. Each is traced from its first instruction through
the reader's inherited trace options, with a recorded joined birth (`PTRACE_O_TRACEFORK|VFORK|CLONE|
EXEC|EXIT`, `EXITKILL`; `reader.c:52`) and no late attach.

The bootstrap principals — the owner terminal controller, the reader and the first launch helper —
are not owned LV01/LV02 processes. They are listed separately in the ancestry table and are covered
by four controls, each a separate L2 assertion in v2:

- **B-1 clean launch.** argv only, empty or exact environment, pinned image digest checked by the
  launching principal before exec; no terminal fd, key, password or private body exists before the
  reader does.
- **B-2 independent birth records.** The controller records the reader's birth; the reader records
  the helper's birth. Neither is predicted or backfilled.
- **B-3 helper interrupted before any effect.** The helper is seized and stopped before its first
  `clone`; the design names the unobserved instruction range and states that it holds no secret and
  creates nothing. This is what J2 measured (`d3a-fixture-report.md`, round twenty; design.txt §2.3).
- **B-4 no second chance.** No second helper, no reader restart, no re-exec after checkpoint; any
  attempt refuses.

Contract basis: C:197 ("separately controlled reader"; "The supervisor launches the traced subjects
from birth and follows fork, vfork, exec and clone"), P:11 (reader above the supervisor), D3(a)
design v7 §2 and J2's accepted result.

DR-1 is TRUE for v2 if, and only if, the v2 ancestry table and kernel rules show every process in
the stated scope traced from its first instruction, and B-1 to B-4 are present as frozen L2
assertions with their fixture controls.

## Reading of DR-7 ("listener")

"Listener" in DR-7 means the campaign listener: the fixed broker socket path and port 17723 of
C:12, C:17, `readiness.md:25` and `owner-decision.md:16–17`. Both authorization records exclude
"any listener start on the campaign socket" (`b4-w3-preparatory-authorization.md:23`,
`b4-w3-g4-bind-authorization.md:30`). The D3(a) holder's private seqpacket server
(`scripts/b4/d3a/holder.c:2254`, `bind`/`listen`/`accept4`) ran under that wording in the second
measurement and was accepted by three independent reviews.

A private Unix socket is a permitted facility, not a listener dependency, when v2 binds all of the
following as tested controls: the path lies inside the fixture's 0700 private root and is never the
campaign path or an abstract name; mode 0600; P:71 authentication on a fresh post-birth connection
with per-message credentials; no IP transport; closed and unlinked before exit; the campaign
listener is unreachable from the preparation path and no step of the design starts it.

DR-7 is TRUE for v2 if every facility in the §7 inventory is attributed to a measured host fact or
declared as an access grant with its owner decision, and the private socket carries the controls
above. A design that used the campaign socket before its gate would be FALSE regardless of this note.

## What this note does not do

It does not edit the task, the design v1, the review r1 or any contract file. It does not approve
v2 in advance. Review r2 scores v2 against the frozen text with this note in hand and must raise a
MUST if it finds a contract clause that contradicts either reading.
# B4 W3 · G4 reader binding · parent rulings on the four gaps of design v1

Written by the parent 2026-12-19T16:29Z after reading `b4-w3-g4-bind-design-v1.md`
(276 lines, 63,978 bytes, SHA-256 `44c6613ce2917e99aaaee38ad98328dbad8be3bb7fd39e9445fbd020766b8f6d`).
Private evidence file, mode 0600.

Status: **parent readings under the owner's standing instruction of 2026-10-23 ("recommendations are
approved automatically; do not ask at intermediate decisions") and "do as recommended" of
2026-12-19 (`1583876411083460674`). Each ruling is vetoable by the owner at the W-level report.
No ruling starts a listener, touches a credential, calls a provider, spends money or changes a
contract file. The frozen rubric DR-1 to DR-11 is not altered; design v2 must answer it.

The independent review of v1 (`b4-w3-g4-bind-design-review-r1.log`) runs on v1 as written, without
these rulings, so that its verdict is uncolored. These rulings feed the v2 amendment task.

## Parent checks done before ruling

- The four SHA-256 set pins in §10 recomputed from the worktree: all four match.
- Anchors in §11 spot-checked at HEAD `b88e23fb`: `custody.py` 666, 770, 884, 890, 891, 894, 917,
  947, 964, 1170, 1273, 1312, 1431, 1438, 1442, 1459, 1483, 2079; `observe.py` 48, 63, 78, 127,
  198, 218, 294, 311; `lane.py` 127, 139, 165, 174, 222, 235, 287, 349, 382, 415, 452, 786, 801,
  826, 996, 1012; `d3a/reader.c:52` is the seven-option constant including `EXITKILL`;
  `d3a/launcher.c:46` is the legacy `clone` with `CLONE_PARENT|17`; `run_private` calls
  `admission(step, argv)` at 670 before `subprocess.run` at 671. P:71 and P:73 read as quoted.
  C:197 reads "separately controlled reader" and "The supervisor launches the traced subjects from
  birth".
- Design correction accepted: `job.operands` at `custody.py:1431,1438` exists and was missing from
  the inventory supplied in the task. The task's inventory was the parent's error.

## Ruling 1 · Gap 2 ("the measured P:71 transport requires a listener") — resolved by reading

Both authorization records exclude "any listener start on the campaign socket"
(`b4-w3-preparatory-authorization.md:23`, `b4-w3-g4-bind-authorization.md:30`). The campaign socket is
the fixed broker path and port 17723 (`readiness.md:25`, `owner-decision.md:16–17`). The D3(a)
holder's `serve_peer` (`scripts/b4/d3a/holder.c:2254`) bound, listened and accepted a private
`AF_UNIX` seqpacket socket inside the fixture's private directory during the second measurement, under
that same wording, and three independent reviews accepted it. The prohibition therefore concerns the
campaign socket, not same-uid IPC inside an owned private directory.

Reading for design v2: a private Unix socket is a permitted facility when all of the following hold
and are tested: the path is inside the fixture's 0700 private root, never the campaign path or an
abstract name; mode 0600; `SO_PEERCRED`/`SCM_CREDENTIALS` checked per P:71 on a fresh post-birth
connection; no network namespace or IP transport; closed and unlinked before exit; and the campaign
listener remains unreachable from the preparation path. The disposable-exercise authorization will
name this private socket explicitly. Gap 2 is withdrawn as an owner decision; it becomes a design
control.

## Ruling 2 · Gap 1 ("literal DR-1 includes the first launch helper") — scope statement

No process can trace its own birth, so every tracing chain has a first principal whose first
instructions are not observed by the reader. C:197 anticipates this: it requires birth-tracing for
the subjects the supervisor launches (serve, broker, the provision child, the custody client) and
calls the reader "separately controlled". P:11 places the reader above the supervisor. D3(a)
qualified exactly this shape: the reader seizes its helper after creation, interrupts it before it
creates anything, and the helper's child is traced from its first instruction.

Scope statement for design v2, without editing the rubric text: an "owned process of LV01 and LV02"
is every process at or below the holder's birth, the holder included, and every thread and child
they create; each is traced from its first instruction through the reader's inherited trace options
with a recorded joined birth. The bootstrap principals (owner terminal controller, reader, first
launch helper) are listed separately in the ancestry table as "bootstrap principals, not owned LV01
or LV02 processes", covered by these controls, each of which becomes a separate L2 assertion:

- B-1 clean launch: argv only, empty or exact environment, pinned image digest checked by the
  launching principal before exec; no terminal fd, key, password or private body is loaded before
  the reader exists.
- B-2 independent birth records: the controller records the reader's birth; the reader records the
  helper's birth; neither is predicted.
- B-3 helper interruption before any effect: the helper is seized and stopped before its first
  `clone`; the design names the instruction range that executes unobserved and states that it
  holds no secret and creates nothing.
- B-4 no second helper, no restart, no re-exec after checkpoint; any attempt refuses.

The design must say plainly that the bootstrap prefix is unobserved by construction and that the
coverage claim starts at the holder's first instruction. The reviewer of v2 is asked to check this
against C:197 and P:11 as a design matter; the rubric item is scored on the v2 text.

## Ruling 3 · Gap 3 ("independent loss veto and private-edge evidence are unqualified") — scheduling

This is not a design gap; it is the qualification step the design itself schedules: the §8 matrix
(83 cases) plus the C:269/273 outcome fixtures (10) on a separately authorized disposable host
interval, with fresh identities and synthetic material. Nothing in it may run before that
authorization. The parent will request it at the W-level report together with the implementation
results, naming the private socket (Ruling 1), the synthetic decision issuer and the disposable
store. Until then every positive live path stays refused and the register rows stay NOT-RUN.

## Ruling 4 · Gap 4 ("original acceptance access is missing") — later owner input

The dual bind happens only after the LV02 seal, before the proposal. The design already keeps the
session sealed and unbound when original-channel access is absent. The owner's designation of
verifiable access for both principals is an input at the proposal gate, listed with the D6 cells.
Nothing is decided now and nothing is blocked before LV01.

## What v2 must contain (amendment task input)

1. Rulings 1 and 2 written into the design with their citations; Gap 2 replaced by the private-socket
   control and its §8 cases; Gap 1 replaced by the scope statement and B-1 to B-4 as L2 assertions.
2. Every MUST of the independent review of v1, answered or explicitly declined with a reason.
3. No new mechanism beyond the §12 list unless a MUST requires it; any addition is named under
   "Mechanisms added" with the requiring clause.
4. `job.operands` kept in the inventory with the note that the task's inventory was incomplete.

## Not done by the parent

No design byte was edited. The v1 file stays as authored for the review and the record.
