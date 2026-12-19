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

## Addendum 1 · holder root acquisition (round A-2)

- Cause: round C attempt 7 stopped before the first edit because the accepted design never said how
  the payload-born holder (zero descriptors at exec) obtains its first independently pinned
  directory. The parent did not improvise a mechanism in the round C task; it opened an addendum round.
- Authoring: `gpt-6.2-astra` through `codex exec --sandbox read-only`, 18:06:51–18:10:35Z,
  92,226 tokens, from `E/b4-w3-g4-bind-addendum-1-task.md`. The final message is filed verbatim at the
  end of this record: 81 lines, 16375 bytes, SHA-256 `1877be183abc7578d14205cb89be8c60c1d9380defd833525a35d91a95988ca6` (after the two
  parent precision edits below and the emptying of whitespace-only lines; the as-authored bytes were `0f229d9193960ed6ff05723ca660d6ffec22ff9c696676b8e22a12f356eb4b90`).
- Review r1: `deepseek/deepseek-v4-pro`, thinking high, read-only tools, 2026-12-19T18:12:24Z–2026-12-19T18:19:28Z, rubric AR-1 to
  AR-11 frozen in `E/b4-w3-g4-bind-addendum-1-review-task.md`. **ACCEPTED, MUST 0, SHOULD 3**, all
  eleven rows TRUE. Verdict filed verbatim at the end of this record, body SHA-256 `f4295b0fb7bc9cf778d6b89e07c4482bd53747199016c485a4209746991657e8`.
- Decision: option (a) adopted — the pinned holder image carries the fixture's literal absolute
  directory components, the full boot component and the expected dev/ino/mount/uid/mode of `/` through
  `ipc`; the holder reads its own kernel boot ID, opens each component with `O_NOFOLLOW` relative to
  the verified predecessor and compares `fstat` and mount ID before use. Option (b) (reader supplies
  the first root) rejected. Reader binds and listens on `ipc/ack` after holder birth; the holder
  connects. No departure required; the fd 6 field-set departure keeps its own gate.
- SHOULD disposition (parent, verified against the files before editing): SHOULD-1 applied (second
  row labelled "(c)" in §2 relabelled "(d)"). SHOULD-2 applied (the boot-source sentence now cites
  `holder.c:4015–4038` and `parent.py:1230,3305,7600`; the component walk `reader.c:244–292` is named
  as a separate primitive; `parent.py:1061–1073` is `private_dir`, not a boot read). SHOULD-3 not
  applied: the reviewer's premise is off by one — `protocol.md:271` is row A11 and S01 is at 272, so
  the addendum's range 272–284 already covers S01–S13.
- Filing: the four §4 texts are inserted verbatim (verified by the inserting program) into design v2
  and protocol v1. Two placement adjustments, both to keep tables intact: the §3 note sits after the
  last row of the §3 table (line 61) rather than between rows, and the §G note sits after the S01–S13
  table (line 143) rather than between S08 and S09. No accepted sentence changed; 8 inserted lines, 0
  deleted. Protocol tests 13 OK after the insertion.
- Amended files at HEAD before commit `c0318b7c`: `g4-bind-design.md` 328 lines, SHA-256
  `2b5131892e6651858c6576f6f53b4a712c6d4c9afa21059fe58eda535aaab33a` (was `c5ad50ba…`, 324 lines); `protocol.md` 314 lines, SHA-256 `fb8f95e65f4b5f6f1ca68ee7001a5201ce75dd12f65debf55ea1bc186dfe5ff0`
  (was `c0bd7bd0…`, 310 lines). All line cites below the insertions move: design +2 after line 59,
  +2 more after line 73; protocol +2 after line 56, +2 more after line 139. The round C task cites
  the amended lines.

## Addendum 2 · native pathname removal for the pinned ACK leaf (round A-3)

- Cause: round C attempt 10 stopped before the first edit because protocol §G S12–S13 requires the
  pinned `ipc/ack` leaf to be unlinked at teardown, the J2 native sources contain no unlink
  primitive (`holder.c:2195` "A stale socket is never unlinked."), and addendum 1's option (d)
  classifies a new syscall as an approved-departure-required item. The parent opened an addendum
  round instead of ruling in the task.
- Authoring: `gpt-6.2-astra` through `codex exec --sandbox read-only`, 18:49:18–18:51:48Z,
  57,217 tokens, from `E/b4-w3-g4-bind-addendum-2-task.md`. Final message filed verbatim at the end of
  this record: 80 lines, 12302 bytes, SHA-256 `15804ccc2950f0db0e4c2164075ca3aad4a98f570d101ce2ca97cff424d8d603` (after the two parent precision edits
  required by review SHOULD-1 and SHOULD-2, the emptying of whitespace-only lines and the removal of
  trailing spaces on the §1 quote lines; the as-authored bytes were
  `9606588230e42fcebb47362e29bbe5410c87f175684512dffe53e42722669d1c`, 78 lines, 11,418 bytes).
- Review r1: `deepseek/deepseek-v4-pro`, thinking high, read-only tools, 2026-12-19T18:53:41Z–2026-12-19T18:59:13Z,
  rubric BR-1 to BR-11 frozen in `E/b4-w3-g4-bind-addendum-2-review-task.md`. **ACCEPTED, MUST 0,
  SHOULD 2**, all eleven rows TRUE (60 file:line anchors opened). Verdict filed verbatim at the end of
  this record with trailing spaces removed, body SHA-256 `88eb269ef1a41b30dcabd2c77718b66d1f8515729fd644b97e0529689534ff6f`.
- Decision: the reader alone removes the leaf it bound, on success, post-bind refusal and detected loss,
  after a no-follow `newfstatat` under its retained verified `ipc` fd matches its own post-bind
  filesystem identity (dev, ino, `S_IFSOCK`, uid 1000, mode 0600); then zero outstanding ACK
  descriptors and `ENOENT` from a fresh lookup are required before the parent fd closes. A leaf present
  before bind is refused, never removed. Reader death leaves the leaf in place; the controller authors
  `loss` with `reason:reader-death`. Options rejected: close only (S13), removal at bind (addendum 1),
  controller removal after exit (S12 "before exit", S13 "survivor checks"), `unlink()` through the
  `/proc` magic symlink (equal surface, extra resolution).
- SHOULD disposition (parent, verified against the files before editing): SHOULD-1 applied (decision 2
  now says why the comparison must be a fresh no-follow pathname lookup: a retained fd's `fstat`
  cannot re-establish what `ack` names now). SHOULD-2 applied (two rows added to §2 for the controller
  after-exit removal and `unlink("/proc/self/fd/<n>/ack")`; `__NR_unlink 87` confirmed at
  `/usr/include/x86_64-linux-gnu/asm/unistd_64.h:91`).
- Departure: **one** new syscall, reader-only — amd64 `unlinkat` (263) with `verified_ipc_fd`,
  literal `ack`, flags 0. Under the owner's standing "do as recommended" instruction
  (message `1583876411083460674`, 2026-10-23) the parent treats the addendum's approval sentence as
  approved for round C and records it here as an explicit change-control item the owner may veto;
  the implementation must list it in DELTA.md and PROJECTIONS.md as an owner departure. The fd 6
  field-set departure keeps its own gate (protocol §J).
- Filing: the three §4 texts are inserted verbatim (verified by the inserting program) into protocol v1
  (after the addendum-1 §G note, line 143) and design v2 (after the §7 table, line 167); the §4
  supplement to addendum 1 §5 is the first sentence of this section's Departure bullet. No accepted
  sentence changed.

Addendum 2 proposes one reader-only syscall departure for S12/S13. Owner approval is required before Round C uses it. DELTA identifies the teardown owner and call site. PROJECTIONS lists amd64 `unlinkat` (263) for the reader, its exact operands and the existing `newfstatat` absence check. Reader death retains the attempt 5 loss-authorship ruling and the attempt 9 public refusal path.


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
6. Design addendum 1, holder root acquisition (verbatim, after two parent precision edits).
7. Review r1 verdict on addendum 1 (verbatim).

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

# B4 W3 · G4 reader binding · design addendum 1: holder root acquisition (filed verbatim after review r1; whitespace-only lines emptied)

# G4 binding design — addendum 1: holder root acquisition

Status: proposed (round A-2), awaiting cross-family review

## 1. Gap

> “The pinned launcher starts the holder with zero open descriptors. The accepted inputs specify which root and registration the holder must verify, but they do not specify how the payload-born holder obtains its first independently pinned directory.” (`E/b4-w3-g4-impl-c-attempt7-blocked.log:6404`)

The reader closes slots 0–2 and 6 upward and makes launcher slot 5 close-on-exec. The launcher closes gate slot 3 before clone, marks payload slot 4 close-on-exec, and executes with the single literal `b4-fixture-subject` and a null environment pointer. The reader requires `v->after.count` to equal zero at `PTRACE_EVENT_EXEC`. J2’s *bootstrap* holder had a different starting point. Its parent opened `JOURNAL`, passed the directory as slot 6, and executed `b4-fixture-holder`. `parent.py:8019` opens the holder **image**; `parent.py:8113` opens the journal **directory**. (`scripts/b4/d3a/reader.c:57–85,1252–1271`; `launcher.c:20–24,31–68`; `parent.py:6351–6375,8016–8034,8109–8118`; `holder.c:4173–4177,4552–4565,4703–4712`.)

**Decision:** use a build-time fixture path **and an independently frozen expected directory inventory** in the pinned holder image. Open and compare each component after exec. A literal path plus the holder’s first `fstat` alone leaves the gap open.

## 2. Options evaluated

| Option | J2 primitive reused | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|
| (a) Image-pinned absolute path, expected ancestor/root identities and fixed ACK leaf | Image-resident literal and `openat` in `subject.c:13,24–29`. `fd_open`, `fd_stat` and `DIRECTORY` in `holder.c:242–250,430`. Expected-versus-observed walk in `reader.c:244–292`. | B-1 requires “a pinned image digest checked by the launching principal before exec” (design:44). §G requires resolution “under verified no-follow ancestors” (protocol:127). | Public fixture constants in the reviewed image and a post-exec use of the existing walk. No `openat2` or `RESOLVE_NO_SYMLINKS` occurs in the five named J2 sources. | **Adopt.** A path-only variant fails S01 if another uid-1000, mode-0700 directory replaces the registered inode. |
| (b) Reader supplies the first root by name or descriptor, holder calls `fstat` | J2 can inspect an open fd and authenticate an established peer (`holder.c:247–250,2339–2395`). | S01/S02 require comparison “At address selection” (protocol:131). §E says “Public slot metadata is never a passed fd” (protocol:111). S07 rejects unexpected rights (protocol:135). | Requires an already authenticated route before the first route has been selected. Passing the fd also changes the ancillary allowlist. | **Reject.** `fstat` establishes which object the reader selected. It supplies no independently registered answer to *which object was authorized*. |
| (c) Changed launcher or stub, surviving root fd, additional argv or environment | J2 passes a directory to its original bootstrap holder (`parent.py:6351–6375`), but the pinned payload exec discards every slot. | The helper has “gate read end and pinned next image only” (design:42). The task says “The launcher stays pinned” (round C task:65). The zero-slot check is explicit (`reader.c:1267`). | Changes the launcher digest, launch ABI or verified exec inventory. An environment value cannot traverse the existing `launcher_exec` (`launcher.c:62–68`). | **Approved departure required** for each. |
| (d) New syscall, event source, transport or authentication channel | The existing directory walk, public-original reopen and private seqpacket already cover these operations (`reader.c:251–292`; `holder.c:2178,2229–2307,4995–5019`). | Design §12 says “Reuse role separation and the observed kernel birth join. Adapt payload and topology” (design:276). Round C prohibits mechanism growth (task:158–161). | Changes the closed syscall or facility projection. | **Approved departure required** for each. |

Here and below, `design` means `docs/acceptance/b4/w3/g4-bind-design.md`, `protocol` means `scripts/b4/g4/protocol.md`, `task` means `E/b4-w3-g4-impl-c-task.md`, and bare C/Python filenames refer to `scripts/b4/d3a/`.

## 3. Decision

1. **Freeze the expected object before pinning the image.** For one authorized fixture, provision a fresh private session directory with the full boot ID as a path component, and a distinct `ipc` directory beneath it. The ACK registration selects the single basename `ack` in that directory. Before the holder image digest is frozen, record in the image the absolute public component sequence and the expected device, inode, mount, uid and mode of `/` and each directory through `ipc`. The fixture root and `ipc` must both be directories owned by uid 1000 with permission bits 0700. The owner supplies the actual fixture location at the fixture gate. An unconfigured build has only the refusal path. No future PID, socket inode or image hash is embedded in this inventory. J2’s rule is “Root and each component have distinct expected and observed identities” (`reader.c:244–264`). The accepted design already requires fresh owner-pinned inputs and separate fixture authority (design:26,160,229; protocol:16,50).

2. **Derive the boot component locally.** At entry the holder reads `/proc/sys/kernel/random/boot_id` using J2’s `openat`, bounded `read` and `close`. Require exactly 36 lowercase UUID characters in the prescribed positions followed by one LF, and reject the all-zero identifier. Match all 36 characters against the frozen path component, the controller’s registration and subsequently `B.boot`. Open `/` and then each single component relative to the verified predecessor with `O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC`. Compare the opened object’s `fstat` and fd mount ID with the frozen inventory before using it as a parent. Keep the verified IPC directory fd through address selection and teardown. No cwd lookup, scan, fallback, or creation by the holder. On another boot this fixture image refuses even if the old directory and socket survive. On the same boot an existing `ack` causes refusal before reuse. The normative boot source is “Full independent kernel boot identity” (protocol:35; `holder.c:4015–4038`; `parent.py:1230,3305,7600`). The expected-versus-observed component walk is a separate J2 primitive (`reader.c:244–292`).

3. **Recover B from originals.** Under the pinned session root, the holder opens the controller’s fixed public `run/operand.json` and the separately registered public checkpoint originals read-only. The operand registers the PM identity and selected index, original locations and source identities, private IPC root and `ack` leaf. The holder follows only the registered, no-follow paths to the actual PM and writer originals. A copy of the PM placed in the socket directory cannot establish manifest identity. J2 already publishes a fixed exclusive operand, fsyncs file and directory, bounds the read and cross-reopens a registered writer prefix (`parent.py:1076–1084,7321–7328`; `holder.c:4715–4741,4995–5019`). The governing rule is “Keep both originals and compare their bytes even when their references match” (protocol:56).

   From the original manifest bytes the holder checks PM, manifest version and identity, unique index, exact entry octets, campaign, working root and ancestors, DB/I/D_ID/BIND, receipt issuer/source and `A_E`. The IPC root and the entry’s working root are separate identities. From the controller’s actual launch records, the reader’s held birth-join original, its own task observations and registered live handles, the holder checks the three principal births. The reader remains the witness of the kernel join. From the registered reader stream and its pre-append checkpoint the holder checks the initial source identity, zero sequence/length/loss and SHA-256 of empty bytes. It forms its own complete canonical B line with both JSON nulls and compares it byte-for-byte, including LF, to the reader’s retained B original. It checks `b` against that line on every exchange. Over the socket it accepts only the existing authenticated exchange metadata, challenge and applicable proof references. The reader’s fsynced `genesis` is reopened from the registered stream. The holder fsyncs its own `consume` naming the LF-inclusive genesis proof before the first workload. The 21-key stop ACK remains specific to a held stop. (Design:71–73,89–93; protocol:20–56,78–82,95–105,113–115.)

4. **The reader binds; both principals own admission.** After the joined holder birth, the reader binds and listens on the fresh private `ipc/ack`. It verifies the created inode and publishes its pin in the registered public originals. The holder independently observes that same inode under its pinned `ipc` fd before and after connecting. The reader rechecks its retained pin before admitting the accepted connection. A missing or changed inode, wrong owner/type/mode, or pre-existing leaf ends admission. Neither side unlinks a pre-existing or substituted object to make the check pass. This preserves S05’s cut, “before peer admission” (protocol:133), and J2’s directory-relative `/proc/self/fd/<dir>/ack` addressing, restrictive bind mask and connector recheck (`holder.c:2208–2225,2242–2307`). The reader must continue servicing the holder’s trace stops while awaiting connection; acceptance cannot block the traced holder from reaching `connect`. J2 uses nonblocking sockets and `accept4` (`holder.c:2229–2238,2273–2285`; design:61,91).

## 4. Insertions

**Design §3, immediately after the supervisor/holder row at line 52, as a note to that row**

> The payload exec starts with zero descriptors. The pinned holder image carries the authorized fixture’s literal absolute directory components, full boot component, expected ancestor and directory identities, and registered `ipc/ack` leaf. The holder reads its own kernel boot ID and verifies each opened component from `/` before opening any registration or selecting an address. A missing pin or mismatch refuses bootstrap.

**Design §4, after the paragraph ending at line 73**

> The controller’s fixed public operand and actual launch checkpoints are accessible by independent reopen from the pinned fixture registration. Each principal resolves the selected original manifest, actual joined births and registered reader source at the initial cursor. The holder compares its canonical B bytes with the reader’s retained original, reopens the committed genesis, and durably consumes its exact LF-inclusive proof under the fresh challenge. This consumption gates the first workload. The earlier launcher gate byte belongs to the controller.

**Protocol §B, after line 56**

> The private fixture directory and ACK leaf have their own registration. The holder resolves that registration before connecting. The holder’s expected directory inventory comes from the pinned image, its observed inventory from component-relative opens, and its boot from the kernel. The registered controller, manifest and writer originals supply the independent operands for B. A received reference selects an already registered original. It cannot select a root, writer or manifest.

**Protocol §G, note following the S01–S08 rows at lines 131–136**

> For reader/holder ACK, the reader binds after holder birth and the holder connects. Both enforce S01–S04 at their own address selection. The reader pins the newly bound filesystem socket and checks S05 again before admission. The holder checks S05 against the registered pin before and after connect. Both check the actual sockaddr length, enable S06 before first message, enforce S07 on every received message in both directions, and independently perform S08 on the fresh connection. The service-control leaf has its own registration.

## 5. Round C consequence

| Disposition | J2 functions and required delta | Clause |
|---|---|---|
| Modified | `holder.c:7178 main`, `:4552 bootstrap_inputs`, `:4703 run_directory`, `:4715 open_writer`. Accept the fixed payload name at the holder call site, acquire the root after exec, and pass the verified directory fd explicitly. Remove the holder’s dependency on slots 6 and 10–13. Keep the reader’s separately authorized bootstrap checks. | Design §3:40–46,52; task:54–82; protocol §A, §B |
| Modified for shared use | `reader.c:274 pin_pack`, `:1526 pin_public_input`. Adapt the component walk and expected-pin selection for directories. Share `check_dir` (`reader.c:251`) and retain the actual mount comparison. Source the holder’s first expected chain from the image. | Protocol §B:50, §G:127–131 |
| Modified | `holder.c:2208 address_of`, `:2242 socket_inode`, `:2254 serve_peer`, `:2273 accept_peer`, `:2288 connect_peer`. Move listener/accept ownership to the reader and connector ownership to the holder. Compare the registered leaf and inode at the cuts in decision 4. Preserve `SO_PASSCRED` on the accepted fd. | Design §7:158,196–199; protocol §G S01–S13 |
| Modified | `holder.c:6460 holder_protocol`, `:4995 read_checkpoint`, `:2339 authenticate_peer`, `:2398 receive_bound`; `reader.c:2154 bind_holder`, `:2265 reader_protocol`. Use the actual parent/child relation, independent B and boot, post-birth socket, both live handles, and durable genesis/consume order. | Design §4–5; protocol §B, §D, §E, §G |
| Removed from native bootstrap | `holder.c:6101 make_gate`, `:6183 permit_gate`, `:6264 pre_reader_create`, `:6303 spawn_reader` and their holder-main call sites. The Round D controller creates the reader and writes the launcher gate byte after the verified interrupt stop. Remove the fixture sleep-triggered connector `reader.c:2138 register_at_sleep`; the reader listener belongs at the joined-birth cut. | Design §3:40–46,52; task:67–82; protocol §A, §D |
| Retained constraints | `reader.c:57 reader_create_helper` descriptor staging, `:1252 exec_event` zero-slot cut, and `launcher.c:20–68` fixed payload exec. The holder’s §E `consume` remains native. Veto occurs at detection. Reader death leaves durable prefixes for the controller’s `loss`; the surviving native principal authors loss when able. | Design §5:123, §13:292; task:124–150; protocol §E:101–107 |

DELTA and PROJECTIONS must cite §G **S01–S13** and the corresponding §I cuts at protocol:272–284, including S09–S11 before facility creation and S12–S13 on every teardown path. The §I registry still has **117 rows** (protocol:168–284). Acquisition adds no wire field or frame. Under §H retain one structural `_Static_assert` per actual encoded frame beside its encoder and record its location and formula in PROJECTIONS, as the task requires at lines 120–123,192–196. A fixed path literal can be size-checked at its declaration. The actual socket address still requires the runtime byte-length check at `address_of`.

## 6. Residual

The holder’s image now fixes which filesystem objects it may use to obtain its first registration. Directory and socket pins establish identity at the checked cuts. They do not establish continuous pathname integrity against hostile same-uid replacement, honesty of a same-uid journal writer, or peer liveness after the last poll. The existing register explicitly says “They cannot protect journal integrity against a hostile process with the same uid” (design:290). Preserve the poll-to-resume residual, refuse on detected loss, and retain the last durable prefix (design:123,292; protocol:117). A new boot or reprovisioned directory needs fresh fixture pins and a reviewed image digest. No concrete deployment path or pin value is selected by this addendum. Live arm remains `reader_required`.

## 7. Departures required

None for holder root acquisition. The proposal reuses J2 file pinning, independent public-original reopen and the existing private seqpacket facility. The separately recorded Python-side fd 6 field-set departure retains its own approval gate (protocol §J:302).

```text
ADDENDUM_A2_STATUS
HEAD=c0318b7c31633aa016b88e42831708f8a7e75ed4
files_written=0
quotes_checked=13
departures=none
ADDENDUM_A2_END

# B4 W3 · G4 reader binding · review r1 verdict on addendum 1 (verbatim)

ADDENDUM_A2_REVIEW_R1
Decision: ACCEPTED
MUST: 0   SHOULD: 3
| Row | TRUE/FALSE | Evidence (file:line) | Note |
| AR-1 | TRUE | b4-w3-g4-impl-c-attempt7-blocked.log:6404; reader.c:57–85,1252–1271; launcher.c:20–24,31–68; holder.c:4173–4177,4552–4565,4703–4712; parent.py:6349–6383,8016–8034,8109–8118 | Quote is an exact substring of log:6404. Staging (close_range 0-2 and 6..max, slot 5 O_CLOEXEC), launcher close fd3→clone→fcntl fd4 CLOEXEC→execveat(envp=NULL), `v->after.count != 0` at exec_event, J2 JOURNAL_ROOT=6 all match. |
| AR-2 | TRUE | addendum §2 table; task §3.1 | (a) adopt with clause, (b) reject with clause, launcher/fd/argv/env and new-syscall variants each "approved departure required". No named option omitted. |
| AR-3 | TRUE | design.md:44 (B-1); addendum decision 1–2 | Image is a legitimate anchor: digest checked by launching principal before exec (B-1); holder verifies its own component opens via fstat+mount against image-frozen inventory, never a peer claim. |
| AR-4 | TRUE | holder.c:4026 (boot_id read), :2277 (accept4), :2120/2154/2235/2281 (SO_PASSCRED/SCM_CREDENTIALS), :955 (local_mount), reader.c:251 (check_dir mount compare) | boot_id, accept4, SO_PASSCRED, mount-ID comparison all occur in J2; openat2/statx occur nowhere in the five sources and the decision uses neither (DIRECTORY = openat+O_NOFOLLOW, holder.c:430). No unclassified new mechanism. |
| AR-5 | TRUE | ~60 cites opened (design/protocol/task/holder.c/reader.c/launcher.c/subject.c/parent.py) | All resolve. Three precision notes → SHOULD-1..3. |
| AR-6 | TRUE | design.md:52,73; protocol.md:56,131–136; task.md:64–82,122,158,193; parent rulings + rubric-interpretation | Insertions add text only; consistent with payload-name, permit_gate-removed/gate-byte-controller, §E consume retained, detection-time veto, loss authorship split, and DR-7 (campaign socket only). |
| AR-7 | TRUE | holder.c:6101,6183,6264,6303; reader.c:2138 | Removed bootstrap functions (make_gate/permit_gate/pre_reader_create/spawn_reader) and the sleep-triggered reader connector are not needed by the payload-born holder; modified rows (main/bootstrap_inputs/run_directory/open_writer, socket ownership swap, shared pin_pack/check_dir) carry their deltas with existing primitives. |
| AR-8 | TRUE | holder.c:2254 serve_peer (#ifndef D3A_READER), :2288 connect_peer (#else); protocol.md:127–140 | J2 holder binds/listens/accepts, reader connects (verified guard direction). Decision "reader binds, holder connects" stated with S01–S13 cuts; protocol S rows are symmetric (no named binder), and §4 states the reversal explicitly. |
| AR-9 | TRUE | addendum decision 1–2, §6; parent.py:1419 | parent.py builds images at run time (gcc recipe per role). Per-boot consequence stated honestly; "On another boot this fixture image refuses" + "new boot … needs fresh fixture pins and a reviewed image digest" = no cross-boot reuse claim. |
| AR-10 | TRUE | design.md:290,123,292; protocol.md:117,302 | Residual honest (§13 host same-uid/poll-to-resume limits); fd 6 departure left at its own §J approval gate. |
| AR-11 | TRUE | addendum :raw:1–81; status block | 81 lines ≤ 250, seven sections present, files_written=0, HEAD=c0318b7c31633aa016b88e42831708f8a7e75ed4 (matches pinned input). |
MUST-1: (none)
SHOULD-1: addendum §2 (options table) labels two distinct rows "(c)" — the changed-launcher/argv/env row and the new-syscall/transport row. Relabel the second as "(d)" so §3/§5 cross-references are unambiguous.
SHOULD-2: addendum §3 decision 2 ("The normative boot source is … parent.py:1061–1073"). parent.py:1061–1073 is `read_leaf` (file identity/mount code); the Python-side boot_id read is at parent.py:1230/3305/7600, and reader.c:251–292 is the component walk, not boot identity. Re-point the boot cites (holder.c:4015–4038 is the correct boot source) or drop the identity-code cites from the "boot source" sentence.
SHOULD-3: addendum §5 ("corresponding §I cuts at protocol:272–284"). S01 is at protocol:271; extend the range to 271–284 so the cited span includes all of S01–S13.
Unverified by reviewer (read-only): addendum file byte digest vs the reviewed-input pin (hashing not permitted); `git rev-parse HEAD` not executed (HEAD taken from the pinned task input, which the status block matches); no credential/key file opened.
ADDENDUM_A2_REVIEW_R1_END

# B4 W3 · G4 reader binding · addendum 2 (filed verbatim after review r1; two parent precision edits applied — SHOULD-1 and SHOULD-2 — and whitespace-only lines emptied)

# G4 binding design — addendum 2: native pathname removal for the pinned ACK leaf

Status: proposed (round A-3), awaiting cross-family review

## 1. Conflict

> “J2 closes the socket descriptors, but closing the last descriptor leaves a filesystem socket’s directory entry in place.”
> “The needed ruling is whether Round C may use `unlinkat(verified_ipc_fd, "ack", 0)` specifically for teardown of the socket whose pin it has rechecked.”
> — `E/b4-w3-g4-impl-c-attempt10-blocked.log:8022,8024`

Protocol §G:141 requires “Close every descriptor and unlink the pinned private leaf before exit on success, refusal and loss.” Design §7:162 says “Incomplete cleanup precludes a successful result.” The corresponding **Socket teardown** test row is in design **§8:203**. Design §12:284 requires reuse of the transport and applies the §7 teardown controls to it.

**Departure required.** Addendum 1 option (d) says a new syscall “Changes the closed syscall or facility projection” and requires approval for each (`g4-bind-design-record.md:404`). Round C task:90 says “no new syscall” for root acquisition. It grants no teardown authority. Task:241–244 requires a stop when the listed adaptations are insufficient.

## 2. Options evaluated

| Option | J2 primitive reused | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|
| Close descriptors only | `close`, e.g. `holder.c:2283,6964–6965` | Can satisfy S12. A remaining entry fails S13, “Pathname present after closure” (protocol:288). | None | Reject |
| Remove a leaf found at bind, including on a same-boot rerun | Directory-relative lookup, `holder.c:2242–2249` | Breaches addendum 1’s “On the same boot an existing `ack` causes refusal before reuse” (record:412). | Removal of an object this reader never bound | Reject |
| Round D controller removes the leaf after the reader exits | Python `unlink`, outside the native sources | Breaches S12 “before exit” and S13 “The survivor checks” (protocol:141) on the success and post-bind refusal paths: the reader exits with the leaf present, and a third removal authority appears. | Controller-side removal | Reject |
| `unlink("/proc/self/fd/<n>/ack")` by the reader | `/proc` magic symlink built as in `address_of`, `holder.c:2217–2220` | Satisfies S12/S13 like `unlinkat`, but amd64 `unlink` (87) is equally absent from J2 and adds a `/proc` magic-symlink resolution; `unlinkat` (263) on the retained dirfd is equal or smaller surface. | One new syscall plus `/proc` resolution | Reject |
| Reader removes its freshly pinned leaf at teardown | Retained directory fd, `socket_inode`, `close`, `newfstatat` | Satisfies S12/S13 when the reader survives and both checks pass (protocol:141,287–288). | One reader-only `unlinkat` call site | Adopt subject to §7 approval |

## 3. Decision

1. **The reader owns removal.** “For reader/holder ACK, the reader binds after holder birth and the holder connects” (protocol §G:143). On success, refusal after bind, and detected loss with the reader alive, each live principal closes its ACK descriptors. The reader retains its verified `ipc` directory fd and the filesystem pin captured immediately after its own successful bind, including if `listen`, `accept4`, or authentication subsequently fails. A holder death revokes pending rights. The reader latches loss at detection and proceeds to teardown (design:127, protocol:119, Round C task:188–206).
2. **Check the object immediately before removal.** Use `newfstatat(verified_ipc_fd, "ack", &st, AT_SYMLINK_NOFOLLOW)`. Require `st_dev` and `st_ino` equal to the reader’s saved post-bind **filesystem** identity, type `S_IFSOCK`, uid 1000 and permission bits 0600. J2 obtains this pin from the directory entry in `serve_peer` (`holder.c:2242–2249,2262–2265`). `fstat(listener_fd)` describes the object bound at bind time and cannot re-establish what `ack` names now; only a fresh no-follow pathname lookup can detect a same-uid substitution between bind and teardown, so the comparison must be that lookup. Only on a match may the reader call `unlinkat(verified_ipc_fd, "ack", 0)`. A missing original pin, failed lookup, mismatch or failed removal preserves failure. Close remaining descriptors and leave any unverified entry alone. S01/S02 require the “confined registered leaf,” S05 requires the “pinned socket inode, owner and mode 0600,” and addendum 1 forbids unlinking a substituted object to pass a check (protocol:133,135, record:418).
3. **Verify both teardown conditions before success.** The surviving reader checks zero outstanding ACK socket descriptors across the endpoints from the scoped fd inventory and actual terminal evidence for a dead peer. After removal it repeats `newfstatat(verified_ipc_fd, "ack", &st, AT_SYMLINK_NOFOLLOW)`. Only `ENOENT` establishes absence. A dangling symlink counts as present. Close the retained parent fd after this check. An open socket descriptor at the pre-exit cut, a present entry, or an indeterminate check withholds success. Later cleanup cannot erase an observed failure. “The survivor checks both zero descriptors and absence by pinned parent” (protocol:141,287–288). J2 already inventories descriptors (`holder.c:3726`), lists and uses `newfstatat` (`holder.c:66,589,2244`), and distinguishes `-ENOENT` from other results (`reader.c:866–876`). The absence check needs no new primitive.
4. **An existing entry ends admission.** An entry present before bind, including a same-boot crash remnant, stays in place. A failed bind gives the reader no removal authority. Addendum 1 registers “the single basename `ack`” and says “Neither side unlinks a pre-existing or substituted object to make the check pass” (record:410,412,418).
5. **Reader death leaves no native remover.** If the reader dies before unlink, a bound leaf remains. J2 sets `PTRACE_O_EXITKILL` in `reader_options` and passes it to `PTRACE_SEIZE` (`reader.c:51–53,100`). Attempt 5 assigns L01–L03 to the Round D controller because the equipped holder dies too. Preserve both durable prefixes. From an established session tip the controller writes its own §E `loss` with reason `reader-death`. Before genesis there is no qualifying tip. A holder without a verified writer exits 2 without a write, and the reader writes nothing about a pre-genesis holder refusal. The public refusal is the Round D P:73 `{schema_version,status:"refused",reason}` packet, exit 2, with a closed §C reason. No native cleanup or successful S13 observation is credited on reader death (protocol:103,109,125,233–235, task:202–214,221–238).

## 4. Insertions

**`scripts/b4/g4/protocol.md`, §G, note to S12/S13 at :141, after the existing ACK note at :143**

> For `ipc/ack`, the surviving reader closes the ACK facility on success, refusal after bind and detected loss. Immediately before removal it checks the registered basename without following symlinks under its retained verified `ipc` fd against its own post-bind filesystem device and inode, socket type, uid 1000 and mode 0600. Only a match permits `unlinkat(verified_ipc_fd, "ack", 0)`. Check zero outstanding ACK descriptors and require `ENOENT` from a fresh no-follow `newfstatat` of that basename under the same fd before closing the parent. Preserve any failure. Refuse a pre-existing leaf before reuse. Reader death before removal leaves the entry in place and the controller accounts for the loss.

**`docs/acceptance/b4/w3/g4-bind-design.md`, §7, note to the private socket row at :162, after the table ending at :167**

> The ACK binder owns removal of the filesystem entry it pinned after bind. The connector closes its descriptors. The surviving reader applies the protocol §G identity, closure and absence checks at the §8 S12/S13 pre-exit cut. A bind without a verified pin gives no authority to remove the entry. Reader death before removal leaves cleanup incomplete.

**`docs/acceptance/b4/w3/g4-bind-design-record.md`, supplement to addendum 1 §5 at :438–449, filed after the verbatim review ending at :489**

> Addendum 2 proposes one reader-only syscall departure for S12/S13. Owner approval is required before Round C uses it. DELTA identifies the teardown owner and call site. PROJECTIONS lists amd64 `unlinkat` (263) for the reader, its exact operands and the existing `newfstatat` absence check. Reader death retains the attempt 5 loss-authorship ruling and the attempt 9 public refusal path.

## 5. Round C consequence

| DELTA.md disposition | J2 functions and change | Governing clause |
|---|---|---|
| Modified | `holder.c:2242 socket_inode`, `:2254 serve_peer`, `:2273 accept_peer`. In the reader listener path retain the validated post-bind pin independently of listener lifetime. Track every opened listener and accepted fd through partial failures. | Protocol:135,141,143 |
| Modified | `reader.c:2154 bind_holder`, `:2265 reader_protocol`, `:2612 main`. Carry the parent fd, pin and descriptor ownership to one reader teardown path in `main`. Route success, post-bind refusal and detected loss through it before exit. J2’s early success return is at :2631–2632. | Protocol:141,287–288 |
| Modified | `holder.c:2288 connect_peer`, `:6460 holder_protocol`, `:6952 holder_teardown`, `:7178 main`. Account for connector closure on success and failure, retain the verified directory fd through its required use, and preserve refusal. Removal belongs exclusively to the reader. | Protocol:141,143, task:149–152,182–183 |
| Existing primitives | `holder.c:242 fd_open`, `:247 fd_stat`, `reader.c:251 check_dir` establish the parent. `holder.c:2208 address_of` and `:2229 private_socket` supply addressing and transport. Addendum 1 already classifies the address and role changes (record:443–445). | Protocol:133–138,143 |

In DELTA.md’s reader `main` row, cite the approved departure and explicitly supersede J2 `holder.c:2195`, “A stale socket is never unlinked,” **only for teardown of this reader’s freshly bound, rechecked leaf**. The stale-at-bind rule still applies. `grep -Ec` over `__NR_` names and `K[0-9](` call sites for unlink, unlinkat, rename variants and rmdir returned **0, 0, 0**, exit **1**, for `holder.c`, `reader.c`, `launcher.c`. `subject.c` also returned zero. The sole prose match across all four was `holder.c:2195`.

**PROJECTIONS.md, reader syscall row:** `263 | unlinkat | reader.c:main | verified_ipc_fd, literal "ack", flags 0 | post-bind teardown after pin recheck | §G S12/S13 | owner departure`. The amd64 header defines `__NR_unlinkat 263` at `/usr/include/x86_64-linux-gnu/asm/unistd_64.h:267`. List the retained parent fd in the fd projection, the existing `newfstatat` call sites in the syscall projection, and the two independent failure cuts in the refusal map (task:269–279, CR-7:328–329).

Both manifests cite §G S01–S13 (protocol:133–143) and corresponding §I S01–S13 (:276–288), including S09–S11 before facility creation and S12–S13 on every teardown path (record:449). **`_Static_assert` affected: none.** Removal adds no encoded field or frame (protocol §H:149, task:184–187).

## 6. Residual

“Directory and socket pins establish identity at the checked cuts” (record:453, design §13:294). A same-uid actor with directory access can replace `ack` between the final lookup and `unlinkat`. The syscall can then remove the replacement, and a subsequent `ENOENT` cannot identify what was removed. The absence observation also cannot prevent later recreation. Reader death before removal can leave the same-boot fixture unusable for another bind.

## 7. Departures required

**Proposed owner approval sentence**

> I approve adding amd64 syscall 263 solely to the G4 native reader for `unlinkat(verified_ipc_fd, "ack", 0)` at teardown on success, post-bind refusal or detected loss, immediately after a no-follow lookup under that retained verified fd matches the reader’s own post-bind filesystem device and inode, socket type, uid 1000 and mode 0600.

```text
ADDENDUM_A3_STATUS
HEAD=9c090a2a1e167b7cb58532bfcaf87e290a43ed4f
files_written=0
quotes_checked=24
unlink_grep_exit=1
departures=reader-only amd64 unlinkat(263) for pinned ipc/ack teardown, owner approval pending
ADDENDUM_A3_END
```

# B4 W3 · G4 reader binding · review r1 verdict on addendum 2 (verbatim)

ADDENDUM_A3_REVIEW_R1
Decision: ACCEPTED
MUST: 0   SHOULD: 2
| Row | TRUE/FALSE | Evidence (file:line) | Note |
| BR-1 | TRUE | log:8022,8024 (both quotes exact); protocol:141,287–288; design:162,203,284; record:404; grep over the four C sources finds unlink/rename/rmdir only as holder.c:2195 comment | §1 stop accurate; conflict real; the (d) row reads "Approved departure required". |
| BR-2 | TRUE | addendum §2 table; protocol:141,288 | No compliant cheaper option hidden (see SHOULD-2). |
| BR-3 | TRUE | holder.c:2242–2249,2263 (socket_inode newfstatat + S_IFSOCK/0600/uid); protocol:133,135 | Pin is the directory-entry stat, matching J2 serve_peer. fstat(listener) would be weaker; choice correct, one-sentence reason imprecise (SHOULD-1). |
| BR-4 | TRUE | protocol:141,287–288; design:203 | Order (zero-desc check → unlink → ENOENT → close parent) is sound; parent must stay open for both removal and absence check. |
| BR-5 | TRUE | record:410,412,418 | "Neither side unlinks a pre-existing or substituted object" and "existing ack → refusal" match decision 4; consistent with S13. |
| BR-6 | TRUE | reader.c:51–53,100; protocol:103,109,119,125,233–235; task:202–214,221–238 | Matches attempt-5 loss-authorship split and attempt-9 pre-genesis refusal ruling. |
| BR-7 | TRUE | 60 distinct file:line anchors opened across design/protocol/record/task/J2/log/header; all resolve | No dangling cite. |
| BR-8 | TRUE | protocol:143, design:167, record:489 anchors exist; three insertions add text only | No accepted sentence reworded or contradicted. |
| BR-9 | TRUE | holder.c:2242,2254,2273,2288,6460,6952,6964–6965,7178; reader.c:2154,2265,2612,2631–2632; /usr/include/x86_64-linux-gnu/asm/unistd_64.h:267 = __NR_unlinkat 263 | No "modified" function needs a mechanism beyond the one approved unlinkat. |
| BR-10 | TRUE | addendum §5, §6, §7; holder.c:2195 | Exactly one new syscall, reader-only, owner-facing sentence present; no openat2/statx/channel; fd 6 untouched; 2195 superseded only for the reader's fresh leaf. |
| BR-11 | TRUE | addendum :raw:1–78; status block | 78 ≤ 140; seven sections; files_written=0; HEAD=9c090a2a1e167b7cb58532bfcaf87e290a43ed4f; unlink_grep_exit=1. |

SHOULD-1: addendum §3 decision 2 — "fstat(listener_fd) describes a different object and cannot supply the comparison" is technically imprecise: a bound filesystem socket and its `ack` directory entry name the same inode at bind time, so fstat of the listener describes the same object. The correct reason (which the addendum states correctly in §6) is that a retained fd's `fstat` cannot re-verify the current directory entry and therefore cannot detect a same-uid substitution between bind and teardown. Reword the sentence to say the comparison must be a fresh no-follow pathname lookup because only it re-establishes what `ack` names now. Non-blocking; the chosen mechanism is correct.

SHOULD-2: addendum §2 "Options evaluated" does not name the two near-alternatives the rubric asked about. Neither is a compliant cheaper option, so this is a presentation gap: (a) the Round D controller removing the leaf after reader exit fails S12 "before exit"/S13 "survivor checks" on the success and refusal paths (the reader exits with the leaf present) and adds a third removal authority; (b) `unlink("/proc/self/fd/<n>/ack")` is syscall 87, equally absent from J2 (same one-new-syscall surface) with an added `/proc` magic-symlink resolution, so `unlinkat(263)` on the retained dirfd is equal or better surface. Add these two rows (or a sentence) to §2 so the rejection is explicit.

Unverified by reviewer (read-only): addendum file byte digest vs the reviewed-input SHA-256 pin (no hashing permitted); `git rev-parse HEAD` (not executed — HEAD taken from the pinned round C task and the attempt-10 status block, both `9c090a2a…`); no credential/key file opened.
ADDENDUM_A3_REVIEW_R1_END
