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


## Addendum 3 · terminal evidence for a non-leader tracee thread (round A-4)

- Cause: round C attempt 12 stopped before the first edit because protocol §E's `exit` row requires
  "actual terminal inspection and independent real-parent raw reap", design :34/:58/:59 enrol every
  thread as its own TID, and a non-leader `CLONE_THREAD` TID has no real-parent reap while its group
  continues (`clone(2)`: "nor can the status of such a thread be obtained using wait(2)"). The parent
  opened an addendum round instead of ruling in the task.
- Authoring: `gpt-6.2-astra` through `codex exec --sandbox read-only`, 2026-12-19T19:19:14Z–19:22:55Z,
  106,048 tokens, from `E/b4-w3-g4-bind-addendum-3-task.md`. Final message filed verbatim at the end of
  this record: 87 lines, 16335 bytes, SHA-256 `295035ea51a263288e0a5340962596cec9c1377c53a189f20b0db06ecb6574f2` (after the one parent precision edit
  required by review SHOULD-1 — a rejected variant row — and the emptying of whitespace-only lines; the
  as-authored bytes were `f5a09f824dd7d3f1aa8068389656c06514ee83c933f88cf89476adbf64c754dc`, 86 lines,
  16,039 bytes).
- Review r1: `deepseek/deepseek-v4-pro`, thinking high, read-only tools, 2026-12-19T19:25:07Z–19:30:42Z,
  rubric BR-1 to BR-11 frozen in `E/b4-w3-g4-bind-addendum-3-review-task.md`. **ACCEPTED, MUST 0,
  SHOULD 1**, all eleven rows TRUE (90+ anchors opened). SHOULD-1 applied (the "one consuming `wait4`
  with no prior nonconsuming `waitid`" variant is now tabled and rejected on design :288 and B09).
  Verdict filed verbatim at the end of this record with trailing spaces removed, body SHA-256
  `f0b963143244c708af66d77330556b20ec43d70adb39963afeb83e25bbb59d0f`.
- Decision (option c): at `PTRACE_EVENT_EXIT` the reader preserves the exit-stop raw wait and event
  message, continues once (exit-only, zero signal), then requires its own terminal inspection
  `waitid(P_PID, tid, WEXITED|WNOWAIT|WNOHANG|__WALL)` and consuming `wait4` for that same TID before
  appending and fsyncing that birth's `exit`; `outcome`/`status` are decoded at the scope that produced
  them. The independent real-parent raw reap stays mandatory for every waitable thread group and is
  recorded against its leader from the actual parent's or verified adopter's own originals. Options
  (a) stop-only and (b) group-close are rejected on B09/protocol :119 and design :67/:218 (lines as
  filed in the addendum; after this filing protocol lines ≥112 shift by 2 and design lines ≥68 by 2,
  ≥170 by 4).
- **Change-control item (protocol amendment).** The §E `exit` row's evidence rule gains one scoped
  exception for non-leader TIDs, inserted as the note "Terminal evidence (addendum 3)" below the tag
  table; the wire shape, tags, fields, enums and native syscall set are unchanged. Under the owner's
  standing "do as recommended" instruction (message `1583876411083460674`, 2026-10-23) the parent filed
  it after cross-family review ACCEPTED and records it here as an explicit item the owner may veto; a
  veto stops round C and reverts the note before any build. The owner-facing sentence is in the filed
  addendum's §7.
- Filing: the three design/protocol texts are inserted verbatim (verified by the inserting program) —
  protocol (after the tag table, line 111), design §3 (after line 67) and design §7 (after the addendum-2
  note); the §4 proposal paragraph is the first paragraph of the filed copy. No accepted sentence
  changed. J2 traced no non-leader thread (`reader.c:69,100,171–179,1118–1119`), so the Round C delta
  is new code on an existing path, not a change to an observed J2 behaviour.


## Addendum 4 · terminal record for an enrolled birth without a step lifecycle (round A-5)

- Cause: round C attempt 13 stopped before the first edit because design :34/:67 and the addendum-3
  note require an `exit` for every enrolled birth while protocol §E's only terminal `exit` is
  step-scoped (`STEP, target:H of result`) and the holder — the supervisor, not a workload-step
  subject (design :52–57) — can never produce the result it would have to name.
- Authoring: `gpt-6.2-astra` through `codex exec --sandbox read-only`, 2026-12-19T19:47:11Z–19:50:15Z,
  81,614 tokens, from `E/b4-w3-g4-bind-addendum-4-task.md` (the parent's reading confirmed: the
  self-consumption cycle in the stop text presupposes a step the holder does not have). Final message
  filed verbatim at the end of this record: 84 lines, 14676 bytes, SHA-256 `b4699450a2ec47dba731d204637112fdae668aa261bdf93fdf374ec16e662326` (after the one
  parent precision edit required by review SHOULD-1 — a protocol cite :12–14 → :9–11 — and the emptying
  of whitespace-only lines; the as-authored bytes were
  `7b4b7cb2e6e93da1e9fbc1869169f19c055d55bf97195e8c9f4085052d595070`, 84 lines, 14,677 bytes).
- Review r1: `deepseek/deepseek-v4-pro`, thinking high, read-only tools, 2026-12-19T19:52:06Z–19:59:23Z,
  rubric BR-1 to BR-12 frozen in `E/b4-w3-g4-bind-addendum-4-review-task.md`. **ACCEPTED, MUST 0,
  SHOULD 1**, all twelve rows TRUE (about 30 anchors opened; J2 `parent.py` `wait_principal`/
  `reap_terminal`, `reader.c` and `holder.c` ranges, design :245–251). SHOULD-1 applied. Verdict
  filed verbatim at the end of this record with trailing spaces removed, body SHA-256 `df288df1bd30ac67e4344bbeb76153a4e3a6353274c6aea8c57b8c28828e20d8`.
- Decision (option d): the reader's `exit` has a **second exact form** for an enrolled birth that owes
  no workload-step result — common fields at §E:97 in order, then `target:H, outcome, status`, no
  STEP keys, `target` = `subject` = the §B digest of the registered compact birth object. The form is
  chosen from **positive registration** (role, schedule, observed history), never from a missing
  result; a scheduled child's lost `result` stays a coverage failure. The attribution tuple is copied
  from the registered preparation action (holder: the reader genesis tuple) and, after completed bind,
  from the verified reader bind original; it grants no action and the append is accounting-only (it
  cannot reopen admission, complete a one-sided bind or supply a public packet proof). Holder and
  custody service stay alive through the completed bind; teardown drains children before parents while
  each actual parent can still inspect and reap; two durability cuts (stop evidence fsynced before the
  single exit-only continuation; `exit` fsynced after the addendum-3 terminal inspection and raw
  wait). Options (a) non-row step value, (b) a tenth tag `retire` and (c) a seal attestation are
  rejected in the filed table; (e)/(f)/(g) were checked by the reviewer and are not compliant.
- **Change-control item (protocol amendment).** §E gains a second wire form of the existing `exit`
  tag: no new tag, field or enum value; the step form at §E:108, the nine-tag set and every enum are
  unchanged. Under the owner's standing "do as recommended" instruction (message
  `1583876411083460674`, 2026-10-23) the parent filed it after cross-family review ACCEPTED and records
  it here as an explicit item the owner may veto; a veto stops round C and reverts the note before any
  build. The owner-facing sentence is §7 of the filed addendum.
- Consequence: round C keeps its four-file allowlist (modified reader/holder functions and one
  PROJECTIONS row are listed in the filed §5; no `_Static_assert`). A bounded **round B-2** updates the
  Python twin `prep_types.py` (two ordered `exit` shapes, `transition` route, tombstone without
  `awaiting_exit`, the listed rejections and vectors) before round D; the addendum's §5 text is the
  binding scope for that round. Bind keeps no universal all-births closure test (holder and service are
  alive at bind; liveness is checked by the §A L4 clause, reviewer BR-10).
- Filing: the design/protocol texts are inserted verbatim (verified by the inserting program) — protocol
  (three lines after the addendum-3 note, line 113), design §3 (after the addendum-3 note, line 69);
  the §4 proposal paragraph is the first paragraph of the filed copy. No accepted sentence changed.


## Addendum 5 · LV02 arm withdrawal (round A-6)

- Cause: round C attempt 14 stopped before the first edit because the optional LV02 arm confirms the
  verified checkpoint with a `held` row-arm record (§D :89, §F :129) that §E defines as a still-stopped
  tuple, P:77 and §D/§E require the holder's one-use `consume` before any continuation, and the accepted
  reducer's `confirm-arm` transition leaves no pending stop to consume or resume.
- Authoring: `gpt-6.2-astra` through `codex exec --sandbox read-only`, 2026-12-19T20:12:49Z–20:15:35Z,
  73 clauses opened, from `E/b4-w3-g4-bind-addendum-5-task.md`. The author confirmed the parent's reading
  and added that the accepted decoder itself requires `held(action="arm")` at edge `prep.arm`, the
  holder's birth edge, which cannot recur ("A second bootstrap refuses", design :139). Final message
  filed verbatim at the end of this record: 80 lines, 11157 bytes, SHA-256 `b76ca9d15c60cace0f2c377ffe0b441d2db2e289302b27b30f926838d82b206d` (after the two
  parent edits required by review SHOULD-1 and SHOULD-2 — an explicit option (h) row and a §F anchor
  note — and the emptying of whitespace-only lines; the as-authored bytes were
  `db98097b21072cfc5b06217a240d408da920045b12d0e3217771a49226cad321`, 75 lines, 10,603 bytes).
- Review r1: `deepseek/deepseek-v4-pro`, thinking high, read-only tools, 2026-12-19T20:19:01Z–20:25:20Z,
  rubric BR-1 to BR-13 frozen in `E/b4-w3-g4-bind-addendum-5-review-task.md`. **ACCEPTED, MUST 0,
  SHOULD 2**, all thirteen rows TRUE (about 48 anchors opened). SHOULD-1 and SHOULD-2 applied. Verdict
  filed verbatim at the end of this record with trailing spaces removed, body SHA-256 `4130d29ee367066053c6820c4a90f398dbdb891239662502f62372ed52e4e74f`.
- Decision (option d): the optional LV02 arm is **withdrawn for this campaign**. `arm LV02 admit-local`
  refuses at action selection with {"schema_version":1,"status":"refused","reason":"packet_binding"} plus one
  LF, exit 2, before any stop, ACK, `consume`, continuation, journal original or success proof; no nonce is
  spent; verified LV01 stays the predecessor for the separately registered `admit-local` request; a latched
  loss keeps `inspection_only`. `packet_binding` is the closed §C reason for an inadmissible
  action/row combination (review BR-5). Options (a) an ordinary stop (no registered row-arm event),
  (b) confirmation only (§E :104), (c) resume without consumption (P:77, §E :123) and (h) a `genesis`-style
  consume without `resume`/`result` (the pair retire is unique to the `genesis` tag) are rejected in the
  filed table.
- **Change-control item (protocol amendment).** The withdrawal removes an optional transition named in
  §A :5, §D :89 and §F :129; it adds no tag, field or enum value. Under the owner's standing "do as
  recommended" instruction (message `1583876411083460674`, 2026-10-23) the parent filed it after
  cross-family review ACCEPTED and records it here as an explicit item the owner may veto; a veto stops
  round C and reopens the LV02 arm as a new addendum that must ground the physical row-arm stop. The
  owner-facing sentence is §7 of the filed addendum.
- Consequence: round C keeps its four-file allowlist and documents the refusal in `DELTA.md` and
  `PROJECTIONS.md` (no J2 function is copied or modified for a positive confirmation; no
  `_Static_assert`). A bounded **round B-2** (with the addendum-4 twin changes, before round D) removes the
  successful `confirm-arm` replay and the LV02 arm proof source and replaces the confirmation-only test
  with refusal and state-preservation vectors; the filed §5 text is the binding scope. The refusal itself
  is produced by the public caller (§F refusal encoder); the durable refusal record stays the round D
  controller packet (attempt-9 ruling).
- Filing: the design/protocol texts are inserted verbatim (verified by the inserting program) — protocol
  §D (after :89) and §F (anchor note after :129), design §6 (after the action table ending at :142); the
  §4 record paragraph and Round B-2 sentence are quoted below. No accepted sentence changed.

> Addendum 5 withdraws the optional LV02 arm for this campaign. The accepted row-arm specimen supplies no registered physical event at which an independent holder can consume the stopped tuple. The ordinary P:77 release rule applies in full to every admitted held stop.

> Before Round D, remove successful `confirm-arm` replay and LV02 arm proof generation and acceptance, replace the confirmation-only test with refusal and state-preservation vectors, and retain the addendum-4 exit routes and liveness checks. (record:910)

## Addendum 6 · version-1 campaign manifest grammar (round A-7)

- Cause: round C attempt 16 stopped before the first edit because addendum 1 decision 3 requires the
  holder to derive the selected entry and its binding fields from the original manifest bytes, while no
  authorized input fixed which manifest member carries the entry array or how members map to the B
  fields (protocol §B cites C:38; §2 of the task authorized only W1 :17 and :21; the twin takes indices
  and bounds from a parser that does not exist in the tree).
- Authoring: `gpt-6.2-astra` through `codex exec --sandbox read-only`, 2026-12-19T20:45:03Z–20:47:51Z,
  15 anchors checked, from `E/b4-w3-g4-bind-addendum-6-task.md`. As-authored bytes were
  `f293ecdf0190c8c6f2c1e84a608a2a7f71504b6b0ad02e5d734016553ecec547`, 137 lines, 17,879 bytes
  (`E/b4-w3-g4-bind-addendum-6-r1-reviewed.md`, digest-proven by inverse transform).
- Review r1: `deepseek/deepseek-v4-pro`, thinking high, read-only tools, 2026-12-19T20:49:31Z–20:54:24Z,
  20 anchors opened, rubric BR-1 to BR-14 frozen in `E/b4-w3-g4-bind-addendum-6-review-task.md`. **WITHHELD, MUST 2,
  SHOULD 0**; all fourteen rows were substantively TRUE, BR-11 and BR-14 FALSE. MUST-1: four §6 vector
  rows (unknown member in any of the six object kinds, duplicate key, UTF-8 BOM, entry nested one level
  deeper). MUST-2: three lines of 408–413 characters against the 400 limit. Both applied by the parent
  (`~/.hermes/cache/scratch/amend-addendum-6.py`); the amended copy filed below is 144 lines, 18,352 bytes, SHA-256
  `50962a1937b08ba275623d0002c5cfa9db8aba1a0f829f93a5b222e90b032140`. **Parent ruling on BR-7** (the
  reviewer found the text supports it and the parent adopts it as the binding reading): the native
  holder validates the closed member sets of the manifest top level, `campaign` and each direct
  `campaign.entries[]` element; the other four section objects are envelope-checked (JSON object type,
  unique keys) and covered by PM. The Python twin's `parse_campaign_manifest_v1` validates every closed
  set (vectors below). Verdict filed verbatim at the end of this record with trailing spaces removed,
  body SHA-256 `7e6fd5c42e3b05ddc186fb48cace8c688f788f42720f9673203f1cb66f9ec94a`.
- Review r2: same reviewer configuration, 2026-12-19T21:02:31Z–21:04:48Z, rubric BR-15 to BR-18 in
  `E/b4-w3-g4-bind-addendum-6-review-r2-task.md` (MUST remediation only), 8 anchors opened. **ACCEPTED, MUST 0,
  SHOULD 0**; the diff against the digest-proven r1 copy shows only the four rows and three rewraps.
  Verdict filed verbatim at the end of this record with trailing spaces removed, body SHA-256 `af72f82c4f23aac504486e25a8986dc8b6da08a8f9010130b6020651e19fd230`.
- Decision: the version-1 deployment manifest is **five top-level JSON section objects plus
  `schema_version`**; the indexed preparation entries are `campaign.entries[]` with members `index root
  db installation_id database_id bind receipt_issuer receipt_source a_e`; the entry octets are the
  original byte interval from the element's opening brace to just past its matching closing brace; the
  entry-to-B mapping is the 23-row table in protocol §B; provisioning outside G4 produces the first real
  PM and G4 only consumes the frozen original; the deployment grammar is not a superset of the fixture
  grammar (`lane.py` keeps "Never parse a deployment PM here"). The fixture `port` and
  `allocation_evidence` names stay fixture-only. W1 contract text is unchanged: the grammar is the JSON
  spelling of C:38–46 inside the G4 protocol.
- **Change-control item (protocol addition, no amendment of meaning).** Adds the §B block "Version-1
  campaign manifest" and a B source/comparison table; adds no journal tag, field, enum value, reason,
  syscall or channel; the refusal reasons `packet_binding` and `reader_coverage_required` are the ones
  §B :84 already assigns. Under the owner's standing "do as recommended" instruction (message
  `1583876411083460674`, 2026-10-23) the parent filed it after cross-family review ACCEPTED and records
  it here as an explicit item the owner may veto; a veto stops round C and reopens the grammar as a new
  addendum. The owner-facing sentence is §8 of the filed addendum.
- Consequence: round C keeps its four-file allowlist and implements independent native recovery at the
  checkpoint boundary through the four PROJECTIONS rows quoted below (bounded read of the registered
  original, in-memory JSON byte traversal and SHA-256, public operand comparison, complete B); no J2
  function is copied or modified and no `_Static_assert` is added. A bounded **round B-2** adds
  `parse_campaign_manifest_v1(raw, selected_index)` to the twin with the eleven vectors of filed §6 and
  keeps the checkpoint validator verbatim; the filed §6 sentence is the binding scope.
- Filing: the protocol block (51 lines) is inserted verbatim after :48, before the `manifest_identity`
  paragraph; the design note verbatim after :77; the §4 record decision paragraph, the Round C
  PROJECTIONS table and the Round B-2 sentence are quoted below. No accepted sentence changed.

> Round C attempt 16 stopped before editing because Addendum 1 decision 3 required independent entry recovery and the deployment array path and field mapping were unspecified.
> This read-only A-7 design submits the version-1 grammar and entry-to-B mapping for cross-family review and owner decision. Approval freezes the JSON shape of a W1 artifact without changing the W1 contract text. A veto stops Round C.

> | Projection | Existing primitive and original | Required comparison before transition |
> |---|---|---|
> | Registered PM open | Fixed operand and separate checkpoint; component-relative no-follow `openat`, `fstat`, fd mount ID, bounded `read`, `close` | Verify ordered chain and leaf identity against checkpoint; read the complete original within bound and match whole-file PM. |
> | Entry selection | In-memory JSON byte traversal and SHA-256 of the retained slice | Check version, sections, campaign and entry shapes, all indices and distinct fields; match the unique registered index and original entry digest. |
> | Public operands | Registered roots, component walk and parsed projection | Match campaign root and E; verify selected R and ancestors, root-relative DB, I, D_ID, BIND, issuer, source and derived `a_e`. |
> | Complete B | Existing kernel, launch, held-join and writer originals; canonical encoding and SHA-256 | Compare births and pre-append cursor; compare both complete LF-inclusive B originals and `b`. Preserve genesis/consume and the empty ticket baseline. |

> Round B-2 shall add `parse_campaign_manifest_v1(raw, selected_index)` to `scripts/b4/g4/prep_types.py`, derive the checkpoint context and public projection from its result, replace the abbreviated test manifest with a conformant synthetic original, and cover the vectors in §6 while preserving the validator checks at :781–792 verbatim.

## Addendum 7 · holder image identity (round A-8)

- Cause: round C attempt 17 stopped before the first edit because the holder leader runs two images in sequence (the
  launcher at the joined birth stop, the payload after exec) and no authorized input fixed which digest is
  `B.holder.image` nor at which cut the seven-member holder birth is complete (`protocol.md:38,90,104`;
  `g4-bind-design.md:32`; J2 `reader.c:1965`, `:2107–2110`).
- Authoring: `zai/glm-5.3` through `omp` with read-only tools (`--thinking high`, `--tools read,grep,glob`),
  2026-12-19T21:36:12Z–21:40:39Z, 61 quotes checked, from `E/b4-w3-g4-bind-addendum-7-task.md` — a substitution: the
  pinned author `gpt-6.2-astra` hit its plan usage limit (`E/b4-w3-g4-bind-addendum-7-attempt1-quota.log`, "try
  again at Dec 24th, 2026 12:31 PM"); the task and binding were unchanged and the log's second line records
  `AUTHOR_MODEL`. As-authored bytes were `599d2120085372f1d24d54f116b99a41a2c2f4789e656a9f312dbea7ec9898cc`, 109
  lines, 15,475 bytes (`E/b4-w3-g4-bind-addendum-7-raw.md`); the parent re-wrapped eight lines of 438–583 characters
  to the 400 limit (whitespace only, 141 lines, `66dce448d96a120937e9177f6c96cc315a2135274e5afa4a7b532f1852480468`,
  `E/b4-w3-g4-bind-addendum-7-r1.md`).
- Review r1: `deepseek/deepseek-v4-pro`, thinking high, read-only tools, 2026-12-19T21:44:36Z–21:50:36Z, 50 anchors
  opened, rubric BR-1 to BR-11 frozen in `E/b4-w3-g4-bind-addendum-7-review-task.md`. **WITHHELD — MUST 5, SHOULD
  0**; eight rows TRUE, BR-3, BR-4 and BR-8 FALSE. MUST-1: `protocol.md:13` → `:12`. MUST-2: `reader.c:1233` is the
  exec-path name check, not a launcher-image check. MUST-3: the fsync text is `g4-bind-design.md:77`, not `:59`.
  MUST-4: the grep claim (four protocol hits, none in tests). MUST-5: two B-2 vectors with no twin representation.
  All applied by the parent on logical lines (`~/.hermes/cache/scratch/apply-r1-musts.py`); two reviewer
  replacements were corrected before filing: MUST-2's new anchor `reader.c:1216` is `:1222` at HEAD, and MUST-5's
  `Reason.COVERAGE` for an absent `image` is the frame refusal (`match_binding` → `encode` → `_need` default
  `Reason.FRAME`; `protocol.md:136` "coverage or frame refusal"). The amended copy filed below is 148 lines, 16,039
  bytes, `e6acce622882661d2291917dc8a2e654136bffd803c24559283abd1596ace09c`. Verdict filed verbatim at the end of
  this record with trailing spaces removed (0 lines), body SHA-256
  `dfd5cfdbb374af29191d9cfca19b2d5edc747784bde7b4b062cfe540fd0862c4`.
- Review r2: same reviewer configuration, 2026-12-19T21:59:15Z–22:02:27Z, rubric CR-1 to CR-7 in
  `E/b4-w3-g4-bind-addendum-7-review-r2-task.md` (MUST application, the two parent corrections, scope, carry-over),
  36 anchors opened. **ACCEPTED — MUST 0, SHOULD 0**; CR-2 confirmed `:1222`, CR-5 ruled FRAME the correct twin
  outcome, CR-6 confirmed only the five declared regions differ. Verdict filed verbatim at the end of this record
  with trailing spaces removed (0 lines), body SHA-256
  `81f79f4d527a2171cca31e6f770d12e1b0dfa85c50037b06e8e17a7bd65b9b24`.
- Decision: `B.holder.image` is the payload digest observed at the verified `PTRACE_EVENT_EXEC` stop; the reader
  retains the joined kernel members and live handle before first resume, resumes the newborn once, finalizes `image`
  at the exec stop and forms B and writes genesis only then; the launcher digest is never a B member and stays in
  the reader's immutable join original under B-1/B-3; the birth keeps seven members and the controller and reader
  rows are unchanged; a failed or absent exec stop is a setup exit with no B, no genesis and no arm record.
- **Change-control item (meaning amendment).** Amends the protocol holder row (`:38`), the §B holder mapping row
  (`:90`) and the birth-paragraph cut (`:104`, via the added note "Holder image identity"); design `:32` is a
  clarification and the note after `:61` an addition. Adds no journal member, tag, field, enum value, refusal
  reason, syscall or channel. Under the owner's standing "do as recommended" instruction (message
  `1583876411083460674`, 2026-10-23) the parent filed it after cross-family review ACCEPTED and records it here as
  an explicit item the owner may veto; a veto stops round C and reopens the holder identity as a new addendum. The
  owner-facing sentence is §8 of the filed addendum.
- Consequence: round C keeps its four-file allowlist and implements the holder birth through the eight rows quoted
  below (join and retain, one resume, exec-stop verification, image finalization, B and genesis; own image
  derivation, registration comparison, B reproduction); no J2 function is copied or modified and no `_Static_assert`
  is added. A bounded **round B-2** adds four vectors to the twin tests with the scope sentence quoted below;
  `_birth` and the checkpoint validator stay verbatim.
- Filing: the two protocol rows are replaced in place; the protocol note is inserted after `:104`; the design
  sentence in `:32`; the design note after `:61`; the §4 record decision is this section. No other accepted sentence
  changed. The round C rows and the round B-2 sentence are §5 and §6 of the filed addendum.

> Reader's holder-birth steps (PROJECTIONS-style, J2 primitives only):

> | Step | Existing primitive and original | Required comparison before transition |
> |---|---|---|
> | Join and retain | `join_birth` + registration, `reader.c:1940–1970` (digest from `m->launcher.file.sha256`, `:1965`) | At the newborn's initial stop record creator event, boot, pidns, tgid, tid, start ticks, uid/gid, launcher digest and registered live handle; durably retain before first resume. |
> | Resume once | First `bootstrap_step` of the initial stop, `reader.c:2064` | Exactly one release of the newborn's initial stop after the durable join, then exactly one continuation from each verified setup stop on that TID (`fcntl(F_SETFD)` entry, its successful return and `execveat` entry), with no B yet and a missing initial half classified as C10 (`protocol.md:272`). |
> | Exec-stop verification | `exec_event`, `reader.c:1252–1275` | `PTRACE_EVENT_EXEC`; former TID equals TID; zero open slots after; post-exec `exe` equals the pinned payload stat; image SHA-256 equals the pinned payload digest; start ticks unchanged. |
> | Image finalization | Registration digest replacement, `reader.c:2107–2110` | Registration image := observed payload digest; the launcher digest remains only in the join original. |
> | B and genesis | Arm-record fsync, `g4-bind-design.md:77`; `protocol.md:157` | Form canonical B with the finalized holder birth; fsync file and directory; publish genesis only now. |

> Native holder rows:

> | Step | Existing primitive and original | Required comparison before transition |
> |---|---|---|
> | Own image derivation | `exe` hash in task sampling, `holder.c:4062–4078` | Post-exec digest of its own executable equals the pinned payload digest. |
> | Registration comparison | `independent_held`, `holder.c:2997–3003` | Own image digest equals the registration digest; mismatch → `packet_binding`. |
> | B reproduction | Addendum 1 decision 3, `g4-bind-design-record.md:663` | Reproduce B from registered originals; the reader's join original supplies the kernel half; missing join or exec observation → `reader_coverage_required`. |

> Round B-2 shall add to `scripts/b4/tests/test_g4_protocol.py` four holder-image vectors — holder image equal to
> the registered payload digest (accept); holder image equal to the launcher digest recorded in the join original
> (refuse, `Reason.BINDING`); holder birth `start` differing from the registered `start` (refuse, `Reason.BINDING`);
> holder birth `image` absent (refuse, `Reason.FRAME`, the frame refusal `protocol.md:136` allows for a missing
> original) — while `scripts/b4/g4/prep_types.py` keeps `_birth` (`image=_digest`, no launcher/payload distinction)
> and the checkpoint validator verbatim; no existing vector or test changes. The reader-side join-versus-exec start
> check and the absent-exec-stop refusal (`reader_coverage_required`) are reader-only and out of the twin reducer's
> scope.

> **Holder image identity (addendum 7).** The holder leader runs two images in sequence: the launcher at the joined
> birth stop, the payload after exec. Retain the birth's kernel members and live handle at the join, before first
> resume; finalize `image` only at the verified `PTRACE_EVENT_EXEC` stop, with the observed payload digest. The
> launcher digest stays in the reader's immutable join original and is never a B member. Form B and write genesis
> only after the exec stop; a failed or absent exec stop is a setup exit with no B and no genesis.

## Addendum 8 · Reader barrier after durable consume (round A-9)

- Cause: round C attempt 19 (`codex gpt-6.2-astra`, 2026-12-20T05:05:31Z–05:10:48Z, 143,926 tokens, files 0) stopped
  before its first edit because the zero-descriptor holder has no authorized §H barrier pipe at the cut after its
  durable `consume` and before the reader's `resume`: J2 parks both principals at `pre_release`, the holder writes
  its operand frame to `BR_OUT` and reads one release byte from `BR_IN` (`holder.c:6668–6692`, `:4308`, `:4374`),
  addendum 1 removed slots 6 and 10–13 and granted the holder no barrier pipe (record `:777`; design `:41`, `:52`),
  and §H/§S07 admit only a dedicated single-writer pipe without rights (`protocol.md:215`, `:201`). Verbatim:
  `E/b4-w3-g4-impl-c-attempt19-blocked.log:7537–7541`.
- Authoring: `codex gpt-6.2-astra` read-only (`--sandbox read-only`, reasoning high), from
  `E/b4-w3-g4-bind-addendum-8-task.md` (SHA-256 `e07abd6550a2502c0ec6243dafc4705932d2d3e973a3d6306dbbf266e373df3e`,
  182 lines). Attempts 1 and 2 stopped on two parent-cited anchors that were wrong (design `:46` for the holder row,
  which is `:52`; record `:638–668` labelled addendum-1 decisions, which is the design-v1 gap rulings — withdrawn)
  before any ruling; the task was corrected and the range withdrawn
  (`E/b4-w3-g4-bind-addendum-8-attempt1-anchor.log`, `…-attempt2-anchor.log`). Attempt 3,
  2026-12-20T05:24:39Z–05:27:21Z, 36,518 tokens, 40 quotes checked. As-authored bytes were 110 lines,
  `53b7a0731f78760eac3dd967f686084f19eaec9470b5c55084b9aa674de682fb` (`E/b4-w3-g4-bind-addendum-8-raw.md`); the
  parent re-wrapped twelve lines of 401–457 characters to the 400 limit (whitespace only) into the 148-line r1 draft
  `19fcefdfe18dd55801d27ef834916fb7a8d2eef2a2af08336a9249e36bac1a1d` (`E/b4-w3-g4-bind-addendum-8.md`).
- Review r1: `deepseek/deepseek-v4-pro`, thinking high, read-only tools, 2026-12-20T05:30:02Z–05:36:07Z, 49 anchors
  opened, rubric BR-1 to BR-11 frozen in `E/b4-w3-g4-bind-addendum-8-review-task.md`. **WITHHELD — MUST 1, SHOULD
  0**; ten rows TRUE, BR-3 FALSE: the holder→reader post-fsync reference had no registered form (no delimiter, size
  bound or field list; `protocol.md:177–179` registers only the reader→holder stop ACK). Verdict filed verbatim at
  the end of this record with trailing spaces removed (0 lines), body SHA-256
  `1dc2ff2ce50a632b8b6b65b802b24cec295ccc70f571c096353116d2216eee75`.
- Revision r2: authored read-only by `codex gpt-6.2-astra`, 2026-12-20T05:41:28Z–05:43:27Z, 40,930 tokens, 27 quotes
  checked, from `E/b4-w3-g4-bind-addendum-8-r2-task.md` (SHA-256
  `c56f99a3389d48f8ad8ab5f8dc21914dcaa0586a14a627ea10a5f96a5dd35777`). It registers the **consume return** as the
  protocol's first holder→reader `ipc/ack` message: one compact authenticated UTF-8 JSON datagram **without LF**, at
  most **4,096 bytes**, exact key order
  `schema_version,campaign,pm,pd,index,boot,subject_pid,subject_start,tid,stimulus_nonce,seq,proof,consume_ns,consumption`,
  types `1, ID, H, null, X, BOOT, PID, U+, PID, H, U+, H, U+, H`, with `proof` = `H(held)`, `seq` the held sequence,
  `consume_ns` = `consume.consumed_ns` and `consumption` = `H(consume)` over the complete LF-inclusive line; S06–S08
  at the ACK cut; no rights. Refusals: `packet_binding` (malformed, oversized, truncated or wrongly bound, including
  a mismatch with the reopened original), `reader_coverage_required` (missing original), `deadline` (expiry). The
  parent applied the author's six replacement groups (the §E insertion, §3 rows 2–3, the design-`:152` replacement
  and the record change-control bullet; the role note unchanged) to the r1 draft
  (`E/b4-w3-g4-bind-addendum-8-r2.diff`, four hunks) into the 158-line, 19,550-byte filed copy `{ADD_SHA}`
  (`E/b4-w3-g4-bind-addendum-8-r2.md`). J2 precedent: the holder already emits `consumed`, publishes a receipt and
  transmits on the ACK connection (`holder.c:3141–3144`, bounded `send_bound` `:2431–2454`).
- Review r2: same reviewer configuration, 2026-12-20T05:45:45Z–05:50:31Z, rubric RR-1 to RR-8 in
  `E/b4-w3-g4-bind-addendum-8-review-r2-task.md`, 40 anchors opened. **ACCEPTED — MUST 0, SHOULD 0**; RR-1 confirmed
  the exact application, RR-2 the registered form, RR-6 that r1 MUST-1 is closed, RR-7 the four meaning amendments.
  Verdict filed verbatim at the end of this record with trailing spaces removed (0 lines), body SHA-256
  `97c6ebea3834af5bc7bcd22c9cfebc07b17885d59f91a26fc8cee1e142a70d6d`.
- Decision: at the durable-consume → reader-resume cut the reader is the sole `pre_release` writer on its existing
  dedicated controller pipe and the controller releases only the reader; after a successful fsync of its one-use
  `consume` the holder sends the registered consume return on `ipc/ack` (an ordering signal, never the proof) and
  then waits on the ACK peer under the registered deadline, holding no barrier pipe and reading no release byte; the
  reader derives `resume.consumption` solely from its independent reopen of the holder's LF-terminated `consume`
  line, parks only after a verified return and original, and after release rechecks the pending stop, liveness,
  tracer, lease, deadline and loss veto before attempting continuation once; loss wins over release. L02/L05/L08/L11
  keep the originals named in the table quoted below.
- **Change-control item (meaning amendment).** Amends §H's writer, trigger and operands at this cut (protocol note
  after `:215`), the consume→resume return transport and independent-reopen requirement (protocol note after `:179`;
  design `:152`), registers the first holder→reader ACK message form under the §H ACK budget, and replaces J2's
  holder release with the holder's peer-only wait (design note after `:63`). The existing reference send and the
  descriptor inventories are clarifications. Adds one registered message form; no new journal member, tag, field,
  enum value, refusal reason, syscall or channel. Under the owner's standing “do as recommended” instruction
  (message `1583876411083460674`, 2026-10-23) the parent filed it after cross-family review ACCEPTED and records it
  here as an explicit item the owner may veto; a veto stops round C and reopens the barrier ownership as a new
  addendum. The owner-facing sentence is §8 of the filed addendum.
- Consequence: round C keeps its four-file allowlist and implements the cut through the six projection rows of §5 in
  the filed addendum, using only the J2 primitives they name (`consume_ack` `holder.c:6668–6674`; deadline `ppoll`
  `:4231–4254`; peer event `:4255–4261`; source lookup and `resolve_original` `:6653–6663`; release check and reader
  park `reader.c:743–752`; one-write encoder `holder.c:4303–4312`, `:4345–4368`); refusals stay `packet_binding`,
  `reader_coverage_required` and the deadline refusal; no new syscall, channel, tag, reason or `_Static_assert`. A
  bounded **round B-2** adds the replay vectors of §6 with the scope sentence quoted below; the checkpoint
  validator, schemas, existing vectors and tests stay unchanged.
- Filing: the protocol §H note is inserted after `:215` and the “Consume → resume” note after `:179`; the design
  `:152` sentence is replaced in place and the role note inserted after `:63`; the §4 record decision is this
  section. No other accepted sentence changed. In the verbatim copy filed below the record's Review bullet is
  updated at filing to the actual outcome (one line); every other line is the reviewed r2 text.

> Consume→resume order (§3 of the filed addendum; columns: Order | Required observation or transition):

> |---|---|
> | 1 | The reader retains one independently observed stopped TID, fsyncs `held` and sends the compact stop ACK. |
> | 2 | The holder verifies the ACK and its registered operands, appends and fsyncs one `consume`, sends the §E consume return and enters the peer wait. |
> | 3 | The reader authenticates the §E consume return, matches it to the outstanding stop, independently reopens and verifies the holder line, compares its time and digest with the return, and checks the live holder. |
> | 4 | The reader writes one `pre_release` frame. Its operands identify the exact reader `held` line and independently reopened holder `consume` line. These resolve to B, challenge, subject, cursor and time bounds. The inventory is the reader’s. |
> | 5 | The controller validates the complete frame and its writer before issuing the existing release byte to the reader. After its final checks, the tracer attempts continuation once and records actual return and errno in `resume`, with `target = H(held)` and `consumption = H(reopened consume)`. |
> | 6 | Following successful continuation, `result` names the actual `resume` and records the observed native scalar return. Terminal inspection and raw reap retain their existing ownership. |

> Loss cuts and surviving evidence (§3; columns: Cut | Originals and surviving evidence before resume):

> |---|---|
> | L02 · reader death | The reader’s durable `held` prefix and the holder’s fsynced `consume` survive. The Round D controller closes gates, uses registered handles, accounts for any remaining ACK leaf and writes its own `reader-death` loss. It admits a reader barrier frame only if actually received complete and valid. No holder wake, handle accounting or gate closure is required or credited at L02. |
> | L05 · holder death | The reader retains `held`, reopens the holder’s committed `consume`, and observes death through the registered holder handle. It revokes the pending right. Preserve whether the post-fsync return and barrier were actually observed. A readable line alone cannot qualify the timing of the death against fsync. |
> | L08 · actual lease break | The reader and holder retain their respective `held` and `consume` originals. The surviving detector records the actual lease event and disarms siblings. Preserve the reader’s reopen and controller frame to the extent each completed. |
> | L11 · tracer loss | The same two originals survive. Record the observed tracer change, last covered stop and unknown suffix. A parked frame cannot establish continued tracer ownership or the TID’s state after loss. |

> **Durable-consume barrier (addendum 8).** At the durable-consume → reader-resume cut the reader is the sole
> `pre_release` writer on its existing dedicated controller pipe. After the authenticated post-fsync return and
> independent consume check, write one frame identifying the outstanding `held` and reopened `consume` originals,
> with the reader’s inventory, while the workload TID is still stopped. The controller admits only a complete frame
> and releases only the reader. Apply the existing capacity, size, one-write, cutoff and partial-frame rules. The
> holder acquires no barrier pipe. `ipc/ack` carries neither a barrier frame nor descriptor rights.

> **Consume → resume (addendum 8).** After successful fsync of its one-use `consume`, the holder sends the **consume
> return**, the first registered holder→reader message on `ipc/ack`. Send one compact authenticated UTF-8 JSON
> datagram **without LF**, at most **4,096 bytes**, on the established connection. Apply S06–S08 as specified at the
> ACK cut. Pass no rights. The exact key order is
> `schema_version,campaign,pm,pd,index,boot,subject_pid,subject_start,tid,stimulus_nonce,seq,proof,consume_ns,consumption`.
> Types in this order are `1, ID, H, null, X, BOOT, PID, U+, PID, H, U+, H, U+, H`. All fields through `proof` equal
> their namesakes in the outstanding stop ACK. Thus `seq` is the held sequence and `proof` is `H(held)`.
> `consume_ns` equals the holder line’s `consumed_ns`. `consumption` is `H(consume)`. Both digests cover the
> complete named line including LF. The reader authenticates the return and checks its canonical bytes and stop
> fields against the outstanding tuple. Receipt signals completion of the holder’s fsync. For proof, independently
> reopen the complete LF-terminated `consume` at the continuing cursor of the registered read-only holder journal.
> Verify the holder identity and live handle, B, `target` equal to the outstanding `held` proof, and the matching
> challenge. Check `consumed_ns` against the held interval and `consume_ns` against that verified time. Hash the
> reopened bytes and compare the digest with `consumption`. Refuse a malformed, oversized, truncated or wrongly
> bound return with `packet_binding`, including a mismatch with the reopened original. A missing original refuses
> with `reader_coverage_required`. Expiry refuses with `deadline`. Only a verified return and original permit the
> reader to park at `pre_release`. After controller release, recheck the exact pending stop, holder liveness,
> tracer, lease, deadline and loss veto. Only then attempt continuation once. Record the actual attempt with
> `resume.consumption` equal to the independently computed digest. Peer loss or expiry initiates shutdown and cannot
> release a stop. Reopen the complete LF-terminated holder line from the registered read-only journal source at the
> continuing cursor. Verify holder identity, B, `target` equal to the outstanding reader `held` proof, matching
> challenge and `consumed_ns` within the held interval before expiry. Compare the independently computed line digest
> with the return and require the registered holder handle to be live. Park the reader at `pre_release`. After
> controller release, recheck the exact pending stop, holder liveness, tracer, lease, deadline and loss veto. Only
> then attempt continuation once. Record the actual attempt with `consumption` equal to the independently computed
> digest. Peer loss or expiry initiates shutdown and cannot release a stop.

> Holder independently verifies the held tuple, prior proof, nonce, live births, B, continuing cursor and deadline,
> durably consumes it once, and sends the §E consume return on the authenticated ACK connection after fsync
> succeeds. The reader independently reopens and verifies the holder original before writing its `pre_release`
> barrier and derives `resume.consumption` from those reopened bytes. durably consumes it once, and sends the
> consumption reference back on the authenticated ACK connection after fsync succeeds. The reader independently
> reopens and verifies the holder original before writing its `pre_release` barrier and derives `resume.consumption`
> from those reopened bytes.

> **Note to the reader and Supervisor/holder rows (addendum 8).** The reader owns the controller barrier at
> `pre_release`. After fsync and the authenticated reference return, the holder waits on the ACK peer under the
> registered deadline. It holds no barrier pipe and reads no release byte. Reader loss wakes the holder for
> teardown. Holder loss vetoes reader continuation.

> Round B-2 shall add focused replay tests in `scripts/b4/tests/test_g4_protocol.py` for resume without an ingested
> consume (`Reason.COVERAGE`), separate wrong consume target and challenge cases (`Reason.BINDING`), and consume
> after the held deadline (deadline refusal), asserting that each refusal leaves the stop unadvanced. Keep the
> checkpoint validator, schemas, existing vectors and existing tests unchanged.

> Add focused vectors for successful LV01 `verify-store` and LV02 `seal-admission` with the exact
> reopened seal and holder consume, a notice digest differing from that original (`packet_binding`),
> consumption attempted before seal fsync (`reader_coverage_required`), and expiry at the cut
> (`deadline`). Assert the predecessor phase on every refusal and exactly one phase advance on each
> valid pair.
>
> Model pre-fsync as absence of a qualified durable original, even if line bytes are visible.
> Exercise the notice's `proof`/`prefix`/`receipt` against the independently reopened seal original
> as a native Round C check (§6 Holder · authenticate/reopen); in the pure reducer model the digest-
> mismatch refusal by the existing pair refusals (wrong receipt or consume target →
> `packet_binding`), so `_pair` and its checks stay unchanged. The pure reducer cannot observe a
> live fsync. Existing pair checks, schemas, checkpoint validator, vectors and tests require no
> changes. Retain the attempt-20 controller `reader-death` original replay.
> `prep_types.py:523–524,636–670,750–774` · `test_g4_protocol.py:613`.

> Choose reducer option (a). Retain the two marker raws. For these two transitions supply the
> independently reopened proof bytes for each marker in context. Extend `EXTRA` and `WRITERS` for
> `sync_proof`, both writer roles and the exact stage schemas. `LINE` derives the tenth tag from
> `EXTRA`. `_checked` dispatches through `_record`, which must check stage shape and call domains.
> `prep_types.py:276–310,345–350`.
>
> At `_pair`, validate the reader marker and its proof before the holder marker and its proof. Keep
> `ctx["receipt"]` exclusively for the reader’s original task receipt at `:653–654`. J2 `durable`
> and `consume_durable` are fsync receipts whose operations are represented by `sync_proof`. Ingest
> each reconciled physical original once. Keep its physical tip separately from the qualified
> marker.
>
> Clarifying annotation (addendum 13, round A-14) on the sentence beginning “Keep” above (chain-66 `:588–590`). The filed copy is preserved. Read the sentence as follows:
>
> Keep `ctx["receipt"]` exclusively for the original receipt registered for the cut at
> `prep_types.py:653–654`: the verified store receipt at LV01 `verify-store` and the original task
> receipt at LV02 `seal-admission`.
>
> Use one bounded qualification guard for a present consume with absent, incomplete or mismatched
> proof. Return the preserved state with `inspection_only=True` and `Reason.INSPECTION`, as at
> `:641–643`. A bare raised `_need` that discards the newly covered state is insufficient. At a
> death cut validate the controller loss in the same operation before the latch can reject it at
> `:754`. Apply the `:165` target exception.
>
> Keep all addendum 10 cases and attempt-20 loss replay. Update successful seal-pair fixtures,
> downstream sequence/cursor expectations and tests that enumerate nine tags. Supply valid proofs to
> existing wrong-task-receipt, wrong-target and expiry cases so their original refusal remains
> observable. Checkpoint vectors and the checkpoint validator remain unchanged.
>
> At both milestones cover each missing or torn stage, death on either side of each receipt fsync,
> wrong target/writer/order/cursor, late calls including equality at cutoff, and complete proof.
> Cover reader death before notice with and without a qualified seal. Assert physical positions,
> loss target, predecessor or single advance, latch and refusal on retry. Pure replay cannot observe
> live fsync. `prep_types.py:522–524,636–670,750–774`.

> Replay an own-source cursor gap from the last validated prefix and the independently supplied
> controller `loss` in the same loss operation. Keep torn bytes outside the originals. Preserve
> addendum 11’s seal-cut qualification cases and the existing checkpoint vectors and validator.
> Supply the independently registered original receipt bytes in `ctx["receipt"]` at each verify
> pair (LV01 verified §C store receipt, LV02 original task receipt), carry each accepted seal’s
> receipt digest in state, and keep fsync evidence in the separate `sync_proof` sequences.
> Round D shall independently verify the affected native source and, after native shutdown,
> reconcile the settled registered originals. Keep a qualified reader loss for the same
> holder-source discontinuity. Author one §E controller loss only on verified absence. Record
> actual coverage, suffix and terminal evidence or missing phases in either case, applying the
> existing seal-cut target rule.
> Round D shall register the independently authorized Python scoped source, its birth, read-only
> source and cut under B and the pinned R/DB/I/D_ID. Obtain fresh evidence at `before`, `after`
> and the scoped query cuts used by `verify-store` and `seal-admission`. Record required initial
> absence without creation. For an existing DB, open with `mode=ro`, set `query_only`, run the
> allowlisted projections in one fresh transaction, end it and close the connection. After close,
> persist the independently reopenable scoped-source original with the observed operands and
> outcome, source position, action, row, verb, PM/index, stimulus nonce, cut and SHA-256 of the
> cut’s public receipt exactly as produced, including LF. The coordinator reopens the registered
> original, compares the receipt bytes and binding, and establishes closure before releasing the
> next registered writer. `verify` consumes the sealed evidence. On unavailable source or
> unestablished closure, preserve the command result and observed effects, refuse the dependent
> predicate with `reader_coverage_required` and withhold dependent progression. The native stop
> ACK follows its existing kernel checks.
>
> Round B-2 shall add a focused pure `verify-store` replay with a valid receipt, complete stop
> evidence and an independently supplied scoped observation, then remove only that observation.
> Require `reader_coverage_required`, the checkpointed phase and preservation of the used nonce
> and observed prefix. Keep the scoped input separate from `ctx["receipt"]` and leave the
> checkpoint validator unchanged.
> Before release, Round D shall independently register each held stop’s subject/TID, edge, phase,
> syscall, `fd_slot`, `fd_identity` and `metadata`, including their null values. The reader shall
> select its sample from that registration and compare its own wait/event, pinned-task and
> applicable operand observations while the stop is pending. A mismatch, missing required
> observation or failed close shall refuse the stop and withhold its ACK and release. On
> agreement, append the exact registered operands, fsync `held` and follow the existing
> consume-and-resume sequence.
>
> Add one positive canonical `held` vector for `tree.birth`, phase `birth`, with `syscall`,
> `fd_identity`, `fd_slot` and `metadata` all null. Decode and re-encode it byte for byte,
> including LF, and use the existing `check_ack` with a matching compact ACK and independently
> supplied expected held row. Preserve the checkpoint validator.

## Addendum 9 · L02 reader death after durable consume (round A-10)

**Cause.** Round C attempt 20 stopped before its first edit. Addendum 8 required holder action after reader death although `PTRACE_O_EXITKILL` ends the equipped holder. Attempt 5 assigned L02 to the controller. `b4-w3-g4-impl-c-attempt20-blocked.log:7531–7547`; `b4-w3-g4-impl-c-task.md:398–410`.

**Authoring.** Read-only design ruling against HEAD `8261dfac5a74a2f3d4264b97a5dc435dd2a6016d`. **Review.** Cross-family review r1: `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-20T07:05:04Z–07:11:05Z, rubric BR-1 to BR-10 in `E/b4-w3-g4-bind-addendum-9-review-task.md`, 46 anchors opened, all ten rows TRUE. **ACCEPTED — MUST 0, SHOULD 0**. Verdict filed verbatim at the end of this record (trailing spaces removed, 0 lines), body SHA-256 `377d0024f0ee977ad50e486a406a15d1a5b583afb723b5bd9aa6aad4beea9140`.

**Decision.** A live holder records an observed ACK-peer closure or deadline expiry as terminal evidence and exits. The Round D controller accounts for L02 from both durable originals, its registered handles and its actual frame receipt. It alone writes the L02 `loss`. Round C owes durable-prefix discipline at reader death.

**Change-control item.** Supersede addendum 8 §3 “L02 · reader death” and §5 “Holder · loss wake.” Both replacements amend meaning. The first transfers required detection and gate accounting to the survivor. The second makes the holder duty conditional on an actual live wake and fixes its evidence type. An owner veto stops Round C and reopens this ruling.

**Superseded §3 row** (`b4-w3-g4-bind-addendum-8-r2.md:54`; record `:510,1973`)

| L02 · reader death | The reader’s durable `held` prefix and the holder’s fsynced `consume` survive. The holder detects ACK-peer loss, accounts for the registered reader handle and closes gates. The controller retains a reader frame only if actually received and accounts for any remaining ACK leaf. |

**Replacement §3 row**

| L02 · reader death | The reader’s durable `held` prefix and the holder’s fsynced `consume` survive. The Round D
controller closes gates, uses registered handles, accounts for any remaining ACK leaf and writes its own
`reader-death` loss. It admits a reader barrier frame only if actually received complete and valid. No holder
wake, handle accounting or gate closure is required or credited at L02. |

**Superseded §5 row** (`b4-w3-g4-bind-addendum-8-r2.md:120`; record `:2039`)

| Holder · loss wake | J2 peer event and detection clock, `holder.c:4255–4261` | Observe peer loss, preserve detection and terminal evidence under G4 wait ownership, close gates and tear down. Deadline expiry also vetoes continuation. |

**Replacement §5 row**

| Holder · loss wake | J2 peer event and detection clock, `holder.c:4255–4261` | On closure actually observed while alive, preserve terminal evidence within G4 wait ownership, close local gates and exit. On expiry, preserve the deadline refusal, veto continuation and exit with local gates closed. Neither wake produces a §E loss row or releases a stop. |


## Addendum 10 · The seal-cut wake (round A-11)

**Cause.** Round C attempt 21 stopped before its first edit. The final `after` consume return leaves the holder in peer-only wait. Both verification milestones require its durable consumption of a reader seal, and no existing success event announces that seal. `b4-w3-g4-impl-c-attempt21-blocked.log:7076–7095`.

**Authoring and review.** Read-only ruling against chain 60, `8bca49934b0d23c48c89a57dac374034fc02d961`. Cross-family review r1: `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-20T08:09:34Z–08:19:24Z, rubric BR-1–BR-10 all TRUE, MUST 0, SHOULD 1 (applied at filing in the Round B-2 scope above), ACCEPTED, anchors_opened=72 (`b4-w3-g4-bind-addendum-10-review-r1.log`).

**Decision.** Register the reader’s post-fsync seal notice on `ipc/ack` at LV01 and LV02. The holder independently reopens the seal, verifies the receipt and covered prefix, uses its own registered transition operands, fsyncs one `consume` and waits again. The coordinator advances only on the exact durable pair.

**Change-control item.** The new §E form and the replacement of addendum 8 §5 “Holder · wait” amend meaning by admitting one success wake at the seal cut. Superseding addendum 9’s §5 “Holder · loss wake” is also a change-control item. Its replacement clarifies precedence while preserving both terminal outcomes and their evidence owners. An owner veto stops Round C and reopens this ruling.

**Addendum 8 §5, superseded** (`b4-w3-g4-bind-addendum-8-r2.md:119`, record `:2067`)

| Holder · wait | J2 deadline calculation and `ppoll`, `holder.c:4231–4254` | Project the ACK peer and remaining deadline. Omit `BR_IN`, `BR_OUT`, the holder frame write and the holder release read. Recompute remaining time after interruption. |

**Replacement**

| Holder · wait | J2 deadline calculation and `ppoll`, `holder.c:4231–4254` | Poll only the ACK peer under the registered deadline. At the expected seal cut, accept one valid seal notice, independently reopen and verify the seal, fsync one consume, then poll again. Recompute remaining time on re-entry and interruption. Omit both barrier fds, frame write and release read. |

**Addendum 9 §5, superseded** (record `:594`, which superseded the historical copy at `:2068`)

| Holder · loss wake | J2 peer event and detection clock, `holder.c:4255–4261` | On closure actually observed while alive, preserve terminal evidence within G4 wait ownership, close local gates and exit. On expiry, preserve the deadline refusal, veto continuation and exit with local gates closed. Neither wake produces a §E loss row or releases a stop. |

**Replacement**

| Holder · loss wake | J2 peer event and detection clock, `holder.c:4255–4261` | On closure actually observed while alive, preserve J2 terminal evidence within G4 wait ownership, close local gates and exit. On expiry, preserve `deadline`, veto continuation, close local gates and exit. These terminal outcomes take precedence over a queued notice. Neither writes §E loss or releases a stop. |

## Addendum 11 · The unconfirmed seal consume (round A-12)

**Cause.** Round C attempt 22 stopped before its first edit. Reopening a complete holder line could not distinguish death before fsync from death after its return. `b4-w3-g4-impl-c-attempt22-blocked.log:7661–7665`.

**Authoring and review.** Read-only design against chain 62, `31bc57bd40a17933fd2fefb6badf592f21de7d31`. Cross-family review r1: `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-20T09:58:47Z–10:07:33Z, BR-1–BR-6 and BR-8–BR-10 TRUE, BR-7 FALSE — MUST 1 (the addendum-10 filing note in the Round C task still bound the seal path to “no new tag”), SHOULD 0, WITHHELD, anchors_opened=71 (`b4-w3-g4-bind-addendum-11-review-r1.log`); revision r2 (codex gpt-6.2-astra read-only, 20,485 tokens) added the `:179–180` replacement bullet; review r2: same reviewer, 2026-12-20T10:11:59Z–2026-12-20T10:14:22Z, RR-1–RR-4 TRUE, MUST 0, SHOULD 0, ACCEPTED, anchors_opened=13 (`b4-w3-g4-bind-addendum-11-review-r2.log`).

**Decision.** Qualify each seal and its consume by independent replay through the writer’s terminal §E `sync_proof`. Preserve unconfirmed bytes. At reader death following a qualified seal, target the seal and withhold phase credit unless its exact consume also qualifies.

**Change control.** The tenth tag, its sequence positions, proof-qualified milestones and seal-cut loss target amend meaning. The following replacements supersede addendum 10’s two recovery rows and “Holder · wait”. Supersession of “Holder · loss wake” clarifies the point at which its existing terminal rule applies. Each supersession is a change-control item. Owner veto stops Round C.

| Reader death cut | Durable evidence and survivor action |
|---|---|
| After seal fsync, before notice | Preserve the reader prefix through the seal and the holder prefix through the `after` consume. No notice was sent and no seal consume is due from a dead holder. |
| After seal fsync, before notice | Preserve the reader and holder prefixes through actual coverage. If the seal qualifies, target it. If its proof is incomplete, target the preceding established tip. No notice or seal consumption is credited. Retain the predecessor and latch inspection. |
| After notice, before durable seal consume | Preserve those prefixes and any actual transport observation. A send, receive or torn holder append earns no seal consumption. If the race instead produced a complete durable consume, account for that actual original. |
| After notice, before or during seal-consume qualification | Preserve the qualified seal, all holder bytes and actual transport observations. Credit only the complete qualified pair. Otherwise target the seal, retain the predecessor and latch inspection. |

Both recovery replacements amend meaning. The first defines when the seal itself qualifies. The second defines the proof required to advance, and the loss target when that proof is missing. Superseded texts are at `:2301–2302`, also `b4-w3-g4-bind-addendum-10.md:48–49`.

| Role | J2 primitive | Projection |
|---|---|---|
| Holder · wait | J2 deadline calculation and `ppoll`, `holder.c:4231–4254` | Poll only the ACK peer under the registered deadline. At the expected seal cut, accept one valid seal notice, independently reopen and verify the seal, fsync one consume, then poll again. Recompute remaining time on re-entry and interruption. Omit both barrier fds, frame write and release read. |
| Holder · wait | J2 deadline calculation and `ppoll`, `holder.c:4231–4254` | Poll the ACK peer alone. At the expected cut, verify one notice and its qualified seal. Append one consume and complete its proof under the deadline while live. Recompute remaining time on re-entry and interruption. Apply the loss-wake row on observed closure or expiry. |
| Holder · loss wake | J2 peer event and detection clock, `holder.c:4255–4261` | On closure actually observed while alive, preserve J2 terminal evidence within G4 wait ownership, close local gates and exit. On expiry, preserve `deadline`, veto continuation, close local gates and exit. These terminal outcomes take precedence over a queued notice. Neither writes §E loss or releases a stop. |
| Holder · loss wake | J2 peer event and detection clock, `holder.c:4255–4261` | On observed closure, stop even an in-progress qualification, preserve owned terminal evidence, close local gates and exit. On expiry preserve `deadline`, veto, close gates and exit. Neither wake writes §E loss or releases a stop. |

“Holder · wait” (`:628`) amends meaning by requiring proof before a successful return to wait. “Holder · loss wake” (`:636`) and the closure paragraph (`:2304`) retain terminal precedence. An operation already executed remains evidence. Observed closure starts no further proof operation.

## Addendum 12 · The own-source cursor gap (round A-13)

**Cause.** Round C attempt 23 stopped before its first edit. A positive short write of the reader’s `sync_proof(prefix)` leaves a live detector whose registered journal cannot accept the `loss` assigned by attempt 5. `b4-w3-g4-impl-c-attempt23-blocked.log:6995–7012`.

**Authoring and review.** Read-only design against chain 64, `66b667a322ca847d2c2f29ead262b181b800d9bf`. Cross-family review r1: `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-20T11:23:03Z–11:29:50Z, BR-1–BR-8 and BR-10 TRUE, BR-9 FALSE — MUST 1 (the options-table row (iv) exceeded the 400-character line limit), SHOULD 0, WITHHELD, anchors_opened=63 (`b4-w3-g4-bind-addendum-12-review-r1.log`); revision r2 authored read-only by `codex gpt-6.2-astra` (20,849 tokens) replaced that row with a 391-character row keeping both anchors and the verdict; review r2: `deepseek/deepseek-v4-pro`, 2026-12-20T11:35:16Z–11:37:01Z, RR-1–RR-4 TRUE, MUST 0, SHOULD 0, ACCEPTED, anchors_opened=9 (`b4-w3-g4-bind-addendum-12-review-r2.log`).

**Decision.** On a verified own-source gap the native reader or holder vetoes immediately, preserves the entire stream and takes refusal exit without another append. The controller independently verifies the affected source and authors `cursor-gap` on its own source under §E, including the existing seal-cut target rule.

**Change control.** This meaning amendment narrows the attempt-5 division of `loss` authorship for “cursor gap detected by the reader” to a gap in another principal’s source with an intact reader journal. It assigns own-source gap recovery to Round D. Owner veto stops Round C and reopens this ruling.

## Addendum 13 · The original receipt at each verify cut (round A-14)

**Cause.** Round C attempt 24 stopped before its first edit. The addendum 11 holder projection calls for a task receipt at LV01, while §D requires the verified store receipt there and the task receipt first arises at LV02.

**Authoring.** Read-only design against chain 66, `7ed556adaa11d90a67004d0dcbc51296b9a0d813`. `b4-w3-g4-impl-c-attempt24-blocked.log:6510–6525`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** The holder compares the authenticated notice and seal receipt members with SHA-256 of the registered original for the cut. The reducer compares that original with the seal. Use the verified public store receipt at LV01 `verify-store` and the original task receipt at LV02 `seal-admission`.

**Change control.** Clarification of addendum 11 §6 and §7 and their carried copies. Protocol §D and §E retain their receipt operands and checks. Owner veto stops Round C and reopens this ruling.

## Addendum 14 · Once-only authorship of a holder-source cursor gap (round A-15)

**Cause.** Round C attempt 25 stopped before its first edit. Addendum 12 assigned both the intact reader and the controller to author the same independently verified holder-source gap. `b4-w3-g4-impl-c-attempt25-blocked.log:7403–7412,7416–7420`.

**Authoring.** Read-only design against chain 68, `9ffcb9a95e8e92b9de9c789179668e9fce3aaefb`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** The intact reader authors the §E loss when its registered reopen verifies the holder gap. After native shutdown the controller independently verifies the discontinuity and reconciles the reader’s settled registered originals. It authors on its own source only on verified absence of a qualified reader loss for that discontinuity.

**Change control.** This conditions addendum 12’s controller append in the overlapping case. Its own-source veto, preservation, shutdown, physical sequencing and seal-cut qualification rules continue to apply. Owner veto stops Round C and reopens this ruling.

## Addendum 15 · Ownership of the existing-only SQLite read (round A-16)

**Cause.** Round C attempt 26 stopped before its first edit because it read the SQLite transaction at design `:176` as a prerequisite of the reader’s stop ACK at `:164`. `b4-w3-g4-impl-c-attempt26-blocked.log:10392–10409`.

**Authoring.** Read-only design against chain 70, `acc7a64a767a376168ba3cc9b2aaa134edc7fe6e`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** At a native held stop the reader completes its `observe_held` procfs sample before appending `held`. At a product-state cut the independently authorized Round D scoped source obtains and closes the existing-only SQLite read. The coordinator verifies its registered original before releasing the next writer. Missing scoped coverage blocks the dependent product-state predicate.

**Change control.** This clarifies design §6 and preserves addendum 8’s stop ordering, the native projection and the checkpoint validator. Owner veto stops Round C and reopens transaction ownership.

## Addendum 16 · Procfs observations at a registered held stop (round A-17)

**Cause.** Round C attempt 27 stopped before its first edit because addendum 15’s full `observe_held` sample takes a numbered slot, while §E admits a descriptor-free `tree.birth` held row. `b4-w3-g4-impl-c-attempt27-blocked.log:7057–7061`.

**Authoring.** Read-only design against chain 72, `bce8d35286d6bc22e1583307651d60de6275a8ca`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** The reader checks the wait/event and pinned task at every held stop. The independently registered phase selects the syscall read, and the independently registered slot selects the descriptor read. All applicable reads and closes precede the `held` append, fsync and ACK. The full J2 `observe_held` form applies at the registered close-entry cut.

**Change control.** This clarifies addendum 15’s first decision sentence and design §6. It preserves §E null semantics, addendum 8’s stop ordering, the checkpoint validator and product-state observation ownership. Owner veto stops Round C and reopens held-sample selection.

## Addendum 17 · Observation sources for registered slot metadata (round A-18)

**Cause.** Round C attempt 28 stopped before editing because the slot-6 exec row requires a seal mask that J2’s `slot_in_dirs` does not return. Its slot sample also lacks a lease value. `b4-w3-g4-impl-c-attempt28-blocked.log:6763–6781`.

**Authoring.** Read-only design against chain 74, `fcbf0104ce9314ca8a9844d0205d65d8e7e94951`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** Observe the lease on the subject’s open file description through its complete `fdinfo`. Query inode seals through the observer’s own identity-checked reopen of the independently authorized nonsecret slot. The reader completes and closes its sample before `held`. The holder independently repeats it before `consume`.

**Change control.** This clarifies the observation sources in addendum 16, design §§5–6 and protocol §E. The private-fd prohibition, wire schema, checkpoint validator and release order remain in force. Owner veto stops Round C and reopens this source decision.

## Addendum 18 · Admission of the designated client’s pre-request stops (round A-19)

**Cause.** Attempt 29 stopped before editing. Slot-6 exec required a durable holder consume before the client could send the request that activated ordinary held-stop admission.

**Authoring.** Read-only design against chain 76, `74843594c0a92b48d5846f3c935238fd262a3abd`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** Admit the registered client launch prefix by the §D self-loop and §E forms in addendum 18 §4. Bind the pending request nonce without spending it. Verify the actual join-to-exec identity and consume each held stop before one continuation.

**Change control.** This amends pre-request admission, COMMON subject and nonce meaning, and setup use of STEP and STOP. The authenticated request retains sole authority to activate the job. Owner veto stops Round C and reopens this decision.

## Addendum 19 · Release of the persistent custody service before the first request (round A-20)

**Cause.** Attempt 30 stopped before editing. The service needed to reach clean exec before the designated client prefix, while the filed release rules covered the holder bootstrap and the client’s own stops.

**Authoring.** Read-only design against chain 80, `179547d2c9bf7e6fc6640d5e136e46239b1ef671`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** Admit the scoped reader-native service launch in addendum 19 §4. Register the joined birth against B before first resume, verify the clean image and absent slot 6 at exec, and require the completed chain before the client launch prefix.

**Change control.** This widens the holder-scoped bootstrap exception and amends post-checkpoint admission and release authority. The holder’s checkpoint consume, the client’s per-stop consume and the service’s one-use spend at authenticated request retain their filed order. Owner veto stops Round C and reopens this decision.

## Addendum 20 · Creator release at the designated LV01 client’s birth (round A-21)

**Cause.** Attempt 31 stopped before editing. The client’s join requires its creator’s paired return, while the first client stop ACK already names the joined client.

**Authoring.** Read-only design against chain 82, `2d32092adec3cbf3f5483c0cbe998ab45c365b4e`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** Admit the three native continuations of the enrolled service TID under addendum 20 §4. Require the matched, durable client join before releasing the creating return. Keep the child stopped for its own addendum 18 chain.

**Change control.** This widens addendum 19’s service-launch exception and amends waiting-phase admission. The checkpoint pair, client consume-before-release chain and one-use spend at authenticated request retain their filed meanings. Owner veto stops Round C and reopens this decision.

## Addendum 21 · Creator release at the designated LV02 client’s birth (round A-22)

**Cause.** Attempt 32 stopped before editing. The LV02 client’s first `held` requires a join whose paired return depends on two earlier service-TID continuations in `LV01 verified`.

**Authoring.** Read-only design against chain 84, `15909f860568f617c48d7e9fcb1e4194a399c2fd`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** After the qualified LV01 seal/consume pair, admit three native creator continuations for the designated LV02 client under addendum 21 §4. Require the durable join before return release and all three successful continuations before the newborn’s own `held`.

**Change control.** This adds a service-TID release exception and an LV02 waiting-phase admission rule. The LV01 launch, both milestone pairs, the client’s per-stop consume and each nonce’s one-use spend retain their filed meanings. Owner veto stops Round C and reopens this decision.

## Addendum 22 · Release of the designated client’s observed exec syscall return (round A-23)

**Cause.** Attempt 33 stopped before editing. J2 can observe a paired syscall exit after releasing the verified exec event. The event consume has already authorized its one continuation.

**Authoring.** Read-only design against chain 86, `86ab78fc009a37b61a666b96cdd03c8e38e7c53f`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** Register the observed post-event `execveat` exit as a conditional A18 client cut under addendum 22 §4. Require its own held original and holder consume before one release. Resolve the direct branch from continuous evidence of the actual successor.

**Change control.** This amends the registered client cut set and completion of each waiting-phase prefix. The three pre-exec setup cuts, creator gates, wire forms and sole nonce spend at each authenticated request retain their filed meanings. Owner veto stops Round C and reopens this decision.

## Addendum 23 · Release of the persistent custody service’s observed exec syscall return (round A-24)

**Cause.** Attempt 34 stopped before editing. J2 can receive the service’s paired syscall exit after the verified exec event has used its one continuation and before the service reaches the LV01 creating entry.

**Authoring.** Read-only design against chain 88, `95f785a1c1a2dd4269e1b99c8d9339f1bdd50b4d`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** Register the conditional eighth A19 §4 row for the service. Its checked, fsynced native `exec_return` authorizes one linked continuation. A continuously observed direct successor resolves the undelivered branch.

**Change control.** This amends A19’s registered cut set, its completion at exec-event resume and A20’s completed-service gate. The event retains one release, A20 retains its three creator cuts, and A22 governs the client’s own exit. Owner veto stops Round C and reopens this decision.

## Addendum 24 · Release of the holder’s delivered exec syscall return before genesis (round A-25)

**Cause.** Attempt 35 stopped before editing. J2 can receive a paired syscall exit on the holder TID after the verified exec event has used its continuation and before the holder can verify B or consume genesis.

**Authoring.** Read-only design against chain 90, `186fcac81d255803f9e809e64f9200bddf5c9b07`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** Register the conditional holder-birth cut in addendum 24 §4. Release a delivered exit once on its own fsynced, entry-linked native `exec_return`. Establish direct passage from the actual covered successor. Resolve the branch before forming B and publishing genesis.

**Change control.** This amends A7 r3’s holder-birth cut set and B/genesis precondition. Its three pre-exec setup stops, the event’s one release, the independent checkpoint pair, the service and client rules and the authenticated request spends retain their filed meanings. Owner veto stops Round C and reopens this decision.

## Addendum 25 · Registration of the holder’s first post-launch successor (round A-26)

**Cause.** Attempt 36 stopped before editing. A24 required C to match a successor that D was to register using observations from C.

**Authoring.** Read-only design against chain 92, `493adf244a5ba625999d97dd4ec94290539d12d8`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** Register the pinned holder’s first `clock_gettime(CLOCK_MONOTONIC, …)` entry under addendum 25 §4. C matches the native wait against this filed expectation. D verifies the live instance and its separate one-use release.

**Change control.** This amends A24 §4’s successor registration and §7’s assignment to D. The A24 branch gates, event and exit releases, A7 setup order and independent checkpoint pair retain their filed meanings. Owner veto stops Round C and reopens this decision.

## Addendum 26 · Durability of the holder’s genesis consume (round A-27)

**Cause.** Attempt 37 stopped before editing. A complete sequence-2 consume survives on either side of fsync. The filed return authenticates a held stop, and A11 registered journal proof only at the seal cuts.

**Authoring.** Read-only design against chain 94, `c8d7f1a0d533696eedfed8c968f41704dfa340b9`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** Apply A11’s three holder proof stages to the genesis consume. The reader checks the live cut. The coordinator independently admits the pair. On death, preserve physical sequence and target the consume only if qualified, otherwise genesis.

**Change control.** This extends A11 decisions 1 and 6, §D checkpoint admission, §E proof scope and the loss-target exception, and supersedes A25's unchanged-checkpoint-validator statement (`record.md:5302`) only as to genesis-consume admission and loss replay. Addendum 26 §4 governs genesis coverage for both survivors.
A8 held-stop handling, A9 controller ownership and A25 launch releases retain their filed meanings. Owner veto stops Round C and reopens this decision.

## Addendum 27 · First client syscall entry on the no-close route (round A-28)

**Cause.** Attempt 38 stopped before editing. A22 retained the first post-event wait but gave an unmatched entry no release on the route to P:71.

**Authoring.** Read-only design against chain 96, `406f72978ed4a6159fd0e4cf35f81d08b822ca01`.

**Review.** Cross-family review pending at authoring. The parent records the disposition at filing.

**Decision.** Keep syscall tracing through classification. On the registered no-close route, the fsynced first-entry observation authorizes one native `PTRACE_CONT`. Require continuous supervision and independent reopen of the service’s authenticated pre-spend receive under addendum 27 §4.

**Change control.** This amends A22 §4, the client release selector and §D prefix completion. A18’s registered cuts retain their holder chains. The service spends the nonce once at authenticated admission. Owner veto stops Round C and reopens this decision.

## Addendum 28 · Custody service startup before the LV01 creating entry (round A-29)

**Cause.** Attempt 39 stopped before editing. Both service exec orders can leave the reader holding an interpreter syscall before A20’s creating entry.

**Authoring.** Read-only design against chain 98, `0757d2350215ad8525f590fed0fac52b9fd95b49`.

**Review.** Cross-family review pending at authoring. The parent records the disposition at filing.

**Decision.** Register a bounded LV01 service traversal. Each matched, fsynced native transit stop authorizes one traced continuation of its own TID. On direct passage the first durable matched entry establishes the service pin. Require the complete chain to the still-pending creating entry.

**Change control.** This widens native service release authority and amends A23 direct enrollment and §D prefix replay. A20 owns the creating entry, A18 owns the child’s initial release, and A27 owns its client traversal. Owner veto stops Round C and reopens this decision.

## Addendum 29 · Custody service transit between client births (round A-30)

**Cause.** Attempt 40 stopped before editing. The LV01 creator return spends its traced release before the service can authenticate and durably record the request. A21 later requires the LV02 creating entry.

**Authoring.** Read-only design against chain 100, `36c3f809d883d3e2d6b6d8cb3d8a948926bffe77`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** Under addendum 29 §4, register the interval from the successful LV01 creator-return release to the pending LV02 creating entry. Each matched, fsynced ordinary service stop authorizes one traced attempt within its own window budget. Require continuous replay through the LV01 receive and through arrival at A21.

**Change control.** This widens native service release authority and amends §D prefix admission. Each creator, client, request and seal retains its filed authority. Owner veto stops Round C and reopens this decision.

## Addendum 30 · Custody service transit through LV02 and orderly exit (round A-31)

**Cause.** Attempt 41 stopped before editing. The LV02 creator return spends its release before authenticated receipt, and the service can present further ordinary stops through teardown.

**Authoring.** Read-only design against chain 102, `aa110dc074591673bc9699e009e8b9e9e101925b`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** Under addendum 30 §4, each independently matched, fsynced ordinary service stop after the released LV02 creator return authorizes one traced attempt within a separate window cap and deadline. Require service coverage at N2 admission and through the qualified LV02 pair to the service’s classified exit-stop wait. That event takes the filed exit-only release.

**Change control.** This adds native service release authority and amends §D prefix admission. Creator and client releases, authenticated spends, workload and seal proofs, bind, terminal evidence and §E positions retain their filed meanings. Owner veto stops Round C and reopens this decision.

## Addendum 31 · Holder transit after the first clock entry (round A-32)

**Cause.** Attempt 42 stopped before editing. The first clock entry spends its release before the holder can finish startup, write its genesis consume or qualify it.

**Authoring.** Read-only design against chain 104, `ce0ef9bcaeae1d64477e0f3e5ce8eea4d6d64a70`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** Under addendum 31 §4, continue each qualified ordinary holder stop once on its own fsynced native original within the holder’s separately frozen run cap and deadline. Carry coverage across checkpoint and later cuts to the holder’s own classified exit event. Apply the filed exit-only rule at that event.

**Change control.** This adds native holder release authority and amends §D prefix admission. A25 departure, A26 proof and survivor boundaries, held-stop releases, service registrations, terminal accounting and §E positions retain their filed meanings. Owner veto stops Round C and reopens this decision.

## Addendum 32 · Designated client creation under vfork (round A-33)

**Cause.** Attempt 43 stopped before editing. A vfork creator cannot supply the return required by the client join while the newborn remains at its initial stop.

**Authoring.** Read-only design against chain 106, `e952d7594cf22bbf9c6ef6f338b2960c8789d697`.

**Review.** Cross-family review pending at authoring. The parent records its disposition at filing.

**Decision.** Apply addendum 32 §4 at both designated client births. Register one exact fork form per client. Refuse `vfork` or `CLONE_VFORK` at the creating entry. Account for an unexpected followed birth through shutdown.

**Change control.** This narrows A20/A21 creation-profile admission and qualifies A29 item 8. The three creator releases, return-linked join and newborn’s initial consume retain their filed meanings. Owner veto stops Round C and reopens this decision.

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

# B4 W3 · G4 reader binding · addendum 3 (filed verbatim after review r1; one parent precision edit applied — SHOULD-1 — and whitespace-only lines emptied)

# G4 binding design — addendum 3: terminal evidence for a non-leader tracee thread

Status: proposed (round A-4), awaiting cross-family review

## 1. Conflict

> “The tracer can observe that TID’s exit, but the kernel supplies no separate real-parent reap for it. The eventual process reap belongs to the thread group and cannot serve as the TID’s original.” — `E/b4-w3-g4-impl-c-attempt12-blocked.log:8055`, final `codex` message.

Protocol §E:108 requires “actual terminal inspection and independent real-parent raw reap.” Design §3:59 requires “A new TID is enrolled before first resume.” Design §9:218 requires “Follow each creation/exec/exit path.” No accepted clause permits a tracer wait to satisfy the real-parent requirement. **A semantic amendment to §E is required.** The existing `exit` line can represent the answer.

The host’s `ptrace(2):114–115` says: “Therefore, "tracee" always means "(one) thread", never "a (possibly multithreaded) process".” The two relevant descriptions say: “The tracee's exit status can be retrieved with PTRACE_GETEVENTMSG.” and “For PTRACE_EVENT_EXIT, this is the tracee's exit status.” (`ptrace(2):543–544,675–677`.)

The waitability attribution matters. `wait(2):81–84` says: “In the remainder of this page, a child whose state has changed and which has not yet been waited upon by one of these system calls is termed waitable.” Its Linux notes say: “However, POSIX prescribes such functionality, and since Linux 2.4 a thread can, and by default will, wait on children of other threads in the same thread group.” (`wait(2):565–567`.) The sentence about the terminating thread itself is in `clone(2):1066–1073`: “When a CLONE_THREAD thread terminates, the thread that created it is not sent a SIGCHLD (or other termination) signal; nor can the status of such a thread be obtained using wait(2).” The group rule follows: “After all of the threads in a thread group terminate the parent process of the thread group is sent a SIGCHLD (or other termination) signal.” (`clone(2):1077–1080`.)

Below, `protocol` is `scripts/b4/g4/protocol.md`, `design` is `docs/acceptance/b4/w3/g4-bind-design.md`, `task` is `E/b4-w3-g4-impl-c-task.md`, and C filenames refer to `scripts/b4/d3a/`. Man-page anchors are decompressed host source lines. The protocol and design pins checked were `b78d8152…` and `8f73f128…`. The seven-member J2 set recomputed by the rule at design:241–247 was `ab96300f…`.

## 2. Options evaluated

| Option | J2 primitive reused | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|
| (a) Close the non-leader at its exit stop using the raw stopped wait and event message | `reader_event`, `wait_record` | Preserves the event. Breaches “Never infer termination from a trapped wait” and B09 (protocol:119,255). | Exception to both ownership and terminal inspection | Reject |
| (a′) As (c) but one consuming `wait4` with no prior nonconsuming `waitid` | `reader_reap` | Preserves per-TID coverage. Drops the frozen terminal-inspection step (design :288) and can consume a non-terminal stop state: B09 (protocol :119, :255). | Same as (c) minus the inspection | Reject |
| (b) Close all remaining TIDs at group reap | `account_terminal` on the leader | Preserves one process reap. Loses the individual exit required by design:67,218 and the “actual TID” of protocol:52. | Implicit closure of other births | Reject |
| (c) Keep the exit stop, continue once, then require the tracer’s actual terminal wait for that non-leader | `reader_event`, `reader_exit_only`, nonconsuming `waitid`, consuming `wait4` | Preserves per-TID coverage and B09. Qualifies only the real-parent clause of protocol:108. | One evidence rule, existing wire shape and syscalls | **Select** |

## 3. Decision

1. **Close the registered non-leader on its own terminal notification.** Establish `tid != tgid` from the joined §B birth and observed `CLONE_THREAD` creation (protocol:52, design:59,63). At `PTRACE_EVENT_EXIT`, retain the returned TID, raw stopped `wait4` word, `PTRACE_GETEVENTMSG` word and authorized exit inventory. The raw stopped word identifies the event, including `SIGTRAP`. It cannot supply the exit code. After exit-only continuation, inspect the same tracee with bounded `waitid(P_PID, tid, …, WEXITED|WNOWAIT|WNOHANG|__WALL)`. Require the registered TID and `CLD_EXITED`, `CLD_KILLED` or `CLD_DUMPED`, then consume its terminal `wait4` and retain the returned TID and raw word. Attribute both calls to the tracer. Design:288 says “Zero PID or `CLD_TRAPPED` remains pending.” `ptrace(2):1678–1692` places the event before completed exit. `wait(2):600–606` documents implicit `__WALL` for a ptraced child.

2. **Decode status at the scope that produced it.** For the non-leader, check its event message against the decoded terminal outcome and status. Check terminal `siginfo` against the raw terminal wait, preserving the core bit in the original. For `WIFEXITED`, write `exited` and `WEXITSTATUS` (0–255). For `WIFSIGNALED`, write `signaled` and `WTERMSIG` (1–64). For the leader’s group `exit`, apply those rules to the actual group reap. An earlier leader exit stop can precede the last sibling’s death. Preserve that earlier status separately. “When the tracee calls _exit(2), it reports its death to its tracer. Other threads are not affected.” “When any thread executes exit_group(2), every tracee in its thread group reports its death to its tracer.” “When a (possibly multithreaded) process receives a killing signal (one whose disposition is set to SIG_DFL and whose default action is to kill the process), all threads exit.” Each TID still requires its own observation. A signal-delivery stop alone supplies no terminal status. (`ptrace(2):1137–1152,1167–1174,2853–2868`, `wait(2):171–205`, protocol:108.)

3. **Keep the actual parent’s group wait independently attributable.** For an F child the custody service is the real parent. For a Git child use its observed parent in the verifier subtree. The holder parents the service. The reader itself parents the bootstrap holder (design:52–59). With different owners, the tracer consumes its terminal notification first, allowing the real parent to inspect and reap. The parent retains its own wait-owner birth, child birth, terminal `siginfo`, actual `wait4` return and raw status. The reader independently reopens the registered nonsecret owner original and checks those operands before projecting `outcome,status` into its `exit`. Use J2’s **modified original-reopen path**: `account_terminal` preserves the pair (`holder.c:3302–3399`), and `visit_owner_birth` resolves the reap and its terminal reference (`holder.c:6851–6899`). J2’s barrier write at `holder.c:4303–4315` is no receipt for a descendant’s wait. If the parent supplies no independently reopenable original, the group exit stays unproved. No reading of the parent’s wait buffer is authorized (design:97). Where both roles coincide, retain the early tracer event and the actual parent terminal/reap pair once. “If the tracer and the real parent are the same process, the report is sent only once.” (`ptrace(2):2378–2384`.) Design:161 governs attribution: “Do not assign a real-parent reap to the reader merely because it traced the child.”

4. **Adoption requires an actual change of wait owner.** A living parent’s failure to wait does not transfer ownership. On parent death, establish adoption by the nearest eligible subreaper and reconcile the prior owner’s durable originals under the original deadline. “Only a verified prior pair removes a birth from pending adoption.” If already accounted, do not wait twice. Otherwise the verified adopter inspects and reaps the registered waitable child under its own birth. An unresolved prior wait, `ECHILD`, expiry or missing original cannot complete the group `exit`. Record the missing phase and withhold coverage. The proposed reader subreaper and controller fallback are topology changes from J2 (design:65,209,284,289, protocol:119,256, `wait(2):493–509`).

5. **Fsync the stop evidence before release and the `exit` line after terminal inspection.** Preserve the classified stop original before the single zero-signal `PTRACE_CONT`. For a registered stop ACK, its proof resolves to the just-fsynced `held` line and its per-TID sequence. “Holder fsyncs its one-use marker before any tracer continuation.” Record the actual continuation return/errno. The final `exit` targets the independently recorded **same-subject, same-step result**. Protocol:107 calls it “Native scalar return, distinct from the continuation result.” A missing result, unsuccessful continuation or missing terminal phase leaves an incomplete prefix. Fsync `exit` only after its originals exist. Its append spends one `tid_seq`, one global `seq` and one reader cursor position, adds its exact LF-inclusive length, and sets the reader predecessor to its digest. Retire that birth/TID. Siblings retain their own counters and use the continuing reader cursor. “Per-(writer,birth,TID) sequence advances independently.” (Protocol:54,91,97,105–108,117, design:142,288, `prep_types.py:582–591,685–701`.)

## 4. Insertions

**`scripts/b4/g4/protocol.md`, §E, note to `exit` at :108, after the tag table ending at :111**

> **Terminal evidence (addendum 3).** The independent real-parent raw reap in the `exit` row applies to the waitable thread group and is recorded against its leader. For a joined non-leader `CLONE_THREAD` birth, preserve the tracer’s raw exit-stop wait and event message before exit-only continuation. Require the tracer’s subsequent terminal inspection and consuming raw terminal wait for that same TID before appending and fsyncing its `exit`. Preserve each original under its actual wait owner. Decode `outcome` and `status` from the terminal wait at the applicable scope. The non-leader’s record closes only its registered birth. The group reap belongs only to the group. The existing result target, field order, per-TID sequence and writer cursor apply to both.

**`docs/acceptance/b4/w3/g4-bind-design.md`, §7, note to the wait-ownership row at :161, after the addendum 2 note at :169**

> For a waitable group, the reader joins its tracer evidence to the independently retained terminal inspection and raw reap of the actual parent or verified adopter. Reconcile any prior owner pair before adoption. A missing group reap remains missing. For a non-leader `CLONE_THREAD` TID, protocol §E closes coverage on the tracer’s own terminal inspection and raw terminal wait after exit-only continuation. No real-parent reap exists for that TID.

**`docs/acceptance/b4/w3/g4-bind-design.md`, §3, after the downstream birth/exit paragraph at :67**

> Apply the exit cut to each registered birth. While the tracee is stopped, durably preserve its actual exit-stop status, event message and permitted inventory. After its one exit-only continuation, complete the applicable §E terminal evidence before retiring that birth. Sibling TIDs retain independent sequences on the continuing reader source.

**`docs/acceptance/b4/w3/g4-bind-design-record.md`, new “Addendum 3” entry after addendum 2’s summary at :130**

> Addendum 3 proposes one semantic amendment to protocol §E. A non-leader’s terminal witness is the tracer’s own post-continuation wait for that TID. The independent real-parent raw reap remains mandatory for the waitable group. The §E wire shape and native syscall set are unchanged. Cross-family review and owner disposition are pending.

## 5. Round C consequence

J2 traced **no non-leader thread**. The reader forks and seizes its helper (`reader.c:69,100`), checks the sole creation flags against `(CLONE_PARENT | SIGCHLD)` (`:1118–1119`, `launcher.c:45–51`), and limits accepted event TIDs to helper/child (`reader.c:171–179`). J2 separately serializes `event_msg` and `raw_wait_status` (`:487–510`). Its positive subject and helper paths both require `s.event_msg == 0` (`:1397–1407,2029–2037`). That check is fixture-specific. Design:283 expressly identifies the “single-thread assumption.”

| DELTA disposition | J2 functions and Round C change | Governing rows |
|---|---|---|
| Reuse verbatim where applicable | `reader_terminal` (`reader.c:231–234`) for a registered leader pidfd. `reader_reap` (`:236–242`) for the bound consuming `wait4` following terminal classification. For the ptraced non-leader adapt the inspection selector to `P_PID` and actual TID. | Protocol:52,108,119,255; design:288 |
| Modify stop acquisition and persistence | `next_stop` (`reader.c:123–163`, including :143,149), `reader_event` (`:171–191`), `wait_record` (`:562–580`), `bootstrap_record` (`:1635–1671`). Replace helper/child indexing with registered birth/TID lookup. Preserve both raw words at their actual cuts and retain the per-birth exit-stop reference. | Protocol:97,104,108,117; design:67 |
| Modify continuation and drain | `reader_exit_only` (`reader.c:220–228`), `subject_resume` (`:717–741,786–791`), `trace_subject` (`:1362,1397–1416`), `drain_exit`/`drain_known` (`:1677–1698,1722–1725,1768–1773,1807–1817`), `finish_helper` (`:2014–2039`). Retain classified-stop, once-only and cutoff checks. Add the non-leader terminal branch. Preserve actual status instead of requiring fixture zero. | Protocol:106–109,119,255; design:288 |
| Modify ownership and reconciliation | `account_terminal` (`holder.c:3302,3316,3326–3329,3364–3399`), `visit_owner_birth` (`:6806,6851–6899`), `reconcile_reader` (`:6929–6943`). Keep the owner’s terminal/raw pair, reopen it by registered birth and writer, and distinguish a tracer consumption from a parent/adopter reap. `reader.c:20` includes this shared code. | Protocol:108,119,255–256; design:161,289 |

**PROJECTIONS.md line:** `reader | ptrace(GETEVENTMSG, CONT with signal 0), waitid, wait4 | registered birth/TID | persist exit stop, continue once, inspect terminal, consume raw wait | non-leader: tracer original; group: actual parent/adopter original independently reopened | §E exit, B09/B10`. Cite O04–O10 and L01–L12 for binding, sequence, veto and loss (protocol:228–246). `_Static_assert` additions: **none**. The raw originals are evidence behind the existing projection. No field, tag, enum, barrier frame, descriptor role or syscall is added. Retain “one `_Static_assert` per frame type” for existing encoders (task:219–222,304–313, protocol:99,151).

## 6. Residual

**Non-leader terminal evidence.** The post-continuation wait proves the observed TID’s terminal disposition. It supplies no independent parent observation of that TID, no sibling or group completion, and no product-state predicate. A non-leader `execve` can retire its old TID without a terminal wait under that number (`ptrace(2):1216–1228`). Preserve the exec identity transition or refuse unexplained continuity. Never manufacture an `exit` for the old number. J2 does not qualify this path (design:63,218,283, protocol:89,119).

**Loss and missing originals.** Retain the last durable cursor and missing phase. “Veto at detection, no second resume” leaves the poll-to-resume interval in §13. The surviving native principal records detected loss. Reader death leaves the controller’s Round D record. Before genesis, bootstrap refusal exits 2 without a native record and the controller owns the durable P:73 refusal (task:410–428,472–480, design:209,298). Neither a missing parent original nor a tracer stop establishes a successful group exit.

## 7. Protocol amendment required

**Owner decision requested:** “Approve the §4 note to protocol §E:108 permitting a registered non-leader `CLONE_THREAD` TID’s `exit` to close on the tracer’s classified exit stop and subsequent terminal inspection and raw terminal wait, while retaining the independent actual-parent or verified-adopter raw reap for every waitable thread group.”

```text
ADDENDUM_A4_STATUS
HEAD=dff8f1d1c0f3b6c4afb7bab0e218f4455a8bebbc
files_written=0
quotes_checked=35
thread_grep_exit=1
amendments=protocol §E exit-row evidence rule for non-leader CLONE_THREAD TIDs
ADDENDUM_A4_END
```

# B4 W3 · G4 reader binding · review r1 verdict on addendum 3 (verbatim, trailing spaces removed)

ADDENDUM_A4_REVIEW_R1
Decision: ACCEPTED
MUST: 0   SHOULD: 1
| Row | TRUE/FALSE | Evidence (file:line) | Note |
| BR-1 | TRUE | log:8055 (quote verbatim, final codex msg); protocol:108 (`exit` row "independent real-parent raw reap"); design:34,58,59 ("every thread and child", "A new TID is enrolled before first resume"); clone(2):1066–1073 (thread status not obtainable via wait(2)); design:161,288 (no clause lets a tracer wait satisfy the real-parent reap); addenda 1/2 cover root acquisition and unlink only | Conflict real and accurately quoted. |
| BR-2 | TRUE | §2 options (a)/(b)/(c); protocol:119 "Never infer termination from a trapped wait", :255 B09; ptrace:1678–1692 (tracee still alive at exit stop → GETEVENTMSG/stop-only is premature); reader.c:231–234 (pidfd P_PIDFD; §5 adapts to P_PID+TID) | (a),(b),pidfd all addressed. Single consuming `wait4` without prior nonconsuming `waitid` is not tabled — see SHOULD-1. |
| BR-3 | TRUE | ptrace:1167–1174 (_exit/exit_group report death to tracer), :1678–1692 (CONT to finish exiting), :2378–2384 (death reported to tracer first); wait:571–573 (Linux options usable in waitid since 4.7), :600–606 (implicit __WALL for ptraced); reader.c:128 (waitid __WALL); design:288 A-2, :161 | waitid(P_PID,tid,WEXITED\|WNOWAIT\|WNOHANG\|__WALL) legal; one continuation honoured; no real-parent reap assigned to reader. |
| BR-4 | TRUE | protocol:108 (0..255 / 1..64); Decision 2 (WIFEXITED/WIFSIGNALED decode, event message cross-checked not trusted); ptrace:2853–2868 (leader PTRACE_EVENT_EXIT stop before last sibling exits) | Types match; earlier leader status preserved separately. |
| BR-5 | TRUE | design:52–59 (reader→holder, holder→service, service→F, verifier→Git); holder.c:3302,3316,3326–3329,3364–3399 (account_terminal: waitid inspection + wait4 reap); :6851–6899 (visit_owner_birth: si_code/si_status + terminal_ref + resolve_original reopen) | Genuine original-reopen (terminal inspection, raw reap) pair. |
| BR-6 | TRUE | design:289 ("Only a verified prior pair removes a birth from pending adoption"); wait:493–509 (zombie adopted by init/nearest subreaper on parent death); Decision 4 | Living parent's non-wait transfers nothing; unresolved prior wait blocks group exit. |
| BR-7 | TRUE | J2 "traced no non-leader thread": reader.c:69,100,171–179 (TID ∈ {helper,child}), 1118–1119 (clone flags `CLONE_PARENT|SIGCHLD`), launcher.c:45–51 (CLONE_PARENT\|17), reader.c:1397–1407,2029–2037 (event_msg==0). §5 ranges all open at the named functions (reader.c:123–163,171–191,220–242,487–510,562–580,717–741,786–791,1362,1397–1416,1635–1671,1677–1698,1722–1725,1768–1773,1807–1817,2014–2039,20; holder.c:3302,3316,3326–3329,3364–3399,4303–4315,6806,6851–6899,6929–6943) | 90+ anchors opened; all resolve. |
| BR-8 | TRUE | protocol:111 (bind = last tag-table row); design:161 (wait-ownership row), :169 (addendum-2 note), :67 (downstream birth/exit paragraph); record:130 (addendum-2 closing summary) | Insertions are text-only amendment notes; §E tags/fields/enums/wire unchanged. |
| BR-9 | TRUE | task §3 (four allowlist files holder.c/reader.c/DELTA.md/PROJECTIONS.md), §6 PROJECTIONS, CR-1/CR-10; §5 "Modify" rows name real J2 functions; ptrace/waitid/wait4 all already used by J2; no new field/tag/enum/frame/_Static_assert | Consistent with allowlist and J2 layout; no mechanism growth. |
| BR-10 | TRUE | §6 residual: ptrace:1216–1228 (non-leader execve retires old TID); task:410–428 (attempt 4 poll-to-resume, attempt 5 reader-death→controller loss), :472–480 (attempt 9 bootstrap refusal exit 2 / P:73 packet); status block `amendments=` matches §7 | Exactly one evidence rule; real-parent reap retained for every waitable group. |
| BR-11 | TRUE | 86 lines; seven sections (§1–§7); status block `files_written=0`, `HEAD=dff8f1d1c0f3b6c4afb7bab0e218f4455a8bebbc`, `thread_grep_exit=1` | Form and pins correct. |
SHOULD-1: §2 — the "single consuming `wait4` without the prior nonconsuming `waitid` inspection" variant is not explicitly tabled. It is non-compliant, not a hidden cheaper option: a consuming `wait4` alone drops the frozen A-2 "terminal inspection" step (design:288) and can consume a non-terminal stop state, violating B09/protocol:119 ("Never infer termination from a trapped wait"). Suggest adding a one-line rejected option for completeness; no text change required to the decisions.
Unverified by reviewer (read-only): SHA-256 digests (addendum pins, the seven-member J2 set `ab96300f…`, protocol/design pins `b78d8152…`/`8f73f128…`) — I confirmed the set-pin text and membership at design:241–247 textually but cannot hash read-only; no build or execution was attempted.
ADDENDUM_A4_REVIEW_R1_END

# B4 W3 · G4 reader binding · addendum 4 (filed verbatim after review r1; one parent precision edit applied — SHOULD-1 — and whitespace-only lines emptied)

# G4 binding design — addendum 4: terminal record for an enrolled birth without a step lifecycle

Status: proposed (round A-5), awaiting cross-family review

## 1. Gap

“The design needs a ruling on what evidence closes the holder’s own birth at orderly shutdown. Addendum 3 settles who may reap the holder, but the reader still lacks a valid same-holder `result` to name in `exit`.” (`E/b4-w3-g4-impl-c-attempt13-blocked.log:6007–6011`.)

**The parent’s reading is confirmed.** Coverage includes “the holder included,” but the holder’s birth stop is “pending the joined birth.” The holder parents the service. The service parents the F children. The holder writes `consume` against the “exact reader record,” including genesis before the first workload. None of those clauses assigns the holder a workload step. The self-consumption cycle arises only if an implementer invents such a step to satisfy `exit`. The actual conflict is between “Apply the exit cut to each registered birth” and “STEP, target:H of result.” Addendum 3 retained “the existing result target” for both wait scopes. (Design:34,52–57,69,75–79. Protocol:14,84,91,104–108,113. Design record:717–722.)

J2 supplies terminal evidence for a principal without a step. Its driver forks the holder, which enters through `start_principal`. The reader seizes only `r->helper`. For the holder, the driver’s `wait_principal` appends `terminal` against `identity_ref`, then `reap_terminal` appends `reap` against `terminal_ref` with the raw status. There is no holder step result in that path. The traced helper also has an `exit_event`, continuation and owner accounting. These are precedents for the evidence and its ownership, not existing G4 wire records. (J2 `parent.py:6351–6375,7062–7075,7343–7372`, `holder.c:4015–4019,7178–7185`, `reader.c:96–103,2014–2039`, `launcher.c:45–51`.)

## 2. Options evaluated

| Option | J2/protocol primitive reused | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|
| (a) Extend `exit` with a non-row STEP value and birth target | Existing `exit` layout and §B birth | Identifies the birth, but §E:99 limits `step` to `row` or a registered §D step. There is no independently scheduled step nonce at holder shutdown (§D:91). | Enum value, nonce convention and target rule | Reject |
| (b) Add reader tag `retire` with common fields, birth target and terminal disposition | §B:52 and §E:108,113 | Expresses both wait scopes and leaves the step grammar intact | Tenth tag, decoder and dispatch case | Reject. The existing tag already names the observed event. |
| (c) Let `seal` attest silent closure | `seal.receipt,prefix` | §E:110 identifies a receipt and prefix. Neither identifies the exiting TID, wait owner or status. The LV02 seal also precedes the required live bind (§D:86–87). | An unverifiable assertion unless new evidence is added | Reject |
| (d) Give `exit` a second exact field list for births without a scheduled step | Existing reader tag, common `subject`, §B birth digest and addendum-3 waits | Satisfies design:67–69 and §E:113 without inventing a STEP or weakening the result check for any scheduled child | One shorter wire form and a scoped replay rule. No new tag, field or enum value. | **Select** |

## 3. Decision

1. **Scope follows the joined birth and its registered work.** The holder requires a birth-targeted `exit` at orderly shutdown. The custody service must stay alive “across LV01, LV02 and the proposed bind” and requires its own record if it exits under coverage. Apply the same rule to a selector/thin client, `before`/`after`/`verify` client, verifier, exec shim, internal child or thread **when its registered birth has no scheduled workload step**. Exec-in-place continues the enrolled identity through its exec link. It does not itself create a second birth or terminal wait. F and scheduled Git step subjects retain result-targeted `exit`. The controller, reader and first helper are explicitly listed as bootstrap principals outside the owned cohort. (Design:34,36–42,52–59,67,222. Protocol:9–11,52,91. Round C task:164–181.)

2. **Classify from positive registration, never from a missing result.** The independent schedule “fixes actual interleaving, child/TID, step nonce and public image.” A lost result for a scheduled child remains a coverage failure even if a terminal wait exists. A row-level observation may have a `result` without creating a child-step exit obligation. The twin returns from its `step == "row"` branch before adding to `awaiting_exit`. (Protocol:80,91,99,107–108. Twin `prep_types.py:685–699,740–747`.)

3. **Keep the holder and service live through the completed bind.** On the successful P1 path the reader observes the holder’s orderly exit stop **after both bind appends, both peer reopens and recorded completion**. At shutdown, drain descendants while their actual parents can still inspect and reap them, including service children before service retirement and the service before orderly holder retirement. Handle interleaved sibling stops as observed. Each TID closes independently when its applicable originals are complete. An early holder death revokes pending rights. An unclassified exit refuses coverage even if its status is zero. (Protocol:87 “same live session,” 121,176 “synthetic bind and final teardown.” Design:53,59,91,129,173,292–293.)

4. **There are two durability cuts.** Fsync the classified exit-stop evidence while the tracee is stopped. Make one exit-only continuation with signal zero and preserve its actual return and errno. Fsync the terminal `exit` **after** the subsequent inspection and raw wait. The reader is both tracer and actual parent of the holder, so it retains the parent pair once. For custody, reopen the holder’s pair. For a joined non-leader, require the tracer’s own terminal inspection and consuming wait for that TID. “The group reap belongs only to the group.” This exit-only continuation spends no workload permission and requires no holder self-ACK. (Design:52–53,69,163,173,292–293. Protocol:108,113,119. Design record:717–722.)

## 4. Insertions

**`scripts/b4/g4/protocol.md`, §E, immediately after the addendum-3 note at line 113**

> **Exit of a birth without a scheduled step (addendum 4).** The reader has a second exact form of `exit`. Emit the common fields at §E:97 in order, followed immediately by `target:H, outcome, status` in that order. Omit both STEP keys. `target` equals `subject`, the §B digest of the independently registered compact birth object without LF. Compare its original, B, actual TID and joined enrollment. The registered role, schedule and observed history must establish that this birth owes no workload-step result. A missing, interrupted or unaccounted scheduled step cannot take this form. For a step exit the §E:108 field list, same-step result target and addendum-3 rule apply in full. Reject mixed forms, a second exit for the birth, or a concurrent outstanding held tuple for that birth.
>
> Before bind, copy `action,id,stimulus,stimulus_nonce` from the independently registered preparation action under which the birth was enrolled, using the reader genesis tuple for the holder. At orderly teardown following completed bind, copy those four fields from the verified reader bind original (`verify,LV02,admit-local` and its actual nonce). These fields attribute the observation and grant no action. The birth-targeted line carries `pd:null,allocation:null` as evidence against historical B. Replay retains the authenticated PD and bound phase. This teardown append cannot reopen admission, complete a one-sided bind or supply a public packet proof.
>
> Apply §E:113 terminal evidence and §E:108 outcome/status domains to this form. Fsync the classified raw exit-stop wait, event message and permitted inventory before the single zero-signal exit-only continuation. Record the continuation result. Append and fsync `exit` only after the applicable terminal inspection and consuming raw wait agree at the registered scope. Each appended line advances global `seq`, the reader’s sequence for this birth/TID, and the continuing reader cursor once, by its exact LF-inclusive bytes with their digest as the new predecessor. Across bind, global ordering includes the custody append while the reader cursor continues from the reader’s own last append.

**`docs/acceptance/b4/w3/g4-bind-design.md`, §3, after “Exit cut per birth” at line 69**

> At orderly shutdown after completed `campaign.bind`, the reader closes the holder’s joined birth with the birth-targeted §E `exit`. Apply that form also to the service and other enrolled births without a scheduled step when they exit under coverage. Keep each wait owner available through its children’s accounting, or establish actual adoption and reconcile the prior owner’s originals. Preserve sibling stops in observed order and retire each birth on its own completed evidence. Reconcile the owned enrollment inventory before claiming complete teardown. An unclassified exit or missing required original leaves coverage incomplete.

**`docs/acceptance/b4/w3/g4-bind-design-record.md`, new entry after the addendum-3 review ending at line 794**

> Addendum 4 proposes a second exact form of the reader’s `exit` for an enrolled birth without a scheduled step. Its target is the immutable §B birth reference. Both forms use the accepted per-TID or group terminal evidence. A bounded Round B-2 updates the Python twin before Round D. Cross-family review and owner disposition are pending.

## 5. Round C consequence and twin/reducer round

Round C retains its four files, `holder.c`, `reader.c`, `DELTA.md` and `PROJECTIONS.md` under `scripts/b4/g4/native/`. The J2 seven-member set recomputes to `ab96300f…` under design:245–251. (Round C task:65–82,127–133.)

| DELTA disposition | J2 functions and application | Governing clause |
|---|---|---|
| Reuse verbatim where applicable | `reader_terminal` for a registered leader pidfd and `reader_reap` for the bound terminal TID. Use the accepted `P_PID` inspection adaptation for a non-leader. | `reader.c:231–242`. Protocol:113. Design record:748. |
| Modify stop handling and append | `next_stop`, `reader_event`, `wait_record`, `bootstrap_record`, `reader_exit_only` and `drain_exit` use registered births and preserve both durability cuts. Adapt the fixed subject/helper exits in `trace_subject` and `finish_helper` to emit the selected form and actual status. | `reader.c:123–163,171–191,220–228,562–580,1362,1397–1410,1635–1671,1677–1698,2014–2039`. Design:69,292. |
| Modify owner accounting | `account_terminal` retains inspection and raw reap. `visit_owner_birth` reopens the registered owner original and checks `terminal_ref` and raw status. `reconcile_reader` applies the prior-owner check per registered group. | `holder.c:3302–3399,6806,6851–6899,6929–6943`. Design:173,293. Protocol:257–258. |

**PROJECTIONS.md line**
`reader | ptrace(GETEVENTMSG, CONT signal 0), waitid, wait4 | joined birth/TID | fsync exit-stop evidence, continue once, inspect and consume terminal wait | step exit targets result; birth exit targets subject | actual parent/adopter pair for group; tracer pair for non-leader | §E exit, P1, O04–O10, L01–L12, B09/B10`

Cite P1 and S12/S13 for the teardown cut (protocol:143–147,176,291–292). `_Static_assert` additions for this change: **none**. The shorter exit uses the existing encoder bound and nine-tag set. Retain the structural maximum for each actual frame as required by protocol:153 and task:242–245.

**Round B-2, before Round D.** Teach `_record` to accept exactly the two ordered `exit` shapes and apply the existing writer and status checks to both. Route the birth form in `transition` after binding validation and independently of `_at_stop`’s active-row requirement. Keep the inspection-only latch. Use `_ingest` for the registered birth comparison, TID and cursor checks. Compare the attribution tuple, schedule and scoped terminal originals independently. Reject a tombstone, a same-birth pending tuple or `awaiting_exit` entry, and any birth owing a scheduled step. On acceptance add one tombstone without consuming an `awaiting_exit` entry or crediting `completed`. Preserve phase, PD, seal, receipt and unrelated pending state. An abnormal or unexpectedly early exit retains its actual disposition and vetoes further admission. (Twin:267–294,306–329,551–552,559–592,673–701,740–759,795–812,830–835.)

**Bind has no universal closure or liveness test.** `_pair` requires “`s.pending is None and not s.awaiting_exit`,” the row evidence at seal, and the matching bind pair and peer reopens. It does not compare all registered births to `tombstones`. Preserve the closed exits owed by completed steps and independently check liveness of principals required to continue, including holder and custody. A tombstone’s absence cannot prove liveness. Complete owned-birth reconciliation belongs at final orderly teardown. B-2 vectors must distinguish a valid post-bind holder exit from a missing step result, duplicate exit, wrong birth or nonce, missing owner wait and attempted completion after a one-sided bind. (Protocol:80,84–87,226. Twin:631–669,685–701.)

## 6. Residual

**Coverage after the last observation.** A birth-targeted exit proves the disposition of one joined birth at the applicable wait scope. It cannot establish a product effect, sibling completion, death time between polls or a terminal event after tracer loss or detach. Preserve the last covered cursor and missing phase. “Veto at detection, no second resume” leaves the poll-to-resume interval open. A surviving native principal records detected loss. Reader death leaves the controller’s Round D loss record. Pre-genesis refusal remains exit 2 with no native journal line and a Round D controller packet. (Design:129,213,298–308. Protocol:89,109,121,237–248. Task:433–452,495–503.)

## 7. Protocol amendment required

“Approve a second exact form of the §E reader `exit` for an enrolled birth without a scheduled workload step, omitting STEP and targeting its immutable §B birth reference, with addendum-3 terminal evidence and accounting-only replay through orderly post-bind teardown.”

```text
ADDENDUM_A5_STATUS
HEAD=85eb36e4e52d5d9d321fc66d947ebe03bddbf5d3
files_written=0
quotes_checked=71
reducer_grep_exit=0
amendments=protocol §E birth-targeted exit form and accounting-only post-bind replay
ADDENDUM_A5_END

# B4 W3 · G4 reader binding · review r1 verdict on addendum 4 (verbatim, trailing spaces removed)

ADDENDUM_A5_REVIEW_R1
Decision: ACCEPTED
MUST: 0   SHOULD: 1

| Row | TRUE/FALSE | Evidence (file:line) | Note |
|---|---|---|---|
| BR-1 | TRUE | log:6011 (quote verbatim); protocol:108 (only `exit` = STEP, `target:H of result`); design:69 ("Apply the exit cut to each registered birth"); design:34 ("the holder included"); protocol:113 ("existing result target"); design:52–57 (service child of holder :53, F children of service :55–56); protocol:105 (holder writes `consume`) | Gap real; no accepted clause assigns the holder a workload step or closes a step-less birth. Quote is at the tail of the cited :6007–6011 range (line 6011). |
| BR-2 | TRUE | design:36–42 ("Bootstrap principals, not owned LV01 or LV02 processes": controller/reader/helper rows); design:54 ("exec-in-place … An arbitrary second shell invocation has no registration"); protocol:52 ("three bootstrap/holder principals") | Decision 1 names mandatory (holder) and conditional births. Substance TRUE; protocol range precision is SHOULD-1. |
| BR-3 | TRUE | protocol:80 ("already independently obtained originals, birth/source registrations"); protocol:91 ("independently registered schedule fixes … child/TID, step nonce"); addendum §4 ("registered role, schedule and observed history must establish that this birth owes no workload-step result"; "A missing, interrupted or unaccounted scheduled step cannot take this form"); B-2 "Reject … any birth owing a scheduled step" | Positive classification from the schedule (not from a missing result); a scheduled child's lost result cannot launder into the birth form. Twin today requires a `result` (prep_types.py:306–329, 685–699); B-2 adds the schedule comparison. |
| BR-4 | TRUE | protocol:97 (common fields), :99 (STEP `step,step_nonce` appended, "H references only a named nonsecret original"), :108 (exit step form); protocol:52 (birth ref "hashes the compact birth object **without LF**"); §F (exit absent from packet-proof list); §D:84–87, D14:226 (one-sided bind → no completion); §4 (attribution tuple copied only from registered preparation/bind originals) | Second exact form well-formed; no new tag/field/enum; `target`=subject is a named nonsecret birth original; replay is accounting-only. |
| BR-5 | TRUE | design:67 ((e) forbidden), :53 + protocol:176 ((g) impossible — final teardown); protocol:109 ((f) loss is for real losses, not orderly exit); twin `_record` :306–329 (two `exit` shapes are a bounded dispatch change) | (b) adds a tenth tag/enum (more surface) and is not materially safer; (d) enforces strict per-shape + mixed-form rejection. No cheaper compliant option omitted. |
| BR-6 | TRUE | design:53 ("Keep this service alive across LV01, LV02 and the proposed bind"; service child of holder), :173 (wait ownership), :129 (early holder death revokes); protocol:87 ("same live session"), :176 (final teardown), :291–292 (S12/S13); addendum 2 (reader unlinks ACK leaf before exit) | Decision 3 (children before parents; holder exit only after both binds + peer reopens) contradicts no accepted clause. |
| BR-7 | TRUE | design:292 (A-2), :52 (`clone(CLONE_PARENT\|SIGCHLD)` → reader real parent **and** tracer); protocol:108,113,119,257–258 (B09/B10) | Two durability cuts match A-2/addendum-3; no clause requires a `consume` for an exit-only continuation (`consume` :105 is held-record-scoped). |
| BR-8 | TRUE | J2 opened: parent.py:6351 (fork_exec), 7062 (reap_terminal), 7343 (wait_principal); reader.c:96–103 (reader_seize→r->helper), 123 (next_stop), 171 (reader_event), 220 (reader_exit_only), 231–242 (reader_terminal/reap), 562 (wait_record), 1362 (trace_subject), 1397–1410, 1635 (bootstrap_record), 1677 (drain_exit), 2014 (finish_helper); holder.c:3302 (account_terminal), 4015 (start_principal), 6806/6851–6899 (visit_owner_birth), 6929 (reconcile_reader), 7178–7185 (main); launcher.c:45–51 (`CLONE_PARENT\|17`); design:245–251 (D3(a) 7-member set, pin `ab96300f…`) | ~30 anchors opened; all resolve except the protocol range flagged in SHOULD-1. |
| BR-9 | TRUE | protocol:113 and design:69 anchors exist; record end :794 (`ADDENDUM_A4_REVIEW_R1_END`, final line); nine tags, :108 step-form field order, and all enums unchanged | Insertions are text-only amendment notes, presented as "second exact form," not a silent change. |
| BR-10 | TRUE | task:65–82,127–133 (four allowlist files), :164–181, :242–245, :433–452, :495–503; PROJECTIONS uses only ptrace/waitid/wait4 (all J2-used); "_Static_assert additions: none"; twin `_pair` :631–669 (no all-births closure) | Allowlist and layout consistent; B-2 scope bounded. Liveness is independently checked (protocol:97 "Check actual birth/liveness… on both sides of blocking work", §A L4), not merely asserted; no bind-time all-births check is correct since holder/service are alive at bind. |
| BR-11 | TRUE | §7 (exact amendment); §6 residual (post-last-observation window, tracer loss/detach, attempt 4/5/9 = task:433,444,495); status `amendments=` matches §7 | Honest and exact. |
| BR-12 | TRUE | ~84 lines (≤140); seven sections §1–§7; `files_written=0`; `HEAD=85eb36e4e52d5d9d321fc66d947ebe03bddbf5d3`; `reducer_grep_exit=0` | Matches the round-C HEAD string in the blocked log. |

SHOULD-1: Decision 1 parenthetical — "Protocol:12–14" is cited for "the controller, reader and first helper are explicitly listed as bootstrap principals outside the owned cohort". The explicit listing is at protocol :9–11 (Terminal controller :9, Independent reader :10, First helper :11); :12 is the holder row and :14 the coverage note, which support only the "outside the owned cohort" half. Change the cite to protocol :9–11 (or :9–14). Substance is already carried by design :36–42.

Unverified by reviewer (read-only): SHA-256 digests — the seven-member J2 set pin `ab96300f…` (confirmed textually at design:245–251 as the D3(a) set with 7 members, not re-hashed); the addendum's own binding digest; HEAD string equality confirmed textually against the blocked log, not re-hashed or checked against git. No build or execution performed.

ADDENDUM_A5_REVIEW_R1_END

# B4 W3 · G4 reader binding · addendum 5 (filed verbatim after review r1; two parent precision edits applied — SHOULD-1, SHOULD-2 — and whitespace-only lines emptied)

# G4 binding design — addendum 5: retiring the LV02 arm confirmation stop

Status: proposed (round A-6), awaiting cross-family review

## 1. Gap

“Emitting the marker in C would produce a journal the accepted reducer rejects. Resuming without it would violate P:77.” The parent’s reading of `confirm-arm` is **confirmed**. It ingests the reader’s `held` and spends the nonce, leaving `active` and `pending` unset. `_at_stop` requires an active row, compares the nonce to `active`, and requires a pending original for consumption. Ordinary `held` rejects `arm`. A subsequent request requires an unused nonce. The accepted test expressly requires `confirmed.pending` to be `None` while allowing a success packet. (Twin `prep_types.py:673–684,703–709,723–743,798–806,820–831`. Test `test_g4_protocol.py:598–611`. Protocol §E:104–107,123.)

**The LV01 precedent needs one correction.** The holder consumes the *genesis original* before the first workload. Its newborn stop is held “pending the joined birth.” Addendum 1 says “The 21-key stop ACK remains specific to a held stop” and requires the tracer to service the holder’s setup stops so it can reach `connect`. `_pair` ingests exactly `genesis,consume` and advances to checkpointed. It journals no §E `resume` targeting genesis. The LV01 packet takes `seq` and the LF-inclusive proof from the reader’s genesis after the checkpoint pair succeeds. (Design:52,63,77,139. Record:550–552,854. Protocol:84,103,106,129. Twin:482–496,522,631–638,645–647,655–670.)

The attempt-14 quotation and correction rulings are from the parent’s supplied text. The cited `E/` log and task were unavailable in this checkout. The design, record, protocol, twin and seven-member J2 set matched the supplied pins.

## 2. Options evaluated

| Option | J2/protocol primitive reused | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|
| (a) Retire an ordinary stop | `held → ACK → consume → resume → result` | Satisfies P:77 and §E:104–107,123 **if** a registered subject reaches an identified edge with an observable native return | Define that physical event, then extend pending-stop replay outside an active job | Reject for this campaign. No such row-arm event is specified. |
| (b) Treat `held` as confirmation alone | Existing `confirm-arm` and §F packet | Breaches §E:104, “One independently observed, still-stopped tuple.” The packet proves the bytes. | Redefines `held` | Reject |
| (c) Resume without consumption | Tracer continuation | Breaches P:77 and §E:123, “Holder fsyncs its one-use marker before any tracer continuation.” | Exception to the release rule | Reject |
| (d) Withdraw the optional LV02 arm | §D verified predecessor, ordinary `admit-local` registration, §F refusal | Preserves the checkpoint and release rules. Requires an explicit campaign restriction on §A:5, §D:89 and §F:129. | One refused action/row combination, no new wire value | **Adopt** |
| (h) Consume and resume without §E `resume`/`result` | LV01 `genesis,consume` checkpoint pair (`_pair` :522/:631–670) | Breaches §E:104–108: the pair retire is unique to the `genesis` tag (§D :84); a `held` arm is governed by §E:104–108, §D :91 and P:77 | A second checkpoint pair on a `held` | Reject |

## 3. Decision

1. **No registered birth or edge qualifies for LV02 arm in this campaign.** The test copies the row-before stop of TID 13, the holder, retaining `phase="entry", syscall=3` and relabelling its edge `prep.arm`. The decoder requires that exact edge for `held(action="arm")`. The holder’s birth join cannot recur. A stopped holder TID cannot itself execute the fsync that would release it. Nothing registers another holder writer for that cut. (Test:46–52,123–130,156–165,598–604. Twin:314–321. Design:52,139. P:90.)
2. **The custody service is traceable, but there is no specified pre-admission operation to stop.** The service is the holder’s followed child and must stay alive. Its F children belong to scheduled jobs. The schedule fixes “actual interleaving, child/TID, step nonce and public image” at **protocol:91**. Design:91 concerns lane selection. Neither schedules a custody syscall for row-arm. `custody.view` covers actual view/lease operations before private CLI release. A signal, interrupt or arbitrary syscall supplies neither that registration nor the native scalar return required by §E:107. J2’s `reader_interrupt` targets the seized bootstrap helper. (Design:53,56–59,91,99,144–146. Protocol:89,91,99,107. P:81,90,92. J2 `reader.c:106–110`.)
3. **Refuse before creating a stop.** For an otherwise valid `arm LV02 admit-local` invocation in the continuing session, return `packet_binding`, exit 2, at action selection. There is no confirmation to consume, resume or close, and no success packet before or after that cut. Preserve verified LV01 and its journal position. Only the independently registered `admit-local` request can set the active row. An already latched loss retains `inspection_only`. (Protocol:70,76,80,85–86,93,125,129–131. Twin:754–759,813–829.)

## 4. Insertions

**`scripts/b4/g4/protocol.md`, §D after :89**

> **LV02 arm in this campaign (addendum 5).** The optional LV02 arm described in §A, §D and §F is withdrawn. Do not register or solicit a row-arm stop. In a continuing eligible session, refuse `arm LV02 admit-local` at action selection with `{"schema_version":1,"status":"refused","reason":"packet_binding"}` followed by one LF, exit 2. Emit no journal original or success proof and spend no nonce. Preserve the existing loss veto. Verified LV01 is the predecessor for the separately registered `admit-local` request. Its `before`, `after` and `verify` use the same persistent reader.

**`scripts/b4/g4/protocol.md`, §F after :129 (anchor note)**

> **LV02 arm packet (addendum 5).** No success packet is produced for `arm LV02 admit-local` in this campaign; the §D refusal applies before any held row-arm record exists.

**`docs/acceptance/b4/w3/g4-bind-design.md`, §6 note after the action table ending at :142**

> **Campaign arm selection (addendum 5).** Arm once at LV01. Carry the verified checkpoint into LV02 and require the registered `admit-local` request before workload admission. An LV02 arm takes the protocol §D refusal before any stop or helper creation.

**`docs/acceptance/b4/w3/g4-bind-design-record.md`, new addendum entry after the addendum-4 summary ending at :220**

> Addendum 5 withdraws the optional LV02 arm for this campaign. The accepted row-arm specimen supplies no registered physical event at which an independent holder can consume the stopped tuple. The ordinary P:77 release rule applies in full to every admitted held stop.

**Round B-2 scope sentence for that new entry, extending the filed instruction at record:910**

> Before Round D, remove successful `confirm-arm` replay and LV02 arm proof generation and acceptance, replace the confirmation-only test with refusal and state-preservation vectors, and retain the addendum-4 exit routes and liveness checks.

## 5. Round C consequence and twin/reducer round

**J2 has no function that resumes the holder’s first instruction after holder consumption.** Its holder is the reader’s parent. `clean_exec` calls `bootstrap_step` on the joined **payload** initial stop. That call records `resume`, purpose `setup`, with the stop reference, target TID, ptrace request, timing, return and errno, without a consumption reference. The measured consume-gated release occurs later at the payload’s close entry. `continue_subject` requires the durable consume and calls `subject_resume` with purpose `release_close`. (Design:28,65. J2 `reader.c:698–715,781–812,1292–1304,1386–1391,1586–1615,2060–2066,2154–2164`.)

**Native disposition.** No J2 function is copied or modified for a positive LV02 confirmation. `next_stop` collects a kernel notification, `wait_record` appends a wait already obtained, and `bootstrap_record` records bootstrap evidence. `drain_exit` and `finish_helper` apply to terminal handling. None produces the missing row-arm event. Round C documents the refusal in `DELTA.md` and `PROJECTIONS.md` within the existing four-file allowlist. The public caller uses §F’s existing refusal encoder. `_Static_assert` additions for this change: **none**. (J2 `reader.c:123–163,562–580,1635–1671,1677–1698,2014–2039`. Protocol:113–117,131,157. Record:897–912.)

**PROJECTIONS.md line**

`G4 arm LV02 admit-local | refuse at action selection | packet_binding, exit 2 | no registered stop, ACK, consume, ptrace continuation, journal append or success proof | §D:89, §E:104–107,123, §F:129–131 | P1, O03–O10, L01–L12`

**Reviewed twin change.** Remove the successful `transition("confirm-arm")` branch. After the existing inspection and binding checks, the unsupported event returns the input state and `Reason.BINDING`. Reject the withdrawn arm/row combination in `_record("held")` and the public `success` validator. Restrict `public_packet`’s arm proof source to genesis so `check_packet` also rejects the old proof. Keep `_at_stop`’s active-row, pending-stop and nonce checks. No synthetic `result` or `exit` is owed. (Twin:314–325,367–370,482–509,673–706,723–747,754–755,795–806,830–835.)

Replace test:598–611 with vectors for first and repeated refusal on the old specimen, identical full state including `used`, cursors and tip, rejection of its public success bytes, and the exact §F refusal. Show a fresh registered `admit-local` still succeeds after refusal, LV01 genesis still yields its packet, and latched loss still vetoes both confirmation and admission. Preserve P1’s continuous two-row path and addendum 4’s two terminal forms. (Protocol:84–87,125,129–131,180,233–252. Record:910–912.)

## 6. Residual

**Continuity between verified LV01 and LV02 admission.** The refusal observes no new kernel event. A holder or custody service can die, or coverage can lapse, after verification. Check registered handles, tracer relation, cursor, loss and deadline at the next request and across blocking work. Veto at detection and preserve the last covered prefix. Apply the surviving-principal loss rule, Round D controller accounting on reader death, and the existing pre-genesis exit-2/no-native-record ruling. A tombstone’s absence does not establish liveness. The poll-to-resume interval at admitted stops remains unproved. (Design:99,131,304–310. Protocol:97,109,123–125. Record:912–916.)

## 7. Protocol amendment required

“Approve withdrawal of `arm LV02 admit-local` for this campaign. Refuse it with `packet_binding` before creating a stop or emitting a proof, and carry verified LV01 directly to the independently registered LV02 admission request.”

```text
ADDENDUM_A6_STATUS
HEAD=4e3c0a5be12af11964fe3c6b8631027bc54de88b
files_written=0
quotes_checked=73
reducer_grep_exit=0
amendments=campaign withdrawal of optional LV02 arm under protocol §§A/D/F and matching Round B-2 replay and packet restrictions
ADDENDUM_A6_END

# B4 W3 · G4 reader binding · review r1 verdict on addendum 5 (verbatim, trailing spaces removed)

ADDENDUM_A6_REVIEW_R1
Decision: ACCEPTED
MUST: 0   SHOULD: 2
| Row | TRUE/FALSE | Evidence (file:line) | Note |
| BR-1 | TRUE | prep_types.py:674 (active required), :677 (consumption before resume), :706 (`held` refuses `action=="arm"`), :723 (pending original), :798–806 (`confirm-arm` spends nonce, leaves active/pending unset), :822 (unused nonce); test_g4_protocol.py:598–611 (:609 `assertIsNone(confirmed.pending)`, :610 success packet); protocol.md:104,123; w2-protocol.md:77 | Gap stated exactly; no accepted clause supports "confirmation only" — §F:129 names "held row-arm confirmation" but §E:104 defines held as a still-stopped tuple subject to P:77/§E:123/§D:91. Contradiction is real. |
| BR-2 | TRUE | prep_types.py:319–320 (`held(action=="arm")` ⇒ id LV02, step row, edge prep.arm); g4-bind-design.md:139 ("A second bootstrap refuses"); test_g4_protocol.py:46–52 (holder=birth(13)), :123–130 (phase entry, syscall 3), :156–165, :598–604 (relabel edge prep.arm) | Decoder accepts the relabelled specimen, but no physical second prep.arm edge can recur; test is a fiction. |
| BR-3 | TRUE | g4-bind-design.md:53 (custody = followed child, reader tracer, holder real parent), :91 (lane selection), :144–146 (edge list / stop sampling); protocol.md:89,91,99,107; w2-protocol.md:81 (lifecycle events have no syscall number), :90 (prep.arm "no implementation"), :92 (custody.view = view/lease); reader.c:106–110 (`reader_interrupt` targets seized helper) | Option (a) ungroundable without a new registration and a new edge enum value. |
| BR-4 | TRUE | protocol.md:104 (b breach), w2-protocol.md:77 + protocol.md:123 (c breach) | (h) not compliant: the `genesis` checkpoint-pair retire (ARROWS `genesis,consume`, prep_types.py:522) is unique to the `genesis` tag; a `held` arm is governed by §E:104–108/§D:91/P:77/§E:123. (e) is a heavier amendment than (d); (f) contradicts §F:129; (g) ≡ (d). No compliant cheaper option hidden ⇒ presentation gap only (SHOULD-1). |
| BR-5 | TRUE | protocol.md:76 (GATES), :129–131; prep_types.py:12 (`Reason.BINDING="packet_binding"`), :820–822; observe.py:74 (action grammar), :81 (`reader_required` stub), :250 (`packet_binding` for pd/row mismatch) | `packet_binding` is the exact closed reason for an inadmissible action/row (F01–F10, O01–O10 all use it). `owner_decision_required`/`owner_acceptance_required` are decision-record reasons at bind, not action withdrawal. |
| BR-6 | TRUE | protocol.md:85–86 (verified LV01 predecessor); prep_types.py:813–829 (only registered request sets active), :754–759 (inspection_only latch); record:807,916 (pre-genesis refusal exit 2, no native record, Round D controller packet) | No clause requires a durable refusal record for this refusal. |
| BR-7 | TRUE | prep_types.py:482–496 (`seq`/`proof` from genesis), :522 (ARROWS checkpoint = genesis,consume), :631–670 (ingests exactly first+second, no §E resume); g4-bind-design.md:52,63,77,139; record:550–552,854; reader.c:698–715 (`resume_data` setup resume, no consume ref), :781–812, :1292–1304 (release_close consume-gated) | LV01 correction accurate. |
| BR-8 | TRUE | All §1–§6 cites opened and resolve (protocol :5,70,76,80,84–87,89,91,93,97,99,103–108,113,115,117,121–125,129–131,157,180,233–252; design :28,52,53,56–59,63,77,91,99,131,139,142,144–146,304–310; record :175–222,550–552,807,854,897–916; twin :306,314–325,367–370,482–509,522,631–747,750–835; test :46–52,123–130,156–165,598–611; w2 :77,81,90,92; observe.py :74,81,250; reader.c all listed ranges) | ~48 anchors independently opened; none unresolved. |
| BR-9 | TRUE | protocol.md:89 (anchor after), g4-bind-design.md:142 (table end), record:220 (Filing bullet, end of addendum-4 summary); protocol.md:131 + prep_types.py `REFUSED`/`encode` (refusal packet + one LF, exit 2 matches exactly) | Insertions add text only, no rewording. §D note names §A and §F, so not self-contradictory; §F:129 still reads operative ⇒ SHOULD-2. |
| BR-10 | TRUE | reader.c ranges cited only, none copied/modified; prep_types.py:314–325,367–370,482–509,673–747,795–806,830–835; test:598–611 | Round B-2 scope bounded and sufficient; `_at_stop` active-row/pending/nonce checks untouched (held-arm already refused there at :706). |
| BR-11 | TRUE | g4-bind-design.md:99 (repeat after blocking work), :131 (loss veto); record:912 ("a tombstone's absence cannot prove liveness"), :916 (poll-to-resume interval open) | Residual honest. |
| BR-12 | TRUE | §7 sentence + status `amendments=` line; no new tag/field/enum | Campaign withdrawal of an optional transition = protocol amendment. |
| BR-13 | TRUE | 75 lines (≤140); seven sections; `files_written=0`, `HEAD=4e3c0a5be12af11964fe3c6b8631027bc54de88b`, `reducer_grep_exit=0`, `quotes_checked=73` (≥60) | `grep -c confirm-arm` over prep_types.py is 1 → exit 0, consistent. |
SHOULD-1: §2 options table — add an explicit "(h) holder consumes + reader resumes without §E resume/result" row and reject it with the clause that the `genesis` checkpoint-pair retire (prep_types.py:522, ARROWS) is unique to the `genesis` tag and §E:104–108 govern a `held` arm. Presentation gap only; (h) is not a compliant option, so no MUST.
SHOULD-2: §4 insertions — add a one-line anchor note at protocol §F:129 (beside "held row-arm confirmation for LV02 arm") recording the withdrawal, so the packet-production section itself states the refusal. The §D note names §A/§F so the text is not self-contradictory; this is a precision/consistency gap, not a MUST.
Unverified by reviewer (read-only): `E/b4-w3-g4-impl-c-attempt14-blocked.log` and `E/b4-w3-g4-impl-c-task.md` (Correction record: attempt 4/5/9 rulings) — not present in this checkout; the attempt-9 "pre-genesis refusal, exit 2, no native record" ruling is corroborated in-file at record:807 and :916.
ADDENDUM_A6_REVIEW_R1_END

# B4 W3 · G4 reader binding · review r1 verdict on addendum 6 (verbatim, trailing spaces removed)

# B4 W3 · G4 reader binding · Addendum 6 (A-7) r1 — cross-family review

BR-1: TRUE — w1-contract.md:38–46; lane.py:175,181; prep_types.py:786; test_g4_protocol.py:38; b4-provision.rs:338–360 — no authorized input fixes the deployment v1 manifest's top-level member set, entry-array location, or entry member names (fixture is explicitly synthetic, the "independent full PM parser" does not exist).

BR-2: TRUE — w1-contract.md:38–46; addendum §2 dec 2, §4 grammar rows 1–6 — `schema_version` plus five top-level section objects satisfies C:38's "closed sections," `cohort_release` is a defensible spelling of "cohort and release," and no line forbids a section being a top-level object.

BR-3: TRUE — w1-contract.md:40–46; addendum §4 grammar table — every C:40–46 inventory item is named (identity 24, admission 26, observation 12, cohort_release 18, campaign 23 incl. the 5 digests/2 commits/build+source hashes); R/DB/BIND correctly relocate to `entries[]` per C:38's "indexed preparation entries," and `campaign_root` is borrowed from lane.py:181, not forbidden.

BR-4: TRUE — record:599; protocol:34; design:77; lane.py:181,195 — `campaign.entries[]` (index, root, db, installation_id, database_id, bind, receipt_issuer, receipt_source, a_e) carries every decision-3 field; `ancestors` is sourced from the kernel walk + checkpointed inventory, and the fixture grammar is untouched.

BR-5: TRUE — protocol:32; prep_types.py:792; test_g4_protocol.py:106; addendum §4 — the `[lo,hi)`-from-`{`-to-after-`}` rule is deterministic, equals `manifest[lo:hi]` the validator hashes, matches the test's `(MANIFEST.index(b'{"index"'), MANIFEST.index(b']'))`, and byte offsets are defined for multibyte UTF-8 and braces inside strings.

BR-6: TRUE — protocol:26–48,56,30,31; addendum §4 B-mapping table — exactly 23 rows for the 23 keys `:26–:48`; sources match :56 (PM, index, root, boot, births, cursor), :30 (`manifest_version`←`schema_version`), :31 (index spelling/uniqueness), and `campaign`←`campaign.id`.

BR-7: TRUE — addendum §3 table, §4 intro, §5, Round C projection "Entry selection" — the text supports the lighter reading: Provisioning validates the typed inventories, the holder "checks their envelopes and structurally traverses PM-only values" and "checks version, sections, campaign and entry shapes," i.e. envelope + PM-cover for the four non-campaign sections, implementable on already-read bytes with no new syscall.

BR-8: TRUE — lane.py:151–200; custody.py:770; addendum §2 dec 3 — `mode` nested under `campaign` with `fixture`/`real`; `observer_argv` passes manifest+index with no range; nothing requires the deployment grammar to be a superset of the fixture grammar, so lane.py's "Never parse a deployment PM here" stays.

BR-9: TRUE — b4-provision.rs:338–360,399–413; addendum §2 dec 5 — `Mapping.entries` is the proposal/acceptance mapping (eligible/terms/grant/request_key/receipt_sha256), `Operands.manifest` is a `Blob`, and G4 only consumes the frozen original.

BR-10: TRUE — protocol:84,135; addendum §5, §6 — `packet_binding` (bad B/entry) and `reader_coverage_required` (missing cursor/original) are the closed reasons already assigned at :84; no new reason/tag/field/enum appears.

BR-11: FALSE — prep_types.py:779–793; addendum §6 — the signature keeps the validator verbatim, but the vector list pins only the top-level closed set (vector 2) and the octet rule, leaving the entry/section closed sets, duplicate-key, BOM, and nested-entry cases unpinned.

BR-12: TRUE — addendum §4 insertions, §7, §2 dec 6 — all insertions target protocol/design/record, not w1-contract.md, and the grammar is a JSON elaboration of C:38–46, so no contract amendment is required.

BR-13: TRUE — record:593–601; addendum §5, §7 + Round C PROJECTIONS — §7 honestly defers Round B-2/C/provisioning and asserts no real PM/checkpoint/workload authorization, and all four projection rows use only primitives authorized by decisions 1–4.

BR-14: FALSE — addendum lines 12, 51, 87; status block — 137 lines and a correct `ADDENDUM_A7` block (quotes_checked=15, files_written=0, HEAD=7a68a7…), but three lines exceed 400 characters (12, 51, 87), violating the form's line-length limit.

MUST: 2   SHOULD: 0

1. (BR-11) §6's vector table has only one closed-set vector ("Unknown top-level member"). Replace it by appending these rows so the per-object closed sets, key uniqueness, BOM and direct-element nesting are pinned:
   `| Unknown member in a \`campaign\`, \`identity\`, \`admission\`, \`observation\`, \`cohort_release\` or \`campaign.entries[]\` object | \`packet_binding\`, after the otherwise-valid top-level/campaign/entry shapes pass. |`
   `| Duplicate key inside any object | \`packet_binding\` (member names unique after decoding at every depth). |`
   `| UTF-8 BOM at byte 0 | \`packet_binding\`. |`
   `| Entry object nested one level deeper (not a direct element of \`campaign.entries\`) | \`packet_binding\`. |`

2. (BR-14) Rewrap the three over-length lines to ≤400 chars, preserving wording:
   - Line 12: split the trailing citations to an indented continuation line after "…with no entry-range argument."
   - Line 51: break into two `>` lines at "…index parsed from the same object. / > Hash original bytes `[lo,hi)`, including both braces…".
   - Line 87: break into two `>` lines at "…field mapping were unspecified. / > This read-only A-7 design submits…".

Decision: WITHHELD

anchors_opened=20

# B4 W3 · G4 reader binding · addendum 6 (filed verbatim after review r2; the two review-r1 MUST edits applied — four §6 vector rows and three rewrapped lines — and whitespace-only lines emptied)

# B4 W3 · G4 reader binding · Addendum 6 (A-7) · Version-1 campaign manifest and entry-to-B mapping

## 1. Gap confirmed

None of the authorized inputs fixes the deployment manifest’s top-level JSON member set, the path to its preparation entry array, or the names of the entry members needed to recover B independently.

## 2. Decisions

1. Addendum 1 requires the holder to recover B from registered originals. Protocol §B defines the values to compare and the octets to hash. Manifest identity and working-root ancestry require independent opened-object observations in addition to the PM bytes. `docs/acceptance/b4/w3/g4-bind-design-record.md:597–599`, `scripts/b4/g4/protocol.md:26–56`
2. C:38 requires a fixed schema, and C:40–46 names five mandatory sections. “cohort and release” is one section. Adopt the five JSON objects below, with a single campaign ID and one indexed array at `campaign.entries`. `docs/acceptance/b4/w1-contract.md:38–46`
3. The deployment grammar need not be a superset of the fixture grammar. The fixture explicitly says “Never parse a deployment PM here.” Keep that rule. Deployment nests `mode` under `campaign`; a real campaign uses `"real"`. Neither the fixture’s scalar top-level `campaign` nor its integer `port` is a deployment operand. `scripts/b4/lane.py:151–200`, `docs/acceptance/b4/w1-contract.md:42`
4. The twin expects independently enumerated indices and byte bounds. The test actually supplies `(7,)` and finds delimiters in a one-entry sample. No authorized input supplies the independent deployment parser. The observer signature supplies a manifest and index, with no entry-range argument.
   `scripts/b4/g4/prep_types.py:779–793`, `scripts/b4/tests/test_g4_protocol.py:38,105–107`, `scripts/b4/custody.py:770`
5. Provisioning owns the first real PM. The Rust `Mapping.entries` belongs to the proposal/acceptance mapping and includes eligibility, grant and receipt data. `Mapping.pm` links that record to the earlier PM; `Operands.manifest` is a separate `Blob`. G4 consumes the frozen original. `crates/foundry/examples/b4-provision.rs:323–360,399–413`, `docs/acceptance/b4/w3/g4-bind-design.md:77,93`
6. No authorized line conflicts with this grammar. C:38 says “Before LV01 freeze the exact nonsecret R/manifest.json bytes with SHA-256 PM and the following closed sections.” The insertion supplies the JSON spelling for that requirement. Root protections and the listener boundary still apply. `docs/acceptance/b4/w1-contract.md:17,21,38–46`

## 3. Grammar

The protocol insertion in §4 is the filing text. Its tables distinguish three obligations.

| Obligation | Version-1 rule |
|---|---|
| Provisioning | Emit all five sections and their required inventories, validate the C:38–46 typed values, and freeze the exact nonsecret file before LV01. Private references remain references. |
| Holder parsing | Validate the closed member sets, JSON structure and unique keys. Interpret the version, campaign ID, mode, roots and entry projections. Use only the selected entry for operand or path resolution. |
| PM coverage | Hash every original byte. Consume the remaining section values structurally without using their contents to form B or opening the resources they name. |

## 4. Insertions

**`scripts/b4/g4/protocol.md` — after :48**, before the `manifest_identity` paragraph.

> **Version-1 campaign manifest.** Read the registered original at the pinned campaign root’s `manifest.json`. It is one UTF-8 JSON object. Member names are unique after JSON decoding at every depth. Member order is free. Accept JSON whitespace and either presence or absence of a final LF. Hash the entire opened file as received, including all whitespace. Reject extra JSON values.
>
> The table gives exact, case-sensitive direct member sets. Continuation rows extend the same set. Every listed member is required; unknown members refuse. The five section members are objects. C:42–46 supplies the required typed inventories in section order. Provisioning validates those inventories before freeze. The holder checks their envelopes and structurally traverses PM-only values.
>
> | Object | Required direct members | Interpretation |
> |---|---|---|
> | manifest | `schema_version campaign identity admission observation cohort_release` | `schema_version` is the JSON integer token `1`. `cohort_release` is the single C:46 section. |
> | `campaign` | `id mode campaign_root evidence_root entries` | `id` is the single campaign ID string, with B type `ID` and spelling `[A-Za-z0-9._-]{1,128}`. `mode` is the string `fixture` or `real`. The two roots are canonical absolute path strings. `entries` is a nonempty array of objects. |
> | `campaign` continued | `design_commit controller_commit contract_digest register_digest review_digest design_digest amendment_digest build_hashes source_hashes receipt_ids host_id boot_id clock_id artifact_root session_root claim_root` | Remaining C:42 inventory, PM-only for B. Build/source pins cover F, PROVISION and wrapper. The entry array carries the indexed working R, DB and BIND. |
> | `identity` | `connector s repo_id source_origin organization provider rk generation source_revision instance_revision bootstrap_manifest owner_actor hs_role hs_scopes sid service_revision credential_revision lease service_expiry observed owner_session service_file hs decision_token terms` | C:43 inventory. The indexed I and D_ID reside in the entries. The five private references are paths. |
> | `admission` | `o life issue k_config k_service k_query k_pack k_select k_task k_produce k_human task_repo qual_pack base_pin tree_pin lock_pin member_pins pack img task_sha snapshot_sha admission_location admission_selector receipt_location receipt_selector approval_revision selection_revision` | C:44 precommitted inventory, PM-only. |
> | `observation` | `clock_origin build_pin syscall_descriptor_mapping ack_ceilings aggregate_headroom barrier_hash verifier_hash event_schema evidence_allowlist bind_rules handle_rules release_sources` | C:45 precommitted inventory, PM-only. |
> | `cohort_release` | `from to source_filter repo_filter pack_filter absent_operation_key release_url release_tag release_asset asset staged installed signed_object_refs public_trust_refs index_pins package_pins tool_pins qual_id` | C:46 inventory, PM-only. Its Track-Q-only pins use the C:46 `available` or `unavailable` tagged record. |
> | `campaign.entries[]` | `index root db installation_id database_id bind receipt_issuer receipt_source a_e` | Exact entry object. `index` is an integer. All eight other values are JSON strings with the types and comparisons below. |
>
> `campaign.id` replaces the fixture’s scalar `campaign` because `campaign` names a section. `campaign_root` locates the shared PM; entry `root` selects the row’s working R. `evidence_root` names E. The indexed fields have one authoritative spelling across sections. Campaign is inherited by every entry. Ancestor inventories and their hashes come from independent registrations.
>
> `index` is a literal unsigned decimal uint32, `0` or `[1-9][0-9]*`, at most 4294967295. Apply the same spelling to the ASCII CLI selector. Enumerate the entire array before selection succeeds. Require distinct index, R, DB, I, D_ID, BIND and receipt source across entries. Preserve `receipt_issuer` independently; one issuer may serve multiple distinct sources.
>
> Use entry `bind` for the complete B string in place of fixture `port`, and `a_e` for the B evidence path in place of fixture `allocation_evidence`. Validate all entry projections as data. Require anchored, allowlisted canonical paths, `db` exactly `root/product.sqlite`, and `a_e` exactly `E/allocations/` followed by the canonical index. E is disjoint from the campaign root and each working root.
>
> Parse the original bytes with JSON nesting and string/escape recognition. At each direct element of `campaign.entries`, retain the byte offset `lo` of its opening `{` and `hi` immediately after its matching `}`. Associate that interval with the index parsed from the same object.
> Hash original bytes `[lo,hi)`, including both braces and all internal whitespace. Exclude array separators and external whitespace.
>
> Offsets are byte positions even after multibyte UTF-8. Neither a controller range, delimiter search nor serialization of a decoded object establishes this interval. Match the registered index exactly once. In the table, `e` denotes that selected object. Compare the complete locally formed B to the independently retained reader B, byte for byte including LF.
>
> | B key | Source | Holder comparison |
> |---|---|---|
> | `schema_version` | B schema constant | Emit integer `1` and compare with reader B. |
> | `campaign` | `campaign.id` | Compare the literal ID with the independent campaign checkpoint. |
> | `pm` | Computed over the whole opened PM | SHA-256 must equal the registered digest and reader checkpoint PM. Include any final LF. |
> | `manifest_identity` | Kernel metadata on the no-follow open and retained chain | Match checkpoint device, inode, mount, uid, permission bits, single link and ordered ancestor pin. Require the registered regular file. |
> | `manifest_version` | Top-level `schema_version` | Require integer `1`; match the checkpointed manifest version. |
> | `index` | `e.index` | Match the canonical registered selector after full enumeration and uniqueness checks. |
> | `entry` | Computed over `e`’s original object octets | Compare SHA-256 of the locally located interval to the independent selected-entry pin. Retain the interval under PM. |
> | `root` | `e.root` | Compare the canonical working R with the independent registration and the root actually opened. |
> | `ancestors` | Kernel walk of working R and checkpointed ordered inventory | Compare each no-follow component through R inclusive, and match the hash of the retained inventory bytes. This is the working-root chain. |
> | `boot` | Kernel boot identity | Match the full ID to the frozen boot component, controller registration and B. |
> | `controller` | Controller launch/image original, kernel task metadata and retained live handle | Match the complete controller leader birth, including boot, namespace, IDs, start, handle and image. |
> | `reader` | Controller’s independently pinned reader, launch/image original and live task/handle registration | Match the complete reader leader birth on the same boot. |
> | `holder` | Reader’s held birth-join original, holder’s own task observations and registered handle/image | Match the complete holder leader birth acquired before first resume. Require three distinct leaders. |
> | `cursor` | Registered independent reader stream and pre-append checkpoint | Match writer source, zero sequence, byte length and loss, and SHA-256 of empty bytes as predecessor. |
> | `db` | `e.db` and independent root-relative resolution | Match the registered DB and exactly `R/product.sqlite` under the selected working R. |
> | `installation_id` | `e.installation_id` | Require B `ID`; compare the selected I to registration. |
> | `database_id` | `e.database_id` | Require B `ID`; compare the selected D_ID to registration. |
> | `bind` | `e.bind` | Compare the full registered string as data. Require `127.0.0.1:` and canonical decimal port 1–65535 excluding 17723. |
> | `receipt_issuer` | `e.receipt_issuer` | Require B `ID`; compare the designated issuing authority to registration. |
> | `receipt_source` | `e.receipt_source` | Require B `ID`; compare the designated original issuance source to registration. |
> | `a_e` | `e.a_e`, `campaign.evidence_root`, independent E registration and selected index | Match E to the independent root; derive `E/allocations/<canonical index>` and compare the entire path with the entry and registration. |
> | `pd` | Preparation-state constant | Emit JSON `null`, including in the historical B retained after binding. |
> | `allocation` | Original absent claim/allocation | Require absence and emit JSON `null`. The evidence path supplies no allocation. |

**`docs/acceptance/b4/w3/g4-bind-design.md` — after :77.**

> Recover the selected public entry from `campaign.entries` in the registered version-1 PM under protocol §B. The holder independently enumerates indices, locates the selected object’s original byte interval and compares its projection with registration. It verifies manifest identity, root ancestry, births and the initial cursor from their registered originals before acknowledging reader genesis.

**`docs/acceptance/b4/w3/g4-bind-design-record.md` — Addendum 6, decision paragraph.**

> Round C attempt 16 stopped before editing because Addendum 1 decision 3 required independent entry recovery and the deployment array path and field mapping were unspecified.
> This read-only A-7 design submits the version-1 grammar and entry-to-B mapping for cross-family review and owner decision. Approval freezes the JSON shape of a W1 artifact without changing the W1 contract text. A veto stops Round C.

**Round C PROJECTIONS — at `clean → checkpointed / checkpoint`, protocol :84.**

> | Projection | Existing primitive and original | Required comparison before transition |
> |---|---|---|
> | Registered PM open | Fixed operand and separate checkpoint; component-relative no-follow `openat`, `fstat`, fd mount ID, bounded `read`, `close` | Verify ordered chain and leaf identity against checkpoint; read the complete original within bound and match whole-file PM. |
> | Entry selection | In-memory JSON byte traversal and SHA-256 of the retained slice | Check version, sections, campaign and entry shapes, all indices and distinct fields; match the unique registered index and original entry digest. |
> | Public operands | Registered roots, component walk and parsed projection | Match campaign root and E; verify selected R and ancestors, root-relative DB, I, D_ID, BIND, issuer, source and derived `a_e`. |
> | Complete B | Existing kernel, launch, held-join and writer originals; canonical encoding and SHA-256 | Compare births and pre-append cursor; compare both complete LF-inclusive B originals and `b`. Preserve genesis/consume and the empty ticket baseline. |

**Round B-2 — binding scope sentence at the checkpoint context producer, `scripts/b4/g4/prep_types.py:779–793`.**

> Round B-2 shall add `parse_campaign_manifest_v1(raw, selected_index)` to `scripts/b4/g4/prep_types.py`, derive the checkpoint context and public projection from its result, replace the abbreviated test manifest with a conformant synthetic original, and cover the vectors in §6 while preserving the validator checks at :781–792 verbatim.

## 5. Round C consequence

The four projection rows use the bounded reads, no-follow identity walk, original comparisons and digest operations already authorized by `docs/acceptance/b4/w3/g4-bind-design-record.md:593–601`. JSON traversal and interval selection operate on bytes already read. No new syscall, channel, tag or `_Static_assert` is required.

A missing independent checkpoint yields `reader_coverage_required`. A malformed PM, changed identity or bytes, invalid selection, or mismatched manifest operand yields `packet_binding`. Refuse in `clean` before a permit or workload. Preserve the existing checkpoint transition and durable ordering. `scripts/b4/g4/protocol.md:58,84`, `docs/acceptance/b4/w3/g4-bind-design.md:77,93`

## 6. Round B-2 scope

The parser takes original `bytes` and the validated uint32 selector. Return manifest version, campaign ID, mode, campaign root, evidence root, the selected typed entry, `indices` as a tuple in array order, and `entry_bounds` as `(lo, hi)` into those same bytes. The caller passes the original `manifest`, `indices` and `entry_bounds` to the unchanged validator. Keep the fixture parser independent.

| Vector | Expected result |
|---|---|
| Conformant multi-entry PM, selected entry second | Recover its fields, all indices in source order and exact byte bounds. Include a multibyte character before the entry and a brace inside a JSON string to exercise byte counting and nesting. |
| Unknown top-level member | `packet_binding`, including when all required members are present. |
| Duplicate index | `packet_binding`, including a duplicate among unselected entries. |
| Selected index absent | `packet_binding` after full enumeration. |
| Wrong version | `packet_binding`; also reject `true` and `1.0` in place of integer `1`. |
| Whitespace immediately before and after the entry’s closing brace | Include the interior whitespace in `entry`; exclude the following whitespace before the comma or `]`. Check against independently specified expected octets. |
| Same complete document with and without final LF | Accept each against its own checkpoint. The two PM hashes differ, the selected entry hash agrees, and substituting either original under the other pin refuses. |
| Unknown member in a `campaign`, `identity`, `admission`, `observation`, `cohort_release` or `campaign.entries[]` object | `packet_binding`, after the otherwise-valid top-level/campaign/entry shapes pass. |
| Duplicate key inside any object | `packet_binding` (member names unique after decoding at every depth). |
| UTF-8 BOM at byte 0 | `packet_binding`. |
| Entry object nested one level deeper (not a direct element of `campaign.entries`) | `packet_binding`. |

## 7. Residual

Cross-family review and owner disposition are pending. Round B-2 must implement and verify the twin and vectors. Round C must implement and verify independent native recovery at the checkpoint boundary. Provisioning outside G4 must emit and validate the first real PM, including the PM-only W1 inventories. This design establishes no real PM, checkpoint, conformance result or workload authorization.

No amendment to W1 contract text is required. The frozen inputs were compared at 15 authorized source anchors, counting each requested line or contiguous range once.

## 8. Owner sentence

I approve or veto freezing the version-1 manifest shape, exact entry-octet rule and entry-to-B mapping under the existing W1 contract, with the B wire schema, refusal vocabulary and measurement procedure unchanged.

# B4 W3 · G4 reader binding · review r2 verdict on addendum 6 (verbatim, trailing spaces removed)

# B4 W3 · G4 reader binding · Addendum 6 (A-7) r2 — MUST remediation review

BR-15: TRUE — amended §6 lines 124–127 carry the four r1-required rows verbatim (grep confirms exact text), each ending `packet_binding`, placed immediately after the final-LF vector (line 123) and before `## 7. Residual`; every row keeps the `| Vector | Expected result |` shape, so the table stays well-formed.

BR-16: TRUE — `grep '.{401,}'` over the amended file returns no match; the same pattern over the r1 copy matches exactly lines 12, 51, 87 (the three MUST-2 lines). Decision-4 citations moved to a 3-space-indented continuation line (the r1-prescribed "indented continuation line"); the protocol pair split at "…index parsed from the same object." / "> Hash original bytes…"; the record paragraph split at "…field mapping were unspecified." / "> This read-only A-7 design submits…". Wording identical at all three; only the break (plus the prescribed indent) differs.

BR-17: TRUE — the only edits are the four BR-15 rows and the three BR-16 splits: the r1 copy contains none of the four new row strings (grep empty), and its three over-length lines are exactly 12/51/87. Net +7 lines (137→144) = 4 rows + 3 splits, consistent with no other line added, removed or altered. The binding file records `f293ecdf0190c8c6f2c1e84a608a2a7f71504b6b0ad02e5d734016553ecec547` (r1) and `50962a1937b08ba275623d0002c5cfa9db8aba1a0f829f93a5b222e90b032140` (amended), matching the stated values (parent digest-proven; I have no hashing tool to recompute).

BR-18: TRUE — the grammar text already states "Member names are unique after JSON decoding at every depth", "unknown members refuse", and "At each direct element of `campaign.entries`"; BOM rejection follows from "It is one UTF-8 JSON object" + "Parse the original bytes" + "Reject extra JSON values", and direct-element nesting from the `campaign.entries` direct-element rule. The four vectors pin existing requirements and add no new rule. `parse_campaign_manifest_v1` is not yet defined (it is the Round B-2 addition); the scope sentence keeps the validator at `prep_types.py:781–792` verbatim, and I confirmed that range is exactly the checkpoint validator (indices uniqueness/type, `_sha(manifest)==b["pm"]`, `entry_bounds` tuple/range, `_sha(manifest[lo:hi])==b["entry"]`).

MUST: 0   SHOULD: 0

Decision: ACCEPTED

anchors_opened=8

# B4 W3 · G4 reader binding · review r1 verdict on addendum 7 (verbatim, trailing spaces removed)

# B4 W3 · G4 reader binding · cross-family review r1 of addendum 7 (round A-8)

BR-1: TRUE — protocol.md:12,38,67,90,104,157; launcher.c:45,57–68; reader.c:1965,2064,2107–2110,1252–1275; holder.c:4062–4078,2997–3003 — The gap is real (no authorized input names the digest or the completeness cut) and all six §1 confirmations are accurate, including the corrected anchor: the birth paragraph is `protocol.md:104` and the parent's `:67` is the manifest-index paragraph.
BR-2: TRUE — protocol.md:104; g4-bind-design.md:32; reader.c:2110; holder.c:4062–4078; record:663 — The payload-digest reading is forced, not chosen: post-exec the holder's `/proc/self/exe` yields only the payload digest, so a launcher-digest `image` is unreproducible by the holder and the decision follows from the sources.
BR-3: FALSE — protocol.md:12,104; g4-bind-design.md:44,46; reader.c:1216,1233,1965 — The seven-member birth and "launcher covered by B-1/B-3/join-original" substance is right, but §2.2 miscites the join-original sentence as `protocol.md:13` (text at `:12`) and mislabels `reader.c:1233` (the `b4-fixture-subject` name check) as the "launcher-image literal check".
BR-4: FALSE — reader.c:1252–1275,2107–2110; protocol.md:157,270; g4-bind-design.md:34,46,59,77,228 — The ordering is consistent with C10, first-instruction coverage and the `:59` enrollment rule, but §3/§5 cite `g4-bind-design.md:59` for "B and genesis only after finalization" and "Arm-record fsync"; `:59` is actually the "Other threads, exec shims" row, the fsync text is at `:77`, and the genesis-after-finalization claim stands on `protocol.md:157` plus the new ruling.
BR-5: TRUE — g4-bind-design.md:46; protocol.md:136,270,339 — A failed/absent exec stop is a setup exit with no B/genesis/arm record and only the reader's bootstrap stream surviving, consistent with `:136` "Remain clean, no permit" and the no-durable-holder-refusal-before-genesis ruling.
BR-6: TRUE — protocol.md:36–38,88–90; g4-bind-design.md:32 — `:38`/`:90` are genuine meaning amendments that preserve the source column and "three distinct leaders"; `:32` is a clarification (the original already joins identity at exec); controller/reader rows rightly stay unchanged because each pins one image before exec with no launcher/payload split.
BR-7: TRUE — reader.c:1940–1970,2064,1252–1275,2107–2110,2170–2180; holder.c:4062–4078,2997–3003,7183; protocol.md:136 — Every projection row cites an existing J2 primitive doing what the row says, and refusals remain `packet_binding`/`reader_coverage_required` with no new syscall/tag/reason.
BR-8: FALSE — prep_types.py:142–145,775–803; test_g4_protocol.py:41–43,624,636 — `_birth` (`image=_digest`) and the validator stay verbatim, but "start differing between join and exec" and "an absent exec observation" have no twin representation (single `start`, no join/exec field), and the "grep returns nothing" claim is false (four hits, all in `protocol.md:12,38,90,270`).
BR-9: TRUE — addendum §7 — §7 honestly states no G4 image has been executed, launcher-digest durability is round C's obligation, and the holder derivation is first exercised in the round C review.
BR-10: TRUE — reviewed/raw files; pre-hashes; log — The reviewed file (141 lines ≤160) differs from the raw only by line breaks/whitespace, the status block records `quotes_checked=61`, `files_written=0`, HEAD is unchanged, and the log's `AUTHOR_MODEL` line records the substitution.
BR-11: TRUE — log AUTHOR_MODEL; task §1 — Author `zai/glm-5.3` and reviewer `deepseek/deepseek-v4-pro` are different families; nothing in the text depends on the author model; task and binding unchanged.

MUST: 5   SHOULD: 0

MUST-1 (BR-3, §2.2): "the reader's immutable join original carrying the launcher digest (`reader.c:1965`; `protocol.md:13` "Immutable birth/exec links in independent reader stream")" → "…`protocol.md:12` "Immutable birth/exec links in independent reader stream")". The sentence is on line 12 (the holder coverage row), not 13; §1.4 already uses `:12`.

MUST-2 (BR-3, §2.2): "and the launcher-image literal check (`reader.c:1233`)" → "and the exec-path name literal check (`reader.c:1233`, the `b4-fixture-subject` name; the launcher image is checked by `differs_stat(&v->pre_task.exe,&im->file.after,…)` at `reader.c:1216`)". `reader.c:1233` compares `im->name.bytes` to `"b4-fixture-subject"`, which pins the payload name, not the launcher image.

MUST-3 (BR-4, §3 and §5): "B is formed and genesis written only after finalization (`protocol.md:157`; `g4-bind-design.md:59`)" → "…(`protocol.md:157` "joined holder"; `g4-bind-design.md:77` "Reader fsyncs the arm record and directory")"; and "Arm-record fsync, `g4-bind-design.md:59`; `protocol.md:157`" → "Arm-record fsync, `g4-bind-design.md:77`; `protocol.md:157`". `:59` is the "Other threads, exec shims" row (enrollment rule); the fsync text lives at `:77`.

MUST-4 (BR-8, §6): "grep for "first resume|acquired before|launcher digest" over `scripts/b4/tests` and `scripts/b4/g4` returns nothing, so no test pins the amended sentences" → "grep for "first resume|acquired before|launcher digest" over `scripts/b4/tests` returns nothing; over `scripts/b4/g4` it hits `protocol.md:12,38,90,270` (the protocol rows being amended), so no test pins the amended sentences".

MUST-5 (BR-8, §6): "a `start` value differing between the join and the exec observation (refuse, `Reason.BINDING`); an absent exec observation (refuse, `Reason.COVERAGE`)" has no twin representation: `_birth` carries one `start` and one `image` with no join/exec field, so neither vector is expressible against the reducer as written. Replace with the minimal representation the twin supports — "holder birth `start` differing from the registered `start` (refuse, `Reason.BINDING`); holder birth `image` absent (refuse, `Reason.COVERAGE`)" — and state that the reader-side join-vs-exec start check and the absent-exec-stop refusal are reader-only and out of the twin reducer's scope.

Decision: WITHHELD
anchors_opened=50

# B4 W3 · G4 reader binding · addendum 7 (filed verbatim after review r2 ACCEPTED; the five review-r1 MUST edits and two parent corrections applied — `protocol.md:12`, exec-path name check with `reader.c:1222`, fsync `g4-bind-design.md:77`, grep result, twin vectors with `Reason.FRAME`)

# B4 W3 · G4 reader binding · Addendum 7 (round A-8): the holder's executable identity in `B.holder.image`

## 1. Gap confirmed

Every parent bullet is confirmed against HEAD `587fb5e3f0a58b951e668b2e882908f22e3c270c` (ref `refs/heads/w3-integration` read directly; it matches the frozen value).

1. Confirmed. `launcher.c` clones with `CLONE_PARENT|SIGCHLD` (`launcher.c:45`), the newborn continues launcher code, sets `FD_CLOEXEC` on payload slot 4 (`launcher.c:57–63`) and `execveat`s it (`launcher.c:64–68`). At the joined birth stop the running image is the launcher; only after `PTRACE_EVENT_EXEC` is it the payload.
2. Confirmed. `reader.c:1965` copies `m->launcher.file.sha256` into the registration at `join_birth`; the first
   resume is `bootstrap_step(m,&m->birth.initial,&m->initial,false)` at `reader.c:2064`; the replacement with
   `m->subject.image.sha256` happens only after `exec_event` (`reader.c:2107–2110`), which enforces former TID
   equals TID, zero slots after, post-exec `exe` equals the pinned payload stat, image SHA-256 equals the pinned
   digest, start ticks unchanged (`reader.c:1252–1275`).
3. Confirmed. `holder.c:4062–4078` hashes the task's `exe` into `birth.digest` post-exec; `holder.c:2997–3003` compares it with `reg->binding.subject.digest`. The holder cannot observe the launcher image.
4. Confirmed, with one anchor correction: at HEAD the seven-member birth paragraph ("`image:H` … digest of the pinned executable at exec") is at `protocol.md:104`; `protocol.md:67` is the manifest-index paragraph (post-addendum-6 numbering). `:38`, `:90`, `:157`, `:12` quote as the parent reads them.
5. Confirmed: `g4-bind-design.md:32,44,46,52`; `g4-bind-design-record.md:663` (holder checks births from "the reader's held birth-join original, its own task observations and registered live handles"; "The reader remains the witness of the kernel join").
6. Confirmed. No authorized input names the digest or the completeness cut; "complete holder leader birth acquired before first resume" (`protocol.md:90`) and "`image` … at exec" (`protocol.md:104`) cannot hold at the same instant.

Gap, one sentence: the accepted inputs never fix which digest — launcher at the join or payload after exec — is `B.holder.image`, nor at which cut the seven-member holder birth is complete, so the reader cannot form B.

## 2. Decisions

1. `B.holder.image` is the **payload digest observed at the verified exec stop**. Authority: `protocol.md:104` ("digest of the pinned executable at exec" — the pinned executable at that event is the fd 4 payload); `g4-bind-design.md:32` ("executable identity joined at exec") and `:44` (B-1 pre-exec pin); `reader.c:2107–2110`; `holder.c:4062–4078` with `holder.c:2997–3003`.
2. The launcher digest **may not be a B member**. The birth keeps its seven members unchanged (`protocol.md:104`);
   no new member, no approved-departure item. Launcher identity remains covered by B-1's pre-exec pin
   (`g4-bind-design.md:44`), B-3's bounded prefix (`:46`), the reader's immutable join original carrying the
   launcher digest (`reader.c:1965`; `protocol.md:12` "Immutable birth/exec links in independent reader stream") and
   the exec-path name literal check (`reader.c:1233`, the `b4-fixture-subject` name; the launcher image is checked
   by `differs_stat(&v->pre_task.exe,&im->file.after,…)` at `reader.c:1222`).
3. Rationale: the holder must reproduce B from its own observations and the reader's originals (`g4-bind-design-record.md:663`); post-exec it can observe only the payload. A launcher-digest member would make B unreproducible by one principal and contradict J2, which replaces the digest before any exchange (`reader.c:2110`).
4. Ordering: retain at the join, finalize `image` at the verified exec stop, form B and genesis only then (§3). The holder birth is **complete** when the seventh member is finalized at the exec stop; the six kernel members and handle are fixed at the join. Genesis requires the joined holder (`protocol.md:157`).
5. Controller and reader births (`protocol.md:36–37`, `:88–89`) do not face the question: their rows carry no "before first resume" cut; each launching principal pins the image before exec (B-1, `g4-bind-design.md:44`) and registers the birth from post-exec observation, so exactly one image exists at registration. The same executed-image rule applies by analogy; those rows are unchanged.
6. Failure: a failed or absent exec stop is a setup exit — "Setup/exec failure exits" (`g4-bind-design.md:46`), C10 (`protocol.md:270`), A11 (`protocol.md:339`); no B, no genesis, and the refusal vocabulary of §5 applies only where a counterpart exists (`protocol.md:136`).

## 3. Holder image identity

Normative ruling (filed as the §4 protocol note; the design note carries the same rule):

- The holder leader runs two images in sequence: the launcher at the joined birth stop, the payload after exec.
- The reader retains the kernel members (boot, pidns, tgid, tid, start ticks) and the registered live handle at the join before first resume, releases the newborn's initial stop exactly once after the join is durably retained, and continues once from each subsequent verified setup stop.
- `image` is finalized only at the verified `PTRACE_EVENT_EXEC` stop (`reader.c:1252–1275` checks) with the observed payload digest; the launcher digest stays in the reader's immutable join original and is never a B member.
- B is formed and genesis written only after finalization (`protocol.md:157` "joined holder"; `g4-bind-design.md:77` "Reader fsyncs the arm record and directory").
- Exec stop fails a check or never arrives (newborn exits instead): the reader exits per `g4-bind-design.md:46` —
  this is a setup exit, not a packet refusal, because no holder counterpart exists yet. No B, no genesis, no
  arm-record fsync; state remains clean with no permit (`protocol.md:136`). The durable record that survives is the
  reader's bootstrap stream: the join original (creator event, initial stop, launcher digest, handle) plus the
  recorded failed or absent exec observation. A11 still refuses any later re-exec before advancing
  (`protocol.md:339`).
- Holder-side vocabulary, unchanged: image or birth mismatch → `packet_binding`; missing join or exec observation → `reader_coverage_required` (`protocol.md:136`). No new syscall, no `_Static_assert`, no new tag.

## 4. Insertions

Protocol holder row, `protocol.md:38` — replacement (meaning amendment: the row tied the complete birth to pre-resume acquisition; the new text splits the cut):

> | holder | birth | Reader's joined holder birth: kernel members and live handle acquired before the newborn's first resume; image finalized at the verified exec stop |

Protocol §B holder mapping row, `protocol.md:90` — replacement (meaning amendment: same reason, and it names the image source):

> | `holder` | Reader's held birth-join original, holder's own task observations and registered handle/image | Match the complete holder leader birth: kernel members and handle from the join before first resume, image equal to the payload digest observed at the verified exec stop. Require three distinct leaders. |

Protocol, after `:104` — new normative note "Holder image identity" (addition carrying the ruling; counted with the §B change-control item):

> **Holder image identity (addendum 7).** The holder leader runs two images in sequence: the launcher at the joined
> birth stop, the payload after exec. Retain the birth's kernel members and live handle at the join, before first
> resume; finalize `image` only at the verified `PTRACE_EVENT_EXEC` stop, with the observed payload digest. The
> launcher digest stays in the reader's immutable join original and is never a B member. Form B and write genesis
> only after the exec stop; a failed or absent exec stop is a setup exit with no B and no genesis.

Design birth sentence, `g4-bind-design.md:32` — replacement of that sentence only (clarification: the literal already joins identity at exec; this makes the cut order explicit; no accepted meaning changes):

> "Birth" means full boot ID, PID namespace, PID/TGID, TID, `/proc` start ticks and pinned live handle acquired at the kernel stop, with executable identity joined at exec: a leader that execs after its join retains the kernel members and handle before first resume and finalizes `image` from the executed image at the verified exec stop.

Design, after `:61` — new note (addition; mirrors the addendum-1 note form):

> **Note to the Supervisor/holder row (addendum 7).** The holder leader runs the launcher image at its joined birth
> stop and the payload image after exec. `B.holder.image` is the payload digest observed at the verified exec stop;
> the launcher digest remains in the reader's immutable join original and in the B-1 pre-exec pin, never in B. The
> reader forms B and genesis only after the exec stop; setup/exec failure exits with no B and no genesis.

Record, `g4-bind-design-record.md` — one "Addendum 7" section (cause, authoring, review, decision, change-control, veto):

> ## Addendum 7 · holder image identity (round A-8)
> - Cause: round C attempt 17 stopped before the first edit because no authorized input fixed which digest — the launcher image at the joined birth stop or the payload image after exec — is `B.holder.image`, nor at which cut the seven-member holder birth is complete (`protocol.md:38,90,104`; `g4-bind-design.md:32`).
> - Authoring: read-only design round from `E/b4-w3-g4-bind-addendum-7-task.md`; the parent files the final message verbatim below with its digest.
> - Review: cross-family review before filing; a WITHHELD verdict reopens this addendum before round C.
> - Decision: `B.holder.image` is the payload digest observed at the verified `PTRACE_EVENT_EXEC` stop; the reader
> retains the joined kernel members and live handle before first resume, finalizes `image` at the exec stop, and
> forms B and genesis only then. The launcher digest is never a B member; it stays in the reader's immutable join
> original under B-1/B-3. The birth keeps seven members; the controller and reader rows are unchanged.
> - Change-control item: meaning amendment of the protocol holder row (`:38`), the §B holder mapping row (`:90`) and
> the birth-paragraph cut (`:104`, via the added note); design `:32` is a clarification and the note after `:61` an
> addition. No new member, tag, reason, syscall or channel. Under the owner's standing "do as recommended"
> instruction the parent files it after cross-family review ACCEPTED and records it here as an explicit item the
> owner may veto; a veto stops round C and reopens the holder identity as a new addendum.
> - Filing: the two protocol rows are replaced in place; the protocol note is inserted after `:104`; the design sentence after `:32`; the design note after `:61`. No other accepted sentence changes; the round C rows and the round B-2 sentence are §5 and §6 of the filed addendum.

## 5. Round C consequence

Reader's holder-birth steps, PROJECTIONS-style, J2 primitives only:

| Step | Existing primitive and original | Required comparison before transition |
|---|---|---|
| Join and retain | `join_birth` + registration, `reader.c:1940–1970` (digest from `m->launcher.file.sha256`, `:1965`) | At the newborn's initial stop record creator event, boot, pidns, tgid, tid, start ticks, uid/gid, launcher digest and registered live handle; durably retain before first resume. |
| Resume once | First `bootstrap_step` of the initial stop, `reader.c:2064` | Exactly one release of the newborn's initial stop after the durable join, then exactly one continuation from each verified setup stop on that TID (`fcntl(F_SETFD)` entry, its successful return and `execveat` entry), with no B yet and a missing initial half classified as C10 (`protocol.md:272`). |
| Exec-stop verification | `exec_event`, `reader.c:1252–1275` | `PTRACE_EVENT_EXEC`; former TID equals TID; zero open slots after; post-exec `exe` equals the pinned payload stat; image SHA-256 equals the pinned payload digest; start ticks unchanged. |
| Image finalization | Registration digest replacement, `reader.c:2107–2110` | Registration image := observed payload digest; the launcher digest remains only in the join original. |
| B and genesis | Arm-record fsync, `g4-bind-design.md:77`; `protocol.md:157` | Form canonical B with the finalized holder birth; fsync file and directory; publish genesis only now. |

Native holder rows:

| Step | Existing primitive and original | Required comparison before transition |
|---|---|---|
| Own image derivation | `exe` hash in task sampling, `holder.c:4062–4078` | Post-exec digest of its own executable equals the pinned payload digest. |
| Registration comparison | `independent_held`, `holder.c:2997–3003` | Own image digest equals the registration digest; mismatch → `packet_binding`. |
| B reproduction | Addendum 1 decision 3, `g4-bind-design-record.md:663` | Reproduce B from registered originals; the reader's join original supplies the kernel half; missing join or exec observation → `reader_coverage_required`. |

Failure: as §3 — reader setup exit (`g4-bind-design.md:46`), no B, no genesis, join original survives; `reader.c:2170–2180` keeps comparing the registration digest against the holder image digest at bind. The `argv[0]` literal change at `holder.c:7183` is already task-scoped (`E/b4-w3-g4-impl-c-task.md:88–113`) and unaffected.

## 6. Round B-2 scope

`scripts/b4/g4/prep_types.py` models the birth `image` as a bare `_digest` (`prep_types.py:142–145`): it carries **no launcher/payload distinction** — the twin cannot express it, so the identity is pinned by vectors, not schema. Keep `_birth` and the checkpoint validator (`prep_types.py:775–803`) verbatim.

Binding scope sentence for the record:

> Round B-2 shall add to `scripts/b4/tests/test_g4_protocol.py` four holder-image vectors — holder image equal to
> the registered payload digest (accept); holder image equal to the launcher digest recorded in the join original
> (refuse, `Reason.BINDING`); holder birth `start` differing from the registered `start` (refuse, `Reason.BINDING`);
> holder birth `image` absent (refuse, `Reason.FRAME`, the frame refusal `protocol.md:136` allows for a missing
> original) — while `scripts/b4/g4/prep_types.py` keeps `_birth` (`image=_digest`, no launcher/payload distinction)
> and the checkpoint validator verbatim; no existing vector or test changes. The reader-side join-versus-exec start
> check and the absent-exec-stop refusal (`reader_coverage_required`) are reader-only and out of the twin reducer's
> scope.

No existing vector or test must change: `birth()` uses synthetic labels (`test_g4_protocol.py:41–43`); the
changed-custody-birth refusal already exists (`:624`); grep for "first resume|acquired before|launcher digest" over
`scripts/b4/tests` returns nothing; over `scripts/b4/g4` it hits `protocol.md:12,38,90,270` (the protocol rows being
amended), so no test pins the amended sentences; the protocol note adds no registry ID row, so the 117-ID count test
is unaffected.

## 7. Residual

- No G4 image has been executed; the first real G4 exec stop is observed only in a later qualified round. This ruling matches J2's already-qualified behavior (`reader.c:1965/2064/2107–2110`) but the G4-native reader and holder are unwritten.
- Durability of the launcher digest inside the G4 reader's bootstrap stream is round C's implementation obligation; the twin models it only as a test-supplied digest, never a real image.
- The anchor shift noted in §1 item 4 (`protocol.md:67` vs `:104`) is reported, not fixed here; the parent re-verifies anchors at filing.
- Whether the holder's own `image` derivation and comparison rows behave as ruled is first exercised in the round C review, not by this addendum.

## 8. Owner sentence

Frozen by this addendum: `B.holder.image` is the payload digest observed at the verified exec stop, kernel members retained at the join before first resume, launcher digest never a B member and still covered by B-1/B-3 and the reader's join original; not changed: the seven-member birth, the manifest grammar, any refusal reason, tag or syscall, the W1 contract text, and no measurement is re-run.

# B4 W3 · G4 reader binding · review r2 verdict on addendum 7 (verbatim, trailing spaces removed)

# B4 W3 · G4 reader binding · addendum 7 r2 review — MUST application

CR-1: TRUE — `protocol.md:12`; addendum §2.2 — §2.2 now cites `protocol.md:12` "Immutable birth/exec links in independent reader stream", and that sentence is verbatim on `protocol.md:12` (holder coverage row).
CR-2: TRUE — `reader.c:1233–1234`, `reader.c:1222`; addendum §2.2 — `:1233`/`:1234` is the `b4-fixture-subject` name check (`OUTSIDE(im->name.length,!=,sizeof("b4-fixture-subject"))` + `differs_bytes(im->name.bytes,"b4-fixture-subject",…)`) and `:1222` is `differs_stat(&v->pre_task.exe,&im->file.after,SOURCE_SITE)`, so the filed sentence is accurate.
CR-3: TRUE — `protocol.md:157`; `g4-bind-design.md:77`, `:59`; addendum §3, §5 — §3 quotes `:157` "joined holder" and `:77` "Reader fsyncs the arm record and directory", the §5 row cites `:77`, and grep finds no `:59` anywhere in the final file.
CR-4: TRUE — grep `scripts/b4/g4`, `scripts/b4/tests` for `first resume|acquired before|launcher digest` — `tests` returns nothing and `g4` hits exactly `protocol.md:12,38,90,270`, matching the amended §6 sentence.
CR-5: TRUE — `prep_types.py:38–41,103–106,142–145,404–408`, `:15`; `protocol.md:136` — `match_binding` encodes the remote B, and a missing `image` key fails `_object`/`_birth` via `_need`'s default `Reason.FRAME` (BINDING is unreachable because `encode` raises before the `left == encode(remote)` compare, and COVERAGE is the reader-side coverage refusal, not the schema check), so FRAME is the correct twin outcome and `protocol.md:136`'s "coverage or frame refusal" permits it; the reader-only `reader_coverage_required` sentence matches §5's "missing join or exec observation → reader_coverage_required".
CR-6: TRUE — full raw diff of r1 vs final; grep `^.{401,}` — only the five declared regions differ (MUST-1…MUST-5 plus the two parent corrections :1222/FRAME and the declared reader-only sentence), every other line is byte-identical, and no line exceeds 400 chars.
CR-7: TRUE — HEAD ref (`587fb5e3f0a58b951e668b2e882908f22e3c270c`); §1, §2.1, §3 bullet 5, §4, §5, §7; `protocol.md:136` — the untouched sections carrying BR-1/BR-2/BR-5/BR-6/BR-7/BR-9 remain byte-identical, HEAD is unchanged (BR-10/BR-11), and the corrected anchors only tighten BR-7's `:77` fsync cite.

MUST: 0   SHOULD: 0

Decision: ACCEPTED
anchors_opened=36

# B4 W3 · G4 reader binding · addendum 7 revision r3 — "Resume once" scoped to the initial stop (filed 2026-12-20T05:00Z)

Round C attempt 18 (`codex gpt-6.2-astra`, 2026-12-20T04:40:56Z–04:42:00Z, 65,878 tokens, files 0, HEAD unchanged) stopped
before its first edit on the §5 row "Resume once": the row's "Exactly one resume of the newborn" reads as one
ptrace continuation before the exec stop, while the pinned J2 path (`clean_exec`, `reader.c:2060–2108`) releases four
distinct stops on the newborn's TID with `PTRACE_SYSCALL` (`:2064` the initial stop, `:2074` the `fcntl(F_SETFD)` entry,
`:2082` its return, `:2107` the `execveat` entry), and `exec_event` (`:1256`) refuses unless the `execveat` entry was
recorded. The parent proposed the scoping below; the pinned author `gpt-6.2-astra` (read-only) confirmed it and wrote the
two replacement lines (log `b4-w3-g4-bind-addendum-7-r3.log`); the cross-family reviewer `deepseek/deepseek-v4-pro`
returned the verdict filed below (log `b4-w3-g4-bind-addendum-7-review-r3.log`, sha256 prefix `4971a40c29b00e5f`). Filed as
in-place replacements with no line count change: addendum §3 bullet and §5 row (this record `:1544` and `:1608`, the
verbatim copy at the end of this record) and the §5 row quoted in the header block above (`:395`). Protocol §B (`:38`, `:90`,
`:106`), design §3 (`g4-bind-design.md:32`, `:63`) and the reviewer's r2 verdict (`:369–370`) are unchanged: every filed
use outside those two sentences already speaks of "first resume" as the cut after the durable join. "Resume" denotes the
release of the initial (join) stop — exactly one, after the durable join; each later verified setup stop gets exactly one
continuation; no stop is released twice; B and genesis stay after the verified exec stop. A wording clarification, not a
meaning amendment: no decision, row, member, tag, reason, syscall or channel changes. Recorded as an explicit
change-control item under the owner's standing "do as recommended" instruction; the owner may veto, which stops round C.

## Author's final message (codex gpt-6.2-astra, read-only; verbatim, trailing spaces removed)

23,560
```text
ADDENDUM7_R3_BEGIN
S3_LINE: - The reader retains the kernel members (boot, pidns, tgid, tid, start ticks) and the registered live handle at the join before first resume, releases the newborn's initial stop exactly once after the join is durably retained, and continues once from each subsequent verified setup stop.
S5_ROW: | Resume once | First `bootstrap_step` of the initial stop, `reader.c:2064` | Exactly one release of the newborn's initial stop after the durable join, then exactly one continuation from each verified setup stop on that TID (`fcntl(F_SETFD)` entry, its successful return and `execveat` entry), with no B yet and a missing initial half classified as C10 (`protocol.md:270`). |
ADDENDUM7_R3_END
```

### Reasoning

§2.1 confirmed. All four calls pass `false` and issue `PTRACE_SYSCALL` on the stopped TID. Only the first uses `m->birth.initial` (`reader.c:1602–1603,2064,2074,2082,2107`).
§2.2 confirmed with one anchor correction. J2 records the verified `fcntl(4, F_SETFD, FD_CLOEXEC)` entry as `launcher_cloexec`, checks its error-free zero return, then verifies and records `execveat` entry before release (`reader.c:2066–2084,2102–2108`). `AT_EMPTY_PATH` is at `reader.c:1217`, the null environment check at `reader.c:1216`, and the `b4-fixture-subject` literal check at `reader.c:1233–1236`.
§2.3 confirmed. A direct `PTRACE_CONT` would skip the observation that sets `v->entry`, which `exec_event` requires at `PTRACE_EVENT_EXEC` (`reader.c:1213–1217,1247,1255–1261`).
§2.4 confirmed for the two replacement targets and the first-resume boundary (`g4-bind-design-record.md:395,1513–1515,1544,1559,1563,1607–1608,1653`, `protocol.md:12,38,90,106`, `g4-bind-design.md:32`). Two attributions need correction. The last §3 bullet covers refusals, and the historical “resumes the newborn once” appears in the filed decision summary. The verbatim r2 verdict begins later (`g4-bind-design-record.md:1553,369–371,1655`).
§2.5 confirmed. The durable join precedes the sole release of the initial stop. Each later call releases a distinct observed stop using the existing J2 request (`g4-bind-design-record.md:1607–1609`, `reader.c:1602–1603,2064–2084,2102–2108`). The row preserves its filed C10 citation as requested. At this HEAD, C10 is at `protocol.md:272` and C08 is at `protocol.md:270`.
§3 confirmed. The reader verifies the exec stop and finalizes `image` before continuing from it. B and genesis follow finalization (`reader.c:2107–2110,2124`, `g4-bind-design-record.md:1609–1611`).
§4.3–4.4. This is a wording clarification. It preserves every decision, row meaning, member, tag, reason, syscall and channel (`g4-bind-design-record.md:374–377,1535,1603–1611`). Yes, Round C may quote “exactly one release of the initial stop after the durable join, then exactly one continuation from each verified setup stop.”

```text
AUTHOR_STATUS
files_written: 0
lines_opened: 381
HEAD: 04c0a44bb1672f836395e11b2b7d21d1fbdb84c3
AUTHOR_STATUS_END
```

# B4 W3 · G4 reader binding · review r3 verdict on addendum 7 revision r3 (verbatim, trailing spaces removed)

CR-1: TRUE — `reader.c:2064` (`bootstrap_step(m,&m->birth.initial,&m->initial,false)`), `:2074`, `:2082`, `:2107` (all four pass `exiting=false`); `reader.c:1586,1602` (`long request = exiting ? PTRACE_CONT : PTRACE_SYSCALL`), `reader.c:1591` (`ABSENT(m->birth.joined,"birth_join")`), `reader.c:1959,1965` (`join_birth`; launcher digest copy). The only `&m->birth.initial` continuation is `:2064`, it issues `PTRACE_SYSCALL`, and `join_birth`/`bootstrap_step`'s `birth_join` guard run before it, so nothing releases the initial stop twice or before the join is retained.

CR-2: TRUE — `reader.c:1252–1262` (`exec_event` refuses `ABSENT(v->entry,"exec_entry")` at `:1256`), `reader.c:1203–1250` (`exec_entry` sets `v->entry = true` at `:1247` after the `execveat` entry checks `:1213–1219`, `:1232–1234`). `PTRACE_CONT` never stops at a syscall entry, so a single continue from the initial stop cannot record `exec_entry` and reach a verified exec stop.

CR-3: TRUE — `g4-bind-design-record.md:369–377` (decision summary), `b4-w3-g4-bind-addendum-7.md:20–49,146–148` (§2/§3/§8), `protocol.md:38,90,106`, `g4-bind-design.md:32,63`. Both lines only re-scope "resume" to the initial stop and enumerate the later per-stop continuations; no member, tag, reason, syscall, channel or row meaning changes — a wording clarification matching the already-filed "first resume" cut.

CR-4: TRUE — `reader.c:2064–2108`. Between the initial-stop continuation (`:2064`) and `exec_event` (`:2108`) `clean_exec` releases exactly three verified stops: `fcntl(F_SETFD)` entry (`:2068–2073`, then `:2074`), its successful return (`:2078–2081`, then `:2082`), and the `execveat` entry (`:2084`, then `:2107`) — no stop missing, none extra.

CR-5: TRUE — `protocol.md:270,272` (grep: C08 `Replaced holder` at `:270`, C10 `Missing initial birth half` at `:272`); `b4-w3-g4-bind-addendum-7.md:103` vs S5_ROW. The `:272` citation is correct at HEAD, the C10 classification is kept, and the first two columns are verbatim.

CR-6: TRUE — `reader.c:2108,2110,2124` (exec stop → digest replacement → next continuation), addendum §5 rows (`b4-w3-g4-bind-addendum-7.md:104–106`). "with no B yet" is kept, and image finalization / B+genesis remain after the verified exec stop, consistent with the following rows.

CR-7: TRUE — S5_ROW counts 376 chars and exactly four `|`; S3_LINE ≈285 chars, both single physical lines ≤400; the quotable substring "exactly one release of the initial stop after the durable join, then exactly one continuation from each verified setup stop" is present, and `reader.c:2108–2124` shows no continuation precedes verification+finalization.

MUST: 0   SHOULD: 0

Decision: ACCEPTED
anchors_opened=36

# B4 W3 · G4 reader binding · review r1 verdict on addendum 8 (verbatim, trailing spaces removed)

# B4 W3 · G4 reader binding · addendum 8 (round A-9) · cross-family review r1

BR-1: TRUE — protocol.md:134,147,159-165,179-181,300,303,306,309; design:152,201; record:66-71,777; holder.c:3698-3706,3980,4227-4262,4303-4312,4345-4376,6668-6687; reader.c:743-758; impl-c-task:206-207,306,351,439-444; attempt19:7537-7541 — every §1 confirmation is accurate and no frozen input fixes the §H writer/pipe/trigger at this cut for a holder with no barrier pipe.

BR-2: TRUE — protocol.md:201,215; design:41,52,173; record:777; reader.c:743-754 — addendum 1 removed the holder's slots 6/10-13 (record:777) and its inventory grants no barrier pipe (design:52) while the reader holds the barrier (design:41), and S07 forbids passing pipe ends, so the reader-only ownership is forced.

BR-3: FALSE — protocol.md:177-181,201-208,215; design:152 — the fsync reasoning is correct and the ordering signal is necessary (design:152 already mandates the send; no journal-poll is registered), but the holder→reader reference has no registered form: protocol.md:177-179 defines only the reader→holder stop ACK, and the addendum's "compact reference" fixes neither delimiter, size bound nor field list, introducing a message the protocol does not define.

BR-4: TRUE — protocol.md:134,147,160-162,179; design:41,52; prep_types.py:723-735; reader.c:2149,2158-2160 — the listed comparisons match the reducer's target/consumption link, and the reader does hold a read-only holder source (design:41 "scoped read-only observation sources" implemented as `x->peer_dir = run_directory("holder")` + `find_row`/`read_checkpoint`).

BR-5: TRUE — holder.c:4231-4261,6675-6687; design:152; protocol.md:207,209 — polling the ACK peer under the registered deadline, no release-byte read, peer-loss wake, controller-only reader release and tracer-only continuation are all supported, and the "later traffic follows its own registration" phrasing does not conflict with the ACK cut or leaf removal.

BR-6: TRUE — protocol.md:165,181,300,303,306,309; design:201; reader.c:728-734; parent.py:1500-1515 — each loss row names the surviving originals and detector correctly, the `live_holder`/`release_issued` guards plus the driver's release check enforce loss-over-release, and "a readable line cannot date holder death against fsync" is honest (deferring to live integration per protocol.md:134).

BR-7: TRUE — protocol.md:179,215; design:63,152; record:1672-1738 — each amendment is correctly classified (meaning: §H writer/trigger, return transport + independent reopen, peer-only wait; clarified: the send literal and inventories), every original requirement is retained, none conflicts with addenda 1/2/7-r3, and the change-control item names all meaning amendments.

BR-8: TRUE — holder.c:6668-6674,4231-4254,4255-4261,6653-6663,4303-4312,4345-4368; reader.c:728-734,743-766 — every projection row cites an existing J2 primitive that does what the row says, and refusals stay `packet_binding`/`reader_coverage_required`/deadline with no new syscall/channel/tag/reason/`_Static_assert`.

BR-9: TRUE — prep_types.py:280-281,595-597,677,723-737; test_g4_protocol.py:123-147,516-537,638-653 — `:677` refuses resume without consumption, `:723-735` links `resume.consumption` to the retained tip, `_consume` already enforces target/challenge (BINDING) and deadline (DEADLINE), so the proposed vectors use existing reasons and change no validator/schema/vector.

BR-10: TRUE — raw vs reviewed compared token-for-token — the reviewed file is the raw with the twelve over-400 lines re-wrapped (whitespace only), 148 lines ≤400 chars, status block `ADDENDUM_A9_START/END` with `quotes_checked=40`, `files_written=0`, HEAD `2fca4a1e…` unchanged, §7 residual is accurate.

BR-11: TRUE — author `codex gpt-6.2-astra` and reviewer `deepseek/deepseek-v4-pro` are different model families and no addendum text depends on the author model.

MUST: 1   SHOULD: 0

MUST-1 — BR-3, the holder→reader return on `ipc/ack` is an unregistered message. `protocol.md:177-179` defines only the reader→holder stop ACK ("one compact authenticated reader→holder datagram without LF"); the ACK cut (`:207`) and §H (`:215` "ACK … at most 4,096 bytes with their specified delimiters") never register a holder→reader datagram's delimiter, size bound or field list. The addendum's insertion "After successful fsync of its one-use `consume`, the holder returns its `H` as a compact reference on the established `ipc/ack` connection, with the existing per-message credentials and no rights." therefore introduces a message the protocol does not define, and the reader is told to "authenticate the return" against no registered form. Replace that sentence with one that registers the form, e.g.: "After successful fsync of its one-use `consume`, the holder returns its `H` as one compact authenticated holder→reader datagram **without LF**, at most **4,096 bytes**, carrying `schema_version:1` and the consume digest `H`, S07 credentials in both directions, and no rights, on the established `ipc/ack` connection; this is the protocol's first holder→reader `ipc/ack` message and its form is registered here alongside the reader→holder stop ACK (`protocol.md:177–179`)."

Decision: WITHHELD

anchors_opened=49

# B4 W3 · G4 reader binding · addendum 8 (filed verbatim after review r2 ACCEPTED; the reviewed r2 copy `f197f05e061775ea325e6c6e85becbfb082e661c3e2171697389de4565cbc4ee` with the record's Review bullet updated at filing — line 109; filed copy SHA-256 `1290bcdaa9570055a02df93155a22ae42afeef804b0a1a6c8cd978055ef89bde`)

# B4 W3 · G4 reader binding · Addendum 8 (round A-9) · The §H barrier between durable consume and reader resume

## 1. Gap confirmed

1. J2 parks **both** principals at `pre_release`. The holder consumes the ACK, sets `consume_durable_ref`, `consume_ref` and `response_ref`, retains the deadline, disables peer polling at this particular cut, and parks. After the driver releases it, it accounts for the reader’s terminal state. `scripts/b4/d3a/holder.c:3704–3705,6668–6687`.
2. The holder writes the operands in one LF-terminated frame on `BR_OUT`, calls `await_release`, then reads one byte
   from `BR_IN`. Slots 10–13 are the two barrier pairs. The general wait detects peer loss as `EPIPE` when peer
   polling is enabled. The reader already has its own park after its release check and before its final tuple check.
   `holder.c:3980,4227–4262,4303–4312,4345–4376`; `reader.c:743–758`.
3. Addendum 1 removes the holder’s dependency on slots 6 and 10–13. It specifies independent root acquisition and holder connect on `ipc/ack`. The holder starts with zero descriptors and its role inventory grants no barrier pipe. The reader inventory includes a barrier and scoped read-only sources. `g4-bind-design-record.md:66–71,777`; `g4-bind-design.md:41,52,61–63,173`.
4. §H requires a dedicated, capacity-checked pipe and one writer. B06–B08 cover torn, over-cap and positive short writes. S07 requires credentials and rejects unexpected rights in both directions. `scripts/b4/g4/protocol.md:201,207,215,316–318`.
5. §D requires independently obtained originals. The holder’s `consume` precedes actual continuation. The reader’s `resume` names the marker, `result` names the actual resume, and a survivor writes `loss`. All four specified losses fall between durable consume and resume. `protocol.md:134,147,160–165,179–181,300,303,306,309`.
6. The design requires the holder to send the consumption reference back, reserves continuation to the tracer, and distinguishes three loss cuts. Round C was given the consume, dropped slots and frame budgets. Attempt 19 correctly identified the missing decision. `g4-bind-design.md:152,201`; `E/b4-w3-g4-impl-c-task.md:206–207,306,351,439–444`; `E/b4-w3-g4-impl-c-attempt19-blocked.log:7537–7541`.

No frozen input fixes the G4 writer, its pipe, and the event that permits its barrier write at this cut once the holder has no barrier pipe, or specifies the holder’s corresponding wait.

## 2. Decisions

1. **The reader owns `pre_release`.** Adopt the requested ruling. The reader is the sole writer on its existing controller barrier pipe. The controller releases that reader park. The holder acquires no pipe, passes no rights and sends no barrier frame on `ipc/ack`. `g4-bind-design.md:41,52,173`; `g4-bind-design-record.md:777`; `protocol.md:201,215`; `reader.c:743–754`.
2. **Keep the return already required by the design.** After successful fsync, the holder sends the consume digest
   on the existing authenticated ACK connection. Receipt supplies the ordering signal. A complete line can be
   readable before the writer’s fsync returns, so seeing it alone cannot establish this cut. The returned digest has
   no standing as an original or as authority to resume. `g4-bind-design.md:152`; `protocol.md:134,179,201–208`.
3. **Derive `resume.consumption` solely from the independent reopen.** Resolve the next holder original at the
   registered source and continuing cursor. Check writer and birth, identical B, exact outstanding `held` digest and
   challenge, and the registered time bounds. Hash the complete line including LF and compare with the return.
   Require a live holder and an unexpired minimum deadline. `protocol.md:134,147,160–162,179`;
   `prep_types.py:723–735`.
4. **The holder waits as a peer, never as the barrier owner.** After its return send it monitors the ACK peer and
   registered deadline using J2’s bounded `ppoll` logic. Nobody sends the holder a release byte. Only the controller
   may release the reader park, and only the reader may continue the TID. Expected later protocol traffic follows
   its own registration. Peer closure or expiry grants no right. `holder.c:4227–4261,6675–6687`;
   `g4-bind-design.md:152`.
5. **Loss wins over release.** Reader death wakes the surviving holder for teardown. Holder death revokes the
   pending right even with a fully verified consume. On release, the reader rechecks the holder handle, exact
   stopped tuple, tracer, lease, deadline and loss veto immediately before continuation. A controller byte cannot
   override a failed check. `reader.c:728–734,743–766`; `parent.py:1500–1515`; `protocol.md:147,179–181`.

## 3. Consume→resume barrier

| Order | Required observation or transition |
|---|---|
| 1 | The reader retains one independently observed stopped TID, fsyncs `held` and sends the compact stop ACK. |
| 2 | The holder verifies the ACK and its registered operands, appends and fsyncs one `consume`, sends the §E consume return and enters the peer wait. |
| 3 | The reader authenticates the §E consume return, matches it to the outstanding stop, independently reopens and verifies the holder line, compares its time and digest with the return, and checks the live holder. |
| 4 | The reader writes one `pre_release` frame. Its operands identify the exact reader `held` line and independently reopened holder `consume` line. These resolve to B, challenge, subject, cursor and time bounds. The inventory is the reader’s. |
| 5 | The controller validates the complete frame and its writer before issuing the existing release byte to the reader. After its final checks, the tracer attempts continuation once and records actual return and errno in `resume`, with `target = H(held)` and `consumption = H(reopened consume)`. |
| 6 | Following successful continuation, `result` names the actual `resume` and records the observed native scalar return. Terminal inspection and raw reap retain their existing ownership. |

On the admitted path the workload TID stays stopped from `held` through the controller release until actual tracer continuation. A frame proves arrival at the park. It proves neither continuation nor a native return. `protocol.md:147,160–165,215`; `g4-bind-design.md:181`; `parent.py:312–317,919–923,1500–1515`.

| Cut | Originals and surviving evidence before resume |
|---|---|
| L02 · reader death | The reader’s durable `held` prefix and the holder’s fsynced `consume` survive. The holder detects ACK-peer loss, accounts for the registered reader handle and closes gates. The controller retains a reader frame only if actually received and accounts for any remaining ACK leaf. |
| L05 · holder death | The reader retains `held`, reopens the holder’s committed `consume`, and observes death through the registered holder handle. It revokes the pending right. Preserve whether the post-fsync return and barrier were actually observed. A readable line alone cannot qualify the timing of the death against fsync. |
| L08 · actual lease break | The reader and holder retain their respective `held` and `consume` originals. The surviving detector records the actual lease event and disarms siblings. Preserve the reader’s reopen and controller frame to the extent each completed. |
| L11 · tracer loss | The same two originals survive. Record the observed tracer change, last covered stop and unknown suffix. A parked frame cannot establish continued tracer ownership or the TID’s state after loss. |

At each cut the right is spent. There is no authorized `resume` or `result` for that stop. Compare actual
continuation, return and shutdown evidence. The surviving writer records the last complete tip, affected source
cursor, unknown boundary, detection time, pending `held`, loss count and reason. Preserve observed terminal evidence
or its absence. `protocol.md:165,181,209,300,303,306,309`; `g4-bind-design.md:201`.

## 4. Insertions

`scripts/b4/g4/protocol.md`, after `:215`. Extend “A barrier frame is at most **16,384 bytes including LF**, with a single writer on a dedicated capacity-checked pipe and one write.” Meaning amendment assigning this cut to one principal and defining its trigger.

> **Durable-consume barrier (addendum 8).** At the durable-consume → reader-resume cut the reader is the sole
> `pre_release` writer on its existing dedicated controller pipe. After the authenticated post-fsync return and
> independent consume check, write one frame identifying the outstanding `held` and reopened `consume` originals,
> with the reader’s inventory, while the workload TID is still stopped.
> The controller admits only a complete frame and releases only the reader. Apply the existing capacity, size, one-write, cutoff and partial-frame rules. The holder acquires no barrier pipe. `ipc/ack` carries neither a barrier frame nor descriptor rights.

`scripts/b4/g4/protocol.md`, after `:179`. Extend “Holder fsyncs its one-use marker before any tracer continuation.” This anchor places the ordering signal with ACK verification and immediately before loss handling. Meaning amendment fixing the return transport, independent reopen and release conditions.

> **Consume → resume (addendum 8).** After successful fsync of its one-use `consume`, the holder sends the **consume return**, the first registered holder→reader message on `ipc/ack`. Send one compact authenticated UTF-8 JSON datagram **without LF**, at most **4,096 bytes**, on the established connection. Apply S06–S08 as specified at the ACK cut. Pass no rights.
> The exact key order is `schema_version,campaign,pm,pd,index,boot,subject_pid,subject_start,tid,stimulus_nonce,seq,proof,consume_ns,consumption`.
> Types in this order are `1, ID, H, null, X, BOOT, PID, U+, PID, H, U+, H, U+, H`. All fields through `proof` equal their namesakes in the outstanding stop ACK. Thus `seq` is the held sequence and `proof` is `H(held)`. `consume_ns` equals the holder line’s `consumed_ns`. `consumption` is `H(consume)`. Both digests cover the complete named line including LF.
> The reader authenticates the return and checks its canonical bytes and stop fields against the outstanding tuple. Receipt signals completion of the holder’s fsync. For proof, independently reopen the complete LF-terminated `consume` at the continuing cursor of the registered read-only holder journal.
> Verify the holder identity and live handle, B, `target` equal to the outstanding `held` proof, and the matching challenge. Check `consumed_ns` against the held interval and `consume_ns` against that verified time. Hash the reopened bytes and compare the digest with `consumption`.
> Refuse a malformed, oversized, truncated or wrongly bound return with `packet_binding`, including a mismatch with the reopened original. A missing original refuses with `reader_coverage_required`. Expiry refuses with `deadline`. Only a verified return and original permit the reader to park at `pre_release`.
> After controller release, recheck the exact pending stop, holder liveness, tracer, lease, deadline and loss veto. Only then attempt continuation once. Record the actual attempt with `resume.consumption` equal to the independently computed digest. Peer loss or expiry initiates shutdown and cannot release a stop.
> Reopen the complete LF-terminated holder line from the registered read-only journal source at the continuing cursor. Verify holder identity, B, `target` equal to the outstanding reader `held` proof, matching challenge and `consumed_ns` within the held interval before expiry. Compare the independently computed line digest with the return and require the registered holder handle to be live.
> Park the reader at `pre_release`. After controller release, recheck the exact pending stop, holder liveness, tracer, lease, deadline and loss veto. Only then attempt continuation once. Record the actual attempt with `consumption` equal to the independently computed digest. Peer loss or expiry initiates shutdown and cannot release a stop.

`docs/acceptance/b4/w3/g4-bind-design.md:152`. Replace only “Holder independently verifies the held tuple, prior
proof, nonce, live births, B, continuing cursor and deadline, durably consumes it once, and sends the consumption
reference back.” The send remains literal. Its evidentiary role is clarified. The newly mandatory return path and
independent reopen are part of the consume→resume meaning amendment.

> Holder independently verifies the held tuple, prior proof, nonce, live births, B, continuing cursor and deadline,
> durably consumes it once, and sends the §E consume return on the authenticated ACK connection after fsync
> succeeds. The reader independently reopens and verifies the holder original before writing its `pre_release`
> barrier and derives `resume.consumption` from those reopened bytes.
> durably consumes it once, and sends the consumption reference back on the authenticated ACK connection after fsync
> succeeds. The reader independently reopens and verifies the holder original before writing its `pre_release`
> barrier and derives `resume.consumption` from those reopened bytes.

`docs/acceptance/b4/w3/g4-bind-design.md`, after `:63`. The existing note ends “The reader forms B and genesis only after the exec stop; setup/exec failure exits with no B and no genesis.” Append a separate role note. The descriptor inventory is a clarification. The peer-only wait is a meaning amendment replacing J2’s holder release.

> **Note to the reader and Supervisor/holder rows (addendum 8).** The reader owns the controller barrier at `pre_release`. After fsync and the authenticated reference return, the holder waits on the ACK peer under the registered deadline. It holds no barrier pipe and reads no release byte. Reader loss wakes the holder for teardown. Holder loss vetoes reader continuation.

`docs/acceptance/b4/w3/g4-bind-design-record.md`, new section after Addendum 7 and its revisions. Filing precedent at `:369–388,1672–1689`.

> ## Addendum 8 · Reader barrier after durable consume (round A-9)
>
> - Cause. Round C attempt 19 stopped before its first edit because the zero-descriptor holder has no authorized barrier pipe at the durable-consume cut.
> - Authoring. Read-only design round A-9 at `2fca4a1e2a1f29ef0ee86d03e2e48fe35775e1c3`. The parent files the addendum after review.
> - Review. Cross-family review r1 (`deepseek-v4-pro`) WITHHELD — MUST 1: the holder→reader return had no registered form. Revision r2 registered the consume return; review r2 ACCEPTED — MUST 0, SHOULD 0. Filed below.
> - Decision. The holder sends its existing consumption reference after fsync and waits on the ACK peer. The reader independently verifies the original, owns the controller barrier and alone attempts continuation after release and final checks.
> - Change control. The §H writer, trigger and operands, the consume→resume return transport and independent-reopen requirement at protocol §E and design §152, and the holder’s peer-only wait are meaning amendments.
> Registering the holder→reader consume return in §E under the §H ACK budget is also a meaning amendment. It fixes the delimiter, size bound, ordered fields, types and refusal checks. The existing reference send and descriptor inventories are clarified. An owner veto stops Round C and reopens the decision.

## 5. Round C consequence

| Role and step | Existing primitive or original | Required projection |
|---|---|---|
| Holder · durable consume | J2 `consume_ack` and durable/response references, `holder.c:6668–6674` | Verify the registered ACK, fsync once, then send the consume reference with credentials on the connected ACK fd. An unsuccessful fsync cannot trigger the reader park. |
| Holder · wait | J2 deadline calculation and `ppoll`, `holder.c:4231–4254` | Project the ACK peer and remaining deadline. Omit `BR_IN`, `BR_OUT`, the holder frame write and the holder release read. Recompute remaining time after interruption. |
| Holder · loss wake | J2 peer event and detection clock, `holder.c:4255–4261` | Observe peer loss, preserve detection and terminal evidence under G4 wait ownership, close gates and tear down. Deadline expiry also vetoes continuation. |
| Reader · reopen and verify | J2 registered source lookup and `resolve_original`, `holder.c:6653–6663`, applied to the holder journal | After the return, resolve the expected complete original and perform §2’s comparisons. Missing original → `reader_coverage_required`. Wrong binding, target, challenge or digest → `packet_binding`. Apply the existing deadline refusal on expiry. |
| Reader · barrier | J2 release check and reader park, `reader.c:743–752`; one-write encoder, `holder.c:4303–4312,4345–4368` | Project the two proof operands and reader fd inventory. Bound the actual encoder including LF before admission. A short write or incomplete frame leaves the stop unreleased. |
| Reader · resume | J2 pending-stop guard and final tuple, `reader.c:728–734,753–766`; `protocol.md:147,162–164` | Consume the controller release, recheck at the call boundary, attempt once, record actual return/errno, then account separately for result and exit. |

Round C projects existing descriptors, syscalls and encoder maxima per `E/b4-w3-g4-impl-c-task.md:306,351,439–444`. No new syscall, channel, tag, reason or `_Static_assert` is required. The addendum 7 initial-stop and exec-stop rules remain in force. `g4-bind-design-record.md:1674–1689`.

## 6. Round B-2 scope

Yes. `prep_types.py:677` refuses resume without prior consumption. `:723–731` validates the consume against the
pending original and retains its ingested tip. `:734` checks consumption and one-use state. **Line 735** compares
the resume’s two digests with the pending held bytes and retained consume tip. This establishes the link in replay.
Actual fsync, reopen and liveness remain live obligations. `protocol.md:134`.

> Round B-2 shall add focused replay tests in `scripts/b4/tests/test_g4_protocol.py` for resume without an ingested
> consume (`Reason.COVERAGE`), separate wrong consume target and challenge cases (`Reason.BINDING`), and consume
> after the held deadline (deadline refusal), asserting that each refusal leaves the stop unadvanced. Keep the
> checkpoint validator, schemas, existing vectors and existing tests unchanged.

The positive replay already uses `consumption=h(consume)`. The loss tests cover latching and surviving-writer evidence. Exercise the absent-original case from the pre-consume state, and each malformed consume from a valid held state. `prep_types.py:280–281,677,726–735`; `test_g4_protocol.py:123–147,516–537,638–653`.

## 7. Residual

No G4 image has been executed. The actual consume/resume race is first observed in a later qualified round. Review
and filing remain pending. Replay cannot establish successful holder fsync, authenticated return ordering,
independent source access, pipe capacity, peer wake, or liveness at the actual continuation. Loss evidence extends
only through its observed cursor. `protocol.md:134,181,215`; `g4-bind-design.md:201,236,297`.

## 8. Owner sentence

Approval freezes the holder’s post-fsync reference return and peer wait, the reader’s independent consume proof and sole `pre_release` barrier, and the tracer’s final release checks, preserving Addenda 1 and 7, existing descriptor grants, journal schemas, refusal vocabulary, syscalls and channels.

```text
ADDENDUM_A9_START
HEAD=2fca4a1e2a1f29ef0ee86d03e2e48fe35775e1c3
quotes_checked=40
files_written=0
ADDENDUM_A9_END
```

# B4 W3 · G4 reader binding · review r2 verdict on addendum 8 (verbatim, trailing spaces removed)

# B4 W3 · G4 reader binding · addendum 8 (round A-9) · cross-family review r2

RR-1: TRUE — r2.md, r2.diff, r2.log:1184-1201,1205-1229, r2-pre-hashes.txt, r2-reviewed-input.txt — the r2 file equals the r1 file (SHA-256 `19fcefdf…`) with exactly the author's six replacement groups applied as the four diff hunks (E insertion +6, §3 rows 2–3 ±0, design-:152 +3, record CC +1 → 148+10=158 lines), grep finds no line >400 chars and no trailing whitespace, and the log's AUTHOR_STATUS shows `files_written=0`, `quotes_checked=27`, HEAD `2fca4a1e…`.

RR-2: TRUE — protocol.md:20,22,161–162,177–179,200–202,207,215; prep_types.py:473–478 — the return is one UTF-8 JSON datagram without LF ≤4,096 bytes under §H:215, its 14 keys/types mirror the stop ACK's namesakes (subject_pid PID, subject_start U+, tid PID, stimulus_nonce H, seq U+, proof H with `proof=_sha(held_raw)`), `consume_ns` copies `consume.consumed_ns`, `consumption=H(consume)` over the LF-terminated line, S06–S08 apply at the ACK cut, no rights, and no binding field is missing or mistyped.

RR-3: TRUE — prep_types.py:12–18,677,723–737 — the three refusals reuse the existing Reason vocabulary (`BINDING`=`packet_binding` for malformed/oversized/truncated/wrongly-bound, `COVERAGE`=`reader_coverage_required` for a missing original per :677, `DEADLINE`=`deadline` for expiry) with no new reason, tag, channel or syscall.

RR-4: TRUE — r2.md §3 rows 2–3, §4 role note, record Authoring/Review/Decision/Change-control bullets; design.md:152,61–63 — rows 2–3 and design:152 now name the §E consume return, the Decision bullet ("sends its existing consumption reference after fsync") stays true because Change control records the form registration as a separate meaning amendment while the send literal is clarified, the Review bullet needs only the parent's filing-time update, and the role note's/§8's "reference return" wording now denotes the registered return without contradicting it.

RR-5: TRUE — holder.c:3141–3144,2431–2454,6668–6669,4303–4312,4345–4368; reader.c:1387 — the holder emits `consumed`, publishes a receipt and transmits on the ACK connection through the bounded 4,096-byte `send_bound` after `consume_ack`, the reader sends the ACK at :1387, and the §5 projection rows use these primitives plus the one named encoder, implying no new `_Static_assert`, encoder or channel.

RR-6: TRUE — protocol.md:177–179,215; r2.md §4 — every datagram/frame the addendum requires is either pre-existing (stop ACK, §H `pre_release` barrier) or registered by this addendum (the §E consume return key order/types/size/delimiter/refusals; the §H durable-consume barrier note), closing r1 MUST-1.

RR-7: TRUE — r2.md record Change control; design.md:152; protocol.md:215 — the four meaning amendments (§H writer/trigger/operands, return transport + independent reopen, registration of the form, holder peer-only wait) are each real, and the two clarifications (existing reference send, descriptor inventories) are not amendments.

RR-8: TRUE — r2.md §7–8; r2.log AUTHOR_STATUS — §7 residual holds (no image executed; the return's actual ordering against fsync is deferred to a later qualified round), author `codex gpt-6.2-astra` and reviewer `deepseek/deepseek-v4-pro` are different model families, and the text does not depend on the author model.

MUST: 0   SHOULD: 0

Decision: ACCEPTED
anchors_opened=40

# B4 W3 · G4 reader binding · addendum 8 filing correction (parent)

Parent filing correction (2026-12-20, chain 55). The author's revision r2 replaced two of the four r1 lines of the design-`:152` replacement block and added five, so the reviewed r2 copy (`E/b4-w3-g4-bind-addendum-8-r2.md:91–97`, verbatim below at the filed copy's §4) carries three leftover r1 lines after the four replacement lines: "durably consumes it once, and sends the consumption reference back on the authenticated ACK connection after fsync succeeds. The reader independently reopens and verifies the holder original before writing its `pre_release` barrier and derives `resume.consumption` from those reopened bytes." The parent's first filing (chain 53) joined all seven lines into design `:154`, duplicating the sentence; review r2 (RR-1, RR-4) did not open the filed design line. Corrected: design `:154` now carries only the author's four replacement lines (`…-r2.md:91–94`, the sentence ending "derives `resume.consumption` from those reopened bytes.") and nothing of the r1 wording. The verbatim copy below is unchanged, as reviewed. No other line of the protocol, design or this record changed; the Addendum 8 section's Filing bullet stands.

# B4 W3 · G4 reader binding · review r1 verdict on addendum 9 (verbatim, trailing spaces removed)

## B4 W3 · G4 reader binding · Addendum 9 (round A-10) · cross-family review r1

HEAD verified: `8261dfac5a74a2f3d4264b97a5dc435dd2a6016d` (worktree HEAD → refs/heads/w3-integration → `8261dfac…`). Reviewed bytes match the bound SHA-256 `dd043bf1…`.

BR-1: TRUE — design.md:137, record:1002, impl-c-task:398–410,582–590, record:510,1973,2038–2039, r2.md:54,119–120, design.md:52, reader.c:51–53,96–104, holder.c:4248–4261,6675–6687, protocol.md:159–165,181–183,219,304, r2.md:43–50, prep_types.py:285–288, attempt20.log:7531–7547 — all five §1 confirmations are accurate and no frozen input reconciles addendum 8's unconditional holder detection/gate duty with design §5 / addendum 2 decision 5 / attempt 5 (EXITKILL ends the equipped holder).

BR-2: TRUE — protocol.md:165,183,304, design.md:137, addendum-2.md:31, prep_types.py:280–281,330–333 — `WRITERS` admits a controller-authored `loss` (writers `reader,holder,controller`; only `(reader-death,reader)` and `(holder-death,holder)` are forbidden), and no native principal can lawfully author L02 because EXITKILL kills both (design.md:137, addendum-2:31) and "a dead writer cannot author its own post-death record" (protocol.md:165).

BR-3: TRUE — holder.c:4231–4261,6675–6687, protocol.md:147,165,181,159–165, r2.md:43–50, prep_types.py:18 — the scheduled reader exit (resume→result→exit) also closes the ACK peer and no frozen input lets the *holder* classify the cut (classification needs the reader's originals); "records" is J2 terminal evidence (`channel_loss`/`loss_operation`/`loss_detection` via `unavailable_at`), not a §E row, and is implementable with the named primitives; the deadline refusal is `Reason.DEADLINE="deadline"` (prep_types.py:18).

BR-4: TRUE — r2.md:54,120, record:510,1973,2039 — the superseded §3 row is character-for-character r2.md:54 (record:510, :1973) and the superseded §5 row r2.md:120 (record:2039); each replacement keeps the surviving requirements (both originals, frame admission only if actually received complete and valid, ACK-leaf accounting, J2 peer event + detection clock) and amends only detection/gate transfer to the survivor and the live-wake condition, and the change-control item names both as meaning amendments.

BR-5: TRUE — protocol.md:160–165,183,217–219,304, record:497–520, prep_types.py:285–288,330–332 — the three-row division names the surviving originals correctly; `loss.target`=ingested consume / `pending`=outstanding held / `unknown_from=last_covered.length` / `loss_count=last_covered.loss+1` match prep_types.py:285–288,330–332; `pending` is a digest (`_digest(x)`); "fsync alone proves neither consume-return delivery nor barrier arrival" follows from protocol.md:181,219.

BR-6: TRUE — design.md:65,137,154, protocol.md:165,183,219,304, record:560–570 — the design note clarifies :65 (wake only while alive and observing closure) without changing any requirement of :65/:137/:154; "no protocol note" is defensible because :165/:183/:219/:304 already express the ruling; the record section's Authoring line leaves the review outcome to the parent.

BR-7: TRUE — holder.c:4231–4254,4255–4261,4237–4254, record:2040–2042, impl-c-task:200–210,403–410, protocol.md:181,219 — each holder projection row cites an existing J2 primitive that does what it says (remaining-time `ppoll`; peer event/`take_clock`/`unavailable_at`; `EXPIRED` bounded `ppoll`), the three reader rows remain as filed at record:2040–2042, PROJECTIONS.md/DELTA.md are in the four-file allowlist, refusals and the syscall/tag/reason set are unchanged, so "close local gates and exit" needs no new primitive.

BR-8: TRUE — prep_types.py:280–293,750–760, test_g4_protocol.py:76–86,187–190,311–322,516–537,638–653 — `WRITERS` permits a holder `loss` and a `loss` latches `inspection_only` even without an original, so feeding scheduled closure into that branch would misclassify; the proposed controller `reader-death` replay at the consumed tip naming the pending `held` (retention, one sequence advance, inspection-only veto, resume refusal) is implementable, distinct from the holder/golden and pre-consume surviving-writer tests, and "one sequence advance" matches the reducer (`stopped.seq == s.seq+1`).

BR-9: TRUE — addendum + raw + task + pre-hashes + logs + reviewed-input; grep `.{401}` → no match — §7 residual is accurate (no G4 image executed; wake-before-kill ordering deferred to a later qualified round and may yield no holder sample); the reviewed 136-line file is the 112-line raw re-wrapped whitespace-only (token-for-token identical), every line ≤400 chars and ≤200 lines, status block `ADDENDUM_A10_START/END` with `quotes_checked=38`, `files_written=0`, HEAD unchanged.

BR-10: TRUE — addendum status/author block — author `codex gpt-6.2-astra` and reviewer `deepseek/deepseek-v4-pro` are different model families and no addendum text depends on the author model.

MUST: 0   SHOULD: 0

Decision: ACCEPTED

anchors_opened=46

# B4 W3 · G4 reader binding · addendum 9 filing note (parent)

Addendum 9 (round A-10) was filed at chain 59 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 0). The parent applied the reviewed text `E/b4-w3-g4-bind-addendum-9.md` (136 lines, SHA-256 `dd043bf1e7e3e8053f2c8ff0edfe00d083e0987d823a5fc563b40cc501051f65`): the record section was inserted after the addendum 8 section (after `:565` at HEAD `8261dfac`) with the “> ” insertion markers removed and its Review sentence completed at filing to the actual outcome — the one at-filing edit the author reserved; the addendum 8 §3 “L02 · reader death” row of the record's addendum 8 decision table (`:510` at HEAD) was replaced in place by the author's replacement row; the design note “L02 (addendum 9)” was inserted after `g4-bind-design.md:137`; the protocol is unchanged (the addendum inserts no protocol note). One departure from the author's literal anchor: the verbatim copy of addendum 8 (r2) filed at `:1918–2077` at HEAD is unchanged as reviewed — its §3 “L02 · reader death” row (`:1973` at HEAD) and §5 “Holder · loss wake” row (`:2039` at HEAD) are superseded by the Addendum 9 section above and by the addendum file, not edited in place, so the filed copy keeps matching the reviewed bytes. Line numbers at HEAD `8261dfac` are cited as such; after this filing every record line after `:565` shifts by the inserted section and the copies filed below.

# B4 W3 · G4 reader binding · review r1 verdict on addendum 10 (verbatim, trailing spaces removed)

# Cross-family review r1 · Addendum 10 · The seal-cut wake (round A-11)

BR-1: TRUE — protocol.md:134,139–140,161,166,177–179,219 · prep_types.py:522–524,648–669,700–711,702,740–743 · r2.md:29–30,119 · record :558–559,573,594,2067 · design :65,139 · holder.c:2824,3141–3144,3154–3162 · reader.c:1387 — All six confirmations hold and no frozen input registers a holder success wake between the `after` consume return and the seal consumption.

BR-2: TRUE — prep_types.py:702 · protocol.md:139–140,181,219 · r2.md:29–30 · record :2067 — Same-row `held` fails the completed-row guard, next-row admission presupposes the missing pair, the controller has no holder endpoint, and periodic reopen is an unregistered surface, so the post-fsync notice is the minimal surface.

BR-3: TRUE — design :87,105 · record :922–924,1342 · prep_types.py:645–647,665–667,595–597 — The frozen design routes only the genesis/checkpoint operand (controller's fixed public operand, record :1342); the twin takes `ctx["challenge"]/start_ns/deadline_ns` at `:666`, and decision 3 honestly labels the verify-cut resolution "a new obligation", extending the genesis route with the exact byte layout deferred by §8.

BR-4: TRUE — protocol.md:177–179,202–204 · prep_types.py:12,15,18,650,700–711 — The 11-key/11-type form is compact, LF-free, ≤4,096 bytes under the ACK budget with S06–S08 auth; `b` matches §E's `b:H`; `seq` is the seal's global sequence; `stimulus_nonce` is `s.active`; the three refusals map to `packet_binding`/`reader_coverage_required`/`deadline`, pre-fsync→coverage being the twin's actual COVERAGE path; 618 bytes recomputes exactly.

BR-5: TRUE — r2.md:119 · record :2067,:594 · holder.c:4231–4261 — Both superseded rows are character-for-character; replacements preserve every surviving requirement and add only the one success wake and the precedence clause; `fds[1].revents` surfaces POLLHUP/POLLERR and expiry-before-data is the projected new check, not a claim that J2 already does it.

BR-6: TRUE — protocol.md:165,183,304 · prep_types.py:285–288,330–332,636,750–774 — `target`=tip, `pending`=null-after-stop, `unknown_from`=last covered length, `loss_count`+1 all match the loss schema/transition; a lone seal fails `len(raws)==2`; the dead-principal rule matches addendum 9.

BR-7: TRUE — record :594,:597 · design :65,137,139,156 · protocol.md:181,217,219 · impl-c-task :258–262 — The record section leaves review to the parent ("Cross-family review pending"); the design note preserves :65/:137/:139/:156 and is a clarification; the protocol registration is correctly a meaning amendment; the §H note changes neither :217's budget nor :219's barrier ownership; the impl-c note is the parent's own document.

BR-8: TRUE — holder.c:4231–4261,2339,2398,6653–6663,4995,3141–3144,6668–6674,3154–3162 · reader.c:1387 — All six rows name existing J2 primitives; `send_ack`→`transmit(response=false)`→`wire_packet` is the 21-key stop ACK, so the 11-key notice needs a new/modified encoder — a new function inside the four-file allowlist, recorded in DELTA, which the addendum flags via "Round C records the actual encoder bound"; omit-return is a direct edit at :3141–3144.

BR-9: TRUE — prep_types.py:522–524,636–670 · test_g4_protocol.py:600–660 — Pre-fsync is correctly modeled as absent originals (COVERAGE); existing pair checks/schemas/validator/vectors/tests are unchanged; the attempt-20 reader-death replay is retained; the scope appends after record :562–565 without touching addendum 8's four refusal cases.

BR-10: TRUE — reviewed vs raw · status block · HEAD — Reviewed differs from raw only by re-wrapped line breaks/blockquote continuation (token-identical), all lines ≤400 chars (grep-verified), 156 ≤ 200 lines, status block correct, HEAD unchanged, author and reviewer families differ, no author-model dependence.

MUST: 0   SHOULD: 1

1. §7 — "Exercise the notice comparison before handing the pair to `_pair`." The pure reducer ingests only the seal+consume originals and transition context (`prep_types.py:631–667`); it has no notice input, so a notice-digest-vs-original refusal cannot be a `_pair`-level check, and this sentence risks implying a reducer change that "existing pair checks require no changes" otherwise forbids. Replacement: "Exercise the notice's `proof`/`prefix`/`receipt` against the independently reopened seal original as a native Round C check (§6 Holder · authenticate/reopen); in the pure reducer model the digest-mismatch refusal by the existing pair refusals (wrong receipt or consume target → `packet_binding`), so `_pair` and its checks stay unchanged."

Decision: ACCEPTED

anchors_opened=72

```text
ADDENDUM_A11_REVIEW_R1
Decision: ACCEPTED
ADDENDUM_A11_REVIEW_R1_END
```

# B4 W3 · G4 reader binding · Addendum 10 (round A-11) · The seal-cut wake

# Addendum 10 · The seal-cut wake (round A-11)

## 1. Gap confirmed

**No authorized input registers a success wake for the holder between its final `after` consume return and its consumption of the row seal.**

1. Both milestones require two durable originals. The reader writes `seal`. The holder writes `consume` targeting the exact seal line. The reducer checks the pair, the original receipt, the registered challenge and the consumption interval before advancing. `protocol.md:134,139–140,161,166` · `prep_types.py:522–524,648–669`.
2. A stop ACK needs an outstanding `held`. Once the row’s `after` result completes, the reducer rejects another `held`. The LV02 workload requires the verified LV01 milestone. Consequently neither row can supply a stop ACK to wake the holder for its own seal. `protocol.md:139–140,177–179` · `prep_types.py:700–711,740–743` · `g4-bind-design.md:152`.
3. After its return send, the holder polls the ACK peer under the registered deadline. The controller receives the reader’s barrier and releases only the reader. `b4-w3-g4-bind-addendum-8-r2.md:29–32,119` · `g4-bind-design-record.md:558–559,2067` · `protocol.md:219`.
4. Actual peer closure while the holder is alive and deadline expiry are both terminal. With both peers live and no registered seal message, the campaign reaches the deadline at LV01 without attaining verification. `g4-bind-design-record.md:573,594` · `g4-bind-design.md:65,139`.
5. Appending `result`, `exit` or `seal` changes a journal, not the polled socket. J2’s shared `transmit` can encode either direction. The holder’s consumed path sends the return, and the reader’s `send_ack` path sends the stop ACK. Neither sends a seal notice. `protocol.md:163–166,219` · `holder.c:2824,3141–3144,3154–3162` · `reader.c:1387`.
6. LV02 has the same gap. After its seal is consumed, scheduled reader exit can wake a still-live holder through observed closure. Closure alone does not establish the cause of exit. `protocol.md:140` · `g4-bind-design.md:139` · `g4-bind-design-record.md:594`.

## 2. Options evaluated

| Option | J2/protocol primitive reused | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|
| Post-fsync reader seal notice | Connected `ipc/ack`, authenticated datagram, peer `ppoll`, existing-only reopen | Supplies the missing order at `protocol.md:139–140` using the signal/reopen discipline of `:181` | One message form and its state-specific validation | **Register** |
| Next `held` stop ACK | Existing 21-key ACK | Same-row `held` fails `prep_types.py:702`. Next-row admission already requires the missing pair at `protocol.md:139` | Would change stop admission or milestone order | Reject |
| Controller wake | Existing controller release pipe terminates at the reader | `protocol.md:219` and addendum 8 decision 4 give the holder no release endpoint | New controller→holder path | Reject |
| Periodic journal reopen | J2 lookup and deadline clock | Record `:2067` registers peer readiness and the deadline. Visibility of bytes cannot order successful fsync | New polling schedule and success criterion | Reject |

## 3. Decisions

1. Register one reader→holder notice for each of `verify-store` and `seal-admission`, only at the expected seal cut. It sequences independent verification. Advancement still requires the durable pair. `protocol.md:134,139–140,181` · `g4-bind-design.md:150`.
2. Use the holder’s independently registered transition operand. For genesis, the controller’s fixed public operand under the pinned fixture root identifies the registered originals, the holder reopens the checkpoint, and the paired transition checks its fresh challenge and bounds. The genesis line contains no challenge. `g4-bind-design.md:87,105` · `g4-bind-design-record.md:922–924,1342` ·
    `prep_types.py:645–647,665–667`.
3. Extend that operand route to each seal transition. The registration selected by B, transition, row and active stimulus nonce must independently resolve one fresh `challenge`, `start_ns` and `deadline_ns` for both holder and coordinator. This is a new obligation for the two verify cuts. Neither the preceding stop’s challenge nor the notice supplies it. `protocol.md:138–140,160–161,166` ·
    `prep_types.py:595–597,665–667`.
4. The holder consumes once and returns to peer-only wait. There is no return datagram for a seal consume, controller release, barrier or tracer continuation at this cut. The coordinator independently obtains the pair before admitting the successor. `protocol.md:134,139–141,181,219` · `g4-bind-design.md:156`.
5. Observed loss wins over queued notice data. Expiry wins over further work. The holder preserves only observations it made while alive. The controller alone writes `reader-death`. `g4-bind-design-record.md:510,573,594` · `b4-w3-g4-impl-c-task.md:424–444` · `reader.c:51–53`.

## 4. Seal notice

The normative §E registration is quoted in §5. The two replacement projection rows are:

| Role and step | Existing primitive or original | Required projection |
|---|---|---|
| Holder · wait | J2 deadline calculation and `ppoll`, `holder.c:4231–4254` | Poll only the ACK peer under the registered deadline. At the expected seal cut, accept one valid seal notice, independently reopen and verify the seal, fsync one consume, then poll again. Recompute remaining time on re-entry and interruption. Omit both barrier fds, frame write and release read. |
| Holder · loss wake | J2 peer event and detection clock, `holder.c:4255–4261` | On closure actually observed while alive, preserve J2 terminal evidence within G4 wait ownership, close local gates and exit. On expiry, preserve `deadline`, veto continuation, close local gates and exit. These terminal outcomes take precedence over a queued notice. Neither writes §E loss or releases a stop. |

**Evidence at send.** The reader holds its fsynced `seal`, the covered `result` and applicable `exit` originals, and the receipt verified for that row. Each raw terminal wait or reap stays with its actual wait owner. The holder already holds its fsynced consume of the final `after` held line. Its consume of the seal exists only after its own append and successful fsync. `protocol.md:161–166,169`.

The controller retains the earlier reader `pre_release` frame only if actually received complete and valid. That frame identifies the stop and its consumption. It proves neither seal receipt nor seal consumption. `protocol.md:219` · `g4-bind-design-record.md:510`.

| Reader death cut | Durable evidence and survivor action |
|---|---|
| After seal fsync, before notice | Preserve the reader prefix through the seal and the holder prefix through the `after` consume. No notice was sent and no seal consume is due from a dead holder. |
| After notice, before durable seal consume | Preserve those prefixes and any actual transport observation. A send, receive or torn holder append earns no seal consumption. If the race instead produced a complete durable consume, account for that actual original. |

At either cut, a holder that observes closure while alive records J2 terminal evidence, closes local gates and exits. If it observes expiry, it preserves `deadline`, vetoes, closes local gates and exits. If killed first, it leaves its durable prefix only. It never infers reader death from closure or writes a §E loss from either wake.

The surviving controller latches veto, closes gates, uses registered handles and accounts for the ACK leaf, durable seal, actual holder prefix and covered cursor. It alone writes `loss(reason=reader-death)` against the established session tip, with `pending:null` after the completed stop and unknown coverage beginning at the last covered length. A lone seal does not advance §D.
`protocol.md:165,183,304` · `prep_types.py:750–774`.

## 5. Insertions

`docs/acceptance/b4/w3/g4-bind-design-record.md` after the addendum 9 section at `:594`, before `:597`:

> ## Addendum 10 · The seal-cut wake (round A-11)
>
> **Cause.** Round C attempt 21 stopped before its first edit. The final `after` consume return leaves the holder in peer-only wait. Both verification milestones require its durable consumption of a reader seal, and no existing success event announces that seal. `b4-w3-g4-impl-c-attempt21-blocked.log:7076–7095`.
>
> **Authoring and review.** Read-only ruling against chain 60, `8bca49934b0d23c48c89a57dac374034fc02d961`. Cross-family review pending.
>
> **Decision.** Register the reader’s post-fsync seal notice on `ipc/ack` at LV01 and LV02. The holder independently reopens the seal, verifies the receipt and covered prefix, uses its own registered transition operands, fsyncs one `consume` and waits again. The coordinator advances only on the exact durable pair.
>
> **Change-control item.** The new §E form and the replacement of addendum 8 §5 “Holder · wait” amend meaning by admitting one success wake at the seal cut. Superseding addendum 9’s §5 “Holder · loss wake” is also a change-control item. Its replacement clarifies precedence while preserving both terminal outcomes and their evidence owners. An owner veto stops Round C and reopens this ruling.
>
> **Addendum 8 §5, superseded** (`b4-w3-g4-bind-addendum-8-r2.md:119`, record `:2067`)
>
> | Holder · wait | J2 deadline calculation and `ppoll`, `holder.c:4231–4254` | Project the ACK peer and remaining deadline. Omit `BR_IN`, `BR_OUT`, the holder frame write and the holder release read. Recompute remaining time after interruption. |
>
> **Replacement**
>
> | Holder · wait | J2 deadline calculation and `ppoll`, `holder.c:4231–4254` | Poll only the ACK peer under the registered deadline. At the expected seal cut, accept one valid seal notice, independently reopen and verify the seal, fsync one consume, then poll again. Recompute remaining time on re-entry and interruption. Omit both barrier fds, frame write and release read. |
>
> **Addendum 9 §5, superseded** (record `:594`, which superseded the historical copy at `:2068`)
>
> | Holder · loss wake | J2 peer event and detection clock, `holder.c:4255–4261` | On closure actually observed while alive, preserve terminal evidence within G4 wait ownership, close local gates and exit. On expiry, preserve the deadline refusal, veto continuation and exit with local gates closed. Neither wake produces a §E loss row or releases a stop. |
>
> **Replacement**
>
> | Holder · loss wake | J2 peer event and detection clock, `holder.c:4255–4261` | On closure actually observed while alive, preserve J2 terminal evidence within G4 wait ownership, close local gates and exit. On expiry, preserve `deadline`, veto continuation, close local gates and exit. These terminal outcomes take precedence over a queued notice. Neither writes §E loss or releases a stop. |

`docs/acceptance/b4/w3/g4-bind-design.md` after `:139`. Clarification of how the terminal rule applies alongside the new success event. Line `:156` needs no edit because it governs stop consumption and tracer resume.

> **Seal cut (addendum 10).** After the final `after` consume return, a live holder may receive the registered §E seal notice on the ACK peer. It independently verifies and durably consumes the seal, then waits again. Observed closure and expiry retain their terminal outcomes. Only the surviving controller attributes `reader-death`.

`scripts/b4/g4/protocol.md` after `:181`. Meaning amendment registering the additional form and its operands:

> **Seal notice (addendum 10).** For LV01 `verify-store` and LV02 `seal-admission`, send once on the established reader→holder `ipc/ack` connection after the row seal’s fsync returns successfully and before the next §D request. Use one canonical compact UTF-8 JSON object, without LF, whitespace or ancillary rights, within the 4,096-byte ACK budget.
>
> Exact key order: `schema_version,b,id,writer_birth,subject,tid,stimulus_nonce,seq,proof,prefix,receipt`. Exact types: `1,H,LV01|LV02,H,H,PID,H,U+,H,H,H`, where `id` is the corresponding JSON string. Use §A canonical scalars. The maximum is 618 bytes with ten decimal PID digits and twenty sequence digits. Admit only this exact form at the expected seal cut, with no outstanding stop.
>
> Apply S06–S08. Check the pinned endpoint, both live registered handles, boot and births, `SO_PEERCRED`, and exactly one matching `SCM_CREDENTIALS`. Reject rights, other ancillary data and either truncation flag. Match canonical bytes, including exact keys, order and types. Recheck liveness, loss and the earliest applicable deadline across blocking operations.
>
> `b` names the complete LF-inclusive B line. Match independently retained B and its principal births. Independently reopen the registered reader stream, reconcile intervening originals from its continuing cursor, and require the complete canonical `seal` at the expected position. A notice cannot select a source or path. Verify reader writer and birth, subject and TID, `verify`, row, stimulus and
>   active nonce.
>
> Match global `seq`, per-TID sequence, source position and unchanged loss count. Require `pd:null,allocation:null`. Compare `proof` to SHA-256 of the exact seal bytes including LF, `prefix` to both the seal member and the independently covered reader predecessor, and `receipt` to both the seal member and the digest of the independently registered original receipt bytes.
>
> Resolve the transition-specific challenge and interval from the holder’s own registered operand through the pinned fixture registration. Require the registered start at or after the last accepted time. Append one §E `consume` with the same row, action, subject, TID and nonce, targeting the locally computed seal digest, using the registered challenge and actual `start_ns <= consumed_ns <
>   deadline_ns`.
>
> Require successful fsync and recheck the cutoff before crediting consumption. The coordinator checks the same independently registered operands and both durable originals. A late append remains prefix evidence. Return to bounded peer wait with the remaining deadline. The notice grants no release and receives no consume return.
>
> Malformed, oversized, truncated, unauthenticated, duplicate, replayed, out-of-phase or wrongly bound notice, including wrong digest, prefix, receipt or operand binding: `packet_binding`. Missing durable original, transition operand or required coverage, including attempted consumption before seal fsync: `reader_coverage_required`. Expiry: `deadline`. None advances the milestone.

`scripts/b4/g4/protocol.md` after `:219`. Clarification of the existing §H budget and barrier ownership:

> The §E seal notice uses the ACK budget. It creates no `pre_release` frame or controller release.

`E/b4-w3-g4-impl-c-task.md` after `:262`. Meaning amendment extending the native exchange inventory:

> At each registered verify cut the reader also sends the §E seal notice on `ipc/ack` after successful seal fsync. The holder authenticates it, independently reopens and verifies the exact original, consumes once under its registered transition operands, and returns to peer-only wait. The existing stop ACK and stop consume return retain their forms.

## 6. Round C consequence

Binding insertion beside the Round C ACK-leaf projection at `b4-w3-g4-impl-c-task.md:258–262`:

> | Role and step | J2 primitive | Required projection |
> |---|---|---|
> | Holder · wake | `holder.c:4231–4261` | Poll only the connected ACK peer with the remaining deadline. Distinguish readable data from actual closure. Check expiry and live handles before treating data as a candidate notice. Preserve addendum 9 on terminal events. |
> | Holder · authenticate | `holder.c:2339,2398` | Authenticate the connection and per-message credentials. Enforce the exact §E form and expected row cut. Reject truncation, other ancillary data, replay and wrong binding. |
> | Holder · reopen | `holder.c:6653–6663,4995` | Project existing-only registered lookup and `resolve_original` onto the reader journal. Verify the LF-inclusive seal digest, coverage, prefix, receipt and registration. |
> | Holder · consume | `holder.c:3141–3144,6668–6674` | Project the durable append and successful fsync once, with locally resolved operands. Omit the stop-return send on this path. No phase credit on refusal. |
> | Holder · wait again | `holder.c:4231–4261` | Recompute remaining time on re-entry and after interruption. Accept later traffic only under its own registration. Observed closure or expiry closes local gates and ends the wait terminally. |
> | Reader · notify | `reader.c:1387`, sender in `holder.c:3154–3162` | After seal fsync succeeds, send one authenticated seal notice before the next §D request. Preserve the seal if delivery fails. |

Round C records the actual encoder bound. These projections add no syscall, journal tag, refusal reason, channel or `_Static_assert`.

## 7. Round B-2 scope

Binding insertion after the existing B-2 scope at `g4-bind-design-record.md:562–565`:

> Add focused vectors for successful LV01 `verify-store` and LV02 `seal-admission` with the exact reopened seal and holder consume, a notice digest differing from that original (`packet_binding`), consumption attempted before seal fsync (`reader_coverage_required`), and expiry at the cut (`deadline`). Assert the predecessor phase on every refusal and exactly one phase advance on each valid pair.

Model pre-fsync as absence of a qualified durable original, even if line bytes are visible. Exercise the notice comparison before handing the pair to `_pair`. The pure reducer cannot observe a live fsync. Existing pair checks, schemas, checkpoint validator, vectors and tests require no changes. Retain the attempt-20 controller `reader-death` original replay. `prep_types.py:523–524,636–670,750–774`
· `test_g4_protocol.py:613`.

## 8. Residual

HEAD matched the chain-60 bundle and the checkout was clean. No G4 image has been executed. Cross-family review, B-2 vectors, native projections, actual encoder bounds and builds remain outstanding. Actual fsync→notice→reopen→consume ordering, liveness and loss races are first observable in a later qualified round. `protocol.md:134,217` · `b4-w3-g4-impl-c-attempt21-blocked.log:7085–7094`.

## 9. Owner sentence

Approve or veto one post-fsync seal notice on `ipc/ack` at each verify cut, with independent holder reopen and one durable consume, preserving the existing milestones, tracer-only resume, controller-only reader release and reader-death accounting, and terminal closure and expiry rules.

```text
ADDENDUM_A11_START
HEAD=8bca49934b0d23c48c89a57dac374034fc02d961
quotes_checked=58
files_written=0
ADDENDUM_A11_END
```

# B4 W3 · G4 reader binding · addendum 10 filing note (parent)

Addendum 10 (round A-11) was filed at chain 61 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 1). The parent applied the reviewed text `E/b4-w3-g4-bind-addendum-10.md` (156 lines, SHA-256 `8889568258e02558a82b6440f482db8fecb45d01a4e19e44d308128c3b83c3ec`): the record section was inserted after the addendum 9 section (after `:596` at HEAD `8bca4993`) with the “> ” insertion markers removed and its Authoring sentence completed at filing to the actual outcome — the one at-filing edit the author reserved; the Round B-2 scope paragraph was inserted after the existing B-2 scope at `:565` with the reviewer's SHOULD 1 applied: “Exercise the notice comparison before handing the pair to `_pair`.” is replaced by the reviewer's sentence, which the parent verified against `prep_types.py:654,656` (a wrong receipt or consume target is refused by the existing pair check as `Reason.BINDING`); the design note “Seal cut (addendum 10)” was inserted after `g4-bind-design.md:139`; the protocol registration “Seal notice (addendum 10)” — a meaning amendment — was inserted after `protocol.md:181` and the §H clarification after `:219`. The verbatim copy of addendum 8 (r2) at `:1918–2077` and the addendum 9 section's replacement §5 row at `:594` are unchanged as reviewed: their rows are superseded by the Addendum 10 section above and by the addendum file, not edited in place. The reviewer's BR-8 observation is recorded for Round C: `send_ack` → `transmit(response=false)` → `wire_packet` encodes the 21-key stop ACK, so the 11-key notice needs a new or modified encoder inside the four-file allowlist, recorded in DELTA. Line numbers at HEAD `8bca4993` are cited as such; after this filing every record line from `:566` shifts by 15 and every line from `:596` by 26 more, and the copies filed below shift accordingly.

# B4 W3 · G4 reader binding · review r1 verdict on addendum 11 (verbatim, trailing spaces removed)

# B4 W3 · G4 reader binding · Addendum 11 (round A-12) — cross-family review r1

BR-1: TRUE — protocol.md:134,139-141,153,155,157-167,181,183-190,228,230; record:2301-2304,567-579; holder.c:2773-2821,3141-3144,3173-3174,3193,2480-2495; reader.c:1299; parent.py:242,261,275,1565-1611,1662-1665; prep_types.py:595-597,636-670,750-774; impl-c task:277-281,603-604; attempt22 log:7661-7677 — no frozen input registers a reopenable G4 original establishing both the holder's fsync return and its final cutoff recheck after holder death (the `consume_durable` receipt is appended before the remaining F5 checks at holder.c:2796-2810, so a complete line+receipt can precede a late append/fsync).

BR-2: TRUE — protocol.md:119-126,164,181,189; addendum-8-r2 (resume.consumption from independent reopen); holder.c:2796-2810 — vii is correctly rejected (live credit needs authenticated reader receipt of a return neither §D nor `exit` records, unlike the `after` consume whose credit comes from the reader's independent reopen, not the return); i/iii fail because J2 rows breach the closed §E grammar and a receipt alone precedes its own late-append/fsync checks; iv is closed by :192; v is a new message that still dies before send; vi is the minimal surface (one tag, three rows, existing fsync/readback calls, no new message).

BR-3: TRUE — protocol.md:153,155,157-167,189; prep_types.py:276-310,345,348; holder.c:2773-2821; parent.py:1565-1611 — the `target,stage,calls,read_bytes,read_sha256` appended fields obey the :155 order rule, `target`=H(exact marker incl. LF) binds without a marker field (as `consume.target` already does), `prefix`/`file`/`dir` call arities match J2's durable_prefix+two-fsync sequence, the `dir` row terminates proof exactly as J2's second `native` does (its own append needs no recursive proof), losing the `dir` row loses the final dir-sync cutoff check (under-credit), and begin m1/end m0 with end strictly-before-deadline are J2's actual bounds.

BR-4: TRUE — protocol.md:139-140,183-190,189; reader.c:1387; holder.c:2773-2821,3154-3162 — the reader-qualifies-seal-before-notice amendment is labelled "meaning amendment," holds at both verify cuts, reuses the named J2 primitives, and keeps "the notice grants no release and receives no consume return," so the 11-key/618-byte wire form and one-way transport are untouched.

BR-5: TRUE — protocol.md:165; prep_types.py:750-774,763-774 — the :165 extension's target/predecessor/physical-cursor split is representable because the unconfirmed consume is never ingested into the semantic tip (`loss["target"]==state.tip` still holds with target=H(seal)), the physical consume bytes stay beyond `last_covered`/`unknown_from`, and the "meaning amendment" label is right.

BR-6: TRUE — record:628,636,2301-2302; holder.c:4231-4261 — each filed row is quoted character-for-character; the replacements keep bounded peer `ppoll` under deadline, remaining-time recompute, peer-only poll (barrier fds omitted), closure/expiry terminal outcomes, and no §E loss/no release; decision 3 is implementable because J2's `await_release` surfaces POLLHUP/POLLERR via `fds[1].revents` and checks expiry (`park_until`) before treating the peer event.

BR-7: FALSE — record:636,638,166,167; design:141; impl-c task:123,152-172,179,277-281,296-312,381,603-604 — the record section, §E-row insertion (after :166 before bind, meaning amendment) and design note (a clarification pointing at the already-labelled :165/:189 amendments) are correctly placed and labelled, and the listed impl-c edits are within the parent's authority, BUT the addendum-10 filing note still binds the seal path to "no new tag" at impl-c task:179 and the addendum does not amend it.

BR-8: TRUE — reader.c:1387; holder.c:2773-2821,3154-3162,3141-3144,2805-2821,4231-4261,2480-2495; parent.py:1565-1611; impl-c task:167-237,305-310 — each projection row names an existing J2 primitive doing what the row says; the §E row writer (`emit_enrolled`, holder.c) is inside the four-file allowlist and DELTA rules; the rows add no syscall/refusal/channel/`_Static_assert`; "record its actual encoded bound" is a testable PROJECTIONS.md byte-count deliverable.

BR-9: TRUE — prep_types.py:276-310,345-350,522-524,641-643,653-654,750-774 — option (a) is coherent: `_record` dispatching stage shape/call domains, `ctx["receipt"]` reserved for the original task receipt, reader proof validated before holder's; "a bare raised `_need` discarding covered state is insufficient" matches :641-643 (which preserves via `replace(s, inspection_only=True)`); the bounded guard lives in prep_types.py, not the parent.py checkpoint validator; validating the loss before the :754 latch is consistent with the :757 loss branch ordering; addendum-10 cases and attempt-20 replay are retained.

BR-10: TRUE — addendum-11.md §8/status block; addendum-11-raw.md (compared token-for-token) — no G4 image executed; the reviewed 172-line file differs from the 165-line raw only by 7 re-wrapped long lines (whitespace/continuation markers); status block `ADDENDUM_A12_START/END`, `quotes_checked=116`, `files_written=0`, HEAD=31bc57bd…; author/reviewer families differ and no text depends on the author model.

MUST: 1   SHOULD: 0

MUST-1 (BR-7). The impl-c task edits cover `:277–281`, `:603–604`, `:296–312` and the `:152–172` pointer, but the addendum-10 seal-cut filing note still instructs "no new tag" on this exact path and is not amended. Quoted text at `E/b4-w3-g4-impl-c-task.md:179`: "record the seal-cut division in PROJECTIONS.md and DELTA.md under the §E clause; no new tag, reason, channel, syscall or `_Static_assert`." Replace with: "record the seal-cut division in PROJECTIONS.md and DELTA.md under the §E clause; addendum 11 adds the one journal tag `sync_proof` (this note's 'no new tag' is superseded); no new reason, channel, syscall or `_Static_assert`." (The other residual "no new tag" occurrences — `:123` (addendum 8 consume→resume cut) and `:381` (manifest recovery) — do not bind the seal path and need no note.)

Decision: WITHHELD

anchors_opened=71

```text
ADDENDUM_A12_REVIEW_R1
Decision: WITHHELD
ADDENDUM_A12_REVIEW_R1_END
```

# B4 W3 · G4 reader binding · review r2 verdict on addendum 11 r2 (verbatim, trailing spaces removed)

# B4 W3 · G4 reader binding · Addendum 11 (round A-12) — cross-family review r2

RR-1: TRUE — r2.diff; r2.md; addendum-11.md; r2.log (deliverable + AUTHOR_STATUS); r2-reviewed-input.txt; r2-pre-hashes.txt — the r2 file is r1 with exactly the diff applied (header gains `:179–180,`; one standalone `>` continuation marker plus the `RCT_NOTE` bullet verbatim; `CC_LINE: UNCHANGED` so the record's change-control sentence stands); 174 lines ≤200, no line >400 chars, no trailing whitespace (grepped `[ \t]+$` and `.{401}` → no matches); both filled author blocks agree (`files_written: 0`, `quotes_checked: 13`, HEAD `31bc57bd…`); HEAD verified via the log's recorded `git rev-parse HEAD` (read-only toolset cannot re-run git).

RR-2: TRUE — impl-c-task.md:176-183,277-281,296-313,603-605,118-125,373-383; r2.md:117-125 — the new bullet quotes the clause exactly as it wraps across `:179–180` ("no new tag, reason, channel, syscall or `_Static_assert`.") and replaces only the tag prohibition with the one tag `sync_proof` while re-affirming no new reason/channel/syscall/`_Static_assert`, ending before the `:180–182` remap and `:392` Round D cite; `:123` (addendum-8 stop consume→resume) and `:381` (manifest recovery) each bind their own path, not the seal path, so after filing the note reads consistently with the ten-tag bullet at `:277–281` and CR-5 at `:603–604`.

RR-3: TRUE — r2.md:67,117-120; addendum-11.md:67,120 — the change-control sentence already names "the tenth tag … amend meaning" as the item, and the note amendment is exactly that tenth-tag change applied to the addendum-10 filing note, so classifying it as a clarification of that named item (not a further item) is correct and the sentence need not name it.

RR-4: TRUE — r2.md:117-125,§8; r2.log (AUTHOR_STATUS); addendum-11.md:§8 — the new bullet is ≤400 chars, stands as its own blockquote paragraph via the `>` marker, and matches the three `> Replace … with …` bullets above; author `codex gpt-6.2-astra` (OpenAI) and reviewer `deepseek/deepseek-v4-pro` differ in family; nothing in the revision depends on the author model; no G4 image executed (`files_written: 0`), §8 residual unchanged.

MUST: 0   SHOULD: 0

Decision: ACCEPTED

anchors_opened=13

```text
ADDENDUM_A12_REVIEW_R2
Decision: ACCEPTED
ADDENDUM_A12_REVIEW_R2_END
```

# B4 W3 · G4 reader binding · Addendum 11 (round A-12) · The unconfirmed seal consume · r2 as filed

# B4 W3 · G4 reader binding · Addendum 11 (round A-12) · The unconfirmed seal consume

## 1. Gap confirmed

No authorized input registers a reopenable **G4** original that establishes both successful seal-consume fsync and the holder’s final cutoff recheck after the holder dies. `protocol.md:161,183–190` · `g4-bind-design-record.md:2302` · `b4-w3-g4-impl-c-attempt22-blocked.log:7661–7665`.

1. The recovery gap is real, with one correction. Death during the append can leave a torn line. Once the LF is visible, identical complete bytes can survive death on either side of fsync. The line supplies no observation of that return. `g4-bind-design-record.md:2301–2304`.
2. J2 appends `consumed`, syncs the file and directory, checks the readback, then appends the `consume_durable` fsync receipt. It checks that append and each subsequent fsync before emitting the corresponding `native` record. Its first `native` carries the receipt append interval. `holder.c:2773–2821,3141–3144`.
3. J2’s second `native` witnesses the final check. Its controller compares the marker, prefix, readback, calls, order and deadline. The holder’s response references the fsync receipt, which the reader requires. A complete marker and receipt alone can survive a failed cutoff check. `parent.py:242,261,275,1565–1611,1662–1665` · `holder.c:3173–3174,3193` · `reader.c:1299`.
4. Filed B-2 excludes visible pre-fsync bytes from qualification. `_pair` checks the original task receipt and two raw lines. `_consume` checks target, challenge and time. Neither checks an fsync witness. One-sided bind and loss already preserve evidence and latch inspection. `g4-bind-design-record.md:567–579` · `prep_types.py:595–597,636–670,750–774`.
5. The filed loss target is the last **complete session tip**, which need not be the seal if a complete unconfirmed holder line follows it. The notice follows reader fsync, and J2 uses `durable` for a reader fsync receipt. Neither fact supplies a G4 reader fsync witness. Selecting the qualified seal as loss target requires an express amendment. `protocol.md:153,165–166,183` · `parent.py:275`.
6. A controller fsync on reopen establishes only its own later operation. Recovery preserves committed effects and actual unknowns. It cannot repair the dead writer’s evidence. `protocol.md:189,192`.
7. The preceding `after` consume has an authenticated return and a reader-owned `pre_release` frame. The seal notice has neither. J2 supplies a proof *pattern* at this cut, but G4 registers no equivalent sequence today. `protocol.md:181,189,228,230` · `g4-bind-design.md:65,158`.
8. The nine-tag grammar fixes field order, writer, sequence and exact LF-inclusive cursor advance. Inserting J2 `kind`/origin records or skipping their bytes breaks replay and CR-5. `protocol.md:153,155,157–167` · `holder.c:2480–2495` · `b4-w3-g4-impl-c-task.md:277–281,603–604`.

## 2. Options evaluated

| Option | J2/protocol primitive reused | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|
| i. Line + complete J2 fsync receipt sequence | `consume_durable` for holder, `durable` for reader, then file and directory `native` records | Establishes `:189` on independent replay of all intervals. Literal J2 rows breach `:153,155`. | Three foreign records per original | Adopt ordering and termination through vi. |
| ii. Line alone | §E `consume.consumed_ns` | Cannot establish “Require successful fsync and recheck the cutoff before crediting consumption.” | None | Reject. |
| iii. Line + J2 fsync receipt alone | `durable_prefix`, then receipt append | A complete receipt can precede rejection of its own late append or either late fsync. `holder.c:2796–2810` | Foreign receipt | Reject. |
| iv. Controller fsync on reopen | Existing fsync call | Cannot establish the holder’s historical return or cutoff. `:192` closes repair. | Recovery write authority | Reject. |
| v. Holder→controller confirmation | Post-check send pattern | Death before send or delivery leaves the same ambiguity. A controller observation would also need registration. | New message and evidence path | Reject. |
| vi. Line + three §E `sync_proof` rows | Project J2’s fsync receipt, file witness and directory witness into one tag with three stages | Satisfies `:189` from either writer’s registered journal after death | Tenth tag, cursor advances, loss-target exception and replay changes | **Adopt.** |
| vii. Seal consume return | Rebind `:181` on `ipc/ack` to seal `seq`/proof and reopened consume digest/time | Reverses `:189`. Live credit requires actual authenticated reader receipt, both live handles, registered operands, cutoff and independently reopened pair. A dead holder’s seal consume receives no credit under this option. | New return cut and trusted live observation | Reject. |

Under vii, the live coordinator would also have to establish that the reader verified that particular return. Neither the next §D request nor `exit` records it. A later request, an exit or a holder-side send cannot stand in for receipt. `protocol.md:119–126,164,181,189`.

## 3. Decisions

1. Register `sync_proof` only for the reader `seal` and its holder `consume` at `verify-store` and `seal-admission`. Qualify each independently. Keep the notice one-way. `protocol.md:139–140,153,183–190` · `holder.c:2773–2821`.
2. The terminal directory witness proves that the writer passed the last cutoff check. Death before the fsync receipt append, after it, before or during either receipt fsync, or after the final successful sync but before a complete terminal witness earns no credit. Actual successful work can therefore remain unconfirmed. `holder.c:2787–2821` · `g4-bind-design-record.md:573`.
3. On **observed** closure, stop qualification immediately, preserve actual terminal evidence, close gates and exit. A queued notice, an appended consume or an unfinished fsync receipt sequence gives no authority to finish after observing closure. Expiry retains `deadline`. A complete proof produced before observation remains available. `g4-bind-design-record.md:628,636,2304`.
4. Retain separate physical journal positions and qualified loss target. Every attributable complete canonical original occupies its sequence and bytes, including an unconfirmed consume. A qualified seal can therefore be the loss target while a later row owns the physical tip. `protocol.md:134,153,165` · `prep_types.py:569–592,763–774`.
5. Use bounded proof validation in `_pair`. Preserve the original task receipt comparison separately. At reader death with an unconfirmed consume, retain `checkpointed` for `verify-store` or `LV01 verified` for `seal-admission`, then latch `inspection_only`. `prep_types.py:522–524,641–654,750–774`.
6. Keep the checkpoint validator unchanged. The tracer alone can resume. Seal qualification authorizes neither a release nor a continuation. `g4-bind-design.md:158` · `protocol.md:189,228,230`.

## 4. Qualified original

A qualified original comprises the independently reopened LF-inclusive marker and its `prefix`, `file` and `dir` proof rows in order. The marker is the reader’s exact `seal` or the holder’s exact `consume` of that seal. A canonical marker, a transport observation and a partial proof sequence each remain evidence of what was observed.

The controller shall reopen both registered streams read-only, reconcile every attributable row, independently resolve B, births, row, nonce, task receipt, challenge, covered prefix and deadline, and replay the calls specified in §5. It shall credit a milestone once only if **both** originals qualify and the other §D comparisons pass. `protocol.md:134,139–140,185–190`.

At reader death after a qualified seal, an absent, torn, mismatched or late holder proof leaves the consume unconfirmed. Preserve the actual bytes and transport observations, target `H(seal)`, retain the predecessor and latch inspection. With a qualified pair, account for the transition before latching loss and target `H(consume)` at this cut. The controller never fsyncs, truncates or repairs
either stream.

| Replacement recovery row | Durable evidence and survivor action |
|---|---|
| After seal fsync, before notice | Preserve the reader and holder prefixes through actual coverage. If the seal qualifies, target it. If its proof is incomplete, target the preceding established tip. No notice or seal consumption is credited. Retain the predecessor and latch inspection. |
| After notice, before or during seal-consume qualification | Preserve the qualified seal, all holder bytes and actual transport observations. Credit only the complete qualified pair. Otherwise target the seal, retain the predecessor and latch inspection. |

The first row distinguishes reader death after the seal’s own fsync but before its terminal witness. In that interval the controller cannot establish the seal’s qualification either. `protocol.md:165,183,192` · `g4-bind-design-record.md:2301–2304`.

## 5. Insertions

**Design record, after `g4-bind-design-record.md:636`, before `:638`.** Proposed filing text follows. In each pair the first row is the filed text and the second its replacement.

> ## Addendum 11 · The unconfirmed seal consume (round A-12)
>
> **Cause.** Round C attempt 22 stopped before its first edit. Reopening a complete holder line could not distinguish death before fsync from death after its return. `b4-w3-g4-impl-c-attempt22-blocked.log:7661–7665`.
>
> **Authoring and review.** Read-only design against chain 62, `31bc57bd40a17933fd2fefb6badf592f21de7d31`. Cross-family review pending.
>
> **Decision.** Qualify each seal and its consume by independent replay through the writer’s terminal §E `sync_proof`. Preserve unconfirmed bytes. At reader death following a qualified seal, target the seal and withhold phase credit unless its exact consume also qualifies.
>
> **Change control.** The tenth tag, its sequence positions, proof-qualified milestones and seal-cut loss target amend meaning. The following replacements supersede addendum 10’s two recovery rows and “Holder · wait”. Supersession of “Holder · loss wake” clarifies the point at which its existing terminal rule applies. Each supersession is a change-control item. Owner veto stops Round C.
>
> | Reader death cut | Durable evidence and survivor action |
> |---|---|
> | After seal fsync, before notice | Preserve the reader prefix through the seal and the holder prefix through the `after` consume. No notice was sent and no seal consume is due from a dead holder. |
> | After seal fsync, before notice | Preserve the reader and holder prefixes through actual coverage. If the seal qualifies, target it. If its proof is incomplete, target the preceding established tip. No notice or seal consumption is credited. Retain the predecessor and latch inspection. |
> | After notice, before durable seal consume | Preserve those prefixes and any actual transport observation. A send, receive or torn holder append earns no seal consumption. If the race instead produced a complete durable consume, account for that actual original. |
> | After notice, before or during seal-consume qualification | Preserve the qualified seal, all holder bytes and actual transport observations. Credit only the complete qualified pair. Otherwise target the seal, retain the predecessor and latch inspection. |
>
> Both recovery replacements amend meaning. The first defines when the seal itself qualifies. The second defines the proof required to advance, and the loss target when that proof is missing. Superseded texts are at `:2301–2302`, also `b4-w3-g4-bind-addendum-10.md:48–49`.
>
> | Role | J2 primitive | Projection |
> |---|---|---|
> | Holder · wait | J2 deadline calculation and `ppoll`, `holder.c:4231–4254` | Poll only the ACK peer under the registered deadline. At the expected seal cut, accept one valid seal notice, independently reopen and verify the seal, fsync one consume, then poll again. Recompute remaining time on re-entry and interruption. Omit both barrier fds, frame write and release read. |
> | Holder · wait | J2 deadline calculation and `ppoll`, `holder.c:4231–4254` | Poll the ACK peer alone. At the expected cut, verify one notice and its qualified seal. Append one consume and complete its proof under the deadline while live. Recompute remaining time on re-entry and interruption. Apply the loss-wake row on observed closure or expiry. |
> | Holder · loss wake | J2 peer event and detection clock, `holder.c:4255–4261` | On closure actually observed while alive, preserve J2 terminal evidence within G4 wait ownership, close local gates and exit. On expiry, preserve `deadline`, veto continuation, close local gates and exit. These terminal outcomes take precedence over a queued notice. Neither writes §E loss or releases a stop. |
> | Holder · loss wake | J2 peer event and detection clock, `holder.c:4255–4261` | On observed closure, stop even an in-progress qualification, preserve owned terminal evidence, close local gates and exit. On expiry preserve `deadline`, veto, close gates and exit. Neither wake writes §E loss or releases a stop. |
>
> “Holder · wait” (`:628`) amends meaning by requiring proof before a successful return to wait. “Holder · loss wake” (`:636`) and the closure paragraph (`:2304`) retain terminal precedence. An operation already executed remains evidence. Observed closure starts no further proof operation.

**Protocol §E, add after `protocol.md:166` and before the existing `bind` row.** Meaning amendment to the closed table at `:155–167`. The following row and its definitions are binding.

> | sync_proof | reader for its seal, holder for its seal consume | `target:H,stage:prefix or file or dir,calls:array,read_bytes:U or null,read_sha256:H or null`, in that order. `target` in every stage is the digest of the exact marker including LF. |
>
> A call has exactly `begin_ns:U,end_ns:U,result:signed int64`, in order. Use the measured boot-monotonic call bounds, J2 begin `m1` and end `m0`. The stage and array index fix the operation and its registered object. Require `begin_ns <= end_ns`, ordered nonoverlapping calls and every end strictly before the independently registered applicable deadline.
>
> `prefix` has four calls in order: marker write, journal-file fsync, journal-directory fsync, pinned-prefix readback. Require full marker length, zero, zero and full prefix length as results. Require the pinned existing-only reopen to succeed. Compare `read_bytes` and `read_sha256` to the length and hash of the independently reconstructed prefix through the marker.
>
> `file` has two calls: the `prefix` row write and its journal-file fsync. `dir` has two calls: the `file` row write and the journal-directory fsync. Require the exact preceding row length and zero as results. Both readback members are null in these stages. Check each measured write and sync against the cutoff. Emit `dir` only after the successful final check.
>
> Apply all common fields. Copy the marker’s B, action, row, stimulus, nonce, subject and TID. Require the same writer, birth and registered source. The three rows immediately follow the marker in session order. Each uses the next global and per-TID sequence and extends its writer’s cursor by its own LF-inclusive length. Each cursor’s `previous` binds the preceding exact row.
>
> The complete reopened `dir` row terminates proof, as J2 terminates at its second `native`. It attests the preceding calls and final check. Its own append has no recursive fsync-proof requirement and establishes no timestamp for its own completion. Loss of that row loses qualification. The marker’s pre-append `consumed_ns` retains the §E interval check. The later directory-sync end is measured
> separately.

**Protocol `:165`, extend the loss row.** Meaning amendment. This exception keeps actual cursor and sequence accounting valid when the semantic target precedes the physical tip.

> At these two seal cuts, target the last qualified marker: the consume if the pair qualifies, otherwise the qualified seal, otherwise the preceding established tip. Continue physical global sequence, per-TID positions and writer cursors through all reconciled complete originals. Keep `last_covered` and `unknown_from` tied to the affected source. Preserve torn bytes beyond coverage. Never skip a
> gap or reuse a sequence.

**Protocol `:189`, replace the paragraph.** Meaning amendment. This also specifies how `:183,186–187` apply when proof rows follow the seal.

> At both verify cuts the reader shall qualify its seal before sending the notice. Notice `seq`, `proof`, `prefix` and `receipt` still name the seal and its operands. Reconcile the following three reader proof rows before appending the holder consume. The holder shall qualify that consume by the same §E proof sequence. The coordinator independently reopens and validates both markers, both
> sequences and the registered operands.
>
> Credit once only on a qualified pair. Preserve late appends and incomplete sequences as prefix evidence. On reader death apply the seal-cut loss target in the loss row and latch inspection. On observed closure or expiry take the terminal outcome immediately. Otherwise return to bounded peer wait with the remaining deadline. The notice grants no release and receives no consume return.

**Protocol `:190` and `:230`.** `:190` needs no new refusal. Missing live coverage uses `reader_coverage_required`, wrong binding uses `packet_binding`, and expiry uses `deadline`. `inspection_only` is the recovery latch. `:230` needs no change because the notice still creates no barrier frame or controller release. `prep_types.py:750–774`.

**Design, after `g4-bind-design.md:141`.** Clarification pointing to the amended §E proof.

> **Seal qualification (addendum 11).** Each writer qualifies its marker through its terminal §E `sync_proof`. At reader death the controller reopens both streams. An unconfirmed holder append leaves the qualified reader seal as the loss target and the milestone at its predecessor. Only the tracer can actually resume.

**Round C task, `b4-w3-g4-impl-c-task.md:179–180,277–281,296–312,603–604`.** Meaning amendments to payload and CR-5. Extend the seal-notice bullet and its projections with §6 below. The reference at `:152–172` should point to addendum 11 for qualification.

> Replace “The nine tags are genesis, held, consume, resume, result, exit, loss, seal, bind” with “The ten tags are genesis, held, consume, resume, result, exit, loss, seal, sync_proof, bind”.
>
> In CR-5 replace “§E nine tags” with “§E ten tags, including the three ordered stages of `sync_proof` with their exact call arities, cursor bindings and terminal cutoff check”. Retain the stop ACK, seal notice and their wire bounds.
>
> Replace the seal-notice projection’s no-new-tag statement with “Addendum 11 adds one journal tag. Record its actual encoded bound. These projections add no syscall, refusal reason, channel or `_Static_assert`.”
>
> Replace “no new tag, reason, channel, syscall or `_Static_assert`.” in the addendum-10 filing note with “addendum 11 supersedes this note’s tag prohibition by adding one journal tag, `sync_proof`. No new reason, channel, syscall or `_Static_assert`.”

## 6. Round C consequence

**Binding insertion at `b4-w3-g4-impl-c-task.md:303–312`.** Replace the consume and reader-notify projections and extend the reopen and wait projections. The additional proof operations amend meaning.

> | Role and step | J2 primitive | Required projection |
> |---|---|---|
> | Reader · qualify and notify | `reader.c:1387`, `holder.c:2773–2821,3154–3162` | Append the seal once. Run the registered proof sequence. Only after its terminal row, send the existing notice once before the next §D request. Preserve actual coverage on failure. |
> | Holder · authenticate and reopen | Existing addendum 10 projections at task `:305–307` | Check peer, ancillary data, live handles and notice. Reopen the reader marker and its three proof rows. Compare the original task receipt, LF-inclusive digests, physical positions and registered operands. |
> | Holder · consume | `holder.c:3141–3144,2773–2804` | Append one §E consume. File-sync, directory-sync and read back the pinned prefix. Check the cutoff, emit `sync_proof(prefix)` and check its write. |
> | Holder · finish proof | `holder.c:2805–2821` | Sync the file, check its return and cutoff, emit `file`, then sync the directory, check its return and cutoff, and emit `dir`. Fail closed on failed calls, short writes, mismatch or expiry. Emit only §E records. |
> | Holder · wait again | `holder.c:4231–4261` | Re-enter peer-only `ppoll` with recomputed remaining time. On observed closure or expiry apply the terminal row, including during qualification. Send no seal consume return. |
> | Coordinator · recover | `parent.py:1565–1611` as a comparison pattern | Independently reconstruct prefixes, validate exact rows, results, timing and deadline, distinguish physical tip from qualified loss target and record actual coverage before latching. |
>
> Clarifying annotation (addendum 13, round A-14) on the “Holder · authenticate and reopen” row above (chain-66 `:2686`). The filed row is preserved; its task reference is chain-62 numbering, and the corresponding chain-66 projection rows are at `b4-w3-g4-impl-c-task.md:357–364`. Read the row as follows:
>
> | Holder · authenticate and reopen | Existing addendum 10 projections at task `:305–307` | Check peer, ancillary data, live handles and notice. Reopen the reader marker and its three proof rows. Compare seal and notice `receipt` to SHA-256 of the registered original (LV01 verified §C store receipt, LV02 original task receipt), LF-inclusive digests, physical positions and registered operands. |

## 7. Round B-2 scope

**Binding insertion after `g4-bind-design-record.md:580`.** Meaning amendment to the filed assumption at `:573–579` that pair checks and schemas stay unchanged.

> Choose reducer option (a). Retain the two marker raws. For these two transitions supply the independently reopened proof bytes for each marker in context. Extend `EXTRA` and `WRITERS` for `sync_proof`, both writer roles and the exact stage schemas. `LINE` derives the tenth tag from `EXTRA`. `_checked` dispatches through `_record`, which must check stage shape and call domains.
> `prep_types.py:276–310,345–350`.
>
> At `_pair`, validate the reader marker and its proof before the holder marker and its proof. Keep `ctx["receipt"]` exclusively for the reader’s original task receipt at `:653–654`. J2 `durable` and `consume_durable` are fsync receipts whose operations are represented by `sync_proof`. Ingest each reconciled physical original once. Keep its physical tip separately from the qualified marker.
>
> Clarifying annotation (addendum 13, round A-14) on the sentence beginning “Keep” above (chain-66 `:2699`). The filed copy and its carried copy (chain-66 `:588–590`) are preserved. Read the sentence as follows:
>
> Keep `ctx["receipt"]` exclusively for the original receipt registered for the cut at
> `prep_types.py:653–654`: the verified store receipt at LV01 `verify-store` and the original task
> receipt at LV02 `seal-admission`.
>
> Use one bounded qualification guard for a present consume with absent, incomplete or mismatched proof. Return the preserved state with `inspection_only=True` and `Reason.INSPECTION`, as at `:641–643`. A bare raised `_need` that discards the newly covered state is insufficient. At a death cut validate the controller loss in the same operation before the latch can reject it at `:754`. Apply the
> `:165` target exception.
>
> Keep all addendum 10 cases and attempt-20 loss replay. Update successful seal-pair fixtures, downstream sequence/cursor expectations and tests that enumerate nine tags. Supply valid proofs to existing wrong-task-receipt, wrong-target and expiry cases so their original refusal remains observable. Checkpoint vectors and the checkpoint validator remain unchanged.
>
> At both milestones cover each missing or torn stage, death on either side of each receipt fsync, wrong target/writer/order/cursor, late calls including equality at cutoff, and complete proof. Cover reader death before notice with and without a qualified seal. Assert physical positions, loss target, predecessor or single advance, latch and refusal on retry. Pure replay cannot observe live fsync.
> `prep_types.py:522–524,636–670,750–774`.

## 8. Residual

Cross-family review, owner disposition, twin changes and vectors, native projections, encoded bounds and both builds remain outstanding. No G4 image has been executed. Actual call ordering, cutoff timing, closure observation and which terminal proof bytes survive a real death are first observable in a later qualified round. `protocol.md:134` · `b4-w3-g4-impl-c-attempt22-blocked.log:7670–7676`.

## 9. Owner sentence

Approve or veto the tenth §E tag, its terminal directory witness and the qualified loss target at both seal cuts, with the existing tracer authority, one-way notice, terminal closure and expiry outcomes, checkpoint validator and syscall surface preserved.

```text
ADDENDUM_A12_START
HEAD=31bc57bd40a17933fd2fefb6badf592f21de7d31
quotes_checked=116
files_written=0
ADDENDUM_A12_END
```

# B4 W3 · G4 reader binding · addendum 11 filing note (parent)

Addendum 11 (round A-12) was filed at chain 63 after cross-family review r1 WITHHELD (MUST 1, SHOULD 0) on the drafted addendum `E/b4-w3-g4-bind-addendum-11.md` (172 lines, SHA-256 `321057cd9de7fb72ccafcd516cfb8c81fa231e662aa85938bccbeecc6441c81b`) and review r2 ACCEPTED (MUST 0, SHOULD 0) on the revision `E/b4-w3-g4-bind-addendum-11-r2.md` (174 lines, SHA-256 `38a3f81ca3d2a95308e21797d2c40eb0add3baf056b656e801406fef47a158cf`), whose only changes are the “Round C task” header naming `b4-w3-g4-impl-c-task.md:179–180` and one replacement bullet for the addendum-10 filing note's “no new tag” clause (the parent added the blockquote continuation marker before that bullet). The parent applied the reviewed r2 text: the record section was inserted after the addendum 10 section (after `:637` at HEAD `31bc57bd`) with the “> ” insertion markers removed and its Authoring sentence completed at filing to the actual outcomes — the one at-filing edit the author reserved; addendum 10's recovery rows (`:2301–2302`), its “Holder · wait” (`:628`) and “Holder · loss wake” (`:636`) rows and the closure paragraph (`:2304`) are unchanged as reviewed and superseded by the Addendum 11 section, not edited in place. The Round B-2 scope paragraphs were inserted after the addendum 10 scope at `:580` (98-column wrap of the addendum's §7 block, tokens unchanged). In `protocol.md` the `sync_proof` row was inserted after the `seal` row (`:166`) before `bind`; its five definition paragraphs were inserted after the table (`:167`) with the parent-written lead “**`sync_proof` stages (addendum 11).**” on the first; the `loss` row (`:165`) was extended in its meaning cell by the addendum's two sentences; the credit paragraph `:189` was replaced by the addendum's two paragraphs; `:190` and `:230` are unchanged as the addendum directs. In `g4-bind-design.md` the note “Seal qualification (addendum 11)” was inserted after `:141`. The Round C task edits the addendum names (`:152–172` pointer, `:179–180`, `:277–281`, `:296–312`, `:603–604`) are applied at chain 64 with the forward remap. Line numbers at HEAD `31bc57bd` are cited as such; after this filing every record line from `:581` shifts by 29 and every line from `:638` by 28 more; every protocol line from `:167` shifts by 1, from `:168` by 11 and from `:190` by 13; every design line from `:142` shifts by 2; the copies filed below shift accordingly.

# B4 W3 · G4 reader binding · review r1 verdict on addendum 12 (verbatim, trailing spaces removed)

# B4 W3 · G4 reader binding · Addendum 12 (round A-13) · own-source cursor gap — cross-family review r1

BR-1: TRUE — task:416–418,504–516; protocol.md:153,165,205,327–338; design:137,139,160; holder.c:1557–1558,1627,1675–1711,3809,3849,5443,5712–5717,7152; record:641–693,2309,2358–2361 — All seven confirmations are accurate: attempt 9's seq-2 reader `loss` sits inside L04 (holder-death, reason `holder-death`) and does not establish own-source authorship; the three `loss` writers and "preserve torn bytes / never skip a gap" are at `protocol.md:153,165`; sequence-gap disarms siblings (`:205`, design `:137`) and L02 assigns controller authorship (design `:139`); J2 poisons before `write` (append body), keeps poison on a short return and clears it only after the full-append tip update, with guards at `:1627,:3809,:5443,:5712–5717,:7152`; repair is closed; addenda 10/11 never assign own-source gap authorship — no authorized input specifies it.

BR-2: TRUE — protocol.md:153,155,164–165,200–202,205; holder.c:1677–1695 — (i)–(iii) and (vi) are rejected on the exact clauses they cite (canonical line, preservation, no second file/side channel has a registered cursor, poison-bars-report, `exit` needs a real terminal observation), (iv)'s "retain the existing reader peer-gap case only" is consistent with keeping reader authorship for a verified peer gap while rejecting general peer election, and (v) is the minimal one-authorship-amendment surface with no new tag/message/syscall.

BR-3: TRUE — holder.c:1675–1711; protocol.md:172–176,176–178,200–205; task:490–503; prep_types.py:750–774; record:673–684 — The `SHORT` return precedes the tip update so a positive short return leaves the tip at the preceding complete append, "absent proof stage = lack of qualification, not a cursor gap" matches addendum 11's recovery rows, the latch matches `:205`/task `:490–503`/`inspection_only`, the recovery rule matches design `:137–143` and `:205` ("never infer … from EOF"), and decision 5 restates the seal-cut target rule verbatim without changing it.

BR-4: TRUE — task:416–418,504–516,340–343; holder.c:1627,1675–1711,5712–5717,1557–1558,5443,7152; reader.c:51–53,754,786; protocol.md:165; prep_types.py:569–592 — The `:516` extension is correctly a meaning amendment preserving the L04 genesis projection and other assignments; both native rows cite real primitives that do what they claim (`refusal_shutdown` returns unwritten when poisoned, `:7152` skips the shutdown checks when poisoned), the controller field table matches the `loss` field order (`protocol.md:165`, `prep_types.py` EXTRA["loss"]), and `unknown_from = last_covered.length` against the affected source is representable for a controller row.

BR-5: TRUE — record:693–695,641–695,679–693; design:143; task:340–343; protocol.md:165,205 — Insertions are correctly placed and labelled: the record section leaves review "pending", the §5 note is a meaning amendment, the `:165` append is a clarifying cross-reference (not a disguised amendment), `:205`/`:137` genuinely need no inline change, and the Round B-2 scope explicitly preserves addendum 11's B-2 cases so no conflict arises.

BR-6: TRUE — reader.c:51–53,754,786; holder.c:1675–1711,5712–5717; task:167–240,265–345 — Both native rows bind append and refusal shutdown; a reopen mismatch can set/retain the `poisoned` flag before cleanup writes using existing J2 primitives inside the allowlist; the ruling adds no syscall/reason/channel/tag/`_Static_assert`; the reader keeps poll-before-resume and `PTRACE_O_EXITKILL`; "no final native journal line attests the latch" honestly describes the source-plus-refusal evidence left.

BR-7: TRUE — protocol.md:164–165,205; design:139; prep_types.py:750–774 — The controller's verification rule (registered handles, verified births, reopen both streams, reconstruct coverage, compare suffix, never infer short count from EOF or manufacture a native `exit`, latch inspection if unvalidated) is consistent with the L02 precedent and the `:205`/`inspection_only` recovery clauses.

BR-8: TRUE — prep_types.py:522–524,636–670,750–774,569–592 — The existing `loss` transition advances the controller source and session tip via `_ingest` while `last_covered` is checked against the named (reader) source, the latched `inspection_only` state returns immediately on replay, no checkpoint vector/test is replaced, "inspected inputs establish the representation" is honest, and addendum 11's B-2 work is left intact.

BR-9: FALSE — addendum-12.md:22,135–139; attempt23 log:7002–7010 — §9's no-execution/no-build claims, the `ADDENDUM_A13_START/END` status block (`quotes_checked=41`, `files_written=0`), unchanged HEAD, ≤180 lines, no trailing whitespace (grep `[ \t]+$` empty) and token-identical re-wrap all check out, but options-table row (iv) at reviewed `:22` is 457 characters (my recount 458), exceeding the 400-character line limit — the one form deviation.

BR-10: TRUE — record:641–695; addendum §10 — The owner sentence covers every meaning amendment (the `:516` narrowing, the two §4 rows, the §5 note, the Round D scope), "Owner veto stops Round C and reopens this ruling" matches the record's change-control convention, and no insertion touches PD, money, provider calls, listeners or credentials.

MUST: 1   SHOULD: 0

1. BR-9 (form): options-table row (iv) at `b4-w3-g4-bind-addendum-12.md:22` is 457 characters, over the 400-character line limit. Replace the row, changing no verdict and dropping no cited anchor, with this 393-character row:
`| (iv) Elect the other live native writer | Permitted `loss` writer, registered peer reopen | Must verify affected birth, source, covered prefix, discontinuity and reconcile session tip and pending stop; existing reopens cover particular cuts only. `g4-bind-design.md:160`; `b4-w3-g4-impl-c-task.md:333–340`. | General peer recovery, fallback | Retain the existing reader peer-gap case only |`

Decision: WITHHELD

anchors_opened=63

```text
ADDENDUM_A13_REVIEW_R1
Decision: WITHHELD
ADDENDUM_A13_REVIEW_R1_END
```

# B4 W3 · G4 reader binding · review r2 verdict on addendum 12 r2 (verbatim, trailing spaces removed)

# B4 W3 · G4 reader binding · addendum 12 r2 · cross-family review r2

HEAD verified: `refs/heads/w3-integration` → `66b667a322ca847d2c2f29ead262b181b800d9bf` (matches).

RR-1: TRUE — r2.md:22; r2.diff:4; r2.log; r1-review-r1.log — The diff is exactly −1/+1 on `:22`; the new row counts 391 chars (≤400), all other lines ≤400 (prior max 400), 139 lines ≤180, no trailing whitespace; log `AUTHOR_STATUS` shows `files_written: 0`, `quotes_checked: 16`, HEAD `66b667a3…`, and the two copies of the author's block agree.

RR-2: TRUE — r2.md:22; g4-bind-design.md:160; b4-w3-g4-impl-c-task.md:333–340 — Verdict cell "Retain the existing reader peer-gap case only" and both anchors are verbatim/retained; `:160` states the reader "independently reopens and verifies the holder original" at the consume cut, and `:333–340` lists only the holder reopen/consume, reader seal-qualify and coordinator-recover rows (select consume/seal cuts); the compressed cell keeps every element of the 457-char cell including "independently", and the dropped "only" is carried by "select" plus the verdict cell.

RR-3: TRUE — r2.md:22,28 — "Peer recovery and fallback" still names the rejected general peer-election surface, and the row still reads as rejecting general peer election while retaining the reader's own peer-gap authorship (decision 1 narrowing at `:28`), so the shortened fourth cell loses no rejection ground.

RR-4: TRUE — r2.log; r2.md:135–139 — One physical 391-char five-cell row (six pipes, cells 1 and 5 unchanged); author `codex gpt-6.2-astra` vs reviewer `deepseek/deepseek-v4-pro` are different families; the revision is pure design text with citations (no author-model dependency); no G4 image executed (sandbox read-only, no build/run in log) and §9 residual is untouched by the diff.

MUST: 0   SHOULD: 0

Decision: ACCEPTED

anchors_opened=9

```text
ADDENDUM_A13_REVIEW_R2
Decision: ACCEPTED
ADDENDUM_A13_REVIEW_R2_END
```

# B4 W3 · G4 reader binding · Addendum 12 (round A-13) · The own-source cursor gap · r2 as filed

# B4 W3 · G4 reader binding · Addendum 12 (round A-13) · The own-source cursor gap

## 1. Gap confirmed

1. Attempt 5 assigns a reader-detected `cursor-gap` to the surviving native reader. Attempt 9 does **not** independently establish that rule. Its reader `loss` at global seq 2, targeting the exact genesis line, is explicitly inside L04, a holder-death cut. `b4-w3-g4-impl-c-task.md:416–418,504–516`.
2. §E permits a surviving reader, holder or controller to write `loss`. Each original extends its writer’s registered source by its exact LF-inclusive bytes. The affected cursor and torn bytes must be preserved. `cursor-gap` is a reason on that row. L01–L12 contain no cursor-gap exercise. `protocol.md:153,155,157–168,176,327–338`.
3. A sequence gap disarms all subjects, including siblings. Design §5 assigns reader-death recovery to the survivor under its own identity. L02 specifically assigns authorship to the controller because an equipped holder can die before observing closure. These clauses supply a precedent for independent authorship. `g4-bind-design.md:137,139`.
4. J2 sets poison before `write`. A positive short return leaves it set, with the tip still at the preceding complete append. Only the full append reaches the tip update and poison clear. The writer guards and refusal-shutdown guard exclude a subsequent journal write. `holder.c:1557–1558,1578,1607,1617,1627,1675–1711,3809,3849,5443,5712–5717,7152`.
5. The locations differ. At the ordinary consume cut the reader independently reopens the holder original and can report a verified gap on its own intact source. A short write of the reader’s own `sync_proof(prefix)` leaves no valid append position there. An own-source reopen that disproves continuity likewise defeats the next append. `g4-bind-design.md:160`; `protocol.md:153,165,172–176`.
6. Repair is closed. §E requires preservation beyond coverage and forbids skipping a gap. Its shutdown paragraph expressly excludes repair and restart. The task repeats that exclusion, and J2 makes partial-append poison permanent. `protocol.md:165,205`; `b4-w3-g4-impl-c-task.md:490–494`; `holder.c:1557–1558`.
7. Addendum 10 governs seal notice, reopen and terminal peer wakes. Addendum 11 qualifies both markers, fixes the two recovery targets and preserves terminal precedence. Neither assigns own-source gap authorship. `g4-bind-design-record.md:641–666,667–693,2309,2358–2359,2361`; `g4-bind-design.md:141,143`.

No authorized input jointly specifies who authors `cursor-gap` and how a live native detector shuts down when its own established source cannot accept another valid original.

## 2. Options evaluated

| Option | J2/protocol primitive reused | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|
| (i) Insert LF and append `loss` | Journal append | “Each journal original is one canonical line.” LF leaves a malformed original. “Never skip a gap or reuse a sequence.” The extra bytes cannot extend the covered cursor as a valid row. Poison also bars the write. `protocol.md:153,165`; `holder.c:1677–1695`. | Out-of-grammar delimiter and skipped bytes | Reject |
| (ii) Truncate or repair, then append | Last covered cursor | “Preserve torn bytes beyond coverage.” Truncation destroys that evidence. §E also says “No second resume, replacement, repair or private job restart.” `protocol.md:165,205`. | Tail mutation and writer reset | Reject |
| (iii) Use a second file or side channel | Existing `loss` encoding | §E checks the writer’s registered source. A second file has no registered cursor for this writer. The ACK peer carries registered messages, not journal originals. `protocol.md:153,165,200–202`. | New source or message | Reject |
| (iv) Elect the other live native writer | Permitted `loss` writer, registered peer reopen | Verify affected birth, source, covered prefix and discontinuity independently. Reconcile session tip and pending stop. Reopens cover select consume/seal cuts. `g4-bind-design.md:160`; `b4-w3-g4-impl-c-task.md:333–340`. | Peer recovery and fallback | Retain the existing reader peer-gap case only |
| (v) Veto locally and let the controller verify and author | J2 poison and refusal shutdown, controller reopen, existing `loss` | Preserves the affected bytes and extends a separate registered writer cursor. Works if the other native principal is dead. `holder.c:5712–5717`; `protocol.md:153,165,205`; `g4-bind-design.md:139,143`. | One authorship amendment | Adopt |
| (vi) Prewrite a self-report or use `exit` | Existing reader `exit` | Before the write returns there is no observed short count. Afterward poison forbids reporting there. `exit` requires an actual terminal observation targeting `result`, and the holder cannot write it. `protocol.md:155,164–165`; `holder.c:1684–1695`. | New tag or changed `exit` meaning | Reject |

## 3. Decisions

1. **Meaning amendment.** Narrow attempt 5’s “cursor gap detected by the reader” to a verified gap in another principal’s source while the reader’s own source remains appendable. Assign an own-source refusal by either native writer to the controller. The prior division assigned the live reader to write even at the disputed cut. `b4-w3-g4-impl-c-task.md:504–516`; `protocol.md:165`.
2. **Detection.** For an established source, `0 < write return < exact row length` is sufficient for immediate local veto. So is a pinned, existing-only reopen that demonstrates a `cursor.previous` or covered-prefix proof mismatch against independently established coverage. An absent proof stage by itself establishes lack of qualification, not a cursor gap. `holder.c:1675–1711`;
`protocol.md:153,172–178,202`.
3. **Latch.** At detection, close local gates, disarm all subjects including siblings, suppress further appends and take the registered refusal exit. No second resume, notice, consume return or proof completion follows detection. `inspection_only` is the reducer counterpart of this native veto. `b4-w3-g4-impl-c-task.md:490–503`; `protocol.md:205`; `prep_types.py:750–774`.
4. **Recovery.** The controller establishes the cause from the registered originals. Closure, expiry and actual death retain their existing evidence rules. If the available bytes cannot establish a gap, retain inspection and the explicitly missing phase. EOF alone supplies neither the cause nor a wait status. `g4-bind-design.md:137–143`; `protocol.md:165,202,205`.
5. **Seal cuts.** Adopt the parent candidate with §E’s target qualification. Preserve every reconciled complete original for physical sequencing. At the two seal cuts use the qualified consume, else the qualified seal, else the preceding established tip. Only a qualified pair earns milestone credit. `protocol.md:165,176–178,200–202`; `g4-bind-design-record.md:673–684`.

## 4. Own-source gap rule

**Binding extension to the division bullet, after `b4-w3-g4-impl-c-task.md:516` (meaning amendment).**

> For `cursor-gap`, “detected by the reader” assigns native authorship when the reader independently verifies a discontinuity in another principal’s established source and its own registered source can accept the loss. Preserve the attempt-9 L04 genesis projection and the existing assignments for other reasons.
>
> A reader or holder detecting a discontinuity in its own established source shall veto at detection, suppress every further journal write, preserve the covered prefix and actual suffix, close local gates and take the registered refusal exit. It emits neither an own-source `loss` nor a journal `exit` for this refusal.
>
> The surviving controller shall independently reopen and verify the discontinuity and author `cursor-gap` on its own registered source. Reconcile the settled prefixes and account for each loss once. A live peer follows its existing observation and shutdown rules. No peer-election or holder cleanup handler is introduced. State this division in PROJECTIONS.md and DELTA.md.
>
> Clarifying annotation (addendum 14, round A-15) on the controller paragraph above (chain-68 `:2869`). The filed paragraph is preserved; the annotation conditions the controller append it directs (controller-duty meaning amendment). Read it with the following:
>
> **Addendum 14.** Apply the controller’s verification duty in every own-source recovery. Before a
> controller append, reconcile the settled reader originals. A qualified reader loss under the
> first paragraph accounts for that same gap once. The controller authors only on verified absence
> and records coverage, preserved suffix and terminal or explicitly missing phases in either case.

**Binding §4 projection rows, insert after `b4-w3-g4-impl-c-task.md:340`, before `:342` (meaning amendment).** These extend the table for both native writers, including their marker and proof writes.

> | Role and step | J2 primitive | Required projection |
> |---|---|---|
> | Reader · own-source gap | `holder.c:1627,1675–1711,5712–5717`; `reader.c:51–53,754,786` | On a positive short append or verified own-source continuity mismatch, latch veto, disarm siblings, close gates and preserve all bytes. Keep the journal poisoned through refusal exit. Append nothing further and issue no resume. |
> | Holder · own-source gap | `holder.c:1557–1558,1675–1711,5443,5712–5717` | Apply the same detection, poison and veto to the holder source. Preserve all bytes, close local gates and exit by refusal. Append nothing further. Send no consume return and start no further qualification or wait. |
> | Coordinator · own-source gap recovery | Registered reopen and prefix comparison as at `:340` | Reconcile both native streams, independently verify the affected cursor and discontinuity, and account for missing native phases. Write the existing `cursor-gap` loss on the controller source under §E. Round D, not Round C. |

**Controller row.** Use the controller’s registered `writer`, birth and source cursor. Advance the physical global sequence and applicable per-TID position once from the reconciled complete originals. The affected writer’s torn line consumes no position. Keep the §E common and appended field order. `protocol.md:153,155,165`; `prep_types.py:569–592`.

| Field | Required value |
|---|---|
| `target` | Digest of the last complete session tip, subject to the two seal-cut targets in decision 5. A complete proof row can advance the physical tip without becoming the qualified target. |
| `last_covered` | Exact independently validated cursor of the **affected** registered reader or holder source, through its last continuous complete original. |
| `unknown_from` | `last_covered.length`, the byte offset where unknown coverage begins. Preserve all bytes beyond it. |
| `detected_ns` | Controller’s actual boot-monotonic detection time. Preserve independently available native timing separately. |
| `pending` | Digest of the exact outstanding held line, or `null` when none is outstanding at the cut. |
| `loss_count` | `last_covered.loss + 1`, using the affected cursor’s count. |
| `reason` | `cursor-gap`. The refusal exit does not by itself establish `reader-death` or `holder-death` as the cause. |

## 5. Insertions

**`g4-bind-design-record.md` after `:693`, before `:695` (change-control item).**

> ## Addendum 12 · The own-source cursor gap (round A-13)
>
> **Cause.** Round C attempt 23 stopped before its first edit. A positive short write of the reader’s `sync_proof(prefix)` leaves a live detector whose registered journal cannot accept the `loss` assigned by attempt 5. `b4-w3-g4-impl-c-attempt23-blocked.log:6995–7012`.
>
> **Authoring and review.** Read-only design against chain 64, `66b667a322ca847d2c2f29ead262b181b800d9bf`. Cross-family review pending.
>
> **Decision.** On a verified own-source gap the native reader or holder vetoes immediately, preserves the entire stream and takes refusal exit without another append. The controller independently verifies the affected source and authors `cursor-gap` on its own source under §E, including the existing seal-cut target rule.
>
> **Change control.** This meaning amendment narrows the attempt-5 division of `loss` authorship for “cursor gap detected by the reader” to a gap in another principal’s source with an intact reader journal. It assigns own-source gap recovery to Round D. Owner veto stops Round C and reopens this ruling.

**`g4-bind-design.md` after `:143` (meaning amendment to §5).**

> **Own-source cursor gap (addendum 12).** A reader or holder detecting a positive short write or independently verified discontinuity in its own established source latches veto, closes gates, preserves the bytes and takes refusal exit without another append. The controller independently verifies and authors `cursor-gap` under §E. An intact reader retains authorship for a verified peer-source gap.

**`protocol.md:165`, append to the existing meaning cell (clarifying cross-reference).**

> For own-source `cursor-gap` apply design §5, addendum 12. The controller extends its own registered cursor and reports coverage of the affected native source. The seal-cut target and physical sequence rules above apply.

**`protocol.md:205` and design `:137` need no inline change.** Their disarm, preservation, registered-handle and shutdown requirements apply directly. The new §5 note assigns the disputed writer. Addendum 11’s rows need no replacement. Its reopen and qualification rules still determine coverage, and observed closure or expiry retains terminal precedence. `g4-bind-design-record.md:679–693`.

**Round C reporting sentence, after the projection table at `b4-w3-g4-impl-c-task.md:342–343` (clarification).**

> In PROJECTIONS.md and DELTA.md identify each native detector, its detection-time veto, retained coverage and torn suffix, suppression of journal writes and registered refusal exit. Assign independent own-source gap verification and the controller-source `loss` to Round D.

**Round D scope, beside the coordinator projection at `b4-w3-g4-impl-c-task.md:340` (meaning amendment).**

> Round D, not Round C, shall independently verify an own-source discontinuity of either native principal, preserve the actual terminal evidence or explicitly missing phase, and author the §E `cursor-gap` loss under the controller’s registered identity. Apply the L02 accounting precedent and the existing seal-cut qualification rule.

**Round B-2 scope, after `g4-bind-design-record.md:609` (clarification).**

> Replay an own-source cursor gap from the last validated prefix and the independently supplied controller `loss` in the same loss operation. Keep torn bytes outside the originals. Preserve addendum 11’s seal-cut qualification cases and the existing checkpoint vectors and validator.

## 6. Round C consequence

The two native projection rows in §4 bind both normal append and refusal shutdown. A reopen mismatch must set or retain the same write suppression as a short append before cleanup can write. The reader retains J2’s poll-before-resume and `PTRACE_O_EXITKILL`. The holder retains its registered terminal paths. Only a principal still alive can perform its refusal exit. `holder.c:5712–5717`;
`reader.c:51–53,754,786`.

Round C records the code paths and evidence division in PROJECTIONS.md and DELTA.md. The evidence left for recovery is the actual source and observable refusal disposition. No final native journal line attests the latch. This ruling adds no syscall, reason, channel, tag or `_Static_assert`.

## 7. Round D scope

**Round D, not Round C.** As at L02, the controller uses registered handles, verifies births and reopens the affected source and the other session originals. It reconstructs continuous coverage and compares the actual suffix or mismatched link/proof. It accounts for the absent native loss and terminal row through independent shutdown evidence, actual wait status or an explicitly missing phase.
`g4-bind-design.md:139`; `protocol.md:165,205`.

The controller must not infer a native short count from EOF, manufacture a native `exit`, or count effects past coverage. If its evidence establishes the discontinuity, it writes the §4 row. If it cannot validate a row, inspection remains latched and the last validated prefix stands. `protocol.md:164–165,205`; `prep_types.py:750–774`.

## 8. Round B-2 scope

The pure reducer advances a registered source only on a validated complete original. A torn reader suffix remains external prefix evidence. In the existing pre-bind `loss` transition, a valid controller original advances the controller source and session position while `last_covered` names the reader. Absent or unusable loss evidence still returns `inspection_only=True` and `Reason.INSPECTION`.
`prep_types.py:569–592,750–774`.

Supply the original in that same transition: a later replay against the latched state returns immediately. This representation requires no replacement of an existing checkpoint vector or test. The inspected inputs establish the representation, not a claim that a named fixture already exercises it. The previously assigned B-2 proof and seal-target work still applies.
`prep_types.py:522–524,636–670`; `g4-bind-design-record.md:582–609`.

## 9. Residual

No G4 image has been executed. Attempt 23 issued no build command. The four Round C deliverables, function dispositions, closed projections, frame bounds and both builds remain unverified. Native refusal behaviour, controller verification and integrated replay remain unobserved. A real short write is first observable in a later qualified round. `b4-w3-g4-impl-c-attempt23-blocked.log:7002–7010`.

The poll-to-resume race remains as accepted. Pure replay cannot observe live fsync or the return of a native short write. Cross-family review and filing remain pending. `b4-w3-g4-impl-c-task.md:494–503`; `g4-bind-design-record.md:605–609`.

## 10. Owner sentence

Approve or veto freezing immediate native veto, byte preservation and refusal exit on an own-source gap, with independently verified controller authorship in Round D, preserving peer-gap authorship, seal qualification, terminal-wake precedence, the §E grammar and the checkpoint validator.

```text
ADDENDUM_A13_START
HEAD=66b667a322ca847d2c2f29ead262b181b800d9bf
quotes_checked=41
files_written=0
ADDENDUM_A13_END
```

# B4 W3 · G4 reader binding · addendum 12 filing note (parent)

Addendum 12 (round A-13) was filed at chain 65 after cross-family review r1 WITHHELD (MUST 1, SHOULD 0) on the drafted addendum `E/b4-w3-g4-bind-addendum-12.md` (139 lines, SHA-256 `b4d95fc9d6dd9982ad20453f8fb2ae07ebc338879c0c4d1ec2a00ff185d4f270`) and review r2 ACCEPTED (MUST 0, SHOULD 0) on the revision `E/b4-w3-g4-bind-addendum-12-r2.md` (139 lines, SHA-256 `ed1e90ae7e6c07a969a49d95ae2c2525ba74c38782347277662ce36df835f9d6`), whose only change is the options-table row (iv) (457 → 391 characters, five cells, both anchors and the verdict cell unchanged; diff −1/+1). The parent applied the reviewed r2 text: the record section was inserted after the addendum 11 section (after `:694` at HEAD `66b667a3`) with the “> ” insertion markers removed and its Authoring sentence completed at filing to the actual outcomes — the one at-filing edit the author reserved. The Round B-2 scope paragraph was inserted after the addendum 11 scope at `:609` (98-column wrap of the addendum's §5 block, tokens unchanged). In `protocol.md` the `loss` row (`:165`) was extended in its meaning cell by the addendum's three sentences; `:167` and `:205` are unchanged as the addendum directs. In `g4-bind-design.md` the note “Own-source cursor gap (addendum 12)” was inserted after `:143`. The Round C task edits the addendum names (`:340` projection rows, `:342–343` reporting and Round D scope, `:516` division bullet) are applied at chain 66 with the forward remap. Line numbers at HEAD `66b667a3` are cited as such; after this filing every record line from `:610` shifts by 4 and every line from `:695` by 10 more; every design line from `:144` shifts by 2; the protocol line count is unchanged; the copies filed below shift accordingly.

# B4 W3 · G4 reader binding · review r1 verdict on addendum 13 (verbatim, trailing spaces removed)

# B4 W3 · G4 binding · Addendum 13 (A-14) · cross-family review r1

BR-1: TRUE — addendum-13.md vs attempt2.log:936–1045,1046–1157; addendum-13-task.md §1; attempt24-blocked.log:6510–6530,1–2,6545–6551; refs/heads/w3-integration — reviewed file matches both log copies verbatim; 116 lines ≤180; status block shows `quotes_checked=51`, `files_written=0`, HEAD `7ed556ad…`; task §1 HEAD line equals log line 6516 (incl. repeated `cbc51296b9a0d`); real HEAD resolves to `7ed556adaa11d90a67004d0dcbc51296b9a0d813`.

BR-2: TRUE — protocol.md:139–140,166; g4-bind-design.md:257; record:2331,2450,2686,2699 — :139 names the store receipt and original public receipt hash, :140 names the original task receipt, :166 joins each row's original, :2331/:2450 stay generic, :2686/:2699 add the "task" qualifier, design:257 puts the task receipt at LV02; no authorized input makes the LV02 task receipt an LV01 input.

BR-3: TRUE — protocol.md:130,139,140,166,198; prep_types.py:555 — each options row cites the correct sentences and (i)/(ii)/(iv) rejections follow; (iii) "New surface: None" holds (no key/syscall/reason/channel/tag/_Static_assert added; state `receipt` pre-exists at :555; checkpoint vectors/validator unchanged).

BR-4: TRUE — protocol.md:44–45,96–97,130,139; holder.c:2773–2821,4995,6653–6663 — prepare-store registration, PM pins, action/nonce match and reopen-at-source each supported; `read_checkpoint` (:4995), `resolve_original` (:6653–6663), `publish_receipt` fsync/readback (:2773–2821) exist and match decision 2; LV01 registration is the existing §C issuance, not new surface.

BR-5: TRUE — prep_types.py:448–459,522–524,555,606–610,636–670 — `_pair` hashes `ctx["receipt"]` against `a["receipt"]` (:649–657), stores `receipt=a.get("receipt", s.receipt)` (:658–670); `receipt=None` at :555; `_decision` rehashes seal/receipt/proposal/acceptance originals (:606–610), so campaign.bind rehash matches decision 4.

BR-6: TRUE — protocol.md:195–203; impl-c-task.md:157–160 — decision 5's eleven keys, order, types, 618-byte bound and once-only credit match both anchors.

BR-7: FALSE — record:2686,2699,588–590,600–613,707–709; task:360; protocol:139,166,198; design:143,145 — all anchors are right, but the §6 annotation and the Round C replacement row rewrite/drop non-receipt sentences rather than changing only the receipt sentence.

BR-8: TRUE — test_g4_protocol.py:100–107,154–169,191–193,554–559; record:600–603 — replay builds different bytes per row (:164), §C reply uses a separate public receipt (:192–193), reply test matches; `pair(..., receipt=)` supports the substitution vectors; no conflict with "keep all addendum 10 cases / checkpoint vectors unchanged".

BR-9: TRUE — protocol:139,166,198; design:143,145; addendum §8/§9 — no protocol/design text amended; §8 states no G4 image executed; §9 is one owner sentence; author (codex gpt-6.2-astra) ≠ reviewer (deepseek); nothing depends on the author model.

BR-10: TRUE — record:698–707,2651–2660 — record section, two annotations, B-2 sentence, task row, PROJECTIONS/DELTA statement all present and unambiguous; no contradiction with addendum 12's filed text or addendum 11's amendment paragraph.

MUST: 1   SHOULD: 0

MUST-1 (BR-7). The Round C §4 replacement row and the §5 "Round C task" copy (and the addendum 11 §6 annotation at record `:2686`) do not preserve every non-receipt sentence of the filed rows. Filed `task:360` cell 3 reads: "Project existing-only registered lookup and `resolve_original` onto the reader journal. Verify the LF-inclusive seal digest, coverage, prefix, receipt and registration. Reopen the reader marker and its three proof rows. Compare the original task receipt, LF-inclusive digests, physical positions and registered operands." The addendum's replacement drops sentence 1 and rewrites sentences 2–3 ("Reopen the registered reader seal and three proof rows. Verify LF-inclusive digests, coverage, prefix, physical positions and registered operands."). Change the replacement row to keep sentences 1–3 verbatim and alter only the receipt sentence, e.g.: `> | Holder · reopen | \`holder.c:6653–6663,4995\` | Project existing-only registered lookup and \`resolve_original\` onto the reader journal. Verify the LF-inclusive seal digest, coverage, prefix, receipt and registration. Reopen the reader marker and its three proof rows. Reopen existing-only the registered original for the cut (LV01 verified store receipt, LV02 task receipt) and match SHA-256 of its exact bytes to the seal member and the authenticated notice \`receipt\`; mismatch: \`packet_binding\`. |` The §6 annotation at record `:2686` must likewise keep "Reopen the reader marker and its three proof rows." verbatim and change only "Compare the original task receipt, …" — its "Reopen the registered reader marker and three proof rows. Check LF-inclusive digests, coverage, prefix, positions and registered operands." alters a non-receipt sentence and the non-receipt clauses of the receipt sentence.

Decision: WITHHELD
anchors_opened=50

```text
ADDENDUM_A14_REVIEW_R1
Decision: WITHHELD
ADDENDUM_A14_REVIEW_R1_END
```

# B4 W3 · G4 reader binding · review r2 verdict on addendum 13 r2 (verbatim, trailing spaces removed)

# B4 W3 · G4 reader binding · Addendum 13 (A-14) · cross-family review r2

RR-1: TRUE — refs/heads/w3-integration; r2.md (whole, :40-83 raw); r1.md:40-83 raw; r2.diff; r2-reviewed-input.txt; r2.log:160-190 — HEAD resolves to `7ed556adaa11d90a67004d0dcbc51296b9a0d813`; the diff is exactly −3+3 (ROW_RC at `:47`/`:79` without `> `, ROW_A11S6 at `:67` with `> `), the r2 log's two code-block copies of both rows are verbatim-identical, its status block shows `quotes_checked=2`/`files_written=0`/HEAD `7ed556ad…`, and grep finds no line ≥401 chars, no trailing whitespace, no tab.

RR-2: TRUE — task:360; record:2686; r2.md:40-43,89-91; protocol.md:139-140,198 — cell by cell, ROW_RC and ROW_A11S6 keep cells 1–2 and every non-receipt sentence/clause byte-identical and change only "the original task receipt" to the cut's SHA-256 operand; the compressed "SHA-256(LV01 store/LV02 task)" is unambiguous because §4 `:42` names the LV01 verified §C store receipt and the LV02 original task receipt, §6 `:89` resolves "the cut's receipt from its registered source", and protocol `:139`/`:140`/`:198` pin store-vs-task plus the three-way comparison — no further revision is needed within 400 characters.

RR-3: TRUE — r2.md:24,29; r1.md:40-43,71,75,83 vs r2.md — both rows read as option (iii) "Original registered for the cut" (`:24`) and decision 1 (`:29`); the retained clause "LF-inclusive digests, physical positions and registered operands" is verbatim; §4's normative paragraphs, the §7 "Keep …" (`:71`), the B-2 sentence (`:75`) and the PROJECTIONS/DELTA statement (`:83`) are byte-identical to r1.

RR-4: TRUE — r2.md:47,67,79; r2.log:160-190; r2b.log:100-121 — each row is one physical line of 399 (ROW_RC, no prefix) and 398 (ROW_A11S6, with `> `) characters ≤400, a well-formed three-cell table row with no tab; author `codex gpt-6.2-astra` ≠ reviewer `deepseek/deepseek-v4-pro`; nothing depends on the author model; §8/§9 are unchanged (no diff hunk past `:79`) and §8 states no G4 image executed.

MUST: 0   SHOULD: 0

Decision: ACCEPTED
anchors_opened=13

```text
ADDENDUM_A14_REVIEW_R2
Decision: ACCEPTED
ADDENDUM_A14_REVIEW_R2_END
```

# B4 W3 · G4 reader binding · Addendum 13 (round A-14) · The original receipt at each verify cut · r2 as filed

# B4 W3 · G4 reader binding · Addendum 13 · The original receipt at each verify cut (round A-14)

## 1. Gap confirmed

Protocol §D defines the original verified store receipt at LV01 `verify-store` and the original task receipt at LV02 `seal-admission`; no authorized input makes the LV02 task receipt an LV01 input. `protocol.md:139–140`, `g4-bind-design.md:257`.

- **§D.** LV01 requires the original public receipt hash and an independent existing-only store reopen. LV02 requires verified LV01 as predecessor and names the original task actor and receipt. The common `seal` row joins each row’s verified effects to its original receipt. `protocol.md:139–140,166`.
- **§C.** The successful reply binds the public receipt exactly as produced to the action, stimulus nonce and B under the same registration. PM pins issuer and issuance source. `check_reply` compares B, correlates action and nonce, and hashes independently supplied bytes. Its caller supplies their provenance. `protocol.md:44–45,96–97,130`, `prep_types.py:448–459`.
- **§E.** At both cuts the holder compares authenticated notice `receipt:H` to the seal member and the digest of the independently registered original. The notice cannot select the source. `protocol.md:195–200`.
- **Reducer.** Both transitions use `seal`/`consume`. `_pair` selects LV01 or LV02 by event and compares the supplied original to the seal. A successful pair stores its receipt digest. The later `campaign.bind` checks the LV02 digest. `prep_types.py:522–524,555,606–610,636–670`.
- **Addendum 10.** Decision 1 requires the pair, original receipt, registered challenge and consumption interval. Its holder row requires the receipt and registration at the cut. Both agree with §D and §E. `g4-bind-design-record.md:2331,2450`.
- **Addendum 11.** The holder projection and the B-2 sentence both qualify the original as “task.” The latter reserves `ctx["receipt"]` for the seal operand and assigns fsync evidence to `sync_proof`. That separation applies at both cuts. `g4-bind-design-record.md:2683–2690,2694–2700,588–592`.
- **Round C.** The task carries the same qualifier. Applied literally, it leaves a valid LV01 session checkpointed while waiting for a receipt that first arises at LV02. The decisive chronology is “The original task receipt and first snapshot arise at LV02.” The nearby designation sentence concerns original-channel access. `b4-w3-g4-impl-c-task.md:360`, `g4-bind-design.md:257`, `protocol.md:140`.
- **Scope of the conflict.** Addendum 10 preserves the original of the cut. Addendum 11 changes qualification and loss targeting while preserving the notice’s reference to the seal and its operands. Neither redefines the receipt in `protocol.md:139,166,198`. The conflicting qualifier and its carried copies are the gap. `g4-bind-design-record.md:2331,2450,2651–2660,2686,2699`.

The attempt-24 quotation matches the log, including its literal `HEAD=` line. The clean checkout and chain-66 bundle agree on the HEAD in the status block. `b4-w3-g4-impl-c-attempt24-blocked.log:6510–6525,6528–6530`.

## 2. Options evaluated

| Option | J2/protocol primitive reused | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|
| (i) Task receipt at both cuts | Existing lookup against the LV02 task registration | Satisfies `:140` only at LV02. At LV01 it cannot supply the store hash (`:139`), join the row original (`:166`) or compare its digest (`:198`). LV02 requires verified LV01. | Introduces a future prerequisite | Reject. A valid LV01 session cannot advance. |
| (ii) Skip LV01 comparison | Reader-journal reopen and seal hash alone | Omits the original public receipt hash (`:139`), leaves the join to the original receipt unchecked (`:166`) and omits the holder’s digest comparison (`:198`). | Removes an independent check | Reject. A matching seal and notice cannot establish the receipt’s provenance. |
| (iii) Original registered for the cut | §C retention, PM pins, J2 existing-only lookup and `resolve_original` | Satisfies `:130,139,140,166,198`. LV01 reopens the registered `prepare-store` issuance. LV02 reopens the original task receipt. | None | Adopt. Both cuts can meet their stated prerequisites. |
| (iv) Amend §D to rename the LV01 operand | Existing seal and notice could carry another digest | A different original replaces the public receipt required at `:130,139` and changes the join at `:166,198`. A second name for the same bytes resolves nothing in §D. | Changed operand contract or redundant alias | Reject. The projection is the text requiring correction. |

## 3. Decisions

1. **Holder.** At LV01 use the `prepare-store` issuance registration for the selected entry in the independently held B. Match its PM-pinned `receipt_issuer` and `receipt_source`, action and active stimulus nonce. Reopen the public original retained at that source exactly as produced. At LV02 reopen the registered original task receipt. `protocol.md:44–45,96–97,130,139–140,197–198`.
2. **Independent access.** Project J2’s existing-only registered lookup and `resolve_original` using the holder’s own registration and source pin. The reader stream supplies the seal and proof rows. The issuance source supplies the LV01 receipt bytes independently of that stream. `publish_receipt` supplies the fsync and pinned-prefix readback pattern. `holder.c:2773–2821,4995,6653–6663`,
`b4-w3-g4-impl-c-task.md:201–204`.
3. **Reducer.** The replay caller supplies the cut’s original bytes in `ctx["receipt"]`. `_pair` checks their SHA-256 against `a["receipt"]` and checks the consume target against the exact seal. Notice authentication and comparison belong to the holder. The registered challenge and interval retain their existing separate checks. `prep_types.py:649–657,665–670`, `protocol.md:196–200`.
4. **State and bind.** State starts with `receipt=None`. The checkpoint preserves it. A successful `verify-store` stores the store digest. A successful `seal-admission` replaces it with the task digest and stores the LV02 seal digest. At `campaign.bind`, `_decision` rehashes each principal’s originals and checks its bind record against that LV02 seal and receipt.
`prep_types.py:555,606–610,639–646,658–670`.
5. **Notice.** Keep the eleven keys in order: `schema_version,b,id,writer_birth,subject,tid,stimulus_nonce,seq,proof,prefix,receipt`. `receipt:H` names the seal operand for the expected cut. Authentication, types, compact framing, 618-byte bound and once-only credit remain as filed. `protocol.md:195–203`, `b4-w3-g4-impl-c-task.md:157–160`.
6. **Change control.** This is a clarification. It restores §D’s explicit operand in the holder and B-2 projections. It adds no key, syscall, reason, channel, tag or `_Static_assert`. The checkpoint vectors and validator stay unchanged. `protocol.md:139–140,166,198`, `g4-bind-design-record.md:600–613,2686,2699`.

## 4. Receipt operand per cut

Before appending `consume`, the holder shall establish `SHA-256(reopened original bytes) == seal.receipt == authenticated notice.receipt`. Hash the receipt exactly as issued. Hash the canonical seal including its LF. Independently verify the covered predecessor, physical positions, registration and the reader’s three proof rows. `protocol.md:130,195–200`.

At LV01 the original is the verified §C public store receipt under the same `prepare-store` registration. At LV02 it is the original task receipt under the `seal-admission` registration. A wrong receipt or binding yields `packet_binding`. A missing durable original, transition operand or required coverage yields `reader_coverage_required`. Expiry yields `deadline`. None advances the milestone.
`protocol.md:139–140,203`.

Round C §4 replacement row, ready to file as an annotation to `b4-w3-g4-impl-c-task.md:360`:

| Holder · reopen | `holder.c:6653–6663,4995` | Project existing-only registered lookup and `resolve_original` onto the reader journal. Verify the LF-inclusive seal digest, coverage, prefix, receipt and registration. Reopen the reader marker and its three proof rows. Compare seal/notice `receipt` to SHA-256(LV01 store/LV02 task), LF-inclusive digests, physical positions and registered operands. |

## 5. Insertions

**Design record.** After `g4-bind-design-record.md:707` and blank line `:708`, before heading `:709`, file this section:

> ## Addendum 13 · The original receipt at each verify cut (round A-14)
>
> **Cause.** Round C attempt 24 stopped before its first edit. The addendum 11 holder projection calls for a task receipt at LV01, while §D requires the verified store receipt there and the task receipt first arises at LV02.
>
> **Authoring.** Read-only design against chain 66, `7ed556adaa11d90a67004d0dcbc51296b9a0d813`. `b4-w3-g4-impl-c-attempt24-blocked.log:6510–6525`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** The holder compares the authenticated notice and seal receipt members with SHA-256 of the registered original for the cut. The reducer compares that original with the seal. Use the verified public store receipt at LV01 `verify-store` and the original task receipt at LV02 `seal-admission`.
>
> **Change control.** Clarification of addendum 11 §6 and §7 and their carried copies. Protocol §D and §E retain their receipt operands and checks. Owner veto stops Round C and reopens this ruling.

**Addendum 11 §6.** Clarifying annotation at `g4-bind-design-record.md:2686`. Preserve the filed row. Its historical task reference is chain-62 numbering; the corresponding chain-66 projection rows are at `b4-w3-g4-impl-c-task.md:357–364`. Read the row as follows:

> | Holder · authenticate and reopen | Existing addendum 10 projections at task `:305–307` | Check peer, ancillary data, live handles and notice. Reopen the reader marker and its three proof rows. Compare seal and notice `receipt` to SHA-256 of the registered original (LV01 verified §C store receipt, LV02 original task receipt), LF-inclusive digests, physical positions and registered operands. |

**Addendum 11 §7.** Clarifying annotation at `g4-bind-design-record.md:2699` and its carried sentence at `:588–590`. Preserve both filed copies. Read the sentence beginning “Keep” as follows:

> Keep `ctx["receipt"]` exclusively for the original receipt registered for the cut at `prep_types.py:653–654`: the verified store receipt at LV01 `verify-store` and the original task receipt at LV02 `seal-admission`.

**Binding Round B-2 scope.** After `g4-bind-design-record.md:611–613`, before `:614`, insert this clarification:

> Supply the independently registered original receipt bytes in `ctx["receipt"]` at each verify pair (LV01 verified §C store receipt, LV02 original task receipt), carry each accepted seal’s receipt digest in state, and keep fsync evidence in the separate `sync_proof` sequences.

**Round C task.** Clarifying annotation at `b4-w3-g4-impl-c-task.md:360`. Preserve the filed copy. Apply this replacement row:

| Holder · reopen | `holder.c:6653–6663,4995` | Project existing-only registered lookup and `resolve_original` onto the reader journal. Verify the LF-inclusive seal digest, coverage, prefix, receipt and registration. Reopen the reader marker and its three proof rows. Compare seal/notice `receipt` to SHA-256(LV01 store/LV02 task), LF-inclusive digests, physical positions and registered operands. |

**Round C reporting.** Under the §E seal-cut entry in both `PROJECTIONS.md` and `DELTA.md`, as directed by `b4-w3-g4-impl-c-task.md:178–180,208`, use this statement:

> The holder reopens the §C verified store receipt for LV01 `verify-store` and the original task receipt for LV02 `seal-admission` through the cut’s independent registration. Before consume, it matches SHA-256 of the exact original to both the sealed and authenticated notice `receipt`. A mismatch refuses `packet_binding`. Missing original or coverage refuses `reader_coverage_required`.

**Protocol and design notes.** `protocol.md:139` already names the store receipt and its hash. `:166` already joins the row to its original. `:198` already requires the three-way comparison. Each stands without a note. `g4-bind-design.md:143` governs qualification and `:145` governs cursor gaps. Neither rule changes, so no note follows `:145`.

## 6. Round C consequence

The holder performs two independent reopens. It resolves the reader seal and following proof rows from the continuing reader cursor, then resolves the cut’s receipt from its registered source. The notice supplies neither a path nor an original. The challenge and interval still come from the holder’s existing fixture registration. `protocol.md:197–200`, `b4-w3-g4-impl-c-task.md:166–175`.

Only a matching, qualified reader seal permits the holder to append and qualify its consume. Retain the existing send-once projection and the `publish_receipt` sync/readback pattern. J2 `durable` and `consume_durable` describe fsync evidence; neither supplies the store or task receipt. `reader.c:1387`, `holder.c:2773–2821`, `g4-bind-design-record.md:2685–2689,2699`.

## 7. Round B-2 scope

The existing positive replay already distinguishes the two receipts. It constructs different LF-terminated bytes from `row`, seals each digest, passes the matching bytes through `pair`, and uses the final LV02 bytes for both bind originals. The chronology test replays both transitions. A new positive vector solely to distinguish the two byte strings is unnecessary.
`test_g4_protocol.py:100–107,154–185,516–526`.

The §C reply test uses a separate synthetic public receipt. When updating the existing successful pair fixture for addendum 11, use the same LV01 original for the §C reply and the LV01 seal. Exercise cross-cut substitution in both directions with otherwise valid proofs and assert `packet_binding` and no phase advance. Preserve the existing wrong-receipt, target and expiry cases.
`test_g4_protocol.py:166–169,191–193,554–559`, `g4-bind-design-record.md:600–609`.

## 8. Residual

No G4 image has been executed. Attempt 24 made no edit or build. Native source conformance, function dispositions, projection and frame-bound checks, builds and B-2 proof replay remain unverified. The holder’s actual existing-only reopen of the §C issuance at LV01, including its source binding and comparison before consume, is first observed in a later qualified round. Pure replay cannot establish
live reopen or fsync.

## 9. Owner sentence

Approve or veto freezing the verified §C store receipt at LV01 and the original task receipt at LV02 for holder comparison and reducer replay, with the existing notice, proof sequence, refusal reasons, implementation surface and checkpoint validator unchanged.

```text
ADDENDUM_A14_START
HEAD=7ed556adaa11d90a67004d0dcbc51296b9a0d813
quotes_checked=51
files_written=0
ADDENDUM_A14_END
```

# B4 W3 · G4 reader binding · addendum 13 filing note (parent)

Addendum 13 (round A-14) was filed at chain 67 after cross-family review r1 WITHHELD (MUST 1, SHOULD 0) on the drafted addendum `E/b4-w3-g4-bind-addendum-13.md` (116 lines, SHA-256 `d230ac526137f67397ba2f897ee523813b951a8025b58355fc06b3dfb871ae78`) and review r2 ACCEPTED (MUST 0, SHOULD 0) on the revision `E/b4-w3-g4-bind-addendum-13-r2.md` (116 lines, SHA-256 `da48e56fc95c4c96402631ef6e9a6f47a0a26b53b9e2b105622abb5bc394dafc`), whose only changes are the §4 replacement row (`:47`), the addendum 11 §6 annotation row (`:67`) and the §5 “Round C task” copy (`:79`): the author's r2 rows keep cells 1–2 and every non-receipt sentence and clause of the filed rows and change only the operand of the receipt comparison (diff −3/+3). `ROW_RC` (399 characters) is filed without the “> ” prefix its r1 line carried because with it the line would be 401 characters; a second authoring pass that asked for the operand spelled out in full stopped on the 400-character limit (`ROW_RC` has 345 fixed characters) and changed nothing. The parent applied the reviewed r2 text: the record section was inserted after the addendum 12 section (after `:708` at HEAD `7ed556ad`) with the “> ” insertion markers removed, verbatim; the addendum 11 §6 row (`:2686`) is preserved and its clarifying annotation with the author's row follows the §6 table; the addendum 11 §7 “Keep” sentence (`:2699`) and its carried copy (`:588–590`) are preserved and each is followed by the clarifying annotation; the Round B-2 scope sentence was inserted after the addendum 12 scope at `:613` (98-column wrap of the addendum's §5 line, tokens unchanged). `protocol.md` and `g4-bind-design.md` are unchanged as the addendum directs (a clarification: new surface none). The Round C task edits the addendum names (the `:360` replacement row and the PROJECTIONS/DELTA statement) are applied at chain 68 with the task re-pin. Line numbers at HEAD `7ed556ad` are cited as such; after this filing every record line from `:593` shifts by 6, from `:614` by 9, from `:709` by 21, from `:2691` by 25 and from `:2700` by 31; the copies filed below shift accordingly.

# B4 W3 · G4 reader binding · review r1 verdict on addendum 14 (verbatim, trailing spaces removed)

# Cross-family review r1 — Addendum 14 (round A-15) · once-only authorship of a holder-source `cursor-gap`

BR-1: TRUE — `-14.md`, `-14-raw.md`, `-14.diff`, `-14.log:853-861,982-994`, `-14-r2.log:104,117`, `-14-r2-task.md`, `blocked.log:7403-7412,7416-7420` — reviewed file equals the raw text plus exactly ten whitespace-only folds and the r2 row (399 chars); 130 lines ≤180, no line >400 chars, no tab or trailing whitespace (grep `[ \t]+$`, `\t`, `^.{401,}$` all empty); status block shows `quotes_checked=45`, `files_written=0`, `HEAD=9ffcb9a9…`; the task §1 quote matches blocked log `:7416–7420`.
BR-2: TRUE — record `:2835,2865,714,2854,2867-2869`, task `:228-231,394,406-409,583-589`, `protocol.md:153,165`, `prep_types.py:330-334,752-774` — `:2865` assigns the reader when it verifies another principal's source and its own can accept; `:714/:2854/:2869` make the controller append unconditional; the task carries both duties without order; §E refuses a duplicate while two rows each pass `last_covered.loss + 1` in isolation; the reducer returns `INSPECTION` at `:754-755` before any second ingestion; no authorized input already settles the precedence.
BR-3: TRUE — `protocol.md:153,165`, `prep_types.py:754-755`, record `:2835,2865,2869`, design `:145` — each row cites the right sentences and the rejections of (i)/(iii)/(iv) follow; option (ii) adds only the precedence condition on the existing Round D reopen, and decisions 1–4 plus the insertions add no key, syscall, reason, channel, tag or `_Static_assert` and leave the checkpoint vectors and validator unchanged.
BR-4: TRUE — record `:2835,2848,2855-2857,2865-2869,2875-2876,2881-2889`, `holder.c:6653-6663`, `protocol.md:165` — decision 1 is supported; the inserted row's `holder.c:6653–6663` registered lookup and `resolve_original` exist and do what the row says; the §6 field derivation matches `:165` (target/last_covered/unknown_from/pending/loss_count/reason); `:2886`'s "Controller's actual … detection time" is scoped to the controller row (`:2879`), and `:165`'s `detected_ns` is writer-agnostic, so "each detector supplies its own time" is already covered and needs no annotation.
BR-5: TRUE — record `:2869,2879,2883-2889,2936-2939`, `protocol.md:153,165,205`, design `:137,141` — the controller verifies in every case, reconciles the reader's settled originals, matches the same discontinuity, names the three absence cases, authors once only on verified absence and otherwise leaves inspection latched; "a qualified reader original stands even if the reader subsequently dies" conflicts with no death rule (the reader's durable prefix is preserved at `:205`).
BR-6: TRUE — record `:714,2869,2877,2921`, design `:145` — the unconditional controller append in each of these is now conditioned, so a narrow meaning amendment (plus a clarification of the reader assignment) is justified; §9 is one sentence covering exactly that change.
BR-7: TRUE — task `:227,228-231,393,394,398-400,406-409,583-588,589`, record `:620-622,623,728,729,730,2869`, design `:145`, `protocol.md:165` — every replacement changes only the controller duty and reader assignment; the reader row fits the §4 table after `:393`; both inserted table rows ≤400 chars; `:620-622` is addendum 13's Round B-2 receipt instruction and `:623` is blank; the record/design annotations preserve the filed paragraphs; `protocol.md:165` needs no insertion (the design annotation supplies precedence and `:165` already defers to design §5).
BR-8: TRUE — `test_g4_protocol.py:187-190,531-538,638-653`, record `:2923-2925` — the B-2 vector (holder-prefix mismatch, appendable reader source, exact reader original in the same `loss` operation, then a controller duplicate returning `INSPECTION`) is representable with the existing harness and consistent with addendum 12's B-2 sentence; it conflicts with nothing and preserves the controller fallback, seal-cut vectors and checkpoint validator.
BR-9: TRUE — §8 states no G4 image was executed; §9 is one owner sentence; author (`codex gpt-6.2-astra`) and reviewer (`deepseek`) are different families; nothing depends on the author model.
BR-10: TRUE — record `:708-716,718-728,2825-2939` — all filing pieces are present and unambiguous (record section, two annotations, Round D sentence, four task replacements, reader row, reporting lines); addendum 12 §4's first paragraph (`:2865`) stays verbatim and only its third (`:2869`) is conditioned; nothing contradicts addendum 13.

MUST: 0   SHOULD: 0

Decision: ACCEPTED

anchors_opened=76

```text
ADDENDUM_A15_REVIEW_R1
Decision: ACCEPTED
ADDENDUM_A15_REVIEW_R1_END
```

# B4 W3 · G4 reader binding · Addendum 14 (round A-15) · Once-only authorship of a holder-source cursor gap · as filed (E/b4-w3-g4-bind-addendum-14.md)

# B4 W3 · G4 reader binding · Addendum 14 (round A-15) · Once-only authorship of a holder-source `cursor-gap`

## 1. Gap confirmed

Addendum 12 assigns the same holder-source `cursor-gap` to the intact reader at `g4-bind-design-record.md:2865` and to the independently verifying controller at `:2869`, where “account for each loss once” requires a single accounting.

1. **Reader assignment confirmed.** At the ordinary consume cut the reader independently reopens the holder original. A verified discontinuity there qualifies for a reader-authored `loss` if the reader’s registered source can accept it. `g4-bind-design-record.md:2835,2848,2865` and `g4-bind-design.md:145`.
2. **Controller assignment confirmed.** The holder’s own-source veto suppresses every further holder append. The next paragraph directs the controller to verify and author, without an exception for an independently qualified reader original. The summary decision carries the same duty. `g4-bind-design-record.md:714,2854,2867–2869`.
3. **Task overlap confirmed.** The division bullet retains reader authorship. The coordinator projection, Round D sentence and carried extension require controller authorship without first checking the settled reader source. `b4-w3-g4-impl-c-task.md:228–231,394,406–409,583–589`.
4. **Protocol and reducer reading confirmed, with one distinction.** §E refuses duplicates. Its count is relative to the affected cursor, so two rows could each pass the count formula in isolation. The reducer ingests at most one. Once latched, it returns `INSPECTION` before inspecting a second record. `protocol.md:153,165` and `prep_types.py:330–334,752–774`.
5. **Precedents confirmed within their cuts.** The survivor accounts for reader death. At L02 the equipped holder can die before observing closure. At the seal cut only the controller attributes `reader-death`. Addendum 12 §7 specifically accounts for an *absent* native loss and terminal row. `g4-bind-design.md:137–143` and `g4-bind-design-record.md:2936–2939`.
6. **Order confirmed for the stated example.** The holder refuses without a consume append or return. The still-live reader can report only if its own reopen proves the mismatch. Round D reconciles settled native originals before authoring. Closure or a missing proof stage alone supplies no gap. `g4-bind-design-record.md:2835,2855–2858,2869,2876` and
`b4-w3-g4-impl-c-attempt25-blocked.log:7416–7420`.

## 2. Options evaluated

| Option | J2/protocol primitive reused | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|
| (i) Controller always appends a second loss | §E controller writer and cursor | `protocol.md:153` refuses a duplicate. At `:165` the same affected cursor gives the same `loss_count`; incrementing it again breaches the formula. `prep_types.py:754–755` returns before `:756–774` can ingest it. | Duplicate physical original with no second reducer accounting | Reject |
| (ii) Reader original stands, controller authors on verified absence | Pinned existing-only lookup, `resolve_original`, settled prefixes, §E `loss` | Retains `g4-bind-design-record.md:2865` and the once-only duty `:2869`. Conditions controller authorship on independent gap verification and absence of a qualified reader original. | One precedence condition on the existing Round D reopen | Adopt |
| (iii) Reserve every holder-source gap for the controller | Own-source refusal and controller reopen | Removes the ordinary reader report at `g4-bind-design-record.md:2835`, the assignment at `:2865` and the final sentence of `g4-bind-design.md:145`. | Removes an accepted native projection | Reject |
| (iv) First physical append wins, reducer tolerates the second | Global sequence and separate writer cursors | `protocol.md:153` orders complete originals. It grants no election. Tolerating a second accounted row conflicts with `g4-bind-design-record.md:2869` and the immediate return at `prep_types.py:754–755`. | Cross-writer race and a new reducer rule or duplicate disposition | Reject |

## 3. Decisions

1. **Round C implements the reader assignment.** At its existing peer reopen, an intact reader that independently verifies the holder gap shall append one §E `loss` on its own source and retain veto through shutdown. The holder takes own-source refusal immediately. No peer election or extra wait follows. `g4-bind-design-record.md:2835,2848,2855–2857,2865–2869,2875–2876`.
2. **Round D verifies in either case.** After native shutdown the controller shall reconcile both sources, verify the affected gap and inspect the reader’s qualified rows before deciding whether to append. A qualified reader original settles that loss. `g4-bind-design-record.md:2869,2879,2883–2889,2936–2939` and `protocol.md:153,165,205`.
3. **Round B-2 keeps the one-way inspection latch.** Supply the selected complete original in the first loss operation. A later controller duplicate receives `INSPECTION` with the same state. `prep_types.py:752–774` and `g4-bind-design-record.md:2923–2925`.
4. **Change control.** This clarifies the reader assignment and once-only accounting. It is a **narrow meaning amendment** to the controller duty. In the overlap, `g4-bind-design-record.md:714,2869,2877,2921` and the second sentence of `g4-bind-design.md:145` require the controller to author after verification. This ruling makes that append conditional. Independent verification remains mandatory.

## 4. Precedence rule

Round D shall use the registered handles and pinned, existing-only lookup, verify births and binding, and reopen the affected holder journal, the reader journal and the session originals needed to establish coverage, sequence, target and pending stop. Compare the actual holder bytes or link against independently established coverage. `holder.c:6653–6663` and
`g4-bind-design-record.md:2855–2859,2936–2939`.

Reconcile the reader’s settled complete rows through its validated prefix. Check a candidate’s exact bytes, registered reader identity and writer cursor, physical positions and §E fields at its cut. Match `reason=cursor-gap`, affected holder birth and source, `last_covered` and `unknown_from` to the **same observed discontinuity**. Each detector supplies its own time. A matching reason alone is
insufficient.

A qualified reader original stands even if the reader subsequently dies. The three absence cases are death before authoring, a reader source unable to accept the loss, or a reader that did not verify the gap. Each requires checking the settled originals. If absence and the discontinuity are both established, the controller writes once on its registered source. Unresolved evidence leaves inspection
latched at validated coverage.

In both branches record actual coverage, preserved suffix, detector evidence, pending stop, shutdown evidence, actual wait status or explicitly missing phases. Advance physical positions through reconciled complete originals only. At either seal cut target the qualified consume, else the qualified seal, else the preceding established tip. Only a qualified pair earns milestone credit.
`protocol.md:165,200–205`.

**Task §2, replace `b4-w3-g4-impl-c-task.md:228–231`** (controller-duty meaning amendment, continuing line 227 verbatim).

>   poisoned through refusal exit and no resume is issued. An intact reader that independently verifies a gap in the holder’s established source writes one §E `cursor-gap` on its own registered source.
>   Round D independently verifies the affected source and reconciles the settled reader originals. A qualified reader loss accounts for that gap. Only on verified absence does the controller author on its own registered source. Apply the addendum 11 seal-cut target rule in either case.

**Task §4, replace `b4-w3-g4-impl-c-task.md:394`** (controller-duty meaning amendment).

> | Coordinator · own-source gap recovery | Registered existing-only reopen and prefix comparison | Round D reconciles both settled streams, verifies the gap and checks qualified reader rows for that discontinuity. Retain the reader loss if present. Author once on the controller source only on verified absence. Record coverage, suffix and missing phases under §E. |

**Task Round D sentence, replace `b4-w3-g4-impl-c-task.md:406–409`** (controller-duty meaning amendment).

> Round D shall independently verify either native principal’s own-source discontinuity, reconcile the settled originals and account for actual terminal evidence or explicitly missing phases under the L02 precedent. Retain a qualified reader `cursor-gap` for the same discontinuity. Author the §E loss under the controller’s registered identity only on verified absence. Apply the existing seal-cut
> target rule.

**Task carried extension, replace `b4-w3-g4-impl-c-task.md:583–588`** (controller-duty meaning amendment, retaining line 589).

> For `cursor-gap`, an intact reader that independently verifies a discontinuity in the holder’s established source authors one §E loss on its registered source. A native principal detecting its own-source gap latches veto, preserves all bytes and takes refusal exit without another append.
> Round D independently verifies the gap and reconciles the settled registered originals. A qualified reader loss for that discontinuity supplies the accounting. The controller authors on its own source only after establishing that such a reader original is absent.

## 5. Insertions

**Record section.** Insert after `g4-bind-design-record.md:728` and its blank line `:729`, before the heading at `:730`.

> ## Addendum 14 · Once-only authorship of a holder-source cursor gap (round A-15)
>
> **Cause.** Round C attempt 25 stopped before its first edit. Addendum 12 assigned both the intact reader and the controller to author the same independently verified holder-source gap. `b4-w3-g4-impl-c-attempt25-blocked.log:7403–7412,7416–7420`.
>
> **Authoring.** Read-only design against chain 68, `9ffcb9a95e8e92b9de9c789179668e9fce3aaefb`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** The intact reader authors the §E loss when its registered reopen verifies the holder gap. After native shutdown the controller independently verifies the discontinuity and reconciles the reader’s settled registered originals. It authors on its own source only on verified absence of a qualified reader loss for that discontinuity.
>
> **Change control.** This conditions addendum 12’s controller append in the overlapping case. Its own-source veto, preservation, shutdown, physical sequencing and seal-cut qualification rules continue to apply. Owner veto stops Round C and reopens this ruling.

**Filed record annotation.** Attach after `g4-bind-design-record.md:2869`, preserving the filed paragraph (controller-duty meaning amendment).

> **Addendum 14.** Apply the controller’s verification duty in every own-source recovery. Before a controller append, reconcile the settled reader originals. A qualified reader loss under the first paragraph accounts for that same gap once. The controller authors only on verified absence and records coverage, preserved suffix and terminal or explicitly missing phases in either case.

**Filed design annotation.** Insert after `g4-bind-design.md:145`, preserving the filed paragraph (controller-duty meaning amendment).

> **Overlapping holder-source detection (addendum 14).** The intact reader authors its independently verified peer-source `cursor-gap`. After native shutdown the controller verifies the affected source and checks the settled reader originals. It authors on its own registered source only if it establishes the gap and the absence of a qualified reader loss for it.

**Protocol §E.** Disposition at `protocol.md:165` (clarification, no insertion).

> The row already permits the surviving reader and controller, distinguishes writer cursor from affected coverage, and refers own-source recovery to design §5. The design annotation supplies precedence. The §E row grammar, count, physical sequencing and seal-cut targets suffice.

**Binding Round D scope.** Insert in `g4-bind-design-record.md` immediately after `:622`, the final line of addendum 13’s Round B-2 receipt instruction at `:620–622` (controller-duty meaning amendment).

> Round D shall independently verify the affected native source and, after native shutdown, reconcile the settled registered originals. Keep a qualified reader loss for the same holder-source discontinuity. Author one §E controller loss only on verified absence. Record actual coverage, suffix and terminal evidence or missing phases in either case, applying the existing seal-cut target rule.

**Round C reader projection.** Insert after the holder own-source row at `b4-w3-g4-impl-c-task.md:393`, before the replacement coordinator row (clarification of native authorship).

> | Reader · verified holder-source gap | `holder.c:6653–6663` registered lookup and `resolve_original` | Compare the pinned holder original with established coverage. On verified discontinuity latch veto, disarm siblings, close gates and append one §E `cursor-gap` on the intact reader source with holder coverage. Preserve bytes and take shutdown without resume. |

**Round C reporting.** Replace `b4-w3-g4-impl-c-task.md:398–400` (native clarification and controller-duty meaning amendment).

> In PROJECTIONS.md and DELTA.md identify the detector, registered reopen, detection-time veto, covered cursor, actual suffix and shutdown. An own-source detector suppresses further writes through refusal exit. An intact reader independently verifying the holder gap writes the §E loss once. Round D verifies and reconciles in either case and authors only on verified absence of that reader original.

## 6. Round C consequence

At the ordinary consume cut the reader reopens the original in the **registered holder journal** against its retained holder prefix. A changed covered-prefix proof or `cursor.previous` can establish discontinuity even when no new consume exists. A missing consume, missing proof stage, EOF or peer closure alone cannot. `g4-bind-design-record.md:2835,2855–2858` and `holder.c:6653–6663`.

Use the reader’s registered `writer`, birth and append cursor. In §E order supply `target` from the last complete session tip subject to the seal-cut rule, the holder’s last independently validated continuous cursor as `last_covered`, its `length` as `unknown_from`, the reader’s actual boot-monotonic `detected_ns`, the outstanding held-line digest or `null` as `pending`, `last_covered.loss + 1`,
and `cursor-gap`.

The reader keeps veto latched, all subjects disarmed and local gates closed through shutdown. The holder preserves its entire stream, including any torn bytes, and takes refusal exit with no further write, consume return, qualification or wait. Record the division in both documents using §5. `g4-bind-design-record.md:2857,2865–2869,2875–2889` and `holder.c:1557–1558,1627,1675–1711,5712–5717`.

## 7. Round B-2 scope

Add a pure transition vector at the ordinary consume cut with established holder coverage, a verified holder-prefix mismatch and an appendable reader source. Replay from the validated prefix with `event="loss"` and the exact reader original in `context["record"]` **in that same operation**. Keep the mismatched or torn suffix outside the originals. `g4-bind-design-record.md:2923–2925`.

Assert the registered binding and reader append, affected holder cursor and count, target, detection time and pending digest. The accepted loss advances the reader cursor and physical sequence once, sets the tip to the reader original’s digest and returns `INSPECTION`. Submit a controller duplicate next and assert the identical state and `INSPECTION`, with no second ingestion.
`prep_types.py:285–288,330–334,752–774`.

No existing exercise identified in the specified inputs covers that case. L01–L12 contain no cursor-gap exercise. The golden loss uses `reader-death`, the release-boundary test supplies no record, and the pending-cut test reports reader coverage for `reader-death`. Preserve the controller fallback replay, seal-cut vectors and checkpoint validator. `g4-bind-design-record.md:2832,2925` and
`test_g4_protocol.py:187–190,531–538,638–653`.

## 8. Residual

No G4 image has been executed. Attempt 25 issued no compiler command. Its four deliverables, function dispositions, closed projections, frame bounds and both builds remain unverified. The reader’s authorship at an independently verified holder gap and the controller’s settled-source absence check await first observation in their later qualified rounds. The B-2 vector and cross-family disposition
are pending.

## 9. Owner sentence

Approval freezes one qualified reader loss or, on independent verification of gap and absence, one controller loss, preserving veto, shutdown, seal targets, checkpoint validation and the refusal reasons at `protocol.md:203` without adding a key, syscall, reason, channel, tag or `_Static_assert`; owner veto stops Round C.

# B4 W3 · G4 reader binding · addendum 14 filing note (parent)

Addendum 14 (round A-15) was filed at chain 69 after cross-family review r1 ACCEPTED (BR-1–BR-10 TRUE, MUST 0, SHOULD 0, anchors_opened=76) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-20T13:47:19Z–13:55:54Z (`E/b4-w3-g4-bind-addendum-14-review-r1.log`, SHA-256 `40ed5a9b9e1a130bd36d333297c571903a25ed9fa29b63eeb1d6509732d269eb`), on the applied text `E/b4-w3-g4-bind-addendum-14.md` (130 lines, SHA-256 `687ecd1d5e02ce72e689b13b14d0cc79ced0990bea46f30c108d04526338e8bc`). That text differs from the author's final message (`E/b4-w3-g4-bind-addendum-14-raw.md`, 120 lines, SHA-256 `d337b50fdc2360b23eac628a3e739db88bc55db1a0816959ea6053d6caf53025`, authored read-only by `codex gpt-6.2-astra`, 30,652 tokens, quotes_checked=45, files_written=0, `E/b4-w3-g4-bind-addendum-14.log`) only as `E/b4-w3-g4-bind-addendum-14.diff` (45 lines, SHA-256 `1b599c5bf953d2c574ed1110b23f318174614e53e3a77825140f32dfc4b853c1`) records: ten prose lines over the 400-character limit (403–437 characters, raw `:12,:32,:34,:36,:38,:51,:102,:110,:112,:116`) were each folded at whitespace into two lines with every token unchanged, and options-table row (ii) (raw `:19`, 402 characters) was replaced by the author's own minimal revision r2 (399 characters; the only change is the deleted word “at”; authored read-only by `codex gpt-6.2-astra`, 9,130 tokens, `E/b4-w3-g4-bind-addendum-14-r2.log`, task `E/b4-w3-g4-bind-addendum-14-r2-task.md`). Token check: every whitespace-delimited token of the raw text is present in the applied text except the deleted “at”; the only added token is the one “> ” blockquote continuation marker of a folded block-quoted line. The parent applied the reviewed text: the record section was inserted after the addendum 13 section (after `:729` at HEAD `9ffcb9a9`) with the “> ” insertion markers removed, verbatim, its “review pending” line included, this note being the disposition it announces; the addendum 12 §4 controller paragraph (`:2869`) is preserved and its annotation follows it in the same blockquote (98-column wrap of the addendum's §5 annotation, tokens unchanged); the Round D scope sentence was inserted after the addendum 13 receipt sentence at `:622` (5 lines, 98-column wrap of the addendum's §5 line, tokens unchanged); `g4-bind-design.md` gains the annotation paragraph after its `:145` (filed copy preserved, one blank line between, 352 → 354 lines); `protocol.md` is unchanged as the addendum directs (clarification, no insertion). The Round C task edits (the reader projection row after `:393` and the five replacements at `:228–231`, `:394`, `:398–400`, `:406–409`, `:583–588`) are applied at chain 70 with the task re-pin. Line numbers at HEAD `9ffcb9a9` are cited as such; after this filing every record line from `:623` shifts by 5, from `:730` by 17 and from `:2870` by 24; the copies filed below shift accordingly.

# B4 W3 · G4 reader binding · review r1 verdict on addendum 15 (verbatim, trailing spaces removed)

# B4 W3 · G4 reader binding · addendum 15 (round A-16) · cross-family review r1

BR-1: TRUE — diff (8 hunks), log :1648–1759 & :1840–1875, -15-raw.md, -15.md, attempt26 log :10392–10409 — reviewed file equals the log's two copies modulo the diff's whitespace-only folds; 115≤180 lines, only :19–:20 (exempt table rows) exceed 400 chars, grep shows no tab/trailing whitespace, status block `quotes_checked=78`/`files_written=0`/HEAD `acc7a64a…`; §1 quotation matches blocked log :10392–10396 and :10398–10409.

BR-2: TRUE — holder.c:594–600,634–637,657–661,839–850,2996; reader.c:583–593,944–950,962–966,995–1027; design :41,:149,:170–176,:178,:182,:188; protocol :147,:160–162; parent.py:43–47; task :17–22,:123,:356 — `reader.c:997` calls `observe_held` in `CLOSE_ENTRY`; `observe_held` is the stat/status+syscall+fd/fdinfo open-read-close procfs sample; `read_live_slot` only at OPEN_RETURN(:949)/SLEEP(:963); design `:176` closes §6 after the `:170–174` table and before `:178`; `held`/`consume`/`resume` carry only the kernel tuple; no authorized input makes SQLite an ACK operand — the gap is real.

BR-3: TRUE — design :41,:164,:173,:176,:188; protocol :130,:139,:143,:147; task :123; addendum §2 table — each option's "clause satisfied or breached" cites the right sentences; (i)/(ii)/(iv) rejections follow; (iii) adds no key/syscall/reason/channel/tag/field/enum/`_Static_assert` (`reader_coverage_required` already exists at protocol :130, task :123) and leaves checkpoint vectors/validator unchanged.

BR-4: TRUE — design :164,:173–176,:188; protocol :130,:139–140,:143,:194–200; record :500–505; task :441–445 — native stop kept; SQLite read assigned to the Round D scoped source; the Round D paragraph (mode=ro/query_only/one fresh tx/close/reopenable original + receipt SHA-256) matches `:176` (no immutable=1/raw copy/secret-column) and `:130` receipt proof; "no outstanding stop" is at `:195` inside the cited `:194–200`; absent-baseline "without creation" matches `:143`.

BR-5: TRUE — design :156–158,:176; protocol :134,:139–140,:143,:147; task :123,:445 — close-before-writer is consistent; `reader_coverage_required` is an existing reason; "verify cannot reconstruct a missing earlier observation" follows `:134`/`:143` (and design `:158` "cannot … manufacture a before sample").

BR-6: TRUE — design :164,:173,:176; record :499–505; addendum §10 — clarification is justified (accepted text already names both observations, their sources and per-release ordering); §10 is one sentence covering exactly the two frozen boundaries plus what is preserved.

BR-7: TRUE — record :623–627,:628,:735–745,:746,:747; design :164,:176; protocol :139,:143,:147; reader.c:995–1008 — record section after :745/:746 before :747; design annotations after :164/:176; protocol note after :143; Round D/B-2 paragraphs after :623–627 before blank :628; :995–1008 correctly spans `observe_held`(:997)+checks(:999–1006); :139/:147 need no extra insertion (the note applies to both).

BR-8: TRUE — prep_types.py:448–459,631–670; test_g4_protocol.py:100–107,154–169,554–559,627–636; record :562–565 — neither `_pair` nor `check_reply` consumes a scoped observation (only `ctx["receipt"]`/originals); the §5 replay is representable with the existing harness; consistent with addendum 8 B-2; keeps existing cases.

BR-9: TRUE — attempt26 log :10398–10409; addendum §9–§10 — no G4 image executed (no build/executed_images); §10 is one owner sentence; author (`codex gpt-6.2-astra`) and reviewer (`deepseek`) are different families; nothing depends on the author model.

BR-10: TRUE — record :423–628,:594–598,:735–745; protocol :194–200; addendum §4–§5 — all six filing artifacts are present and unambiguous; no contradiction with addenda 8/10/13/14 (`ctx["receipt"]` exclusivity, seal notice, stop ordering, cursor-gap authorship all preserved).

MUST: 0   SHOULD: 1

1. SHOULD — §9 Residual cites `` `protocol.md:134,404–406` ``; the `:404–406` is outside both the author task §2 (protocol `:134,:139,:143,:145,:147,:160–162`) and this review's authorized ranges (protocol `:130–135,:139–140,:143–147,:153–162,:194–205`). The claim ("first live exercise … belongs to a later qualified round") is already supported by the authorized `:134` ("Only the later live integration can establish origin, actual fsync, cross-reopen, liveness or timing"). Replace `` `protocol.md:134,404–406` `` with `` `protocol.md:134` `` (or have the parent verify :404–406 against the frozen inputs at filing).

Decision: ACCEPTED
anchors_opened=52

# B4 W3 · G4 reader binding · Addendum 15 (round A-16) · Ownership of the existing-only SQLite read at each cut · as filed (E/b4-w3-g4-bind-addendum-15.md)

# Addendum 15 · Ownership of the existing-only SQLite read at each cut (round A-16)

## 1. Gap confirmed

The wording leaves the transaction owner ambiguous. The pinned sources resolve it. At a held stop, `:164`’s “short read transaction” is the reader’s `observe_held` procfs sample, completed when its descriptor reads and closes succeed. No inspected clause makes SQLite evidence an operand of stop `held`, `consume` or `resume`, or a precondition of the stop ACK.

1. **Held sample confirmed.** At `CLOSE_ENTRY`, `reader.c:997` calls `observe_held`. It samples task stat/status and syscall number/arg0, reads the held slot through `fd` and `fdinfo`, and closes both directory descriptors. The holder calls it independently at `holder.c:2996`. The syscall reader is `proc_pair_bytes`, called by `proc_pair`. `holder.c:594–600,634–637,657–661,839–850`.
   The reader checks the slot, number, argument, TID and timing before `held_entry` and carries the sample into the held record. `read_live_slot` serves the open-return and sleep cuts. Neither J2 native source nor `parent.py` mentions SQLite. `reader.c:583–593,944–950,962–966,995–1027`. The stop wording also appears at `b4-w3-g4-bind-design-v2.md:138`.
2. **Second source confirmed.** The SQLite sentence closes §6, after the LV01/LV02 evidence table. LV01 requires a separate scoped source/service query. §7 distinguishes measured procfs access from the SQLite access the owner/custodian must designate. `g4-bind-design.md:149,170–176,178,182,188`.
3. **Verification operands confirmed.** LV01 needs the existing-only reopen, scoped source and observed store predicates. `before` captures the baseline ahead of the stimulus, `after` links reopened state, and `verify` consumes retained evidence. A process exit cannot establish product state. The reducer receives independently obtained inputs. `protocol.md:134,139,143`.
4. **Stop ordering confirmed.** Registration, one pending stop, the held tuple, durable consumption and the tracer’s actual continuation govern release. The reader has scoped observation access and no input store or custody journal writer. J2 opens the holder run directory and resolves its registered original there. `protocol.md:147,160–162`, `g4-bind-design.md:41`, `reader.c:2149,2158`.
5. **Build boundary confirmed.** The 15 flags include `-static`, `-ffreestanding`, `-nostdlib` and `-Wl,-e,_start`. They supply no SQLite engine. Round C admits the native projection, freezes the flags and approves no launch stub. `parent.py:43–47`, `holder.c:39`, `b4-w3-g4-impl-c-task.md:17–22,123,356`.
6. **Round C assignments confirmed.** The exact §E fields and independently registered outstanding tuple govern the ACK. The holder-original reopen at `:431` concerns a holder-source gap. The Round D clauses at `:446–450,624–629` assign independent gap verification and reconciliation. The authority for the SQLite observation is design §6. `b4-w3-g4-impl-c-task.md:393–396,431,446–453,624–629`.

## 2. Options evaluated

| Option | J2 or Round D primitive reused | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|
| (i) Native reader runs SQLite | J2 supplies procfs reads and file hashing only | Requires product DB access beyond `g4-bind-design.md:41` and a build outside `b4-w3-g4-impl-c-task.md:17–22,123,356` | Static SQLite archive and link input such as `-lsqlite3`, or vendored engine source, plus freestanding runtime/VFS, pinned DB and side-file access, page-read and locking syscall projections | Reject |
| (ii) Handoff before ACK | Reuse the registered-original reopen pattern | Inserts a prerequisite before addendum 8 row 1. `protocol.md:147,160–162` and `g4-bind-design-record.md:500–505` specify no DB predicate there | Hypothetical `scoped-close` row, registered scoped writer and reader reopen, deadline at the pending stop cutoff, coverage refusal on missing original and deadline refusal on expiry | Reject |
| (iii) Scoped source reads at product-state cuts | J2 `observe_held` for stops. Round D Python existing-only SQLite read and §C receipt comparison for row evidence | Satisfies `g4-bind-design.md:164,173,176` and `protocol.md:130,139,143,147` | Registered Round D observation and coordinator ordering. Existing native records and transport suffice | Adopt |
| (iv) Defer all per-cut reads to qualification | Round E integration checks | Leaves Round D without the baseline, reopened state or scoped operands required by `protocol.md:139,143` and `g4-bind-design.md:176` | A later observation would have to stand in for an earlier cut | Reject. Qualification exercises the wired path |

## 3. Decisions

1. **Keep the native stop sequence.** Reader samples and closes, fsyncs `held` and sends the private ACK. Holder verifies and fsyncs `consume`. Reader authenticates the return, reopens `consume`, parks at `pre_release`, rechecks after release and records the tracer’s actual result. `g4-bind-design.md:164`, `g4-bind-design-record.md:500–505`.
2. **Assign the SQLite read to the independently authorized scoped source registered by Round D.** Its original supplies the allowlisted product-state observations. The holder’s separate seal-cut reopen still compares the registered store or task receipt. The seal notice occurs with no outstanding stop. `g4-bind-design.md:173–176,188`, `protocol.md:139–140,194–200`,
   `b4-w3-g4-impl-c-task.md:441–445`.
3. **Assign close-before-writer to the row coordinator.** Complete and retain the scoped cut before releasing the next registered writer. Preserve actual command results and observed effects on failure. Missing required source evidence blocks the dependent predicate with `reader_coverage_required` and preserves the predecessor phase. `g4-bind-design.md:156–158,176`, `protocol.md:139–140,143,147`.
4. **Classify the ruling as a clarification.** The accepted text already requires both observations, identifies their sources and orders each relative to its own release. This ruling identifies the responsible principal and reopenable evidence at each boundary. Addendum 8’s six stop transitions remain intact. `g4-bind-design.md:164,173,176`, `g4-bind-design-record.md:499–505`.

## 4. Transaction owner and ordering

The coordinator distinguishes absence from failure to inspect. At LV01 `before`, the required observation is absence of the DB **and** side paths. Creating a DB to run a query would destroy that baseline. At verification, the scoped query must already be retained for its registered cut. `verify` cannot reconstruct a missing earlier observation. `g4-bind-design.md:156–158,173,176`,
`protocol.md:134,139,143`.

**Binding Round D paragraph — clarification**

Round D shall register the independently authorized Python scoped source, its birth, read-only source and cut under B and the pinned R/DB/I/D_ID. Obtain fresh evidence at `before`, `after` and the scoped query cuts used by `verify-store` and `seal-admission`. Record required initial absence without creation. For an existing DB, open with `mode=ro`, set `query_only`, run the allowlisted projections
in one fresh transaction, end it and close the connection. After close, persist the independently reopenable scoped-source original with the observed operands and outcome, source position, action, row, verb, PM/index, stimulus nonce, cut and SHA-256 of the cut’s public receipt exactly as produced, including LF. The coordinator reopens the registered original, compares the receipt bytes and
binding, and establishes closure before releasing the next registered writer. `verify` consumes the sealed evidence. On unavailable source or unestablished closure, preserve the command result and observed effects, refuse the dependent predicate with `reader_coverage_required` and withhold dependent progression. The native stop ACK follows its existing kernel checks.

## 5. Insertions

**`g4-bind-design-record.md` after `:745` and blank `:746`, before `:747`**

> ## Addendum 15 · Ownership of the existing-only SQLite read (round A-16)
>
> **Cause.** Round C attempt 26 stopped before its first edit because it read the SQLite transaction at design `:176` as a prerequisite of the reader’s stop ACK at `:164`. `b4-w3-g4-impl-c-attempt26-blocked.log:10392–10409`.
>
> **Authoring.** Read-only design against chain 70, `acc7a64a767a376168ba3cc9b2aaa134edc7fe6e`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** At a native held stop the reader completes its `observe_held` procfs sample before appending `held`. At a product-state cut the independently authorized Round D scoped source obtains and closes the existing-only SQLite read. The coordinator verifies its registered original before releasing the next writer. Missing scoped coverage blocks the dependent product-state predicate.
>
> **Change control.** This clarifies design §6 and preserves addendum 8’s stop ordering, the native projection and the checkpoint validator. Owner veto stops Round C and reopens transaction ownership.

**`g4-bind-design.md` after `:164` — clarification**

> At the native held stop, “closes its short read transaction” means completion of the reader’s own stopped-task procfs sample. J2 `observe_held` reads task, syscall and slot metadata and closes the opened `fdinfo` and `fd` directories before the reader appends `held`. The SQLite observation belongs to the row-evidence cut below. `holder.c:839–850`, `reader.c:995–1008`.

**`g4-bind-design.md` after `:176` — clarification**

> The independently authorized scoped source registered by Round D owns this existing-only read. At the initially absent LV01 baseline it observes the pinned DB and side paths without creation. For a query it completes the transaction and closes the connection before retaining the cut original. The coordinator verifies that original before the next registered writer proceeds.

**`protocol.md` after `:143` — clarification applicable to `:139` and `:147`**

> For each required product-state cut, obtain the scoped observation under the row registration and retain its independently reopenable original after closure. `verify-store` consumes the sealed query evidence and original store receipt. Missing scoped evidence preserves the command result and blocks the dependent predicate with `reader_coverage_required`. The §E stop ACK uses its registered
> kernel tuple.

**`g4-bind-design-record.md` after `:623–627`, before blank `:628` — append these two binding scope paragraphs to the existing quotation**

> Round D shall register the independently authorized Python scoped source, its birth, read-only source and cut under B and the pinned R/DB/I/D_ID. Obtain fresh evidence at `before`, `after` and the scoped query cuts used by `verify-store` and `seal-admission`. Record required initial absence without creation. For an existing DB, open with `mode=ro`, set `query_only`, run the allowlisted
> projections in one fresh transaction, end it and close the connection. After close, persist the independently reopenable scoped-source original with the observed operands and outcome, source position, action, row, verb, PM/index, stimulus nonce, cut and SHA-256 of the cut’s public receipt exactly as produced, including LF. The coordinator reopens the registered original, compares the receipt
> bytes and binding, and establishes closure before releasing the next registered writer. `verify` consumes the sealed evidence. On unavailable source or unestablished closure, preserve the command result and observed effects, refuse the dependent predicate with `reader_coverage_required` and withhold dependent progression. The native stop ACK follows its existing kernel checks.
>
> Round B-2 shall add a focused pure `verify-store` replay with a valid receipt, complete stop evidence and an independently supplied scoped observation, then remove only that observation. Require `reader_coverage_required`, the checkpointed phase and preservation of the used nonce and observed prefix. Keep the scoped input separate from `ctx["receipt"]` and leave the checkpoint validator
> unchanged.

**`b4-w3-g4-impl-c-task.md` §4 reporting instruction — add to `PROJECTIONS.md` and `DELTA.md`**

> The design `:164` held-stop sample is J2 `observe_held` (`holder.c:839–850`, called at `reader.c:997`). Its procfs reads and closes precede the `held` append and stop ACK. Round D owns the independent existing-only SQLite transaction at the product-state cut. The four-file Round C projection uses the frozen `BUILD_FLAGS` and introduces no SQLite primitive, library, link flag or handoff.

## 6. Round C consequence

No §4 table row needs replacement. Record the statement above alongside the §E stop projection. Keep the exact ACK, holder reopen, release checks and refusal paths. Introduce no native key, syscall, reason, channel, tag, field, enum or `_Static_assert`. `b4-w3-g4-impl-c-task.md:123,356,393–396,431,451–453`.

## 7. Round D scope

The binding paragraph in §4 governs implementation. At LV01 verification, retain both the scoped observation and the actual verified store receipt. At LV02, retain the scoped observations and the original task receipt. A source-authored boolean or receipt digest alone cannot establish what the query observed or when its connection closed. `protocol.md:130,134,139–140`,
`g4-bind-design-record.md:594–598`.

## 8. Round B-2 scope

The reducer does **not** consume the scoped query result today. `_pair` checks row and step coverage, hashes `ctx["receipt"]`, matches the holder’s target and checks consumption timing. `check_reply` correlates B, action, nonce and receipt digest. Neither consumes a separately registered scoped observation. `prep_types.py:448–459,636–670`.

The positive replay supplies synthetic receipt bytes. The receipt-mismatch test changes those bytes, and the registry test counts case IDs. None exercises loss of the scoped observation while the receipt remains valid. Add the §5 replay and the verify-only input check it requires. Its positive control must advance once. Live origin, close and timing remain qualification questions.
`test_g4_protocol.py:100–107,154–169,554–559,627–636`.

## 9. Residual

No G4 image has been executed. Attempt 26 produced no edits or builds. Function dispositions, frame maxima, fd/syscall projections and both builds remain unverified. The owner/custodian has yet to designate scoped read access. Round D wires the source. Its first live exercise, including independent reopen, actual closure and writer ordering, belongs to a later qualified round.
`b4-w3-g4-impl-c-attempt26-blocked.log:10398–10409`, `g4-bind-design.md:188`, `protocol.md:134,404–406`.

## 10. Owner sentence

Approve or veto freezing the reader’s procfs close before the stop ACK and the registered scoped source’s SQLite close before the coordinator releases the next writer, preserving the native stop protocol, frozen build and checkpoint validator.

```text
ADDENDUM_A16_START
HEAD=acc7a64a767a376168ba3cc9b2aaa134edc7fe6e
quotes_checked=78
files_written=0
ADDENDUM_A16_END

# B4 W3 · G4 reader binding · addendum 15 filing note (parent)

Addendum 15 (round A-16) was filed at chain 71 after cross-family review r1 ACCEPTED (BR-1–BR-10 TRUE, MUST 0, SHOULD 1, anchors_opened=52) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-20T15:29:52Z–15:41:28Z (`E/b4-w3-g4-bind-addendum-15-review-r1.log`, SHA-256 `19b69585cc020bba58f4797b74a5171852d5ed85183a69e4833316c395ae3077`), on the applied text `E/b4-w3-g4-bind-addendum-15.md` (115 lines, SHA-256 `c631793071cb555c535a89e456b595d85419d12efc7b82b084f01aa773d4b88c`). That text differs from the author's final message (`E/b4-w3-g4-bind-addendum-15-raw.md`, 109 lines, SHA-256 `50943a98c2fe84b28f7cba23247882bec29eff56452eab94e3c587c7d66474f3`, authored read-only by `codex gpt-6.2-astra`, attempt 6, 59,786 tokens, quotes_checked=78, files_written=0, `E/b4-w3-g4-bind-addendum-15.log`) only as `E/b4-w3-g4-bind-addendum-15.diff` (44 lines, 8 hunks, SHA-256 `c40e27fd221db9f867746374a5ed41c47bafc45458f0ba412d2b622820c6bd99`) records: nine prose lines over the 400-character limit (401–438 characters; raw lines `27,33,38,67,71,72,75,87,93`) were folded at whitespace into seventeen lines with every token unchanged; the two options-table rows over 400 characters (raw `:19`, 402; `:20`, 412) are the author's and are exempt. Token check: the only tokens added are the two “> ” blockquote continuation markers of folded block-quoted lines. Attempts 1–5 of the authoring task stopped under the first-contradiction rule on parent-reading citation errors corrected in the task (`E/b4-w3-g4-bind-addendum-15-task.md:36–69`); they authored nothing. SHOULD-1 disposition: the reviewer could not open `protocol.md:404–406` (outside its authorized ranges); the parent opened them — the Round C/D/E bullets of §J, `:406` ending “Native or timed qualification requires its own later authorization.” — and confirms the §9 sentence they support; no text change. The parent applied the reviewed text: the record section was inserted after the addendum 14 section (after `:746` at HEAD `acc7a64a`) with the “> ” insertion markers removed, verbatim, its “review pending” line included, this note being the disposition it announces; the Round D paragraph and the Round B-2 paragraph were appended to the addendum 13 quotation after `:627` (19 lines, 98-column wrap of the addendum's §5 blockquote, tokens unchanged, one “>” separator line, before the blank `:628`); `g4-bind-design.md` gains the two clarification paragraphs after its `:164` and `:176` (filed paragraphs preserved, one blank line between each, 354 → 358 lines); `protocol.md` gains the clarification note after its `:143` as one paragraph (408 → 410 lines; it names `:139` and `:147` and changes neither). The Round C task edit (the PROJECTIONS/DELTA statement) is applied at chain 72 with the task re-pin. Line numbers at HEAD `acc7a64a` are cited as such; after this filing every record line from `:628` shifts by 19 and from `:747` by 31; every design line from `:165` shifts by 2 and from `:177` by 4; every protocol line from `:144` shifts by 2; the copies filed below shift accordingly.

# B4 W3 · G4 reader binding · review r1 verdict on addendum 16 (verbatim, trailing spaces removed)

# Addendum 16 (round A-17) cross-family review r1

BR-1: TRUE — `-16.md`/`-16-raw.md`/`-16.diff`, `-16.log:1296–1410,1411–1523`, blocked log `:7057–7074` — the reviewed file equals the log's two identical copies except the four whitespace-only folds (diff hunks `9c9,10`, `11c12,13`, `28c30,31`, `86c89,90`); 117 lines ≤180, no tab/trailing-whitespace (grep clean), folded prose ≤400 chars, exempt table rows `:21,22,38`; status block shows `quotes_checked=60`, `files_written=0`, HEAD `bce8d352…`; §1 quotation matches blocked log 7057–7061 and 7063–7074 verbatim.

BR-2: TRUE — `protocol.md:157,162,188`, `design.md:162`, `prep_types.py:238–253,259–261,278–279,301–303,314–318`, `reader.c:948–949,583–593`, `holder.c:242,657–661,671–680,839–850,2996`, `reader.c:997` — STOP makes syscall null outside entry/exit, held permits null `fd_slot`+`metadata` (`:162`), `_stop_check`/`_record` admit the four-null birth row, `reader.c:948` takes `l->slot` from the observed open return and `:949` reads via `read_live_slot`, `observe_held` has exactly two call sites (`reader.c:997 l->slot`, `holder.c:2996 reg->slot.number`; grep confirms), `slot_in_dirs` renders `(unsigned)0` as `"0"`; no authorized input requires a slot/syscall operand at a registered null-operand stop.

BR-3: TRUE — §2 table, decisions 1–4, §5 insertions — (i) breaches `design.md:41,311` (fd-zero assumption) and attributes an unregistered fd/syscall pair; (ii) loses the held tuple/challenge/consume target required by `protocol.md:138,149,157,161–163`; (iii) names no pre-exec descriptor, contradicting the null-operand purpose of `:157,162,188`; (iv) reuses only existing primitives and the §E row, checkpoint vectors and validator are unchanged (held schema at `:162` "needs no edit").

BR-4: TRUE — §4 table, `protocol.md:157,162,188`, `holder.c:594,657,839`, `reader.c:583,997`, `design.md:71` — birth = wait/event + `sample_task`, four nulls, no `proc_pair`/descriptor dirs; exec slot 6 = `read_live_slot` pattern (`slot_in_dirs(...,6,false,...)`), `proc_pair` skipped, slot is part of the actual-exec fd inventory (`:71`); close-entry = full `observe_held` against registered `__NR_close`/arg0; holder's operand rule follows from `reg->slot.number` at `:2996` with no J2 edit; "missing observation cannot turn a registered value into null" is consistent with `:149`/`:162`.

BR-5: TRUE — decision 3, `protocol.md:149,162–163`, `design.md:164`, `addendum-15.md:24–30` — append/fsync held → ACK, holder verify/fsync consume, reader reopens holder original → `pre_release` → resume, result and exit distinct; matches addendum 15 decision 1 exactly.

BR-6: TRUE — `record:774–776`, `design.md:166`, `prep_types.py:301–320`, §10 — addendum 15's first sentence was written for the descriptor-bearing cut (`:166` cites `holder.c:839–850`, `reader.c:995–1008`) and the reducer already admits the null row, so scoping is a clarification not a wire amendment; §10 is one sentence covering exactly the frozen selector boundary and what is preserved.

BR-7: TRUE — `record:766–778`, `design.md:162–166`, `protocol.md:162,188`, `record:628–647`, `task:311–315,478–483` — record section anchors after `:776` before blank `:777`/heading `:778`; design annotation after `:166`; protocol note after `:188` with the `:162`-needs-no-edit claim correct (nullable fields already present); Round D (`:628–640`) and Round B-2 (`:642–646`) append before blank `:647` without contradicting addendum 15's filed paragraphs; PROJECTIONS/DELTA scopes task `:478–483` and the `:311–315` observe_held ruling correctly.

BR-8: TRUE — `test_g4_protocol.py:123–145,252–263,451–511,598–611`, `prep_types.py:463–478` — existing accepted held vector/golden bytes use `cli.before`, phase `entry`, syscall 3, null descriptor fields; `check_ack` reconstructs the ACK from STOP fields and its final `held_raw == encode("held", expected)` already binds `fd_slot`/`metadata`, so no change; the added positive vector coexists with all existing cases.

BR-9: TRUE — §9, §10, status block, `-16.log:1–2` — no G4 image executed and attempt 27 built nothing; §10 is one owner sentence; author `codex gpt-6.2-astra` vs reviewer `deepseek/deepseek-v4-pro` are different families; nothing hinges on the author model.

BR-10: TRUE — §5 insertions (record section, design annotation, protocol note, Round D and B-2 paragraphs, PROJECTIONS/DELTA statement) are complete and unambiguous; none contradicts addendum 8 (`record:423–646`), addendum 3 (exit row), addendum 13/14 (`:594–627`) or addendum 15 (`:766–776,3404–3520`).

MUST: 0   SHOULD: 0

Decision: ACCEPTED

anchors_opened=52

# B4 W3 · G4 reader binding · Addendum 16 (round A-17) · Procfs observations at a registered held stop · as filed (E/b4-w3-g4-bind-addendum-16.md)

# B4 W3 · G4 reader binding · Addendum 16 (round A-17) · Procfs observations at a registered held stop

## 1. Gap confirmed

**No authorized clause independently requires a non-null `fd_slot`, a syscall operand or a subject `fd`-directory read where those operands are registered null, and `prep_types.py:301–318` admits the four-null `tree.birth` held row with otherwise valid fields.** The ambiguity comes from applying addendum 15’s full `CLOSE_ENTRY` sample to every stop.

1. **Wire.** `STOP` contains `edge,phase,syscall,fd_identity`. Phase `birth` requires `syscall:null`. The identity may be null, and `held` permits `fd_slot` and `metadata` to be null together. `tree.birth` is an applicable edge. `protocol.md:157,162,188`, `g4-bind-design.md:162`.
2. **Reducer.** The decoders admit null identity, metadata, syscall and slot. `_stop_check` ties syscall presence to entry/exit. `_record` pairs slot and metadata and checks `dev,ino` when metadata is present. The four-null example uses an otherwise admissible action and step. `prep_types.py:238–262,276–279,297–320`.
3. **Prior decision.** Addendum 15 states the sample generically, but its cited reader call is inside `CLOSE_ENTRY`. One correction to the parent reading matters for registration ownership. The subject opens the descriptor. The reader learns `l->slot` from the observed open return and opens the procfs directories to inspect that slot. `b4-w3-g4-bind-addendum-15.md:55–57`,
   `reader.c:583–593,944–950,995–1008`.
4. **J2 primitive.** On success `observe_held` calls `sample_task`, then `proc_pair`, opens `fd` and `fdinfo`, calls `slot_in_dirs` on the supplied number and checks both closes. Its two callers supply `l->slot` and, independently, `reg->slot.number`. Passing 0 selects the decimal name `0`. `holder.c:242,657–661,671–680,839–850,2996`, `reader.c:997`, `g4-bind-design-record.md:3412–3413`.
5. **Birth evidence.** The initial wait has a pinned handle and `initial_task`. `pre_task` and `post_task` belong to distinct exec observations, with an inventory at actual exec. `stop_json` serializes observed stop evidence. “Task-only” describes the descriptor-free birth **procfs sample**, not the whole birth proof. `reader.c:1043,1170,1221,1263–1265`, `g4-bind-design.md:32,71`,
   `protocol.md:138`.
6. **Order.** The reader samples and closes before appending and fsyncing `held`, then sends the ACK. Release requires the registration, the exact held tuple, one pending stop and durable consumption. No later observation can supply the missing original at release. `g4-bind-design.md:164,166`, `protocol.md:149,161–163`.

## 2. Options evaluated

| Option | J2 or Round D primitive reused | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|
| (i) Pass 0 to `observe_held` at birth | Full J2 close-entry sample | Inspects the subject’s fd 0 outside the registered `fd_slot:null` cut. Attributes an unrelated descriptor and syscall pair to birth, or refuses a valid stop. `g4-bind-design.md:41,311`, `protocol.md:157,162` | Implicit fd-zero selection | Reject |
| (ii) Put birth in genesis or a later row | Genesis at `prep.arm` or a later reader append | Loses the independently held `tree.birth` tuple, its challenge and the target for consumption before resume. Genesis cannot stand for either required birth half. `protocol.md:138,149,157,161–163`, `g4-bind-design.md:71,164` | Replacement release proof | Reject. The addendum 8/9 sequence cannot operate at birth. |
| (iii) Register a mandatory slot at birth | Round D per-stop registration and J2 slot lookup | Would require naming a particular pre-exec child descriptor, its identity and metadata. No such descriptor is designated. Null operands represent cuts with no applicable syscall or selected slot, including birth. `protocol.md:157,162,188` | New descriptor obligation in §E | Reject as a meaning amendment |
| (iv) Select observations from registration | Wait/event evidence, `sample_task`, conditional `proc_pair` and registered-slot lookup | Preserves the exact stopped tuple, closes and durable release order. `protocol.md:149,157,162,188`, `g4-bind-design.md:164,166` | Existing native primitives and fields | Adopt as a clarification |

## 3. Decisions

1. **Registration fixes the sample.** Check the observed wait/event and pinned task at every held stop. Read syscall number and argument zero for entry/exit. Inspect a numbered slot only for a registered `fd_slot` with matching identity and metadata. Failure to obtain a required observation or close refuses the stop. `protocol.md:149,157,162,188`, `holder.c:594–630,634–661,839–850`.
2. **Keep `observe_held` at the fcntl close-entry cut.** The reader checks the syscall number, argument zero, slot, TID and timing. The holder independently samples its registered slot. The holder applies the same operand rule to its independent check and retains its live-birth, original, cursor and deadline checks. `reader.c:995–1008`, `holder.c:2988–3002`, `g4-bind-design.md:164`.
3. **Keep the release boundary.** Append and fsync `held` before ACK. The holder verifies and fsyncs `consume`. The reader verifies the authenticated return against the reopened holder original, writes `pre_release` and rechecks before tracer resume. Resume, subsequent result and exit remain distinct. `protocol.md:149,162–163`, `g4-bind-design.md:164`, `b4-w3-g4-bind-addendum-15.md:24–30`.
4. **Classify as clarification.** The registered row already expresses operand absence. This scopes the first sentence of addendum 15 to the inputs its cited J2 primitive accepts. The wire, checkpoint validator, stop ordering and Round D ownership of the product-state SQLite read retain their accepted meanings. `g4-bind-design-record.md:774–776`, `prep_types.py:301–320`,
   `b4-w3-g4-impl-c-task.md:311–325`.

## 4. Tuple-selected sample

| Registered stop | Required independent observations | Close before `held` |
|---|---|---|
| `tree.birth`, phase `birth`, four null operands | Check wait/event, birth identity and pinned handle. Call `sample_task`. Emit null `syscall`, `fd_identity`, `fd_slot` and `metadata`. Skip `proc_pair` and both subject descriptor directories. | Complete and close the task procfs reads. Retain the pinned live handle. |
| `tree.exec`, phase `birth`, syscall null, slot 6 with identity and metadata | Check the exec event and `sample_task`. Use the `read_live_slot` pattern on subject slot 6, including `slot_in_dirs(...,6,false,...)`. Verify the registered identity and metadata. Skip `proc_pair`. The selected slot is one part of the actual-exec inventory. | Close the task reads and both `fdinfo` and `fd` directories. |
| fcntl close-entry, phase `entry`, registered `close` and slot | Check the syscall-entry stop. Use `observe_held` in full. Compare `__NR_close` and argument zero with the registered syscall and slot, and compare the independently observed descriptor with the registration. | Check the task and syscall read closes and both directory closes inside the sample. |

The short procfs leaf reads check `close` before returning. `slot_in_dirs` supplies target stat and selected fdinfo fields. The reader must verify every required registered field through its authorized sources before emitting it. A missing observation cannot turn a registered value into null. `holder.c:439–465,671–691,839–850`, `reader.c:583–593`, `protocol.md:162,188`.

**Binding Round D paragraph — clarification.** File with the Round D per-stop registration and release instructions.

> Before release, Round D shall independently register each held stop’s subject/TID, edge, phase, syscall, `fd_slot`, `fd_identity` and `metadata`, including their null values. The reader shall select its sample from that registration and compare its own wait/event, pinned-task and applicable operand observations while the stop is pending.
> A mismatch, missing required observation or failed close shall refuse the stop and withhold its ACK and release. On agreement, append the exact registered operands, fsync `held` and follow the existing consume-and-resume sequence.

## 5. Insertions

**`g4-bind-design-record.md` after `:776`, before blank `:777` and the heading at `:778` — clarification**

> ## Addendum 16 · Procfs observations at a registered held stop (round A-17)
>
> **Cause.** Round C attempt 27 stopped before its first edit because addendum 15’s full `observe_held` sample takes a numbered slot, while §E admits a descriptor-free `tree.birth` held row. `b4-w3-g4-impl-c-attempt27-blocked.log:7057–7061`.
>
> **Authoring.** Read-only design against chain 72, `bce8d35286d6bc22e1583307651d60de6275a8ca`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** The reader checks the wait/event and pinned task at every held stop. The independently registered phase selects the syscall read, and the independently registered slot selects the descriptor read. All applicable reads and closes precede the `held` append, fsync and ACK. The full J2 `observe_held` form applies at the registered close-entry cut.
>
> **Change control.** This clarifies addendum 15’s first decision sentence and design §6. It preserves §E null semantics, addendum 8’s stop ordering, the checkpoint validator and product-state observation ownership. Owner veto stops Round C and reopens held-sample selection.

**`g4-bind-design.md` after `:166` — clarification**

> The full `observe_held` sample above applies to the descriptor-bearing syscall cut. At every native held stop, check the wait/event and sample the pinned task. Read the syscall pair for a registered entry or exit. Open `fd` and `fdinfo` and inspect the registered number when `fd_slot` and its metadata are present. Complete all applicable reads and closes before appending `held`.
> At descriptor-free `tree.birth`, retain the registered null operands. At a birth-phase `tree.exec` with a registered slot, inspect that slot with the syscall operand null. The actual-exec image/fd inventory remains required.

**`protocol.md` after `:188` — clarification.** The held schema at `:162` already carries the nullable fields and needs no edit.

> At a native held stop, the independent registration selects the observations. Check wait/event and task at every stop, the syscall pair for entry/exit, and the numbered descriptor when slot and metadata are present. Preserve registered nulls in `held`. Complete the selected observations and closes before append, fsync and ACK.

**Round D task, per-stop registration and release instructions — binding clarification**

> Before release, Round D shall independently register each held stop’s subject/TID, edge, phase, syscall, `fd_slot`, `fd_identity` and `metadata`, including their null values. The reader shall select its sample from that registration and compare its own wait/event, pinned-task and applicable operand observations while the stop is pending.
> A mismatch, missing required observation or failed close shall refuse the stop and withhold its ACK and release. On agreement, append the exact registered operands, fsync `held` and follow the existing consume-and-resume sequence.

**Round B-2 task, positive §E held-vector coverage — binding clarification**

> Add one positive canonical `held` vector for `tree.birth`, phase `birth`, with `syscall`, `fd_identity`, `fd_slot` and `metadata` all null. Decode and re-encode it byte for byte, including LF, and use the existing `check_ack` with a matching compact ACK and independently supplied expected held row. Preserve the checkpoint validator.

**`b4-w3-g4-impl-c-task.md` §4, scope the statement at `:478–483` and its ruling at `:311–315` — binding clarification for `PROJECTIONS.md` and `DELTA.md`**

> Record the registered cut and the J2 primitives it uses. Descriptor-free `tree.birth` uses wait/event and `sample_task`. Birth-phase `tree.exec` with a slot adds the `read_live_slot` pattern with `fd_open`, `slot_in_dirs` and both directory closes. The fcntl close-entry cut uses full `observe_held`, including `proc_pair`. The holder independently checks the applicable registered operands.
> Record the closes before `held`, the registered nulls and the fsync before ACK. Keep the frozen build flags and Round D’s independent SQLite ownership. No §4 table row needs replacement.

## 6. Round C consequence

The four-file projection composes the existing primitives as specified in §4. No new native key, syscall, reason, channel, tag, field, enum or `_Static_assert` enters the projection. Subject slot 6 in the exec example is a registered observation in the tracee’s descriptor table. The §J fd 6 responsibility remains Python-side. `b4-w3-g4-impl-c-task.md:300–326,478–483`,
`b4-w3-g4-impl-c-attempt27-blocked.log:7070`.

## 7. Round D scope

The binding paragraph in §4 governs the first exercise of per-stop registration. Registration precedes the release decision and remains independent of the reader’s observation. Each comparison concerns the one pending stop. The holder’s durable consumption must target that exact reader original. `protocol.md:149,162–163`, `g4-bind-design.md:164`.

## 8. Round B-2 scope

Add the single positive vector in §5. The existing accepted held vector and golden bytes use `cli.before`, phase `entry`, syscall 3 and null descriptor fields. The replay also uses syscall 3, and the LV02 arm test inherits it. None covers the four-null birth row. `test_g4_protocol.py:123–145,252–263,451–499,501–511,598–611`.

`check_ack` needs no change. It decodes the held original, checks binding and live birth, reconstructs the compact ACK with the exact `STOP` fields and hashes the full original. Its final comparison binds the entire expected held row, including `fd_slot` and `metadata`. `prep_types.py:463–478`.

## 9. Residual

No G4 image has been executed. Attempt 27 produced no edit or build. Native implementation, J2 function dispositions, closed fd/syscall projections, frame bounds and both builds remain unverified. Round D first exercises per-stop registration. Live wait/event provenance, closure and release timing, and the complete image/fd inventory at actual exec remain later qualification questions.
A successful slot-6 comparison alone cannot establish that inventory. `b4-w3-g4-impl-c-attempt27-blocked.log:7063–7074`, `g4-bind-design.md:32,71`.

## 10. Owner sentence

Approve or veto freezing the independently registered phase and slot as the selectors for the reader’s held-stop observations, with every required read and close completed before `held`, preserving §E null semantics, the consume-and-resume order, SQLite ownership, the native build boundary and the checkpoint validator.

```text
ADDENDUM_A17_START
HEAD=bce8d35286d6bc22e1583307651d60de6275a8ca
quotes_checked=60
files_written=0
ADDENDUM_A17_END
```

# B4 W3 · G4 reader binding · addendum 16 filing note (parent)

Addendum 16 (round A-17) was filed at chain 73 after cross-family review r1 ACCEPTED (BR-1–BR-10 TRUE, MUST 0, SHOULD 0, anchors_opened=52) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-20T17:01:58Z–17:06:19Z (`E/b4-w3-g4-bind-addendum-16-review-r1.log`, SHA-256 `d517212337ccc9fe404e94e4dcf2a749b4128d94efb59ba1c163ff8706c7a706`), on the applied text `E/b4-w3-g4-bind-addendum-16.md` (117 lines, SHA-256 `76259dc509b4b7a5674944be4fdd607c3964d5abf903e89e8aca17fde4e2e02e`). That text differs from the author's final message (`E/b4-w3-g4-bind-addendum-16-raw.md`, 113 lines, SHA-256 `14d193e2defcd8bf50560466ff2dc0bfbee27bc397ae057ace0be6b1a7fba968`, authored read-only by `codex gpt-6.2-astra`, attempt 2, 42,458 tokens, quotes_checked=60, files_written=0, `E/b4-w3-g4-bind-addendum-16.log`) only as `E/b4-w3-g4-bind-addendum-16.diff` (20 lines, 4 hunks, SHA-256 `7cc1b6f0ed12b6363e89f53f6d38f81b7f1a07f7847d59e41fef3f01571cf107`) records: four prose lines over the 400-character limit (411, 402, 408, 416 characters; raw lines `9,11,28,86`) were folded at whitespace into eight lines with every token unchanged; the three options/sample-table rows over 400 characters (raw `:21`, 408; `:22`, 402; `:38`, 402) are the author's and are exempt. Token check: the raw and applied token multisets are identical. Attempt 1 of the authoring task stopped under the first-contradiction rule on a parent-reading error — the task called `reader.c:997` the only call site of `observe_held` while the filed addendum 15 names the holder's independent call at `holder.c:2996`; the task was corrected (`E/b4-w3-g4-bind-addendum-16-task.md`, 218 lines) and attempt 1 authored nothing. The author also corrected one parent-reading bullet in §1 item 3: the subject opens the descriptor and the reader learns `l->slot` from the observed open return; the parent confirmed `reader.c:948–949` and `read_live_slot` at `:583–593` after authoring. The parent applied the reviewed text: the record section was inserted after the addendum 15 section (after the blank `:777` at HEAD `bce8d352`) with the “> ” insertion markers removed, verbatim, its “review pending” line included, this note being the disposition it announces; the Round D paragraph and the Round B-2 paragraph were appended to the addendum 15 quotation after `:646` (12 lines, 98-column wrap of the addendum's §5 blockquote, tokens unchanged, one “>” separator line, before the blank `:647`); `g4-bind-design.md` gains the two clarification paragraphs after its `:166` (filed paragraphs preserved, one blank line between each, 358 → 362 lines); `protocol.md` gains the clarification note after its `:188` as one paragraph (410 → 412 lines; the held schema at `:162` is unchanged). The Round C task edit (the PROJECTIONS/DELTA statement scoping task `:478–483` and `:311–315`) is applied with the task re-pin. Line numbers at HEAD `bce8d352` are cited as such; after this filing every record line from `:647` shifts by 12 and from `:778` by 24; every design line from `:167` shifts by 4; every protocol line from `:189` shifts by 2; the copies filed below shift accordingly.

# B4 W3 · G4 reader binding · Addendum 17 (round A-18) · Observation sources for §E slot metadata · as filed (E/b4-w3-g4-bind-addendum-17.md)

# B4 W3 · G4 reader binding · Addendum 17 (round A-18) · Observation sources for §E slot metadata

## 1. Gap confirmed

**At the designated `tree.exec` stop, the reader must verify both `lease` and `seals` before appending `held`.** Addendum 16 requires verification of every registered field. J2 supplies neither value. The ruling is to read `lease` from the subject’s own `fdinfo` and query `seals` on an identity-checked descriptor opened by the observer under the narrow §5 scope below.

1. **Wire and client.** `protocol.md:188` fixes all ten fields, `lease` to `none/read`, and `seals` to 0..15. It says “Public slot metadata is never a passed fd.” Its final sentence requires independently authorized scoped sources. The designated client separately checks its local installation against registration after exec, including slot 6 and mask 15. `protocol.md:128`,
   `prep_types.py:424–434`.
2. **Cut and timing.** `protocol.md:162,190` requires an independently observed, still-stopped tuple. `g4-bind-design.md:164,168,170` puts reads and closes before append, fsync and ACK. `b4-w3-g4-bind-addendum-16.md:38,67,84` and `g4-bind-design-record.md:3619,3622` require the slot-6 comparison with syscall null. None identifies a held-stop source for either field.
3. **Authority.** `g4-bind-design.md:107` permits scoped observation and forbids private fd reopen. It does not identify a registered magic link as a scoped source. The designated slot contains a bounded nonsecret routing description. A private leased view has a different custodian and access boundary. `protocol.md:128`, `g4-bind-design.md:41,54,120,195`.
4. **J2.** `slot_in_dirs` follows the numbered link for target stat and parses subject `ino:`, `mnt_id:` and octal `flags:`. `F_GETFD` cross-checks CLOEXEC only for `self`. `read_live_slot` uses `false` and closes both directories. Inventory uses the same primitive. Stat supplies the base file kind, with the subtype qualification in §4. `holder.c:664–691,786–800`, `reader.c:583–593,949,963`.
5. **Custody precedents.** `body_description` checks its own fd with `fstat`, `F_GET_SEALS` and `F_GETFL`. `final_custody` compares device, inode and mount before querying seals and requires all four bits. The custody lease check queries the description carrying the read lease. None of these calls observes the pending reader stop. `custody.py:203–212,253–261`, `parent.py:714–725,747–750`.
6. **Seal probe.** On `6.17.0-41-generic`, the successful `/proc/self/fd` reopen matched device, inode, mount and mask 15. It had its own flags. Regular-file, directory, pipe, pidfd and socket queries reported `EINVAL` on the tested descriptors. The three helper tracebacks establish no cross-process reopen result. `b4-w3-g4-a18-seal-probe.log:1–41`.
7. **Lease probes.** Own and inherited descriptions returned `F_RDLCK`; a fresh description of the same inode returned `F_UNLCK` and lacked the lease line. A mask-15 memfd accepted a read lease and retained mask 15 on reopen. The directory rejected lease installation. The displayed memfd `fdinfo` had no `seals:` field. `b4-w3-g4-a18-lease-probe.log:1–10`, `b4-w3-g4-a18-lease-probe-2.log:1–3`.
8. **B-2.** The context registration carries an **expected** top-level `seals=15`, and descriptor value 7 is refused. `_metadata` already admits both lease values and the full seal range. The replay, golden `held` and derived arm vector lack a populated slot/metadata pair. No clause makes registration the observed value of either §E field. `test_g4_protocol.py:115–118,123–133,252–263,598–618`,
   `prep_types.py:247–253`.

Checkout and bundle heads matched chain 74. The worktree was clean. All listed input lengths and hash prefixes matched. Attempt 28 stopped before an edit or build. Attempt 2 correctly identified the private-reopen restriction and the open-description distinction. `b4-w3-g4-impl-c-attempt28-blocked.log:6763–6781,6784–6801`, `b4-w3-g4-bind-addendum-17-attempt2.log:928–936`.

## 2. Options evaluated

**`seals`**

| Option | J2 or Round D primitive reused | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|
| Copy the registration | Round D expected tuple | Breaches independent observation in `protocol.md:162,190` | Expected value becomes evidence | Reject |
| Carry `check_context` back or release first | Client-local descriptor check | Client runs after exec release. `g4-bind-design.md:164` requires the durable reader original before release. | Reordered release or retrospective attestation | Reject |
| Observer reopens the confirmed public slot | `fd_open`, `fd_stat`, custody `F_GET_SEALS`, checked close | Satisfies `protocol.md:188,190` within the explicit `g4-bind-design.md:107` scope in §5 | One temporary read-only descriptor and one existing `fcntl` command newly used at this cut | Adopt as a scoped clarification |
| Holder alone verifies | `independent_held`, `holder.c:2987–2996` | Supplies the second observation. The reader still lacks its own pre-append original. | Transfers reader responsibility | Reject as a substitute |
| Subject passes a descriptor or reports a value | No authorized held-stop primitive | Descriptor transfer breaches `protocol.md:188`. A reported number lacks reader provenance under `protocol.md:162`. | Descriptor rights or subject attestation | Reject both |

**`lease`**

| Option | J2 or Round D primitive reused | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|
| Parse subject `fdinfo` | Complete bounded `read_text` already inside `slot_in_dirs` | Observes the selected description at the required cut under `protocol.md:190` | Local `lock:` parser, no additional syscall | Adopt as a clarification |
| `F_GETLEASE` on reopen | Custody command, fresh description | Can report `F_UNLCK` while the selected description holds `F_RDLCK`. `b4-w3-g4-a18-lease-probe.log:2–8` | Wrong description becomes evidence | Reject |
| `pidfd_getfd` then `F_GETLEASE` | Pinned pidfd, custody command | Would duplicate the selected description. Exceeds the closed syscall set and scoped metadata authority in `g4-bind-design.md:107,195`. | Syscall 438 on amd64 and a subject-description alias | Reject |
| Copy the registration | Round D expected tuple | Breaches `protocol.md:162,190`. Seals 15 is compatible with either lease value. | Expected value becomes evidence | Reject |

## 3. Decisions

1. **Clarify the eight existing projections.** Bind the observed slot to the registered subject, number and identity. Compare all projected values exactly. J2’s `equal_slot` omits fields required by §E, including UID and link count. Its success alone is insufficient. `holder.c:664–691,824–830`, `protocol.md:188`, `g4-bind-design-record.md:3622`.
2. **Clarify `lease`.** Parse all `lock:` records in the same complete subject `fdinfo` sample used for inode, mount and flags. Accept one unambiguous active read lease or the observed absence of a lease. Refuse a write, breaking, contradictory or unclassifiable lease before any reopen. `holder.c:439–465,671–691`, `b4-w3-g4-a18-lease-probe.log:1–9`.
3. **Clarify `seals` with an explicit §5 carve-out.** Design §5 forbids *private* fd reopen. For the independently identified nonsecret slot-6 object, a metadata-only query fits its scoped-source allowance. Registration of a number alone confers no such access. General permission to reopen private objects would be a meaning amendment and is rejected. `g4-bind-design.md:41,54,107,120`,
   `protocol.md:128,188`.
4. **Require two samples.** The reader records its observed values on agreement. Before `consume`, the holder independently repeats the same selection, observations, comparisons and closes for its registered slot and verifies the reader original. A missing observation, mismatch or failed close prevents that principal’s next durable step. `g4-bind-design.md:164`, `holder.c:2987–2996`,
   `g4-bind-design-record.md:3622–3627`.
5. **File the Round D sentence with per-stop registration and release instructions, and the Round B-2 sentence with positive §E held-vector coverage.** Keep `observe_held` as the full close-entry form and preserve the checkpoint validator. `reader.c:995–1008`, `g4-bind-design-record.md:798–800,3659–3666`, `prep_types.py:463–478`.

## 4. Metadata observation

Each row applies to a registered, present slot. “Refuse” means the reader emits no `held` for that sample. At a registered descriptor-free cut, preserve null `fd_slot`, `fd_identity` and `metadata` together.

| Field | Observation source | J2 or Round D precedent | Comparison with registration | Recorded when absent |
|---|---|---|---|---|
| `type` | `slot_in_dirs` target `st_mode & S_IFMT` for the base kind. Resolve a special kind through an independently identified object of known kind. | `holder.c:664–680`, designated creation and identity check in `parent.py:4925,714–719` | Exact §E enum. For slot 6, match the observed regular inode and mount to the pinned memfd created for that exec. | Refuse an unproved kind |
| `dev` | Target `st_dev` | `holder.c:676,826` | Equal to metadata and `fd_identity.dev` | Refuse |
| `ino` | Target `st_ino` and subject `fdinfo` `ino:` | `holder.c:676–679,826–828` | Both agree with metadata and `fd_identity.ino` | Refuse |
| `mount` | Subject `fdinfo` `mnt_id:` in decimal | `holder.c:679`, `parent.py:717–719` | Exact positive mount ID | Refuse |
| `mode` | Target `st_mode & 07777` | `holder.c:664–676`, `custody.py:205–209` | Exact permission and special bits | Refuse |
| `uid` | Target `st_uid` | `holder.c:664–676`, `custody.py:205–209` | Exact numeric UID | Refuse |
| `nlink` | Target `st_nlink` | `holder.c:664–676`, `custody.py:205–209` | Exact count, including an observed zero | Refuse |
| `flags` | Subject `fdinfo` `flags:` parsed in octal, including CLOEXEC | `holder.c:680–688` | Exact numeric flags of the subject slot | Refuse |
| `lease` | Complete subject `fdinfo` lock records | `holder.c:677`, `custody.py:253–255`, lease probe lines 2–8 | Exact `read` or `none` | `none` on established absence of a lease. Incomplete evidence refuses. |
| `seals` | `F_GET_SEALS` on the observer’s identity-checked scoped reopen | `custody.py:203–212`, `parent.py:714–725,747–750` | Exact mask in 0..15, exactly 15 at designated exec. Never mask off unknown bits. | `0` on observed zero or query `EINVAL` for an unsupported object. Missing query refuses. |

`S_IFREG` alone cannot distinguish `memfd` from `regular`, and target mode alone supplies no `pidfd` discriminator. The kind pin must come from independent creation or acquisition evidence. A type label supplied for comparison cannot establish its own provenance.

For seals, first establish that the still-pending slot selects the authorized object. Open only its decimal leaf relative to the pinned subject `fd` directory with `O_RDONLY|O_CLOEXEC`. Compare `fstat` device/inode with the sampled target and verify the mount against the identity pin. Perform the query and check the close. No payload read, write, lease query or descriptor transfer is authorized.

Only `EINVAL` **from `F_GET_SEALS` on the verified fd** represents unsupported seals. An open failure, inaccessible magic link, identity ambiguity, other query error or failed close refuses. The host’s `EINVAL` results for already-held descriptors do not prove that every descriptor kind can be reopened. An unsupported query cannot satisfy the slot-6 requirement of 15.

**Binding Round D sentence**

> Round D fixes the expected slot identity and metadata independently; while the registered stop is pending, the reader observes `lease` from the subject’s `fdinfo` and `seals` through its own scoped, identity-checked descriptor, closes and compares before `held`, and the holder independently repeats the rule before `consume`, with either principal refusing on missing evidence or disagreement.

## 5. Insertions

**`docs/acceptance/b4/w3/g4-bind-design-record.md` after `:800`, before blank `:801` and the heading at `:802`**

> ## Addendum 17 · Observation sources for registered slot metadata (round A-18)
>
> **Cause.** Round C attempt 28 stopped before editing because the slot-6 exec row requires a seal mask that J2’s `slot_in_dirs` does not return. Its slot sample also lacks a lease value. `b4-w3-g4-impl-c-attempt28-blocked.log:6763–6781`.
>
> **Authoring.** Read-only design against chain 74, `fcbf0104ce9314ca8a9844d0205d65d8e7e94951`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** Observe the lease on the subject’s open file description through its complete `fdinfo`. Query inode seals through the observer’s own identity-checked reopen of the independently authorized nonsecret slot. The reader completes and closes its sample before `held`. The holder independently repeats it before `consume`.
>
> **Change control.** This clarifies the observation sources in addendum 16, design §§5–6 and protocol §E. The private-fd prohibition, wire schema, checkpoint validator and release order remain in force. Owner veto stops Round C and reopens this source decision.

**`docs/acceptance/b4/w3/g4-bind-design.md:107`, append to the paragraph — scoped-source clarification**

> Solely to query inode seals at a pending registered stop, an observer may reopen the decimal slot in the pinned subject’s `fd` directory when the independently verified identity selects an authorized nonsecret object, including the designated thin-client routing memfd; this permits only identity checks, `F_GET_SEALS` and close on the temporary descriptor.

**`docs/acceptance/b4/w3/g4-bind-design.md` after `:170`, before blank `:171`**

> Observe `lease` from the selected subject description’s complete `fdinfo`. For `seals`, apply the §5 scoped reopen with `O_RDONLY|O_CLOEXEC`, verify device, inode and mount, query `F_GET_SEALS` and check the close. Compare all observed fields with registration before appending `held`. The holder independently repeats the same sample before consumption.

**`scripts/b4/g4/protocol.md` after `:190`, before blank `:191`**

> Parse the subject slot’s complete `fdinfo`. A `lock:` record of the form `<N>: LEASE ACTIVE READ <pid> <maj:min:ino> <start> EOF` gives `lease:read` with kernel whitespace between tokens. No lease record gives `lease:none`. Recognized nonlease locks, including `FLOCK` and `POSIX`, do not count. Refuse write, breaking, malformed or ambiguous lease evidence.
>
> For `seals`, open only the confirmed, independently authorized nonsecret slot through the pinned subject `fd` directory with `O_RDONLY|O_CLOEXEC`. Check the reopened identity, query `F_GET_SEALS`, and close before append. Record the exact mask or zero for query `EINVAL` on an unsupported object. Refuse an unavailable query, failed close, out-of-range mask or registration mismatch.

**Round D task, per-stop registration and release instructions**

> Round D fixes the expected slot identity and metadata independently; while the registered stop is pending, the reader observes `lease` from the subject’s `fdinfo` and `seals` through its own scoped, identity-checked descriptor, closes and compares before `held`, and the holder independently repeats the rule before `consume`, with either principal refusing on missing evidence or disagreement.

**Round B-2 task, positive §E held-vector coverage**

> Add two canonical `tree.exec` `held` vectors with phase `birth`, syscall null, slot 6, matching device/inode identity, full memfd metadata and seals 15, one for an active read lease and one for no lease line; round-trip each LF-terminated original and verify its compact ACK against an independently supplied expected row with the existing `check_ack`.

## 6. Round C consequence

Check wait/event and `sample_task` at every stop. Descriptor-free birth retains all four nulls. At slot-6 exec use `read_live_slot` with `slot_in_dirs(...,6,false,...)` and skip `proc_pair`. At close-entry retain full `observe_held`, including `proc_pair`, registered `close` and argument zero. Apply the selected metadata rules inside the slot sample. `holder.c:839–850`,
`g4-bind-design-record.md:3616–3620`.

Check every temporary descriptor and directory close before reader append → fsync → ACK. The holder resamples and durably consumes the exact reader original. The reader verifies the return and reopened consume original before `pre_release` and the existing resume checks. The checkpoint validator is unchanged. `reader.c:583–593`, `g4-bind-design.md:164`, `protocol.md:164,190`.

**Statement for both `PROJECTIONS.md` and `DELTA.md`**

> Registered slot stop: use the `read_live_slot` directory pattern and `slot_in_dirs`, parse `lock:` in the same subject `fdinfo` read, reopen the authorized decimal slot, check identity, issue `F_GET_SEALS`, and check every close before `held`. The close-entry form remains `observe_held`. The holder independently performs the applicable sample and closes before `consume`.

No new key, syscall, reason, channel, tag or `_Static_assert` enters `holder.c`, `reader.c`, `PROJECTIONS.md` or `DELTA.md`. `openat`, `fstat`, `fcntl` and `close` already have J2 call sites. The new `fcntl` command at this cut and temporary fd lifetime belong in the projections. `holder.c:242–250,684,848`, `g4-bind-design-record.md:3670`.

## 7. Round D scope

The §4 sentence binds per-stop registration. The Round D creator pins the actual nonsecret routing memfd and its identity, creates it with `MFD_ALLOW_SEALING`, and installs the four required seals. The designated client retains its own later `check_context` comparison. Registration, native stop observation and client installation each have their own evidence. `custody.py:215–222`,
`parent.py:4925`, `protocol.md:128`.

## 8. Round B-2 scope

Add both §5 vectors to `scripts/b4/tests/test_g4_protocol.py` alongside the previously required descriptor-free birth case. The exec cases encode `lease:"read"` and `lease:"none"` respectively. Raw `fdinfo` text remains outside the wire object. These vectors test canonical bytes, identity pairing and ACK binding. Round C tests the native observations.

`_metadata` already accepts both objects. `check_ack` hashes the full LF-inclusive `held` original and compares its exact bytes with the encoded expected row. `check_context` already requires local slot 6 and seals 15. All three functions and the checkpoint validator stay unchanged. `prep_types.py:247–253,314–318,424–434,463–478`.

## 9. Residual

No G4 image has been executed. Round C’s own unit tests first exercise both native observation paths, including distinguishing a subject read lease from the reopened description and obtaining the seal mask through the scoped reopen. Native implementation, function dispositions, closed projections, frame maxima and both builds remain unverified. `b4-w3-g4-impl-c-attempt28-blocked.log:6770–6781`.

The host’s ordinary creation without `MFD_ALLOW_SEALING` started at mask 1 and refused adding 15 with `EPERM`. The probed `MFD_NOEXEC_SEAL` variant produced 47, outside §E. Round D’s actual creator and cross-process access remain unqualified. The full image/fd inventory at actual exec is a later qualification obligation. Slot 6 establishes one inventory member. `b4-w3-g4-a18-seal-probe.log:1–14`,
`g4-bind-design.md:71,170`.

## 10. Owner sentence

Approve or veto freezing the subject’s `fdinfo` as the lease source and the observer’s identity-checked, nonsecret slot reopen as the seal source for both independent samples, preserving private-fd isolation, the §E wire schema, the checkpoint validator and consume-before-resume ordering.

```text
ADDENDUM_A18_START
HEAD=fcbf0104ce9314ca8a9844d0205d65d8e7e94951
quotes_checked=64
files_written=0
ADDENDUM_A18_END
```

# B4 W3 · G4 reader binding · addendum 17 filing note (parent)

Addendum 17 (round A-18) was filed at chain 75 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 2, anchors_checked=57) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-23T02:38:56Z–02:50:02Z (`E/b4-w3-g4-bind-addendum-17-review-r1.log`, SHA-256 `738fcb58b24c1d18862ebbd34da2a34956ddf0664383945e33cbf3f3c3df2119`), on the applied text `E/b4-w3-g4-bind-addendum-17.md` (157 lines, SHA-256 `1fbb50387d45c9f77715e33ad1dfba252c05588abdc92a0d8094dc6c1360157e`). That text differs from the author’s final message (`E/b4-w3-g4-bind-addendum-17-raw.md`, 150 lines, SHA-256 `7a21395997f91d5e8ab1ff8f703ca1e8b80e6ba7a038d7740848191a27ebb437`, authored read-only by `codex gpt-6.2-astra`, attempt 3, 57,842 tokens, quotes_checked=64, files_written=0, `E/b4-w3-g4-bind-addendum-17-attempt3.log:1532–1681`) only as `E/b4-w3-g4-bind-addendum-17.diff` (41 lines, 6 hunks, SHA-256 `359678253653049a9c4c27e667fe3b07819e08adb3efdd0defb7b538e74f6616`) records: seven prose lines over the 400-character limit (401, 421, 410, 424, 410, 420, 427 characters; raw lines `7,14,43,44,114,126,138`) were folded at whitespace into fourteen lines with every token unchanged; the token multisets of the raw and applied texts are identical (2,639 words). Authoring attempts 1 and 2 stopped under the first-contradiction rule: attempt 1 on a parent error (the seal-probe log had been appended to after its digest was taken, so the task cited 37 lines where 41 existed), attempt 2 on design `:107`’s private-fd-reopen sentence and on the open-file-description nature of leases — a fresh reopen’s `F_GETLEASE` cannot report the subject’s lease. Both points are ruled in §2 and §3 of the addendum. Host probes on `6.17.0-41-generic`: `E/b4-w3-g4-a18-seal-probe.log` (41 lines, SHA-256 `7ad933603055f267…`; three Python tracebacks are the probe’s own helper errors), `E/b4-w3-g4-a18-lease-probe.log` (10 lines, `439b29075ecef795…`), `E/b4-w3-g4-a18-lease-probe-2.log` (3 lines, `407bedbf4563a6ab…`), and the post-authoring cross-process probe `E/b4-w3-g4-a18-xproc-probe.log` (8 lines, SHA-256 `dc880f13fb54e3ba37dd639b9f790ce5695920e11f720ca0bb3f43a3540bc82c`): a same-uid observer that is not the tracer, under `yama ptrace_scope` 1, reopened `/proc/<pid>/fd/<n>` of a sealed memfd with equal `dev`/`ino` and read `F_GET_SEALS` 15 through its own description, while its own `F_GETLEASE` was 2 and the subject’s `fdinfo` carried the `LEASE  ACTIVE    READ` line; an `O_WRONLY` reopen of a write-sealed memfd succeeds (the seal refuses writes, not the open), so the design’s `O_RDONLY|O_CLOEXEC` wording is a rule, not a kernel guarantee. Review dispositions. SHOULD-1 (BR-6) adopted: `independent_held` (`holder.c:2987–2996`) calls `observe_held`, which always runs `proc_pair` (`holder.c:841`), so it is the close-entry form only; the holder’s exec-stop repeat composes its own `fd_open`/`slot_in_dirs(...,6,false,...)` sample without `proc_pair`, mirroring `read_live_slot`. That sentence is applied as a Round C task rule at the task re-pin; the reviewed §6 text is filed unchanged. SHOULD-2 (BR-10) adopted by this note: the §9 sentence “Round D’s actual creator and cross-process access remain unqualified” is superseded by “Round D’s actual creator, the tracer-side reader reopen and the full image/fd inventory at actual exec remain unqualified; the same-uid non-tracer reopen of a sealed memfd is shown by `b4-w3-g4-a18-xproc-probe.log`.” BR-2 recorded that the `:107` grant is a real new grant placed under owner veto; the owner sentence in §10 is the change-control instrument. The parent applied the reviewed text: the record section was inserted after the addendum 16 section (after `:800` at HEAD `fcbf0104`), verbatim with the “> ” insertion markers removed and its “review pending” line included, this note being the disposition it announces; `g4-bind-design.md` gains the appended sentence at its `:107` and the clarification paragraph after its `:170` (362 → 364 lines); `protocol.md` gains the two clarification paragraphs after its `:190` as two paragraphs (412 → 416 lines; the held schema at `:162` and the ten-field note at `:188` are unchanged). The Round D sentence (§4) and the Round B-2 sentence (§5) bind those tasks when they are written. The Round C task edit (§6 statement, the holder exec-repeat rule above and the re-pinned line numbers) is applied with the task re-pin. Line numbers at HEAD `fcbf0104` are cited as such; after this filing every record line from `:801` shifts by 12, every design line from `:172` by 2 and every protocol line from `:192` by 4; the copy filed below shifts accordingly.

# B4 W3 · G4 reader binding · Addendum 18 (round A-19) · Admission of the designated client’s pre-request stops · as filed (E/b4-w3-g4-bind-addendum-18-raw.md)

# B4 W3 · G4 reader binding · Addendum 18 (round A-19) · Admission of the designated client’s pre-request stops

## 1. Gap confirmed

**The designated client cannot send P:71 while stopped at its own exec.** Its exec nevertheless requires a reader `held`, a stop ACK, an independent holder `consume` and a verified tracer release. The filed design requires that chain. The filed reducer has no transition that admits it. `g4-bind-design.md:93,164,170,172`, `g4-bind-design-record.md:3722,3793,3835–3838`.

- **Wire.** `tree.birth/birth` and `tree.exec/birth` are representable. COMMON requires a matching row/verb and digest nonce. STEP requires `row` or a workload step and a digest nonce. The expected verb and nonce *can* be registered in advance. What is missing is their meaning and admission before activation. `protocol.md:124,155–162`, `prep_types.py:260–271`.
- **State.** The table at `protocol.md:136–140` lists milestone pairs. The detailed stop chain comes from `protocol.md:149,162–166` and `prep_types.py:673–747,813–831`. An ordinary row interval closes on its result. A scheduled step also owes terminal evidence. Neither rule supplies a pre-request launch transition.
- **Reducer and ACK.** Checkpoint clears `active`. Only `request` sets it after checking the request, registration and local fd 6 context. Ordinary `held` needs the active nonce, exact registered bytes, a non-arm action and the applicable step order. The 21-key ACK copies the nonce and binds the complete held line. `prep_types.py:463–478,668–684,700–732,813–829`, `protocol.md:196–198`.
- **Observation and release.** A16 requires four nulls at descriptor-free birth, a slot sample at exec, and full `observe_held` at registered close-entry. Its binding paragraph ends at **`:3639`**. A17 requires the holder to repeat the exec sample. Design `:164` governs ACK, durable consume, return, reopen and release. `g4-bind-design-record.md:3628–3639,3793,3833–3838`.
- **Checkpoint.** The pre-request milestone pair is reader `genesis` at `prep.arm` and holder `consume` of its LF-inclusive proof. Its subject is the joined holder. The legacy `confirm-arm` branch is LV02-only, spends its nonce and supplies no consume/resume chain. Campaign LV02 arm is withdrawn. `protocol.md:138,147,161`, `prep_types.py:639–670,798–806`.
- **Coverage.** The replay submits the request before its first `held`. Its registered stops and golden bytes use CLI edges and null slot metadata. The derived arm case uses `prep.arm`. No vector registers a pre-request `tree.birth` or slot-6 `tree.exec` and carries it through release. `test_g4_protocol.py:115–145,252–263,598–618`.

**Kernel order matters at two different launches.** The holder’s bootstrap join and verified exec precede B and genesis. Its initial stop cannot consume a proof of that future genesis. The following is the J2 launch order projected onto a separately enrolled designated client *after* checkpoint. `reader.c:2060–2108` supplies the topology, not evidence of a G4 client execution.

| Order on the client TID | Stop and release authority |
|---|---|
| 1 | Initial newborn stop, `tree.birth`. Retain the creating event and initial child wait, pin the child and durably join before its one initial release. A16 requires the four-null `held`. `g4-bind-design-record.md:2074–2078,3630,3638–3639`, `reader.c:2064`. |
| 2 | `fcntl(4,F_SETFD,FD_CLOEXEC)` entry. Verify the entry and arguments before its one continuation. `reader.c:2065–2074`, `g4-bind-design-record.md:2076–2077`. |
| 3 | Same `fcntl` return. Verify the paired exit, no error and native return zero before its one continuation. `reader.c:2075–2082`, `g4-bind-design-record.md:2076–2077`. |
| 4 | `execveat` entry. Verify the launcher and registered exec operands before its one continuation to the exec event. `reader.c:2083–2084,2102–2108`, `g4-bind-design-record.md:2076–2077`. |
| 5 | Verified `PTRACE_EVENT_EXEC`, `tree.exec/birth`. Check the executed image, actual fd inventory and slot 6 while stopped. The holder independently repeats the slot check before consume. `g4-bind-design.md:164,168–172`, `g4-bind-design-record.md:3631,3793,3835–3838`. |
| 6, conditional | Registered `close` syscall entry in the fcntl observation, at its actual scheduled position. Check argument zero against the independently selected slot. J2 obtains that slot from an earlier open return. `reader.c:948–949,995–1008`, `g4-bind-design-record.md:3632,3638–3639`. |

The filed rule for stops 2–4 gives each exactly one continuation. It does not assign each a §E tuple or a §D admission. This amendment does both. The creating event is evidence for the join, not a second release of the newborn’s initial stop.

Neither §C nor design `:93` commands the designated client to `close(6)` before sending. “Close 6 on every other exec” governs other execs. The close-entry cut is required in this prefix only when independent registration places that actual cut before P:71. Its slot need not be 6. An unconditional sixth stop or a total live order beyond these anchors would be conjecture.

## 2. Options evaluated

| Option | §D arrow | §E row form | Reducer transition | Stop ACK | A8 order kept? | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|---|---|---|---|
| i. Admit a registered launch prefix | Waiting phase → same phase | `held/consume/resume` | Inactive, ordered stop branch | Existing 21 keys | Yes | Preserves design `:164,170,172` | Self-loop, subject and nonce semantics | Adopt as meaning amendment |
| ii. Separate launch tag | Waiting phase → same phase | New launch original plus linked consume/resume | New tag dispatch and target validation | Existing keys would need a new proof referent | Yes, if both peers implement it | Requires changing `protocol.md:162–164,198` and A16’s `held` requirement | Tag, encoder, ACK and replay cases | Reject as meaning amendment |
| iii. Reader-only release | Waiting phase → same phase | Reader observation and unconsumed continuation | Advance on reader fsync alone | None | No | Breaches design `:164`, record `:3639,3793,3838` | Independent release path | Reject as meaning amendment |
| iv. Inspect slot 6 after request | Reader-only exec, then ordinary active stop | Exec observation, later ordinary `held` | Early release plus later `_at_stop` | None at actual exec | No at exec | Breaches design `:170,172` and record `:3722,3835` | Changes sampling instant and provenance | Reject as meaning amendment |
| v. Reuse checkpoint or `confirm-arm` | Existing `clean → checkpointed` or LV02 confirmation | `genesis/consume` or single arm `held` | `_pair` or `confirm-arm` | Neither supplies this client’s stop ACK and return | No | Wrong subject, edge, phase or nonce effect under `protocol.md:138,147,161` | Would redefine checkpoint or restore withdrawn arm | Unavailable as clarification. Reject either amendment. |

## 3. Decisions

1. **Meaning amendment.** Admit one `held → consume → resume` per registered client launch stop, including the three verified setup continuations. None of these client stops is reader-only. Keep the holder’s pre-genesis bootstrap under its filed join and continuation rules. `protocol.md:138,149`, `g4-bind-design-record.md:2074–2078,3638–3639`.
2. **Meaning amendment.** Use the independently registered *intended* row, verb and P:71 stimulus nonce throughout the prefix. Use `before,row` with a distinct registered `step_nonce` per stop. These rows neither complete workload `before` nor authorize a stimulus. `protocol.md:124,143,149,155–157`, `prep_types.py:700–722,813–829`.
3. **Meaning amendment.** Before verified exec, allow `subject` to name the immutable kernel join specified in §4. At exec, join the observed image to those same kernel members and use the full birth thereafter. This avoids requiring an unobserved future image at the initial stop. Preserve one continuous per-writer TID position across that change. `protocol.md:155`, `prep_types.py:559–592`, `g4-bind-design-record.md:2074–2077`.
4. **Clarification of the observation cut.** The descriptor-free join, designated slot-6 exec and registered close-entry retain their A16/A17 samples and closes. The holder repeats the applicable sample while the stop is still pending. `g4-bind-design-record.md:3628–3639,3793,3835–3838`. File the binding Round D sentence with per-stop registration and the Round B-2 sentence with reducer coverage.

## 4. Pre-request stop admission

**§D arrow.** `checkpointed → checkpointed` for the designated LV01 `prepare-store` client. For its LV02 counterpart, `LV01 verified → LV01 verified` for the separately designated `admit-local` client. Require the accepted checkpoint pair, continuing B, correct predecessor milestone, `active=None`, no loss veto and the next cut of the independently registered launch. LV02 receives no arm.

Bind the ordered prefix to the exact B, LF-inclusive genesis proof and its qualified holder consume, row, expected request registration, joined client and pinned service. Retain its position independently of workload `completed`, `row_subject` and `awaiting_exit`. A hash selects an independently retained original. A packet cannot establish the expected schedule.

**Canonical `held`, in wire order.** Use the following values. All journal lines include LF.

| Fields in order | Values |
|---|---|
| `schema_version,tag,b,pd,allocation,writer` | `1,"held",H(B line),null,null,"reader"`. |
| `writer_birth,subject,tid` | Digest of the registered reader birth, applicable subject reference below, actual enrolled client TID. |
| `tid_seq,seq,cursor` | Next position for this writer and joined TID, next session sequence, exact continuing reader cursor `{source,seq,length,previous,loss}` before append. |
| `action,id,stimulus,stimulus_nonce` | `"before","LV01","prepare-store",N`, or `"before","LV02","admit-local",N`. `N` is the exact H-valued nonce in the independently retained registration for the later request. |
| `step,step_nonce` | `"row",S`. `S` is a fresh, independently registered H-valued nonce unique to this stop. Reject reuse across positions and collision with `N`. |
| `edge,phase,syscall,fd_identity` | Exact tuple from the table below. An identity shown as `file` is `{dev,ino}` of the independently matched observed slot. |
| `stop_ns,deadline_ns,challenge` | Actual boot-monotonic stop time, frozen earliest applicable deadline, fresh registered one-use challenge H for this stop. Require `last_ns ≤ stop_ns < deadline_ns` and timely independent checks. |
| `fd_slot,metadata` | Exact final two columns below. Preserve JSON nulls. |

Before exec, `subject=H(compact({boot,pidns,tgid,tid,start,handle}))`, in that order, without LF. Both observers resolve it to the durable join and live handle. At actual exec, require equality of all six members, verify the executed image and use `H(compact(full §B birth))` without LF. Retain the association and prior positions. Refuse a changed handle, second join or unmatched birth.

| Registered cut | `edge,phase,syscall,fd_identity` | `fd_slot` | `metadata` |
|---|---|---|---|
| Newborn join | `tree.birth,birth,null,null` | null | null |
| Launcher `F_SETFD` entry | `tree.exec,entry,72,null` | null | null |
| Paired `F_SETFD` return | `tree.exec,exit,72,null` | null | null |
| Launcher `execveat` entry | `tree.exec,entry,322,null` | null | null |
| Verified designated exec | `tree.exec,birth,null,file` | `6` | Observed routing memfd object |
| Registered pre-request close-entry | `cli.before,entry,3,file` | Observed and independently registered slot | Observed object for that slot |

The three `tree.exec` syscall tuples designate **setup for** the registered exec. Only the birth-phase event proves actual exec. The fd argument in `F_SETFD` or `execveat` remains part of the independent setup check. It does not select a metadata sample. `cli.before` at a registered launch close gives no credit for workload `before`.

A present object has exactly `type,dev,ino,mount,mode,uid,nlink,flags,lease,seals` in order. Match type and identity to the independent object pin, stat, subject `fdinfo` and registered mount. Apply A17’s lease parser and scoped seals query, check all closes and compare every value. At designated exec require `type="memfd"` and `seals=15`. Missing evidence refuses the cut.

**Stop ACK.** Send one authenticated compact datagram without LF. In order, its values are `1,B.campaign,B.pm,null,B.index,B.boot,reader.tgid,reader.start,subject.tgid,subject.start,tid,edge,phase,syscall,fd_identity,N,held.seq,held.cursor.previous,H(held line),stop_ns,deadline_ns`. Resolve the subject at the applicable cut. Compare the complete held bytes with the independent expected row.

**Consume and resume.** The holder verifies the peer and live handles, B and checkpoint, joined identity, prefix position, registration, kernel sample, closures, time, prior proof, sequences and cursors. Fsync one `consume` with holder COMMON, the same action/row/subject/TID/`N`, `target=H(held line)`, matching challenge and actual in-interval `consumed_ns`. Send the existing authenticated consume return.

The reader verifies that return and independently reopens the holder line. At `pre_release` and after controller release, apply the existing pending-stop, liveness, tracer, lease, loss and deadline checks. Attempt continuation once. Record reader COMMON and `STEP,target=H(held line),consumption=H(reopened consume line),resume_ns,result,errno`. A failed continuation records its outcome and latches inspection.

Only successful recorded resume advances one prefix position and clears that stop’s pending state. Preserve its originals. Never manufacture a workload `result` or `exit` to clear a launch stop. Keep separately observed native returns and eventual terminal evidence. A missing or interrupted chain cannot advance the prefix or be retried as a fresh stop.

**One use.** Prefix registration reserves `N` for one request and client. No launch transition inserts it into `used`, sets `active` or creates a job. `request` requires the complete successful prefix, no pending stop, the matching finalized caller, exact registered P:71 and fd 6 checks, correct phase and service, `active=None` and `N ∉ used`. Only then atomically spend `N` and set `active=N`.

**Binding Round D sentence**

> Bind the ordered client launch stops to the continuing checkpoint and independent request registration, enroll the actual join and exec identities, register each cut’s tuple, nonce, challenge and deadline, and require both independent samples and one verified consume before its single continuation.

## 5. Insertions

`docs/acceptance/b4/w3/g4-bind-design-record.md` after `:812`, before blank `:813` and the heading at `:814`

> ## Addendum 18 · Admission of the designated client’s pre-request stops (round A-19)
>
> **Cause.** Attempt 29 stopped before editing. Slot-6 exec required a durable holder consume before the client could send the request that activated ordinary held-stop admission.
>
> **Authoring.** Read-only design against chain 76, `74843594c0a92b48d5846f3c935238fd262a3abd`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** Admit the registered client launch prefix by the §D self-loop and §E forms in addendum 18 §4. Bind the pending request nonce without spending it. Verify the actual join-to-exec identity and consume each held stop before one continuation.
>
> **Change control.** This amends pre-request admission, COMMON subject and nonce meaning, and setup use of STEP and STOP. The authenticated request retains sole authority to activate the job. Owner veto stops Round C and reopens this decision.

`scripts/b4/g4/protocol.md` §D after `:149`, before blank `:150`

> In the waiting phase for each preparation verb, admit only the designated client’s independently registered launch prefix under addendum 18 §4. Each successful `held/consume/resume` advances one cut in the same phase. Keep the request nonce unspent and workload progress empty. Require the complete matching prefix before the authenticated `request` can spend that nonce.

`scripts/b4/g4/protocol.md` §E after `:194`, before blank `:195`

> Apply addendum 18 §4’s exact pre-request tuples. Use `before`, the intended row/verb, its registered unspent nonce, `step=row` and a unique per-cut step nonce. Before exec, `subject` names the six-member kernel join. At verified exec, link the full birth on the same handle and continue the writer’s TID position. The existing stop ACK and consume return bind the exact pending original.

`docs/acceptance/b4/w3/g4-bind-design.md` after `:172`, before blank `:173`

> After checkpoint, the designated client’s join, verified launch setup stops, actual slot-6 exec and any independently scheduled pre-request close-entry each take the addendum 18 §4 chain before one continuation. Compare the pending request registration at each cut. The client subsequently verifies its own fd 6 installation, and the service spends the nonce only on its authenticated request.

Round D task, per-stop registration and release instructions

> Bind the ordered client launch stops to the continuing checkpoint and independent request registration, enroll the actual join and exec identities, register each cut’s tuple, nonce, challenge and deadline, and require both independent samples and one verified consume before its single continuation.

Round B-2 task, reducer and canonical-vector coverage

> Replay the complete inactive launch prefix through the authenticated request transition, including four-null birth and both full slot-6 exec metadata cases, and prove refusal on a missing chain, mismatched join or caller, reused stop, or pre-spent request nonce.

## 6. Round C consequence

At every cut check the actual wait/event and `sample_task`. At birth close the task reads after pinning the join. At the three setup cuts use J2’s `reader_syscall`, entry/return checks and `exec_entry` as applicable, with the registered syscall-pair sample for entry/exit. Preserve the native zero return separately. `reader.c:2064–2084,2102–2108`, `g4-bind-design.md:168`.

At exec use `exec_event` and the actual inventory, then `read_live_slot` with `slot_in_dirs(...,6,false,...)`. At close-entry use full `observe_held`, including `proc_pair`, actual `__NR_close`, argument zero and selected slot. Apply A17 in both principals. `reader.c:583–593,948–949,995–1008,2108`, `holder.c:839–850,2987–3004`.

For **each** table row, close the sample, append and fsync its exact `held`, send its §4 ACK, wait for the authenticated return, verify the reopened `consume`, pass `pre_release`, then record the single actual resume and errno. At a setup cut this is the continuation performed by the projected `bootstrap_step`. Calling it again would release the stop twice.

**Statement for both `PROJECTIONS.md` and `DELTA.md`**

> Project the registered pre-request cuts in kernel order, with each cut’s J2 checks, scoped fd lifetimes and closes, fsynced `held`, ACK, reopened holder consume and single actual continuation. Record the join-to-exec reference change, continuous TID position and unspent request nonce. Identify any conditional close by its actual syscall and selected slot.

No new wire key, syscall, reason, channel, tag or `_Static_assert` enters `reader.c`, `holder.c`, `PROJECTIONS.md` or `DELTA.md`. The new transition, use of existing tuples and kernel-join hash input are explicit projection changes.

## 7. Round D scope

The binding sentence in §4 governs registration and release. Pin the schedule and expected operands independently. Enroll actual kernel identities as observed. Match the full caller identity at exec to the later service registration. Establish whether a close-entry belongs before P:71 from the actual registered route. Neither a slot number nor an expected metadata object supplies an observation.

## 8. Round B-2 scope

- `_at_stop` needs an inactive-prefix branch for `held`, `consume` and `resume`. Keep the active workload branch intact. Check exact registered bytes, pending state, one-use stop position, links and deadlines. Clear the prefix stop on successful resume. `request` must check complete matching prefix and unspent `N` before its existing spend.
- `_ingest` must resolve the kernel join at pre-exec cuts and preserve the writer’s TID position when the full birth becomes available. `check_ack` must resolve the same pre-exec subject for its identity comparison. Keep its 21 keys, order, proof calculation and exact expected-row check. At verified exec the ordinary full-birth comparison applies.
- `ARROWS` remains the dispatch table for two-original milestone pairs. Implement the new §D self-loop through stop-event dispatch and private prefix state. `_pair`, the checkpoint validator, `_metadata` and `check_context` need no change. `prep_types.py:463–478,521–526,559–592,645–670,795–797,813–831`.
- Add complete positive replays through request, including four-null birth, the three setup continuations and full slot-6 exec with `lease="read"` and `"none"`, seals 15. Check canonical LF bytes, compact ACK, exact consume/resume links, sequence continuity and unchanged `used` after each stop. Cover the registered close-entry variant.
- Refuse omitted or partial chains, skipped or replayed cuts, premature request, failed resume, substituted caller or handle, wrong metadata, stale ACK, wrong consume proof and pre-spent `N`. Verify that a successful request spends exactly once and that replay refuses. Keep the existing active workload and withdrawn-arm rules distinct.

## 9. Residual

No G4 image has been executed. Attempt 29 created no files and issued no build. Round C’s own unit tests first exercise the native pre-request chain. Round B-2 owns testing the live request **transition** with independently supplied inputs. Reducer vectors cannot establish live peer origin, fsync, kernel timing or cross-process observation. `b4-w3-g4-impl-c-attempt29-blocked.log:19794–19813`.

Native implementation, function dispositions, closed FD/syscall projections, encoder bounds, both builds and the live Round D schedule remain unverified. Checkout and bundle heads matched chain 76. The worktree was clean.

## 10. Owner sentence

Approve or veto freezing the designated client’s ordered pre-request `held/consume/resume` self-loop and join-to-exec identity rule while preserving the holder checkpoint, actual slot-6 observation, consume-before-release order and one-use nonce spend at the authenticated P:71 request.

```text
ADDENDUM_A19_START
HEAD=74843594c0a92b48d5846f3c935238fd262a3abd
quotes_checked=110
files_written=0
ADDENDUM_A19_END

# B4 W3 · G4 reader binding · addendum 18 filing note (parent)

Addendum 18 (round A-19) was filed at chain 77 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 2, anchors_checked=109) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-23T03:40:37Z–03:53:38Z (`E/b4-w3-g4-bind-addendum-18-review-r1.log`, SHA-256 `120cef6d4038ff97a3c274ded7323f7df3d6e937a497f30a94d446bc94b94f81`), on the author’s final message `E/b4-w3-g4-bind-addendum-18-raw.md` (171 lines, SHA-256 `f7181729d3a733fb78c1f9e9c813f15fea1cda09f84e23a5335530e9d0ec262f`), copied by program from the last copy of `E/b4-w3-g4-bind-addendum-18-attempt1.log:1890–2060`, which is byte-identical to the stream copy at `:1716–1886` (authored read-only by `codex gpt-6.2-astra`, attempt 1, 61,802 tokens, quotes_checked=110, files_written=0). The copy filed below is byte-identical to that file. There is no re-wrapped file form: four lines exceed the 400-character limit — raw lines 37 (408, the §2 option-v table row, which cannot be folded whitespace-only), 43 (431), 82 (408) and 84 (411) — and the text is filed as reviewed; the Round C task verifier pins those four lines as exceptions. Review dispositions. SHOULD-1 (BR-8c) adopted: §6 says “Apply A17 in both principals” but names no holder sampler for the exec cut, and the holder functions it cites (`holder.c:839–850,2987–3004`) run `proc_pair` unconditionally (`holder.c:841`), the close-entry form only; the holder’s exec-time repeat is the `proc_pair`-free `fd_open`/`slot_in_dirs(...,6,false,...)` sample fixed as a Round C task rule at the addendum 17 filing, and the task re-pin for this filing restates it against addendum 18 §6 (the reviewer’s alternative anchor `holder.c:791` is noted); the reviewed §6 text is filed unchanged. SHOULD-2 (BR-9) recorded, not applied: the reviewer confirmed the four long lines and proposed this 356-character replacement for the option-v row — “| v. Reuse checkpoint or `confirm-arm` | Existing `clean → checkpointed` or LV02 confirm | `genesis`/`consume` or arm `held` | `_pair` or `confirm-arm` | No stop ACK/return for this client | No | Wrong subject/edge/phase/nonce under `protocol.md:138,147,161` | Redefines checkpoint or restores arm | Unavailable as clarification. Reject either amendment. |” — the row is filed as reviewed under the token-identity rule and the replacement is not adopted, the table row being the author’s own verdict text. BR-2 recorded that the §D paragraph after `protocol.md:149` is the home of the self-loop (the table at `:136–140` enumerates milestone advances, not every transition) and that the Change control line names all four amended meanings; BR-5 recorded that the join-to-exec digest change resets `tid_seq` in `_ingest` as it stands (`prep_types.py:559–592`), which §8 assigns to Round B-2. Decisions 1–3 are meaning amendments filed under the owner’s standing directive, reversible by veto; §10’s owner sentence is the change-control instrument. The parent applied the reviewed text: the record section was inserted after the addendum 17 section (after `:812` at HEAD `74843594`), verbatim with the “> ” insertion markers removed and its “review pending” line included, this note being the disposition it announces; `protocol.md` gains the §D paragraph after its `:149` and the §E paragraph after its `:194` (416 → 420 lines; the milestone table at `:136–140`, the held schema at `:162` and the stop-ACK form at `:196–198` are unrevised, their amended meanings being those stated in §3); `g4-bind-design.md` gains the paragraph after its `:172` (364 → 366 lines). The binding Round D sentence (§4) and the Round B-2 sentence (§5) bind those tasks when they are written. The Round C task edit (§6 consequence, the PROJECTIONS/DELTA statement, the holder exec-repeat rule above and the re-pinned line numbers) is applied with the task re-pin. Line numbers at HEAD `74843594` are cited as such; after this filing every record line from `:813` shifts by 190 (12 for the section, 178 for the block below), every design line from `:174` by 2, every protocol line from `:151` by 2 and every protocol line from `:196` by 4 (the blank lines `:150` and `:195` do not move); the copy filed below shifts accordingly. Chains 79/80 corrected the protocol paragraph spacing: each new paragraph follows the blank line that closes the preceding paragraph — the §D paragraph sits at `:151` and the §E paragraph at `:198`, as the design paragraph follows its blank — without changing any filed word.

# B4 W3 · G4 reader binding · Addendum 19 (round A-20) · Release of the persistent custody service before the first request · as filed (E/b4-w3-g4-bind-addendum-19-raw.md)

# B4 W3 · G4 reader binding · Addendum 19 (round A-20) · Release of the persistent custody service before the first LV01 request

## 1. Gap confirmed

**The filed design requires the service to reach verified exec before the client launch prefix, but supplies no rule for releasing the service to get there.** Adopt a scoped reader-bootstrap exception. The reader must durably register the actual joined birth against B before the service’s first instruction and verify the clean image and complete fd inventory before releasing exec.

The checkout and bundle matched `179547d2c9bf7e6fc6640d5e136e46239b1ef671`. The worktree was clean. All supplied lengths and digest prefixes matched. Attempt 30 recorded no edit, build or executed image. `b4-w3-g4-impl-c-attempt30-blocked.log:6784–6803,6815–6824`.

- **Topology confirmed.** The holder is the service’s real parent and the reader is its tracer. B contains the controller, reader and holder. The service joins B at its actual creation stop. Its private context follows verified clean exec. `design.md:53–54,71,81,113`, `protocol.md:104,128`.
- **Position confirmed, with one qualification.** Genesis consumption precedes the first workload. “Before any other work” would exclude the holder bootstrap needed to form B. The order here is holder exec → B and checkpoint pair → service launch → client prefix with pinned service → authenticated request. `design.md:63,81`, `record.md:1571,3941–3943`, `protocol.md:122–128,138`.
- **Release gap confirmed.** Addendum 7 r3 covers the holder before genesis. Addendum 18 decision 1 covers the designated client. Ordinary `_at_stop` requires `active` and compares the nonce to it. Only `request` sets it. A §E `resume` owes the exact `held` and `consume` proofs. `record.md:2010,2088–2089,3928,3934,3949–3953,3973`, `protocol.md:151,166`, `prep_types.py:673–684,813–831`.
- **Role confirmed.** The service has no request-bearing §A action of its own. Its scheduled F children belong to jobs. A pre-request thread or internal child requires its own actual enrollment before first resume. That requirement supplies no release authority. `design.md:53–59`, `record.md:1588`, `protocol.md:104,124`.
- **J2 precedent qualified.** J2 follows the helper’s payload birth and exec. It supplies primitives for one such launch, with no second-generation service launch. Its cited consume-gated release is the payload’s measured close entry. Calling it a G4 step-child release describes a projection. `reader.c:1586–1615,1929–1955,2060–2108`, `record.md:1615`.
- **B-2 gap confirmed.** The replay supplies the service descriptor at request and then takes CLI stops. The arm case derives from a row stop. None replays a non-client, non-step service birth through exec and release. `test_g4_protocol.py:115–133,252–263,598–618`.

| Kernel order | Stop and existing authority |
|---|---|
| 1. Holder’s creating syscall entry | Verify creator, registered site, syscall and flags. J2 records `clone_entry` and continues its helper. No filed post-checkpoint rule gives that continuation to the holder as service creator. `reader.c:1940–1950`, `record.md:3934`. |
| 2. Creator event and child’s initial wait | The creator event supplies the kernel child ID. The initial wait supplies the stopped child. Either wait can arrive first. “For every downstream birth, record both kernel stops before releasing the child” is an evidence requirement. No filed service-release sentence follows it. `design.md:67,71`, `reader.c:1929–1939`. |
| 3. Holder’s creating syscall return and service join | Continue the creator from its event to obtain its paired return. Match that return to the event and initial wait, acquire the live handle and register the join against B while the child remains stopped. The creator’s return and the child’s initial stop each need their own continuation. `design.md:81` requires registration but authorizes neither. |
| 4. Service launcher `fcntl(4,F_SETFD,FD_CLOEXEC)` entry | Check the actual TID, syscall and all three arguments. The holder and client each have a filed rule for their own launcher. Neither reaches this service. `reader.c:2064–2074`, `record.md:2010,3912,3934`. |
| 5. Paired `fcntl` exit | Verify the same entry, no error and native result zero. No filed service continuation. `reader.c:2075–2082`, `record.md:3913`. |
| 6. Launcher `execveat` entry | Verify the pinned launcher, target and actual exec operands. No filed service continuation. `reader.c:2083–2107`, `record.md:3914`. |
| 7. Service `PTRACE_EVENT_EXEC` | Verify actual image and complete fd inventory, including absence of slot 6. Finalize the service birth on the joined handle. The filed text requires these observations. Its stop ACK and independent consume have no service tuple here. `design.md:53,71,164–174`, `protocol.md:128,198–204`. |

The service receives one initial release at the joined stop. The creator event, return and durable join do not create three child-release rights. The client’s conditional close-entry belongs to its own registration. `record.md:3916–3920`.

## 2. Options evaluated

`W` means checkpointed with `active=None`. `N` is the intended LV01 request nonce. A8 ordering means holder fsync → authenticated return → independent reopen → `pre_release` → tracer continuation.

| Option | §D arrow | §E row or bootstrap record | Reducer transition | Stop ACK | A8 order at service stop? | N unspent? |
|---|---|---|---|---|---|---|
| i. Extend native bootstrap | W → W, service enrollment | Reader-native stop, join, exec and actual `resume` | Verify native chain and gate client prefix | None | No, explicit exception | Yes, never referenced |
| ii. Extend A18 client prefix | W → W, extended prefix | `held/consume/resume` with service subject | Admit service cuts before client enrollment | 21 keys with actual service identity | Yes for service cuts | Yes, referenced |
| iii. Separate enrollment pair | W → W per stop | New enrollment original, holder consume and linked actual resume | New pair and continuation dispatch | Revised proof referent and service correlation | Yes if return, reopen and barrier also change | Yes with independent enrollment identity |
| iv. Wait for authenticated request | `request` then ordinary active stop | Ordinary `held/consume/resume` | Existing `request`, then `_at_stop` | Ordinary 21 keys after activation | Unreachable | Would already be spent |
| v. Separate service stop nonce | W → W, service-specific | `held/consume/resume` with independent service nonce | New inactive branch and nonce domain | 21 keys with service identity and service nonce | Yes for service cuts | Yes, never referenced |

| Option | Clause satisfied or breached | New surface and verdict |
|---|---|---|
| i | Preserves `design.md:71,81` and the subject restriction in `protocol.md:151`. Requires an express exception to `design.md:164`. | **Adopt as a meaning amendment.** Extends bootstrap authority to a named post-checkpoint launch and adds a prerequisite to the client prefix. |
| ii | Would use actual service join/full birth and TID, `before,LV01,prepare-store,N`, `step=row`, unique per-cut `step_nonce`, and service TGID/start/TID in the ACK. `record.md:3943,3950–3953,3973` instead requires the joined client and already pinned service. | Reject as a meaning amendment to prefix order, COMMON subject and nonce meaning. It also needs an independent rule for the stopped creator. |
| iii | Genesis is sequence 1, `prep.arm`, holder subject, clean → checkpointed. A second genesis violates `protocol.md:138,163`. A pair alone cannot prove actual resume under `protocol.md:166,204`. | Reject. A new tag, arrow, ACK referent and resume target are meaning amendments. Reusing genesis would also amend the checkpoint. |
| iv | `protocol.md:124` assigns verification and spending to the service. `record.md:3943` requires its pin even before client launch. Queueing bytes cannot make a stopped service authenticate them. | Reject as unreachable. Moving the spend to the client or accepting before service exec would amend §C and §D. |
| v | Avoids borrowing `N`, but §E still needs a truthful `action,id,stimulus` for service enrollment. A fresh digest supplies none. `protocol.md:157–166`, `prep_types.py:260–270`. | Reject as a meaning amendment to COMMON, nonce purpose and §D admission. A service ACK also cannot release the holder from its own creating syscall. |

## 3. Decisions

1. **Meaning amendment.** Add a reader-native `checkpointed → checkpointed` service-enrollment rule. It covers the registered creator-side launch stops, the service join, verified setup and clean exec. Addendum 7 r3 gains this post-checkpoint application by express exception. Its original holder sequence, including B and genesis after holder exec, stands. `record.md:2010,2088–2089`, `design.md:63,71,81,164`.
2. **Meaning amendment to waiting-phase admission.** Require successful native service enrollment before the first A18 client cut. A18 decision 1 continues to govern every client launch stop. Its client-only §E rule gains no service subject. COMMON, STEP, ACK and the checkpoint pair retain their filed meanings. `protocol.md:138,151,157–166`, `record.md:3934,3941–3943`.
3. **Scope clarification under decision 1.** Only independently classified service infrastructure may use this exception. Map each pre-request service thread or internal child to its actual creator, role and registered cuts. A client or F child retains its designated protocol even when the service creates it. `design.md:54–59`, `record.md:1588`.
4. **Binding task placement.** File the §4 Round D sentence with per-stop registration and release, and the §5 Round B-2 sentence with reducer coverage. The new gate precedes A18’s first client cut. `record.md:3943,3981–3985,4041–4047`, `prep_types.py:813–829`.

## 4. Service launch release

Require the qualified checkpoint pair, exact B, its LF-inclusive genesis proof and holder consume, live enrolled reader and holder, no loss veto and the independently registered service-launch profile. Bind the existing native reader source and its continuing cursor to that checkpoint in the independent registration. A PID, expected image or supplied Boolean cannot establish completion.

`design.md:71` specifies “image/fd inventory at the actual exec and exit on the reader's own stream.” J2 records native stops with `bootstrap_record` and continuations on the enrolled reader stream. The §5 design insertion authorizes that stream as release evidence at these cuts. Its native originals have their own source positions. They consume no §E sequence or cursor position.

At each cut retain the actual wait status/event, TID, task sample, stop time, source position and applicable syscall information. Check the independently registered creator, role, pending stop, handle, tracer, deadline and unchanged loss. Finish and close applicable observations, append and fsync the original before continuation. Preserve the following stop-specific evidence.

| Cut | Durable original and release condition |
|---|---|
| Creator entry | `clone_entry` with creator birth, checked creating syscall, flags and site. Release the holder once to reach its kernel creation event. Use the service’s registered parentage and flags. J2’s helper flags cannot establish those facts. |
| Creator event | `birth_event` with creator, actual event and kernel child ID. Release only the creator once toward its paired return. Retain a child wait that arrives first. Keep the child stopped. |
| Creator return | `clone_return` linked to entry, with the actual successful child ID. Reconcile it with the creator event and child wait. For this ordinary launch, finish the durable join before releasing the creator return once. |
| Child initial wait | `birth_stop`, pinned task and live-handle original, then `birth_join` linking creator event, initial wait, return and handle. Verify boot, namespace, TGID, TID, start, parent, tracer and launcher identity. Durably register that actual join against B. Only then release the child’s initial stop once. |
| `F_SETFD` entry and exit | Separate native `stop` originals. The first records the exact entry and operands. The second links the entry and records the successful zero return. Each original authorizes one continuation of its own pending stop. |
| `execveat` entry | Native `exec_entry` with pinned task and launcher site, target fd/image, flags, checked path, argv, environment and pre-exec fd inventory. Continue once to the kernel exec event. |
| Actual exec | Native `exec_event` with former TID, stopped task, observed executable identity/digest and complete post-exec fd inventory. Match the same join and handle, registered service image, permitted inventory and absent slot 6. Finalize the full §B birth durably before the one exec continuation. |

For each continuation, recheck the pending stop and applicable vetoes immediately before ptrace. Append the native `resume` with exact stop reference, target TID, ptrace request, timing, actual return and errno. Use the registered tracer mode needed to observe the next cut. Only a successful recorded continuation advances that TID. The verified exec continuation completes the principal’s launch chain.

The holder’s qualified genesis consume remains mandatory. For a native launch cut the holder supplies no independent stop sample, `held` consumption, ACK, return or A8 release barrier. The reader waits for durable local evidence and applicable registered launch barriers. The custodian may deliver private context only after supervised birth and clean exec. `design.md:53,65,81,164`, `protocol.md:204`.

For an independently registered infrastructure thread or internal child born before the request, repeat the creator and two-half join checks at its actual stops before first resume. Apply only setup and exec cuts present in its registered profile. A thread sharing the service image owes its own enrollment and terminal evidence. An execing child owes its own verified image and slot-6-free inventory.

Refuse a missing half or registration, wrong parent, flags, handle, TID, image or fd inventory, present slot 6, unclassified descendant, stale cursor, failed close, expiry or loss. A missing append, interrupted chain or uncertain continuation preserves the observed prefix for inspection and blocks further admission. Never reconstruct a release, issue a second resume or credit workload progress.

**Binding Round D sentence**

> Register the service launch against the qualified checkpoint, bind each actual creator and child stop to the reader’s native stream, require durable enrollment before first resume and verified slot-6-free exec before its single continuation, and pin that completed service before the designated client prefix.

## 5. Insertions

`docs/acceptance/b4/w3/g4-bind-design-record.md` after `:824` and blank `:825`, before the heading at `:826`

> ## Addendum 19 · Release of the persistent custody service before the first request (round A-20)
>
> **Cause.** Attempt 30 stopped before editing. The service needed to reach clean exec before the designated client prefix, while the filed release rules covered the holder bootstrap and the client’s own stops.
>
> **Authoring.** Read-only design against chain 80, `179547d2c9bf7e6fc6640d5e136e46239b1ef671`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** Admit the scoped reader-native service launch in addendum 19 §4. Register the joined birth against B before first resume, verify the clean image and absent slot 6 at exec, and require the completed chain before the client launch prefix.
>
> **Change control.** This widens the holder-scoped bootstrap exception and amends post-checkpoint admission and release authority. The holder’s checkpoint consume, the client’s per-stop consume and the service’s one-use spend at authenticated request retain their filed order. Owner veto stops Round C and reopens this decision.

`scripts/b4/g4/protocol.md` §D after `:151` and blank `:152`

> Before the first LV01 client launch cut, admit the registered service launch as a checkpointed self-loop under addendum 19 §4. Require the actual joined birth, clean exec and successful recorded continuations on the reader’s native stream. Keep the request nonce unspent and workload progress empty. Require the completed service pin at client-prefix entry and request.

`scripts/b4/g4/protocol.md` §E after `:198` and blank `:199`

> The service launch cuts in addendum 19 §4 use the reader’s native bootstrap originals and actual continuation records. They produce no §E row, stop ACK or consume return and occupy no §E cursor position. The designated client’s launch cuts continue to use addendum 18 §4.

`docs/acceptance/b4/w3/g4-bind-design.md` after `:174` and blank `:175`

> As an exception to the stop-consumption rule at :164, the reader may release each registered service launch stop once on its own durable native bootstrap evidence under addendum 19 §4. Register both birth halves and the live join against B before first child resume. Verify the clean image and complete fd inventory with slot 6 absent before exec release. The holder consumes no original at these cuts.

Round D task, per-stop registration and release

> Register the service launch against the qualified checkpoint, bind each actual creator and child stop to the reader’s native stream, require durable enrollment before first resume and verified slot-6-free exec before its single continuation, and pin that completed service before the designated client prefix.

Round B-2 task, reducer and canonical-vector coverage

> Replay the qualified checkpoint, native service launch, designated client prefix and authenticated request in order, and prove refusal on missing or unregistered service birth, release before registration, incomplete exec evidence, substituted service or any service stop submitted under the client’s nonce.

## 6. Round C consequence

- **Creation and join.** Project `bootstrap_record`, creator-side `bootstrap_step`, `join_birth`, live-handle registration and `birth_join` from `reader.c:1635–1668,1929–1955,1959–2001`. Track pending stops per actual TID. The service’s initial wait may precede the creator event. Creator continuation never clears the child’s pending stop.
- **Setup.** Project `wait_stop`, `reader_syscall`, `simple_stop`, `exec_entry` and `bootstrap_record` from `reader.c:2064–2107`. For each §4 cut wait for its own verified, fsynced evidence, then record exactly one native setup continuation. Preserve the native `fcntl` return separately.
- **Exec.** Project `exec_event`, post-task/image/fd sampling and linked `subject_resume` from `reader.c:2108–2129`. The pre-exec `bootstrap_step` guard at `reader.c:1589–1592` rejects an already exec’d child. Use the verified-event continuation path at exec. Preserve a separately observed exec syscall return when the registered tracing mode produces it.
- **Holder.** `holder.c:839–850,2987–3004` supplies the descriptor-bearing independent sample for consume-gated cuts. It has no service-bootstrap invocation. Keep the distinct client exec-repeat rule filed at `record.md:4068`.
- No new wire key, syscall, refusal reason, IPC channel, §E tag or `_Static_assert` enters `reader.c`, `holder.c`, `PROJECTIONS.md` or `DELTA.md`. The projected changes are the native stream’s authorized scope, per-TID tracking, checkpoint association and completed-service gate.

**Statement for both `PROJECTIONS.md` and `DELTA.md`**

> Project the holder’s creating stops and the service’s joined birth, setup and clean exec on the enrolled native reader stream. Show both kernel birth halves, registration against B, actual image and fd inventory with slot 6 absent, checked closes, and one linked actual resume per pending stop. Link the completed service pin to client-prefix admission without spending the request nonce.

## 7. Round D scope

The §4 sentence binds Round D. Independently fix creator, permitted flags, launcher and service image pins, operands, fd profiles, deadlines, source cursors and the per-TID traversal needed to reach the next registered cut. Register actual kernel identities when observed. Preserve B, both checkpoint originals and the full service identity across client launch, request and later milestones.

## 8. Round B-2 scope

- Add native service-launch replay in `transition` while checkpointed and inactive. Validate source originals, checkpoint association, stop order, causal links, registration before first release and successful continuations. Retain native progress separately from §E sequences, pending `held`, `completed`, `row_subject`, `active` and `used`. `prep_types.py:559–592,668–684,750–797`.
- Set the verified service pin on completion. Require that exact pin at first client cut and again at `request`. At first request the current allowance `state.service in (None, service)` is insufficient. Require equality with the completed pin and the independently checked descriptor and custody birth. Only accepted `request` spends `N`. `prep_types.py:813–829`, `record.md:3943,3981`.
- No A19 change to `_ingest`, `check_ack`, `check_context`, `ARROWS`, `_pair` or checkpoint validation. Native originals bypass §E ingestion. A18’s outstanding client join/TID and ACK work still applies. `prep_types.py:426–430,463–478,521–526,559–592,645–670`, `record.md:4043–4045`.
- **Positive vectors.** Replay both permitted birth-wait arrival orders through the service’s verified exec release, the complete A18 client prefix and one successful request. Include a registered infrastructure TID. Check independent cursor continuity, unchanged §E position during native launch, empty workload progress and unspent `N` until the request.
- **Refusal vectors.** Omit either birth half or the B registration, move a release before registration, substitute a handle or image, leave slot 6 present, interrupt or duplicate a continuation, or use a different service in fd 6. Submit a service `held` under the client’s `N`. Each fails at the offending cut. A partial native chain cannot admit the client or spend `N`.

## 9. Residual

No G4 image has been executed. Round C’s own unit tests first exercise the native service-launch chain. Function dispositions, fd/syscall projections, frame bounds and both builds remain unverified. Round B-2 tests the request transition with independently supplied originals and observations. Its replay cannot establish kernel timing, live peer origin, fsync durability or Round D’s actual schedule.

## 10. Owner sentence

Approve or veto freezing reader-only release for the registered service launch after durable birth enrollment and verified clean exec, with one continuation per stop, while preserving the holder checkpoint, the designated client’s consume-before-resume chain and the sole nonce spend at authenticated request.
```text
ADDENDUM_A20_START
HEAD=179547d2c9bf7e6fc6640d5e136e46239b1ef671
quotes_checked=56
files_written=0
ADDENDUM_A20_END
```

# B4 W3 · G4 reader binding · addendum 19 filing note (parent)

Addendum 19 (round A-20) was filed at chain 81 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 4, anchors_checked=56) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-23T04:43:30Z–04:54:36Z (`E/b4-w3-g4-bind-addendum-19-review-r1.log`, SHA-256 `bbdc6c26ab76d19b3e71c591881a7fb1690fa129a50add4b6e010b6080613b4a`), on the author’s final message `E/b4-w3-g4-bind-addendum-19-raw.md` (158 lines, SHA-256 `f10d16998ec6d8c2319831c1278414aaebb249337aa8bd577c5e9ad6bc51eaa5`), copied by program from the echo copy of `E/b4-w3-g4-bind-addendum-19-attempt1.log:1506–1664`, which is byte-identical to the stream copy at `:1345–1503` apart from one trailing blank line (authored read-only by `codex gpt-6.2-astra`, attempt 1, 56,697 tokens, quotes_checked=56, files_written=0). The copy filed below is byte-identical to that file, status block included. There is no re-wrapped file form: eight lines exceed the 400-character limit — raw lines 20 and 43 (406 each, §1 and §2 table rows), 50 (411), 73 (404), 75 (402), 77 (401), 111 (404) and 147 (401) — and the text is filed as reviewed; the Round C task verifier pins those eight lines as exceptions. Review dispositions. SHOULD-1 (BR-1b) adopted as a Round C and Round D task rule at the task re-pin: the reviewed §1 order “holder exec → B and checkpoint pair → service launch → client prefix” gates the release but names neither the refusal of a service-creating clone observed before the qualified checkpoint pair nor the holder’s obligation to clone only after its genesis consume (a holder that forks early sits stopped at `clone_entry` and cannot consume genesis); the ruling “Refuse a service-creating clone observed before the qualified checkpoint pair; the holder issues its service clone only after its genesis consume” is bound into the Round C task, and the reviewed §1/§4 text is filed unchanged. SHOULD-2 (BR-2c) recorded: the owner sentence’s “reader-only release” is accurate but reuses the phrase addendum 18 §2 rejected for the client; the addendum’s own term is the reader-native (bootstrap) release of decision 1 and the design paragraph, and the owner report says so. SHOULD-3 (BR-3/BR-8c) adopted at the task re-pin: §4’s “append and fsync the original before continuation” is the journal fsync already required for the reader at `g4-bind-design.md:164` and for the durable join at the record’s addendum 7 r3 lines (before this filing `:2010` and `:2088–2089`), not a new syscall; §6’s “no new syscall” sentence is read against that projection. SHOULD-4 (BR-9) recorded, not applied: the reviewer confirmed the eight long lines and proposed these replacements for the two table rows — line 20: “| 3. Holder's creating syscall return and service join | Continue the creator to its paired return; match it to the event and initial wait, register the join against B while the child stays stopped. The return and the child's initial stop each need their own continuation. \`design.md:81\` requires registration but authorizes neither. |”; line 43: “| ii | Would use actual service join/full birth and TID, \`before,LV01,prepare-store,N\`, \`step=row\`, per-cut \`step_nonce\`, service TGID/start/TID in the ACK; \`record.md:3943,3950–3953,3973\` requires the joined client and pinned service instead. | Reject: amends prefix order, COMMON subject, nonce meaning; also needs an independent stopped-creator rule. |” — the rows are filed as reviewed under the token-identity rule, being the author’s own verdict text. BR-4 recorded that the cut table assumes the clone/join pattern of `reader.c:1929–2001`, that `bootstrap_step` rejects a non-helper TID after its exec event (`reader.c:1589–1592`) and that `subject_resume` with purpose `trace_step` is a legal reader-only continuation because only `release_close` sets a consumption reference. BR-8 recorded that the existing positive vectors do not supply a completed service pin before `request`, so Round B-2 must replay the service launch first — a test change outside the six functions §8 keeps unchanged. Decisions 1–2 are meaning amendments filed under the owner’s standing directive, reversible by veto; §10’s owner sentence is the change-control instrument. The parent applied the reviewed text: the record section was inserted after the addendum 18 section (after `:824` at HEAD `179547d2`), verbatim with the “> ” insertion markers removed and its “review pending” line included, this note being the disposition it announces; `protocol.md` gains the §D paragraph after `:151` and its blank `:152` and the §E paragraph after `:198` and its blank `:199` (420 → 424 lines; the milestone table at `:136–140`, the held schema at `:164` and the stop-ACK form at `:200` are unrevised); `g4-bind-design.md` gains the paragraph after `:174` and its blank `:175` (366 → 368 lines). The binding Round D sentence (§4) and the Round B-2 sentence (§5) bind those tasks when they are written. The Round C task edit (§6 consequence, the PROJECTIONS/DELTA statement, the three task rules above and the re-pinned line numbers) is applied with the task re-pin. Line numbers at HEAD `179547d2` are cited as such; after this filing every record line from `:825` shifts by 177 (12 for the section, 165 for the block below), every design line from `:176` by 2, every protocol line from `:153` by 2 and every protocol line from `:200` by 4; the copy filed below shifts accordingly.

# B4 W3 · G4 reader binding · Addendum 20 (round A-21) · Creator release at the designated LV01 client’s birth · as filed (E/b4-w3-g4-bind-addendum-20-raw.md)

# B4 W3 · G4 reader binding · Addendum 20 (round A-21) · Creator release at the designated LV01 client’s birth

## 1. Gap confirmed

**The filed rules do not authorize the three continuations of the custody service TID that creates the designated LV01 client.** The first two continuations obtain the return needed for `birth_join`. The third releases the service from that return. The newborn has a separate pending stop and a separate release authority.

For this LV01 route, the creator is the enrolled, running custody service. That identity must be independently registered and then observed. `design.md:53–55,59` places the client in the clean holder subtree but does not by itself select its immediate creator. `record.md:4093,4134` fixes the order: holder exec → B and checkpoint pair → completed service launch → client prefix → authenticated request.

| Kernel order and pending TID | Filed release authority at chain 82 |
|---|---|
| 1. Service TID, creating syscall entry | None for this birth. J2 records `clone_entry` and continues its helper. A19 says “Release the holder once to reach its kernel creation event” under the service-launch profile. `reader.c:1940–1950`, `record.md:4140,4148`. |
| 2. Service TID, creation event | None for this birth. J2 records `birth_event` and continues the creator to obtain the paired return. Holding it here prevents completion of the join. `reader.c:1934–1939,1994–2001`. A19’s event release belongs to the launch in `record.md:4148–4150`. |
| 3. Service TID, paired syscall return | None for this birth. `clone_return` references the entry. Its child ID must agree with the event and initial wait. A19 requires the durable join before releasing the return of the holder that created the service. `reader.c:1953–1959,1994–2001`, `record.md:4150`. |
| 4. Client TID, initial stop, still pending at the join | A18 decision 1 governs its one release. Its first `held` is `tree.birth,birth,null,null` with null slot and metadata. Its subject resolves to the joined client and its ACK names that client’s TGID, start and TID. `record.md:3946,3955,3962,3970–3974,3985–3991`. |

Rows 1–3 give the order **on the creator**. Row 4 gives the first client release cut. The child wait can be delivered before the creator event or while the reader awaits the return. Record it when received. The join requires both birth halves, the live handle and the return. `protocol.md:12,104`, `design.md:71,81`, `record.md:4102`, `reader.c:1929–1938,1994–2001`.

A7 r3 covers the holder’s pre-genesis bootstrap. A19 covers the registered service launch and classified service infrastructure. A18 covers the client’s own stops. The general stop rule requires an independent consume and supplies no registered creator tuple here. None reaches rows 1–3. `record.md:2022,2100–2101,4094,4126,4129,4133–4135`, `design.md:164,174–176`, `protocol.md:151–153,200–204`.

Without entry and event release there is no joined client, first `held`, completed prefix or request. The existing B-2 replay supplies the descriptor at request and exercises CLI and derived arm stops. It contains neither this creator chain nor refusal of release before the registered creating site. `test_g4_protocol.py:115–133,252–263,598–618`, `prep_types.py:673–682,813–831`.

## 2. Options evaluated

`W` denotes checkpointed with `active=None`. `N` is the reserved LV01 request nonce. A8 order is holder fsync → authenticated consume return → reader reopen → `pre_release` → tracer continuation. Both tables use the same option numbers.

| Option | §D arrow | §E row or native original | Reducer transition | Stop ACK | A8 at creator stop? | `N` unspent? |
|---|---|---|---|---|---|---|
| i. Native creator release | W → W | `clone_entry`, `birth_event`, `clone_return`, join and linked native resumes | Advance registered creator position, then gate first client `held` | None | Express exception | Yes, unused |
| ii. Holder-gated creator | W → W | Proposed service `held/consume/resume` per cut | New inactive creator branch | 21 keys with actual service TGID/start/TID and service held proof | Required, incomplete at event | Yes if only reserved |
| iii. Holder creates client | W → W | Would require holder-native entry/event/return and resumes for a different launch | Replace registered creator and validate new route | None proposed | Would need exception | Yes |
| iv. Client `held` releases service | Attempt A18 W → W | Client `held/consume/resume` against a service stop | Would clear another TID’s pending stop | 21 keys name the client | No valid creator consume | Yes, unreachable |
| v. Reuse checkpoint consumption | Existing clean → checkpointed | Holder-subject `genesis/consume` | `_pair` once at checkpoint | No creator stop ACK | No | Yes |

| Option | Clause satisfied or breached | New surface and verdict |
|---|---|---|
| i | Preserves both-half enrollment and the A18 client subject. Widens `design.md:176` and `record.md:4135` for three service-TID stops. | Adopt as a meaning amendment to release authority and waiting-phase admission. |
| ii | The holder can sample a live service task and syscall through its registered proc/handle access. `holder.c:839–850,2987–3004` provides no independent tracer event message or paired-return proof. An ACK authenticates the reader’s report. | Reject. Would require creator STOP/COMMON semantics, an independent event-evidence rule and a new §D admission. No filed holder sample completes that chain. |
| iii | `design.md:54` allows a holder-subtree client. A19’s holder rows nevertheless authorize creation of the **service**. Changing the LV01 creator changes the campaign’s registered parentage, creating site, flags and route evidence. `design.md:53–59`, `record.md:4140,4148`. | Reject. Reparenting and admitting that different launch would be meaning amendments. No manifest bytes supplied here establish such a route. |
| iv | `record.md:3962,3985–3989` binds the client subject, TID, proof and consume. The join needed to form that proof already requires the service return. | Reject as circular and wrong-TID. Making it work would amend ACK identity, pending-stop ownership and release order. |
| v | `protocol.md:138` and `prep_types.py:645–670` bind the genesis proof to the holder. There is no creator-stop proof or continuation in that pair. | Reject. Reuse would amend the checkpoint’s subject, phase and one-use purpose. |

## 3. Decisions

1. **Meaning amendment.** Add a `checkpointed → checkpointed` rule for exactly three creator-side stops of the independently registered LV01 client birth. Extend the reader-native authority of A19 decision 1 and expressly widen its scope clarification 3 on the service TID. The A19 service-launch sequence itself stands. `protocol.md:153,202`, `record.md:4133–4135,4148–4156`.
2. **Meaning amendment to admission.** Require completed A19 enrollment before the creating entry, and a durable matching client join plus three successful recorded creator continuations before the first A18 `held`. A19 decision 2 remains necessary. A18 decision 1 governs every client continuation. COMMON, STEP, tags, ACK schema and milestone pairs retain their meanings. `record.md:3946,3955,4134`.
3. **Clarification of stop ownership.** A pending stop belongs to its observed TID and original. Recording the return, forming the join and releasing the return confer no release on the child. Only the client’s verified consume chain permits its initial continuation. `protocol.md:12,149`, `record.md:3974,3985–3991,4206`.
4. **Binding placement.** File the §4 Round D sentence with per-stop registration and release, and the §5 Round B-2 sentence with reducer and canonical-vector coverage, following `record.md:4136,4196–4202`. Apply the insertions at the chain-82 anchors in §5.

## 4. Client birth creator release

Require the qualified checkpoint pair, continuing B, LF-inclusive genesis proof and qualified holder consume. Resolve the completed A19 service pin to its actual join, handle, verified clean image, slot-6-free inventory and successful exec continuation. Require live reader, holder and service, no loss veto, `active=None`, empty workload progress and unspent `N`.

Bind the independently retained client-launch profile to that checkpoint, service birth, actual authorized creator TID, service role, creating image/site, syscall, flags, parentage, expected client role, request registration, native source cursor and deadlines. Register identities as observed. An expected PID, packet, matching image alone or supplied completion flag cannot establish the creator or child.

Use the enrolled reader’s native stream. `record.md:4142–4144,4156` specifies its existing evidence and continuation form. The §5 design and §E insertions authorize its use at these three cuts. At each capture the actual wait/status, event, TID, stopped-task sample, applicable syscall/event information, stop time and continuing source position. Close applicable reads and fsync the original before release.

| Pending service stop | Durable authority and one permitted continuation |
|---|---|
| Creating entry | `clone_entry` names the full pinned creator birth, actual syscall and operands, flags and observed site mapping. Match the registered image/site, TID, flags and parentage profile. After its durable append, release only this entry once toward the registered kernel event. |
| Creation event | `birth_event` names the same creator, actual kernel event and child ID from the event message. Match it to the outstanding registered entry and successful entry continuation. Check any retained child wait for agreement. After its durable append, release only this event once toward the paired syscall exit. |
| Paired return | `clone_return` names the same creator, entry reference and successful positive child ID. Match event ID, returned ID and initial-wait TID. Keep the return pending until `birth_stop`, live `handle` and `birth_join` are durable and the join is registered against B. Release this return once, targeting the `clone_return` original. |

`birth_join` retains `child,creator,fork_ref,handle_ref,initial_ref,return_ref,task`. Verify the stopped child’s boot, namespace, TGID, TID, start, actual parent, tracer, launcher and retained live handle. Resolve A18’s six-member subject to that join. An early initial wait is valid pending evidence. Retain it under its actual TID and original time. Never resume it to discover its identity.

Immediately before each ptrace call, recheck the exact pending original, service TID, live handles, tracer, cursor, applicable registered barriers, deadline and loss. Append the native `resume` linked to that stop, with target TID, ptrace request, timing, actual return and errno. Only a successful recorded continuation advances the service position. Each child and creator pending state is independent.

The holder supplies its qualified checkpoint consume. At these three creator stops it supplies no sample, consume, ACK, consume return or A8 barrier. At the still-pending client stop the reader appends the A18 four-null `held`. The holder independently verifies and consumes that client original. The reader verifies the return, reopens the consume and passes `pre_release` before the one client resume.

Refuse the creating entry or any release before completed service enrollment, at an unregistered site, or on a different TID, role, handle, syscall, flag set or parentage. Refuse duplicate or unmatched waits, missing halves, ID disagreement, stale source, failed close, expiry or loss. An early child wait alone never authorizes release. An unaccounted child closes admission.

Preserve the durable prefix on interruption, failed append or failed or uncertain continuation. Enter inspection on loss or uncertain release. Never reconstruct success, retry a consumed stop, credit workload progress or spend `N`. Only the subsequent authenticated request can spend it.

**Binding Round D sentence**

> Register the LV01 client’s creating site, flags, parentage and exact service TID against the checkpoint and completed service pin, verify one native continuation at each of its three creating stops, and retain the newborn’s initial stop for its own joined A18 consume and release.

## 5. Insertions

`docs/acceptance/b4/w3/g4-bind-design-record.md` after `:836` and blank `:837`, before `:838`.

> ## Addendum 20 · Creator release at the designated LV01 client’s birth (round A-21)
>
> **Cause.** Attempt 31 stopped before editing. The client’s join requires its creator’s paired return, while the first client stop ACK already names the joined client.
>
> **Authoring.** Read-only design against chain 82, `2d32092adec3cbf3f5483c0cbe998ab45c365b4e`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** Admit the three native continuations of the enrolled service TID under addendum 20 §4. Require the matched, durable client join before releasing the creating return. Keep the child stopped for its own addendum 18 chain.
>
> **Change control.** This widens addendum 19’s service-launch exception and amends waiting-phase admission. The checkpoint pair, client consume-before-release chain and one-use spend at authenticated request retain their filed meanings. Owner veto stops Round C and reopens this decision.

`scripts/b4/g4/protocol.md` §D after `:153` and blank `:154`.

> After completed service enrollment, admit the designated LV01 client’s three registered creator-side continuations as a checkpointed self-loop under addendum 20 §4. Require the matching durable join and all three successful service-TID continuations before the first client `held`. Keep the child’s stop pending, workload progress empty and the request nonce unspent.

`scripts/b4/g4/protocol.md` §E after `:202` and blank `:203`.

> At the designated LV01 client’s birth, the service TID’s `clone_entry`, `birth_event` and `clone_return` and their actual continuations use the enrolled native reader stream under addendum 20 §4. They occupy no §E position and produce no stop ACK or consume return. The joined client’s pending initial stop takes its own addendum 18 §4 `held/consume/resume`.

`docs/acceptance/b4/w3/g4-bind-design.md` after `:176` and blank `:177`.

> After the custody service completes its registered launch, the reader may release its TID once at each registered creating stop of the designated LV01 client on the durable native evidence in addendum 20 §4. Finish the client join before releasing the creator return. The holder consumes no creator original. The client’s initial release requires its own verified consume.

Round D task, per-stop registration and release.

> Register the LV01 client’s creating site, flags, parentage and exact service TID against the checkpoint and completed service pin, verify one native continuation at each of its three creating stops, and retain the newborn’s initial stop for its own joined A18 consume and release.

Round B-2 task, reducer and canonical-vector coverage.

> Replay both birth-wait orders from qualified checkpoint through completed service enrollment, all three creator continuations, the joined client’s A18 prefix and one authenticated request. Prove refusal on early enrollment or site release, wrong creator TID or role, incomplete join, premature newborn resume, and interrupted or repeated continuation.

## 6. Round C consequence

| Service stop | J2 projection, wait and recorded release |
|---|---|
| Entry | Project `wait_stop`, `birth_notification`, `reader_syscall`, `sample_task` and `literal_at` onto the pinned service image/site. Use `bootstrap_record` for native `clone_entry`. Wait for the §4 checks and durable entry. Record one linked service `trace_step` toward the event. `reader.c:1083–1123,1635,1940–1950`. |
| Event | Read the actual creator wait and `reader_event` message, recheck the task and record native `birth_event`. Retain any early `birth_stop`. Wait for the durable matching event, then record one linked service `trace_step` toward the return. `reader.c:1090–1112,1929–1939`. |
| Return | Use `reader_syscall` and the paired exit checks. Append native `clone_return`. Use `join_birth`, handle registration, task recheck and `birth_join`. Wait for the durable matched join against B, then record one service `trace_step` referencing the return and preserving the pending child. `reader.c:1125–1184,1953–1959,1991–2001`. |

Project the linked `subject_resume` path for the already-exec’d service, with the actual enrolled TID and registered tracing mode. J2’s `bootstrap_step` rejects an already-exec’d non-helper, and `finish_helper` projects no service exit. Preserve `PTRACE_SYSCALL` where needed to observe the next cut. `reader.c:717–733,1589–1615,2014–2024,2124`, `record.md:4208,4245`.

`holder.c:839–850,2987–3004` supplies independent sampling at applicable consume-gated cuts. The creator path adds no holder invocation. No new wire key, syscall, reason, channel, §E tag or `_Static_assert` enters the projected `reader.c`, `holder.c`, `PROJECTIONS.md` or `DELTA.md`. Use the existing journal fsync. `record.md:4210,4245`.

**Statement for both `PROJECTIONS.md` and `DELTA.md`**

> Show the completed service pin, registered creating site and parentage, native evidence and actual resume for each service-TID stop, and the return-linked client join against B. Show separate pending states, both wait orders, checked closes and the handoff to the client’s four-null `held`, with continuous source positions and no nonce spend before request.

## 7. Round D scope

The §4 sentence binds Round D. Pin the service image and actual creator TID, permitted syscall/site/flags, real-parent expectation, client launcher, native source, fd profile, traversal and deadlines. Match observed identities at their stops. Register the A18 handoff against the same B, service and pending request. A helper literal, predicted PID or service callback cannot establish that registration.

## 8. Round B-2 scope

Extend `transition` with native replay while checkpointed and inactive. Validate independent originals, links, cursor and per-TID pending state from service completion through all three creator resumes. Gate the first A18 `held` on that exact chain and joined, still-stopped child. At `request` require the completed matching client prefix, caller and service before the existing atomic spend.

Native replay advances neither §E sequences nor workload state. A20 adds no change to `_ingest`, `check_ack`, `check_context`, `ARROWS`, `_pair` or checkpoint validation. A18’s join-aware ingestion and ACK checks and A19’s completed-service gate still apply. `prep_types.py:426–430,463–478,521–526,559–592,645–682,750–797,813–831`, `record.md:4055–4057,4222–4224`.

**Positive vectors.** Replay child-wait-first and creator-event-first delivery through the three service continuations, client `held/consume/resume` at birth, complete A18 launch and one accepted request. Include return pending while awaiting the initial wait. Check the native cursor, unchanged §E position at creator cuts, distinct pending TIDs, empty workload progress and `N` unspent until request.

**Refusal vectors.** Release before completed enrollment or before the registered site. Substitute the holder, helper, another service TID or role. Mismatch flags, event ID, returned ID, handle or join reference. Skip, duplicate or interrupt a creator continuation. Resume the child before its join or verified consume. Submit a client ACK for the service. Reject at the offending cut and deny request replay.

## 9. Residual

No G4 image has been executed. Attempt 31 created no files and issued no build. Round C’s own unit tests first exercise the native client-birth creator chain. Function dispositions, fd/syscall projections, encoder bounds, both builds and Round D’s registered schedule remain unverified. `b4-w3-g4-impl-c-attempt31-blocked.log:5003–5011`.

Round B-2 tests the request transition and refusal cuts with independently supplied originals. Its vectors cannot establish live kernel wait delivery, peer origin or fsync durability. The checkout and bundle heads matched chain 82, the worktree was clean, and the listed input lengths and digest prefixes matched.

## 10. Owner sentence

Approve or veto freezing one reader-native continuation of the enrolled service TID at each registered LV01 client-creating entry, event and paired return, with the durable join required before return release, while preserving the holder checkpoint, the newborn’s own A18 consume-before-resume chain, the §E wire forms and the sole nonce spend at authenticated request.
```text
ADDENDUM_A21_START
HEAD=2d32092adec3cbf3f5483c0cbe998ab45c365b4e
quotes_checked=127
files_written=0
ADDENDUM_A21_END
```

# B4 W3 · G4 reader binding · addendum 20 filing note (parent)

Addendum 20 (round A-21) was filed at chain 83 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 2, anchors_checked=72) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-23T05:35:59Z–05:51:46Z (`E/b4-w3-g4-bind-addendum-20-review-r1.log`, SHA-256 `5969baa585c2154915e987b0c34c7870674a1d28d28e3f0436775d817a602893`), on the author’s final message `E/b4-w3-g4-bind-addendum-20-raw.md` (158 lines, SHA-256 `7008e7fc9af61944e7337d45d38dd3820ec6b1cdcb9c40c82e105a431a716596`), copied by program from the echo copy of `E/b4-w3-g4-bind-addendum-20-attempt1.log:1798–1956`, which is identical to the stream copy at `:1637–1795` apart from the author’s one blank line between the owner sentence and the status fence and the echo copy’s one trailing blank line (authored read-only by `codex gpt-6.2-astra`, attempt 1, 62,929 tokens, quotes_checked=127, files_written=0). The copy filed below is byte-identical to that file, status block included. There is no re-wrapped file form: eleven lines exceed the 400-character limit — raw lines 7 (403), 37 (404), 38 (423), 45 (401), 53 (407), 55 (408), 65 (404), 67 (403), 131 (404), 139 (402) and 141 (409) — and the text is filed as reviewed; the Round C task verifier pins those eleven lines as exceptions. Review dispositions. SHOULD-1 (BR-3) adopted as a Round C task cite correction at the task re-pin: the reviewed §6 “Entry” row cites `reader.c:1083–1123` for `wait_stop`, `reader_syscall`, `sample_task` and `literal_at`, but that range holds only `birth_notification` and `join_birth`; the named functions live at `reader.c:196` (`reader_syscall`), `:438` (`literal_at`), `:835` (the `sample_task` call; it is defined in another translation unit), `:1083` (`birth_notification`), `:1618` (`wait_stop`), `:1635` and `:1940–1950`, and the reviewed §6 sentence “Use the existing journal fsync” cites the addendum 19 line that precedes this filing at `:4210` (the no-new-syscall sentence) where the fsync requirement itself is `g4-bind-design.md:164` and the addendum 19 §4 line at `:4144` (before this filing); the Round C task carries the corrected cites and the reviewed text is filed unchanged. SHOULD-2 (BR-9) recorded, not applied: the reviewer confirmed the eleven long lines and proposed these replacements for the two table rows — line 37: “| ii | The holder can sample a live service task and syscall via its registered proc/handle access; `holder.c:839–850,2987–3004` supplies no tracer event or paired-return proof. | Reject: needs creator STOP/COMMON semantics, an event-evidence rule and a new §D admission; no holder sample completes it. |”; line 38: “| iii | `design.md:54` allows a holder-subtree client; A19's holder rows still authorize creation of the **service**. Changing the LV01 creator changes registered parentage, creating site, flags and route evidence. `design.md:53–59`, `record.md:4140,4148`. | Reject: reparenting and admitting that launch are meaning amendments; no manifest bytes establish such a route. |” — the rows are filed as reviewed under the token-identity rule, being the author’s own verdict text. BR-1 recorded that `record.md:4135` (before this filing) makes the service the client’s creator (“even when the service creates it”), that `g4-bind-design.md:59` refuses any other creator, and that the join is a deadlock without the creator’s return (`reader.c:1929–2001` needs `have_initial` and `have_return`). BR-4 recorded that `subject_resume` (`reader.c:717–733`) requires only a recorded stop reference, an armed reader, a seized tracee and no loss veto — no consumption reference, holder barrier or live helper — that it carries `PTRACE_SYSCALL`, and that its `s->tid == r->child` guard must be generalized for the enrolled service TID (a Round C code change, not a new syscall). BR-5 recorded that J2 keeps the child stopped through the creator’s return and releases the return only after the durable join. BR-6 recorded that addendum 19 §4 (the infrastructure sentence before this filing at `:4160`) already releases the service as creator for pre-request infrastructure threads and internal children, so the designated client birth is the one birth excluded by addendum 19 decision 3 and this addendum’s client-birth-only scope is complete. BR-8 recorded that no existing vector supplies a creator chain before the client `held`; Round B-2 adds the positive and refusal vectors of §8. Decisions 1–2 are meaning amendments filed under the owner’s standing directive, reversible by veto; §10’s owner sentence is the change-control instrument. The parent applied the reviewed text: the record section was inserted after the addendum 19 section (after `:836` at HEAD `2d32092a`), verbatim with the “> ” insertion markers removed and its “review pending” line included, this note being the disposition it announces; `protocol.md` gains the §D paragraph after `:153` and its blank `:154` and the §E paragraph after `:202` and its blank `:203` (424 → 428 lines; the milestone table at `:136–140`, the held schema at `:166` and the stop-ACK form at `:204` are unrevised); `g4-bind-design.md` gains the paragraph after `:176` and its blank `:177` (368 → 370 lines). The binding Round D sentence (§4) and the Round B-2 sentence (§5) bind those tasks when they are written. The Round C task edit (§6 consequence, the PROJECTIONS/DELTA statement, the task rules above and the re-pinned line numbers) is applied with the task re-pin. Line numbers at HEAD `2d32092a` are cited as such; after this filing every record line from `:837` through `:4245` shifts by 12 (the section) and the lines after `:4245` by 177 (12 for the section, 165 for the block below), every design line from `:178` by 2, every protocol line from `:155` by 2 and every protocol line from `:204` by 4; the copy filed below shifts accordingly.

# B4 W3 · G4 reader binding · Addendum 21 (round A-22) · Creator release at the designated LV02 `admit-local` client’s birth · as filed (E/b4-w3-g4-bind-addendum-21-raw.md)

# B4 W3 · G4 reader binding · Addendum 21 (round A-22) · Creator release at the designated LV02 `admit-local` client’s birth

## 1. Gap confirmed

The qualified `verify-store` pair moves B from `checkpointed` to `LV01 verified` and clears `active`. The reader’s LV01 seal and the holder’s consume of that exact seal establish the predecessor. Neither original names a pending LV02 creator stop. The later `seal-admission` pair requires the LV02 work that this birth enables. `protocol.md:134,138–140`, `prep_types.py:513–526,645–670`.

For the measured design, this addendum selects the live, enrolled custody service as the LV02 creator. Its exact creating TID must be independently registered and observed. The holder is the service’s real parent. Membership in the clean holder subtree alone does not select the client’s immediate creator. No G4 execution has established an actual LV02 TID. `design.md:53–55,59,71,81`, `protocol.md:12,104`.

1. **Service TID, creating syscall entry.** No filed release. J2 records `clone_entry` and continues its helper to reach the kernel event. A19’s corresponding sentence releases the holder to create the service. A20’s sentence releases the service to create the LV01 client in `checkpointed`. `reader.c:1940–1950`, `record.md:4160,4304`, `protocol.md:155`.
2. **Service TID, creation event.** No filed release. J2 records `birth_event` with the kernel child ID and continues the creator toward its syscall return. A19’s event row belongs to service launch. A20’s event authority has the same LV01 limit as its entry authority. `reader.c:1934–1938`, `record.md:4161,4304,4319–4321`, `protocol.md:206`.
3. **Service TID, paired return.** No filed release. J2 records `clone_return` linked to the entry. The join needs that return, the event, initial wait and live handle. A19 and A20 require the join before return release for their respective births. Neither reaches the LV02 return. `reader.c:1953–1955,1994–2001`, `record.md:4162,4304`, `design.md:176,178`.
4. **Client TID, initial stop, pending at the newborn join.** A18 governs this release in `LV01 verified`. Its first `held` names the joined client and actual client TID. The authenticated ACK binds that client’s TGID, start, TID and exact held proof. The holder’s verified consume permits one client continuation. `record.md:3958,3965,3974,3982,3986,3997–4003`, `protocol.md:151,202`.

Items 1–3 give kernel order on the creator. Item 4 gives the first client release cut. The child wait may arrive before the creator event or while the return is pending. Retain it at its actual time. Holding the creator at entry or event prevents the paired return, hence the join, first `held`, request and LV02 seal. `record.md:4276`, `reader.c:1994–2001`.

A18 fixes separate phases and `before` registrations for the two clients. A19 decision 3 confines its infrastructure exception to classified infrastructure. A20 is complete as filed for LV01, from its phase and nonce through its Round D instruction and owner sentence. No general stop rule supplies the missing creator tuple. `record.md:3965,3976,4145–4147,4265,4278,4284,4304–4306,4335,4411`, `design.md:164`.

The B-2 replay drives both verbs. Its `admit-local` and `LV02-row-before-held` cuts supply an arm-confirmation example. Neither client birth has a creator vector there. A20’s binding replay covers the LV01 birth only. `test_g4_protocol.py:115–133,154–160,252–263,598–618`, `record.md:4395–4401`. Attempt 32 stopped at this gap. `b4-w3-g4-impl-c-attempt32-blocked.log:5301–5317`.

## 2. Options evaluated

`V` means `LV01 verified` with `active=None`. `U` means both request nonces remain unspent **until their respective authenticated requests**. At V, LV01’s nonce N1 is already in `used` and LV02’s distinct N2 is reserved and unspent. A8 orders holder fsync, authenticated return, reader reopen, `pre_release`, then tracer continuation. `protocol.md:124,139`, `design.md:65,164`, `record.md:4005`.

| Option | §D arrow | §E row or bootstrap record | Reducer transition | Stop ACK | A8 at creator? | Both nonces |
|---|---|---|---|---|---|---|
| i. Second native loop | V → V | `clone_entry`, `birth_event`, `clone_return`, join and linked native resumes | Advance registered service position, gate first LV02 `held` | None | Express exception | U |
| ii. Holder creates LV02 client | Would need V → V | Holder-native entry, event, return, join and resumes | Validate a different creator and launch | None proposed | Needs separate exception | U |
| iii. Client `held` releases creator | Attempt A18 V → V | Client `held/consume/resume` | Would clear another TID’s stop | 21 keys name client | No valid creator consume | U, blocked |
| iv. Register both launch profiles at checkpoint | Existing checkpoint, then each birth’s own loop | Registration only at checkpoint, A20 and option i originals at actual stops | Retain expected profiles, resolve actual identities later | None for registration or native cuts | Respective filed exceptions plus i | U |
| v. Holder consumes each creator stop | Would need V → V | Proposed service `held/consume/resume` per stop | New inactive service-stop branch | Would need exact service TGID/start/TID and service proof | Required, event proof missing | U if only reserved |

| Option | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|
| i | Same-B predecessor, service identity and separate client consume | LV02 native release authority and admission gate | Adopt as meaning amendment |
| ii | `design.md:53–59` permits subtree membership. This route would require a new immediate-parent, holder-site, flags and handle profile under `record.md:3965`. A19 releases the holder only for service launch. | Topology change and a new holder release at each stop | Reject meaning amendment |
| iii | `record.md:3974,3982,3997` binds the client subject and TID. Before the join its proof is unavailable. After the join it still names the wrong task. | Cross-TID reinterpretation of `held` and ACK | Reject meaning amendment |
| iv | `design.md:81` permits expected profiles in advance and requires later births at their actual stops. Actual TIDs, joins, future milestone proofs and request operands cannot be certified at checkpoint. | No release surface beyond i | Accept profile registration as clarification only |
| v | `design.md:164` requires independent verification. The holder can sample a stopped task and applicable syscall or slot, but the cited path supplies no independent tracer-event or paired-return proof. `holder.c:839–850,2987–3004`. | New §D admission and service STOP/COMMON, event and ACK semantics | Reject meaning amendment |

## 3. Decisions

1. **Meaning amendment to release authority.** Add a second, LV02-only V → V self-loop. A20 decision 1 remains complete and LV01-scoped. Its native authority is extended by this parallel decision. A19 decision 1 and scope clarification 3 gain an express exception on the creating service TID only. Their service-launch sequence and infrastructure classification stand. `record.md:4145–4147,4304`.
2. **Meaning amendment to admission.** Apply the join-plus-three-successes gate of A20 decision 2 to the first LV02 `held`, with the qualified LV01 pair as additional predecessor. The filed LV01 gate stands. A18 decision 1 still governs every continuation of either client. COMMON, STEP, tags, ACK and milestone pairs keep their meanings. `record.md:3958,3965,4305`, `protocol.md:139–140,167–170`.
3. **Clarification of registration and spend.** Round D may register both expected launch profiles against the checkpoint. Each resolves the actual service TID and child from independent evidence as available and executes only in its own phase. Early registration changes neither A18’s phase discipline nor A20 decision 2. No launch spends or restores either nonce. `design.md:81`, `record.md:3965–3967,4005,4305`.
4. **Binding placement.** File the §4 sentence in Round D’s per-stop registration and release scope and the §5 B-2 sentence in its reducer and canonical-vector scope. Apply the three document insertions and the record section at the chain-84 anchors below. `record.md:4148,4307,848–850`, `protocol.md:155–157,206–208`, `design.md:178–180`.

## 4. LV02 client birth creator release

Require the qualified checkpoint and continuing B, live reader, holder and completed A19 service pin. Resolve the pin to its actual join, live handle, verified service image, slot-6-free exec inventory and successful exec continuation. Require the verified LV01 receipt and reader seal, and the holder’s qualified same-row consume targeting the LF-inclusive seal proof. A phase label alone is insufficient.

Require V, empty new-row workload progress, absent PD and allocation, no loss veto, N1 spent and N2 unspent. Bind the independent LV02 profile to B, the LV01 predecessor pair, service birth, authorized service TID, image, site, syscall, operands, flags, expected real parent and client launcher, request registration, native source position and deadlines. Resolve future identities only when observed.

The §5 §E and design sentences expressly authorize the enrolled reader’s native stream at these three stops. Use the evidence form in `record.md:4154–4156,4168,4315`. At each stop retain actual wait/status, event, TID, stopped-task sample, stop time, continuing native source position and applicable syscall or event information. Finish and close applicable observations and fsync the original before release.

| Pending service stop | Durable original and authority for one continuation |
|---|---|
| Creating entry | `clone_entry` records full pinned creator birth, actual syscall and operands, flags and checked instruction-site mapping. Match the service image, exact TID and registered creation profile. The fsynced entry authorizes continuing that TID once toward the creation event. |
| Creation event | `birth_event` records the same creator, actual kernel event and child ID from its event message. Match the outstanding entry and its successful linked continuation. Reconcile any early child wait. The fsynced event authorizes continuing only the service TID once toward the paired return. |
| Paired return | `clone_return` references the entry and records the same creator and successful positive child ID. Require agreement with the event ID and initial-wait TID. Keep the return pending until the matched `birth_stop`, live `handle` and `birth_join` are durable and registered against B. Continue the service TID once, targeting `clone_return`. |

`birth_join` retains `child,creator,fork_ref,handle_ref,initial_ref,return_ref,task`. Verify the stopped child’s boot, namespace, TGID, TID, start, actual parent, tracer, launcher and retained live handle. Keep an early initial wait pending under its own TID and original time. The return can wait for the child. Neither forming the join nor continuing the service clears the child stop.

Immediately before each continuation recheck the exact pending TID and original, live handles, tracer, native cursor, applicable registered barriers, deadlines and loss. Record a native `resume` linked to that original with target TID, ptrace request, timing, actual return and errno. Only recorded success advances that TID. No creator cut occupies a §E position or obtains a holder sample, ACK, consume return or A8 barrier.

After all three successes, resolve the still-pending child to A18’s six-member pre-exec subject. Its first `held` uses `before,LV02,admit-local,N2`, `step=row`, a distinct registered step nonce, `tree.birth,birth,null,null`, null slot and null metadata. Apply every COMMON, STEP, time, challenge and cursor field in `record.md:3969–3986`. Preserve the actual child stop time.

The holder checks the canonical 21-key ACK, complete expected held bytes, independent stopped-child sample and live join, B, predecessor, nonce, position and deadline. It fsyncs one consume of the LF-inclusive held proof and sends the authenticated return. The reader verifies the return, reopens the consume, passes `pre_release`, rechecks vetoes and records one child resume. `record.md:3997–4003`.

Refuse release before the qualified LV01 pair or at an unregistered site. Refuse wrong creator TID, role, parentage, image, handle, syscall or flags, mismatched child IDs, duplicate or unmatched waits, missing originals, stale cursor, failed close, expiry or loss. An early child wait is valid evidence and gives no release. An unaccounted child closes admission.

On interruption, failed append, or failed or uncertain continuation, preserve the actual prefix and block further admission. Latch inspection on loss or uncertain release. Never infer success, retry a released stop, reset N1 or spend N2. Only the authenticated `admit-local` request after the complete A18 prefix may spend N2.

**Binding Round D sentence**

> Register the LV02 creating site, syscall, flags, parentage and exact enrolled service TID against B and the qualified LV01 seal/consume pair, verify one native continuation at each of its three creating stops, and retain the newborn’s initial stop for its own joined A18 consume and release.

## 5. Insertions

`docs/acceptance/b4/w3/g4-bind-design-record.md` after `:848` and blank `:849`, before `:850`.

> ## Addendum 21 · Creator release at the designated LV02 client’s birth (round A-22)
>
> **Cause.** Attempt 32 stopped before editing. The LV02 client’s first `held` requires a join whose paired return depends on two earlier service-TID continuations in `LV01 verified`.
>
> **Authoring.** Read-only design against chain 84, `15909f860568f617c48d7e9fcb1e4194a399c2fd`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** After the qualified LV01 seal/consume pair, admit three native creator continuations for the designated LV02 client under addendum 21 §4. Require the durable join before return release and all three successful continuations before the newborn’s own `held`.
>
> **Change control.** This adds a service-TID release exception and an LV02 waiting-phase admission rule. The LV01 launch, both milestone pairs, the client’s per-stop consume and each nonce’s one-use spend retain their filed meanings. Owner veto stops Round C and reopens this decision.

`scripts/b4/g4/protocol.md` §D after `:155` and blank `:156`.

> After the qualified LV01 seal/consume pair, admit the designated LV02 client’s three registered creator continuations as an `LV01 verified` self-loop under addendum 21 §4. Require the durable matching join and all three successful service-TID continuations before the first client `held`. Keep `active=None`, workload progress empty, the LV01 nonce spent and the LV02 nonce unspent.

`scripts/b4/g4/protocol.md` §E after `:206` and blank `:207`.

> At the designated LV02 client’s birth, the enrolled reader’s native `clone_entry`, `birth_event` and `clone_return` authorize one service-TID continuation each under addendum 21 §4. Record their linked native resumes. They occupy no §E position and produce no stop ACK or consume return. The joined client’s pending initial stop takes its own addendum 18 §4 `held/consume/resume`.

`docs/acceptance/b4/w3/g4-bind-design.md` after `:178` and blank `:179`.

> In `LV01 verified`, the enrolled custody service creates the designated `admit-local` client. After the qualified LV01 pair, the reader may continue the registered service TID once per creating stop on the durable native evidence in addendum 21 §4. Finish the join before releasing the creator return. The holder consumes no creator original. The newborn requires its own verified consume.

Round D task, per-stop registration and release.

> Register the LV02 creating site, syscall, flags, parentage and exact enrolled service TID against B and the qualified LV01 seal/consume pair, verify one native continuation at each of its three creating stops, and retain the newborn’s initial stop for its own joined A18 consume and release.

Round B-2 task, reducer and canonical-vector coverage.

> Replay both birth-wait orders from the qualified LV01 seal/consume pair through three native service continuations, the joined LV02 client’s complete A18 prefix and one authenticated `admit-local` request, and prove refusal on early creator release, wrong creator TID or role, LV01 nonce substitution, premature newborn resume, and interrupted or repeated continuation.

## 6. Round C consequence

| Service stop | J2 projection, evidence waited for and recorded resume |
|---|---|
| Entry | Project `wait_stop`, `birth_notification`, `reader_syscall`, `sample_task`, `literal_at` and `bootstrap_record` onto the registered service site. Wait for the qualified predecessor and fsynced native `clone_entry`. Record one linked service `trace_step` toward the event. `reader.c:1635,1940–1950`, corrected primitive locations in `record.md:4422`. |
| Event | Use the creator wait, `reader_event` message and task recheck. Append native `birth_event` and retain any early `birth_stop`. Wait for the matching durable event and successful entry continuation. Record one linked service `trace_step` toward the return. `reader.c:1934–1938`, `record.md:4218,4378`. |
| Return | Use `reader_syscall` paired-exit checks and append native `clone_return`. Use `join_birth`, live-handle registration, stopped-task recheck and `birth_join`. Wait for the durable B-registered join. Record one service `trace_step` targeting the return, leaving the client pending. `reader.c:1953–1955,1994–2001`, `record.md:4379`. |

Project `subject_resume` for the already-exec’d service with its actual enrolled TID and registered tracing mode, including `PTRACE_SYSCALL` to observe the paired exit. J2’s `bootstrap_step` guard rejects an already-exec’d non-helper. Its child setup continuation cannot release the A18 newborn. `reader.c:1586–1615,2060–2108`, `record.md:4381,4422`.

Use existing journal fsync. The holder’s independent sample stays at consume-gated cuts. No new wire key, syscall, refusal reason, channel, §E tag or `_Static_assert` enters the projected `reader.c`, `holder.c`, `PROJECTIONS.md` or `DELTA.md`. `design.md:164`, `record.md:4156,4222`, `holder.c:839–850,2987–3004`.

**Statement for both `PROJECTIONS.md` and `DELTA.md`**

> Show the qualified LV01 pair, completed service pin, LV02 site and parentage, each native stop and linked actual resume, and the return-linked join against B. Show both wait orders, per-TID pending states, checked closes, continuous native positions and the client’s four-null `held`. Preserve N1’s spend and show N2’s first spend at authenticated `admit-local`.

## 7. Round D scope

The §4 sentence binds Round D. Pin the service image, creator TID, allowed site and operands, expected parent and launcher, fd profile, traversal, source, barriers and deadlines. Compare the actual joined child and subsequent exec against the same B, service and LV02 request registration. A checkpoint profile cannot certify a future PID, LV01 receipt or successful continuation. `design.md:59,71,81,113`.

## 8. Round B-2 scope

Extend `transition` with ordered native replay in `Phase.STORE` while inactive. Resolve the actual LV01 pair, including the holder’s exact seal target. Preserve the qualified pair or its independently resolvable references across `verify-store`. At HEAD the stored `seal` field is assigned on `seal-admission`. It cannot establish the LV01 predecessor. `prep_types.py:645–670,750–797`.

Advance the native source and per-TID pending states at the registered cuts. Gate the first LV02 `held` on the durable matched join, three successful linked creator resumes and still-pending child. Gate `request` on the complete matching A18 prefix, finalized caller, service, fd 6, exact P:71 registration and unused N2 before atomic spend. `record.md:3982,4005`, `prep_types.py:426–430,813–831`.

A21 adds no change to `_ingest`, `check_ack`, `check_context`, milestone `ARROWS`, `_pair` comparison rules or the checkpoint validator. A18’s join-aware ingestion and ACK comparison still apply to the client. Native creator replay advances no §E sequence, tip, cursor or workload state. `prep_types.py:260–270,463–478,521–526,559–592,673–682,700–733,779–797`, `record.md:4397`.

**Positive vectors.** Replay child-wait-first and creator-event-first, including return pending until the initial wait. Verify three exact service resumes, continuous native positions, unchanged §E position at creator cuts, the child’s independent `held/consume/resume`, complete registered launch prefix and one accepted `admit-local`. Assert N1 stays spent and N2 enters `used` only at request.

**Refusal vectors.** Release before the qualified LV01 pair, including a seal without its consume. Substitute holder, helper, wrong service TID or role. Replay LV01’s nonce in `before,LV02,admit-local` or replay the LV01 tuple or proof. Mismatch site, flags, IDs, handle or join. Skip, repeat or interrupt a continuation. Resume the newborn before join or consume, use its ACK on the service, or repeat the request.

## 9. Residual

No G4 image has been executed. Attempt 32 created no files and issued no build. Round C’s own unit tests first exercise the projected native LV02 birth chain. Function dispositions, fd and syscall projections, encoder bounds, both builds and Round D’s actual registration remain unverified. `b4-w3-g4-impl-c-attempt32-blocked.log:5309–5317`.

Round B-2 tests admission, ordering, refusal and nonce effects from independently supplied originals. Those vectors cannot establish live kernel delivery, peer origin or fsync durability. Checkout and bundle heads matched chain 84, the tree was clean, and the three raw addenda matched their filed copies byte for byte.

## 10. Owner sentence

Approve or veto one native service-TID continuation at each registered LV02 creating entry, event and paired return after the qualified LV01 pair, with the durable join before return release and all three successes before the newborn’s own A18 `held`, preserving the LV01 rule, milestone pairs, §E wire forms, client consume-before-resume order and each nonce’s sole spend at authenticated request.
```text
ADDENDUM_A22_START
HEAD=15909f860568f617c48d7e9fcb1e4194a399c2fd
quotes_checked=127
files_written=0
ADDENDUM_A22_END
```

# B4 W3 · G4 reader binding · addendum 21 filing note (parent)

Addendum 21 (round A-22) was filed at chain 85 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 1, anchors_checked=71) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-23T12:45:48Z–12:58:32Z (`E/b4-w3-g4-bind-addendum-21-review-r1.log`, SHA-256 `0429eae3100a69f175cc79b8170a5b537c8ae326d4ed206baa5cac328a0380ce`), on the author’s final message `E/b4-w3-g4-bind-addendum-21-raw.md` (160 lines, SHA-256 `b1ba098a1c407d59f4dba8129d65ced9594d904409fa7f9762249e0084896fcf`), copied by program from the echo copy of `E/b4-w3-g4-bind-addendum-21-attempt1.log:1568–1728`, which is identical to the stream copy at `:1405–1565` apart from the author’s one blank line between the owner sentence and the status fence and the echo copy’s one trailing blank line (authored read-only by `codex gpt-6.2-astra`, attempt 1, 52,527 tokens, quotes_checked=127, files_written=0). The copy filed below is byte-identical to that file, status block included. There is no re-wrapped file form: nine lines exceed the 400-character limit — raw lines 7 (408), 16 (410), 44 (414), 49 (406), 51 (401), 53 (409), 63 (426), 131 (406) and 143 (415) — all prose, none a table row; the text is filed as reviewed and the Round C task verifier pins those nine lines as exceptions. The authoring task wrote nine of its parent-reading record cites without their colon (`record.md `4304`` for `record.md:4304`); the author read them as line numbers. Review dispositions. SHOULD-1 (BR-2c/BR-10v) recorded and applied as a Round C task cite correction at the task re-pin: the reviewed §2 option iv row and decision 3 cite `g4-bind-design.md:81` for “permits expected profiles in advance”, but that line is a constraint — “Register service and each subsequent actual birth at its held creation point, linking it to B. Never predict a future PID or put a later birth into an earlier record.” — not a permit; the substance stands because §4 resolves future identities only when observed and §7 says a checkpoint profile cannot certify a future PID, and “expected profiles in advance” is grounded in the already-filed launch-profile sentences: addendum 19 §4 (“independently registered service-launch profile”, the line at `:4164` after this filing, `:4152` before it), addendum 20 §4 (“independently retained client-launch profile”, `:4325` after, `:4313` before) and addendum 18’s expected-request registration row (`:3988` after, `:3976` before); the reviewer’s own cites `record.md:4153,4307` were off (a blank line and the addendum 20 decision-4 line) and are not carried. The reviewed text is filed unchanged. BR-1 recorded that the gap is real, that the service is the LV02 client’s creator (`record.md:4147` before this filing, “even when the service creates it”; `g4-bind-design.md:59` refuses any other creator) and that the join is a deadlock without the creator’s return (`reader.c:1929` loops until both halves exist; `return_ref` is a `birth_join` operand at `:1999`). BR-2 recorded that the insertions state the exception exactly and the Change control line names both changed meanings, that decision 3 is a genuine clarification and that the owner sentence is accurate. BR-3 recorded that every named native kind and field exists, that “fsync the original” is the existing journal fsync (`g4-bind-design.md:164`, the addendum 19 line at `:4168` after this filing and the addendum 20 filing note at `:4434`), not a new syscall. BR-4 recorded that `subject_resume` (`reader.c:717–733`) requires only a recorded stop reference, an armed reader, a seized tracee and no loss veto, issues `PTRACE_SYSCALL` (`:772`), and that its `s->tid == r->child` guard must be generalized for the enrolled service TID (a Round C code change). BR-5 recorded that J2 keeps the child pending through the creator’s return and releases the return only after the durable join. BR-6 enumerated every pre-request birth — LV01 client (addendum 20 §4), LV02 client (this §4), service threads and internal children (the addendum 19 §4 infrastructure sentence at `:4184` after this filing), either client’s exec-in-place (addendum 18 §4); F children are post-request — and found the scope complete. BR-7 recorded the four anchors exact and no wire, tag, reason, channel or `_Static_assert` change. BR-8 recorded that native creator replay in `Phase.STORE` is representable with private state, that the stored `seal` is assigned only at `seal-admission` (`prep_types.py:669`) so the LV01 predecessor must be preserved across `verify-store`, and that no existing vector supplies a creator chain before the client `held` (Round B-2 adds them). BR-10 recorded that a second LV02-only loop is safer than re-opening addendum 20 decision 1, that the two §D notes cannot overlap (only two designated clients exist) and that every other option is refused by filed text. Decisions 1–2 are meaning amendments filed under the owner’s standing directive, reversible by veto; §10’s owner sentence is the change-control instrument. The parent applied the reviewed text: the record section was inserted after the addendum 20 section (after `:848` at HEAD `15909f86`), verbatim with the “> ” insertion markers removed and its “review pending” line included, this note being the disposition it announces; `protocol.md` gains the §D paragraph after `:155` and its blank `:156` and the §E paragraph after `:206` and its blank `:207` (428 → 432 lines; the milestone table at `:136–140`, the held schema at `:170` and the stop-ACK form at `:212` are unrevised); `g4-bind-design.md` gains the paragraph after `:178` and its blank `:179` (370 → 372 lines). The binding Round D sentence (§4) and the Round B-2 sentence (§5) bind those tasks when they are written. The Round C task edit (§6 consequence, the PROJECTIONS/DELTA statement, the task rules above, the SHOULD-1 cite correction and the re-pinned line numbers) is applied with the task re-pin. Line numbers at HEAD `15909f86` are cited as such; after this filing every record line from `:849` through `:4422` shifts by 12 (the section) and the lines after `:4422` by 179 (12 for the section, 167 for the block below), every design line from `:179` by 2, every protocol line from `:156` by 2 and every protocol line from `:207` by 4; the copy filed below shifts accordingly.

# B4 W3 · G4 reader binding · Addendum 22 (round A-23) · Release of the designated client’s observed `execveat` return · as filed (E/b4-w3-g4-bind-addendum-22-raw.md)

# B4 W3 · G4 reader binding · Addendum 22 (round A-23) · Release of the designated client’s observed `execveat` return

## 1. Gap confirmed

The gap is real. J2 can stop the designated client twice after `execveat` entry. The verified exec event has a registered release. A subsequently delivered syscall exit has its own native original and needs a second continuation. At chain 86, no filed rule authorizes that continuation. `reader.c:2102–2108,2117,2124–2131`, `record.md:3996–4005,4013–4015`.

| Order on the designated client TID | Filed authority for release |
|---|---|
| 1. Newborn initial stop | After the durable join and the applicable creator gate, consume the four-null `tree.birth` held original before the single initial release. `record.md:3947,3970,3998,4065`, `protocol.md:155,157,208,210`. |
| 2. `fcntl(4,F_SETFD,FD_CLOEXEC)` entry | Verify the entry and all three operands. The `tree.exec,entry,72,null` row takes its own chain. `record.md:3948,3954,3999,4065`, `reader.c:2064–2074`. |
| 3. Paired `F_SETFD` return | Verify the paired exit, `is_error=0` and `rval=0`. Consume the `tree.exec,exit,72,null` row before continuing once. `record.md:3949,4000,4065`, `reader.c:2075–2082`. |
| 4. `execveat` entry | Verify the launcher and operands. The `tree.exec,entry,322,null` chain authorizes “one continuation to the exec event.” `record.md:3950,4001,4065`, `reader.c:2084,2102–2108`. |
| 5. Verified `PTRACE_EVENT_EXEC` | Verify the image, inventory and slot 6. The holder repeats the slot sample and consumes this `tree.exec,birth,null,file` original. Its release is the continuation at `reader.c:2124`. `record.md:3951,4002,4011–4013,4063–4065`. |
| 6. `execveat` syscall exit, if delivered | **No filed release.** J2 checks the exit, records `exec_return` referencing the entry, then continues from the return. “Keep separately observed native returns” preserves evidence. It grants no release. `reader.c:2125–2131`, `record.md:4013–4015`. |
| 7. `close` entry, if independently registered before P:71 | Check syscall 3, argument zero and the selected slot. Consume this `cli.before` original before one continuation. Its slot need not be 6. Otherwise the prefix owes no close-entry row. `record.md:3952,3956,4003,4063–4065`. |

A7 r3 enumerates three pre-exec setup continuations for the pre-genesis launch. A18 projects those three onto the client, lists six cuts and applies its chain to “each table row.” Its decision 1 requires registration. The general consume rule specifies how to release a registered stop but supplies no seventh row. `record.md:395,2046,3945–3954,3970,3996–4005,4061–4065`, `design.md:164,174`.

A19 covers the service launch with the holder as creator and expressly excludes a designated client from its infrastructure exception. A20 and A21 release the **service TID** at each client’s creating entry, event and return. Their authority ends at the handoff to the joined child. `record.md:4159,4162,4172–4174,4316–4318,4479–4481`, `protocol.md:153–157,206–210`.

J2’s `bootstrap_step` selects helper or joined-child state and guards against a post-exec child. A21 §6 projects `subject_resume` for the already-exec’d **service**. The client setup projection is A18 §6. `exec_return` occurs once in `reader.c` and nowhere in the specified protocol, design, reducer or test files. `reader.c:1586–1592,2129`, `record.md:4065,4550–4558`.

A registered close-entry requires syscall tracing across exec. If the kernel delivers the exec syscall exit, the client cannot reach close until released from that exit. J2 also accepts a first post-event wait that is not an exit. The existing wire types can encode an exit tuple. The filed prefix cannot express both orders and authorize both paths. Kernel delivery here is unmeasured. `reader.c:781,2124–2133`, `prep_types.py:54,260–270`.

## 2. Options evaluated

`W → W` is the existing inactive client loop in `checkpointed` for LV01 or `LV01 verified` for LV02. `U` means each nonce stays unspent until its own authenticated request. During the LV02 prefix, N1 is already spent and N2 is unspent. A8 orders holder fsync, authenticated return, independent reopen, `pre_release` and actual continuation. `protocol.md:151,157`, `design.md:164`.

| Option | §D arrow | §E row or native record | Reducer transition | Stop ACK at exit | A8 at exit? | Nonces |
|---|---|---|---|---|---|---|
| i. Register the observed exit | W → W | Own `held/consume/resume` plus native `exec_return` evidence | Resolve observed branch, advance on its successful resume | Existing 21 keys, exit held proof | Yes | U |
| ii. Reader-native release | W → W with client exception | Native `exec_return` and linked native resume | Advance on verified native pair alone | None | No | U |
| iii. Release exec with `PTRACE_CONT` | W → W at event only | Event chain only | Would bypass exit and lose a required next close cut | None | No exit chain | U, close route blocked |
| iv. Use the event consume twice | W → W at event, no valid second release | One event chain for two stops | Would reuse cleared pending state | Event ACK names only event | No | U |
| v. Refuse an observed exit | No successor at exit | Retain actual native evidence | Stop admission at uncovered cut | None | No release | U, request blocked |

| Option | Kernel-conditional case | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|
| i | One chain if delivered. Establish omission from covered successor evidence. | Preserves one consume per observed client stop and one advancement per successful resume. `record.md:3970,4013–4017`. | Seventh registered cut and conditional admission in both waiting phases | Adopt as meaning amendment |
| ii | Could distinguish the two orders with native evidence. | Would exempt this client stop from A18 decision 1 and `design.md:164,174`. The holder would consume nothing for the second release. `protocol.md:206`. | Client-native release authority and native prefix transition | Reject meaning amendment |
| iii | Suppressing delivery cannot establish which exit syscall tracing would have reported. | No filed mechanism reacquires syscall-entry tracing in time for the registered close. `reader.c:781`, `record.md:3952,4003`. | Would weaken close coverage or require a new intervening cut | Reject |
| iv | On delivery the second stop has a distinct original. Without delivery there is nothing to release. | No filed sentence permits a second continuation. The first success clears the event’s pending state. `record.md:4013–4015`. | Would redefine consume, resume target and stop ownership | Reject meaning amendment |
| v | The observed branch halts safely. The direct branch still needs positive evidence of its successor. | Fails to admit a registered route on a kernel delivering the exit. `record.md:3952,4015–4017`. | None as a refusal | Valid fail-closed behavior at chain 86, insufficient as the design |

## 3. Decisions

1. **Meaning amendment.** Add a conditional seventh row to A18’s registered cut set, ordered between its exec-event and close-entry rows. Both existing waiting-phase self-loops gain this branch. A18 decision 1 applies unchanged to every registered client stop. The fourth `tree.exec` syscall tuple is a post-event return. The three setup tuples and A7 r3 enumeration stand. `record.md:2046,3970,3977,4000–4005`.
2. **Meaning amendment to prefix completion.** After successful exec-event resume, require evidence resolving the first post-event observation before accepting the next registered close or P:71. Only a delivered exit owes a return chain. A missing original cannot select the direct path. `reader.c:2124–2131`, `record.md:3994,4013–4017`.
3. **Clarification of ownership and nonce state.** A21 decision 2 still gates the first LV02 `held` on the qualified LV01 pair, durable join and three successful service continuations. Each subsequent client consume belongs to its own stop. Neither launch spends or restores a request nonce. COMMON, STEP, tags, ACK and milestone pairs retain their meanings. `record.md:3971,4317,4480–4481`, `protocol.md:138–140,170–172`.
4. **Binding placement.** File the §4 Round D sentence with per-stop registration and release, and the §5 Round B-2 sentence with reducer and canonical-vector coverage. The document insertions use the chain-86 anchors in §5. `record.md:4019–4021,4051–4057,4482`.

## 4. Exec-return release

Require continuing B, the applicable qualified predecessor, completed service and creator gates, `active=None`, empty workload progress and the independently registered client prefix. Require this client’s paired syscall-322 entry, verified slot-6 exec on its joined handle, and successful recorded event resume. Preserve the full post-exec birth and per-writer TID position. `record.md:3977–3994,4017`.

Insert the following row in the effective A18 cut table between `record.md:4002` and `:4003`.

| Registered cut | `edge,phase,syscall,fd_identity` | `fd_slot` | `metadata` |
|---|---|---|---|
| Observed paired `execveat` return after verified exec | `tree.exec,exit,322,null` | null | null |

Read `record.md:4005` with this qualification. Three `tree.exec` syscall tuples designate setup for the registered exec. A fourth, conditional syscall tuple records its paired return after the verified event. Only the birth-phase event proves actual exec.

On the first post-event client wait, verify the actual TID, live handle, wait status, stopped task and syscall operation. For `PTRACE_SYSCALL_INFO_EXIT`, require the registered syscall-pair exit sample, `is_error=0` and `rval=0`. Resolve syscall 322 from the outstanding checked entry across the verified event. The exit union supplies the result. Retain the native `exec_return` linked to `exec_entry`.

Use A18 COMMON and STEP with the full exec birth, `before,LV01,prepare-store,N1` or `before,LV02,admit-local,N2`, `step=row`, distinct registered `step_nonce`, fresh one-use challenge, actual stop time, frozen deadline and continuing cursors. Close applicable task and syscall reads before appending. The null descriptor columns require no slot, `fdinfo` or seals sample. `record.md:3983–3994`, `design.md:168`.

Fsync the reader’s §E `held` and send the existing authenticated 21-key stop ACK without LF. It names this client, exit tuple, request nonce, sequence, predecessor and LF-inclusive held proof. The holder independently samples the still-stopped task and syscall pair. It checks the entry, event and reader’s native result evidence, registration, exact held bytes, live identities, time and cursors.

The holder fsyncs one `consume` targeting `H(exit held line)` with matching challenge and timely `consumed_ns`, then sends the authenticated return. The reader verifies the return and independently reopens the holder original. **That reopened consume of the exit held line authorizes the one continuation.** The native `exec_return` establishes the observation. `record.md:4009–4013`, `design.md:164`.

Pass `pre_release` and recheck exact pending stop, tracer, live handles, lease, deadline and loss after controller release. Attempt once. Record §E `resume` with the exit STEP, held target, hash of the reopened consume line, actual time, result and errno. Only recorded success clears this stop and advances one observed prefix position. A registered close-entry then takes its own chain.

If no exit is delivered, retain the successful event-resume original and the actual next client observation at its independent source position. Record the direct branch in prefix replay from these originals and uninterrupted, loss-free coverage. For a registered close, use the first non-exit wait and its matched close-entry original. That pending wait remains available for the close chain.

On a route with no pre-request close, resolve coverage through the registered P:71 boundary before the atomic request spend. P:71 alone, elapsed time, an empty journal or a caller-supplied absence flag cannot establish the branch. If coverage cannot distinguish an undelivered exit from a dropped observation, refuse. An unregistered intervening stop gains no release here.

On the direct branch issue no exit `held`, ACK, consume or resume. Assign no return value, §E position or successful prefix increment to the omitted cut. Advance only on the actual registered successor under its own rule. Preserve the verified event as the proof of exec on either branch.

Refuse an error or nonzero result, wrong TID or handle offered for this exit, missing entry pair, exit before verified event release, intervening or duplicate exit, stale cursor, failed sample or close, expired evidence, or reuse of a consume. Preserve the actual prefix on interruption or failed resume. Latch inspection on loss or uncertain release. Never retry the stop or credit workload progress.

**Binding Round D sentence**

> Register the conditional syscall-322 exit for each designated client after its verified exec, bind the actual branch to continuous reader evidence, and require the exit’s own independently verified holder consume before its one continuation toward the registered close-entry or P:71.

## 5. Insertions

`docs/acceptance/b4/w3/g4-bind-design-record.md` after `:860` and blank `:861`, before the heading at `:862`.

> ## Addendum 22 · Release of the designated client’s observed exec syscall return (round A-23)
>
> **Cause.** Attempt 33 stopped before editing. J2 can observe a paired syscall exit after releasing the verified exec event. The event consume has already authorized its one continuation.
>
> **Authoring.** Read-only design against chain 86, `86ab78fc009a37b61a666b96cdd03c8e38e7c53f`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** Register the observed post-event `execveat` exit as a conditional A18 client cut under addendum 22 §4. Require its own held original and holder consume before one release. Resolve the direct branch from continuous evidence of the actual successor.
>
> **Change control.** This amends the registered client cut set and completion of each waiting-phase prefix. The three pre-exec setup cuts, creator gates, wire forms and sole nonce spend at each authenticated request retain their filed meanings. Owner veto stops Round C and reopens this decision.

`scripts/b4/g4/protocol.md` §D after `:157` and blank `:158`, before `:159`.

> In either inactive client launch prefix, resolve the conditional `execveat` exit after the verified exec-event resume under addendum 22 §4. A delivered exit requires its own successful `held/consume/resume` before the next cut. For direct passage to the registered successor, require continuous coverage. Preserve workload and nonce state on both branches.

`scripts/b4/g4/protocol.md` §E after `:210` and blank `:211`, before the stop ACK at `:212`.

> For the designated client’s observed paired `execveat` return, use `tree.exec,exit,322,null`, null `fd_slot` and null `metadata` with the full post-exec subject and a unique registered step nonce. The stop ACK binds this held line and the holder consumes it once. An undelivered exit occupies no §E position.

`docs/acceptance/b4/w3/g4-bind-design.md` after `:180` and blank `:181`.

> After the verified client exec event, retain any observed paired syscall return on the reader’s native stream. At that exit apply addendum 22 §4 and the independent consume-before-release order at :164. Verify the zero result and record one actual continuation against the exit’s own consumed held original. Establish a direct successor from continuous evidence when the exit is undelivered.

Round D task, per-stop registration and release, as placed in §3 decision 4.

> Register the conditional syscall-322 exit for each designated client after its verified exec, bind the actual branch to continuous reader evidence, and require the exit’s own independently verified holder consume before its one continuation toward the registered close-entry or P:71.

Round B-2 task, reducer and canonical-vector coverage, as placed in §3 decision 4.

> Replay both post-exec delivery orders for each client through the registered close-entry where applicable and one authenticated request, and prove refusal on a bad or unpaired return, early or wrong-TID exit, unsupported omission, missing consume or second release under one consume.

## 6. Round C consequence

Project `wait_stop`, `reader_syscall`, `sample_task`, `proc_pair` and the `simple_stop` entry link. Append the checked `exec_return` on the enrolled native reader stream and the separate `held` on the reader’s §E stream. Project the task/syscall portion of the holder sample. The holder checks the tracer’s native exit result against the pair and independently verifies the live stopped tuple. `holder.c:839–850,2987–3004`.

Gate J2’s second `subject_resume(...,"trace_step",...)` on the verified consume return, reopened holder original and A8 barrier. Preserve its native stop linkage and record the §E result of the **same ptrace attempt**. Keep `PTRACE_SYSCALL` where needed for the registered close. Neither the event continuation nor `bootstrap_step` can perform this release. `reader.c:717–733,781,1586–1592,2124–2131`.

Use the existing journal fsync. No new key, syscall, reason, channel, §E tag or `_Static_assert` enters the projected `reader.c`, `holder.c`, `PROJECTIONS.md` or `DELTA.md`.

Statement for both `PROJECTIONS.md` and `DELTA.md`:

> Show the syscall-322 entry, verified slot-6 event and its actual resume, then either the paired native `exec_return`, exit held proof, reopened holder consume and single actual resume, or the covered direct successor with no exit row. Show the native and §E positions, checked closes, registered close or request boundary, and each nonce’s spend only at its own request.

## 7. Round D scope

The §4 sentence binds Round D. Pin the client, outstanding entry, event, native source, tracing mode, conditional successor, step nonce, challenge and deadlines independently for each route. Register the close slot only where a pre-request close is scheduled. Resolve actual stops on the joined live handle. Expected order alone supplies no observation. `design.md:71,81,168–174`, `record.md:3977–3979,3994`.

## 8. Round B-2 scope

Extend A18’s inactive `held/consume/resume` branch in `_at_stop` and its prefix-completion guard at `request`. After successful event resume, retain the unresolved branch. Validate the actual native originals and source continuity. Require either the exit’s successful chain or qualified direct-successor evidence before admitting the next cut. Validate the direct request boundary before spending. `record.md:4079–4083`.

A22 adds no change to `_ingest`, `check_ack`, `check_context`, milestone `ARROWS`, `_pair` or checkpoint validation. A18’s outstanding join-aware ingestion and ACK work still applies. The exit already uses the full birth. At HEAD ordinary `_at_stop` still requires an active nonce. `prep_types.py:426–430,463–478,521–526,559–592,639–682,700–733,779–797,813–831`.

**Positive vectors.** For LV01 and LV02 replay their qualified predecessors, creator gates and complete client prefix. Exercise event → exit → close → request and event → close → request, plus both orders on a registered no-close route. Check canonical LF lines, no-LF ACK, exact links and cursors, one actual resume per consume, empty workload progress and `used` before and after each request.

**Refusal vectors.** Inject `is_error`, nonzero `rval`, missing entry, exit before event release, wrong TID, omitted exit despite a native exit original, or a gap presented as absence. Reuse the event consume at exit, resume twice under the exit consume, interrupt the chain, skip a registered close or replay the request. Check refusal at the offending transition and no new spend.

Existing vectors send the request before ordinary CLI intervals and exercise a derived arm and descriptor checks. They do not establish either post-exec order. `test_g4_protocol.py:115–133,154–160,252–263,598–618`.

## 9. Residual

No G4 image has been executed. Delivery of the post-event exec syscall exit on the measured kernel remains unverified. Attempt 33 issued no build. Native conformance, function dispositions, descriptor and syscall projections, frame bounds, both builds and the actual Round D registration remain unverified. `b4-w3-g4-impl-c-attempt33-blocked.log:6750–6769`.

Round B-2 tests branch selection, release links, ordering, refusals and nonce effects from independently supplied originals. Replay cannot establish live kernel delivery, peer origin or fsync durability. The checkout and bundle heads matched, the tree was clean, all supplied lengths and digest prefixes matched, and the two raw addenda matched their filed copies byte for byte.

## 10. Owner sentence

Approve or veto freezing one holder-consumed release for each observed designated-client `execveat` exit and covered direct passage when it is undelivered, preserving the three setup cuts, verified exec event, creator gates, §E wire forms, single continuation per consume and each nonce’s sole spend at its authenticated request.
```text
ADDENDUM_A23_START
HEAD=86ab78fc009a37b61a666b96cdd03c8e38e7c53f
quotes_checked=162
files_written=0
ADDENDUM_A23_END
```

# B4 W3 · G4 reader binding · addendum 22 filing note (parent)

Addendum 22 (round A-23) was filed at chain 87 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 1, anchors_checked=62) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-23T17:02:08Z–17:11:29Z (`E/b4-w3-g4-bind-addendum-22-review-r1.log`, SHA-256 `896d2e81df76934ad57941408ace26f57a3f9a75daee60cfb21f85b7f2b129b5`), on the author’s final message `E/b4-w3-g4-bind-addendum-22-raw.md` (165 lines, SHA-256 `2dae3561e202a1117f66a212f77305b7967d4466de3056262290cb164e675893`), copied by program from the echo copy of `E/b4-w3-g4-bind-addendum-22-attempt1.log:1803–1968`, which is identical to the stream copy at `:1635–1800` apart from the stream’s one blank line between the owner sentence and the status fence and the echo copy’s one trailing blank line (authored read-only by `codex gpt-6.2-astra`, attempt 1, 70,545 tokens, quotes_checked=162, files_written=0, 2026-12-23T16:48:09Z–16:51:32Z). The copy filed below is byte-identical to that file, status block included. There is no re-wrapped file form: twelve lines exceed the 400-character limit — raw lines 23 (440), 47 (411), 49 (422), 54 (403), 64 (403), 66 (411), 70 (401), 80 (401), 124 (423), 126 (401), 136 (408) and 140 (421) — all prose, none a table row; the text is filed as reviewed and the Round C task verifier pins those twelve lines as exceptions. The cause was Round C attempt 33 (`E/b4-w3-g4-impl-c-attempt33-blocked.log:6750–6769`): J2’s `clean_exec` waits once more after releasing the verified exec event and, on a syscall exit, records `exec_return` and issues a second continuation (`reader.c:2124–2131`) that no filed rule authorized. Review dispositions. SHOULD-1 (the record insertion’s Change control line) recorded: §4 explicitly qualifies “the three `tree.exec` syscall tuples designate setup” (`g4-bind-design-record.md:4005` at HEAD `86ab78fc`, `:4017` after this filing) but the Change control line names only the registered client cut set and prefix completion; the reviewer’s replacement line is carried at the Round C task re-pin as the binding sentence for that qualification — the reviewed text is filed unchanged. BR-1 recorded that the gap is real (the addendum-7 r3 “Resume once” enumeration `:395,2046`, the six-row addendum 18 table `:3996–4003` at HEAD, `:4005`, the preservation-only sentence `:4015`, the addendum 19–21 service-TID exceptions `protocol.md:206–210`, `g4-bind-design.md:164,174`), that J2 is described exactly (the event resume at `:2124`, the new wait and `reader_syscall` at `:2125`, the conditional `exec_return` linked to `exec_entry` through `&m->exec_ref` at `:2127–2131`) and that kernel delivery of the exec syscall exit stays unmeasured. BR-2 recorded that decisions 1 and 2 are meaning amendments, that decision 2 is consistent with the one-use rule, the prefix rule and the request transition (`prep_types.py:813–831`), and that decision 3 is a clarification. BR-3 recorded that `tree.exec,exit,322,null` is a valid stop with null `fd_slot`/`metadata` matching `:4005` and the post-exec subject resolution (`:3994` at HEAD), that the exit sample carries no syscall number (`reader.c:196–215`, `PTRACE_SYSCALL_INFO_EXIT` is `{rval,is_error}`) and that pairing the exit to the outstanding checked entry is exactly J2’s method and sufficient. BR-4 recorded that the direct branch is decidable by positive evidence (the next wait’s kind and source position, the loss-free cursor, the matched close-entry original) with the refusal rule as the fail-closed fallback; no unimplementable sentence. BR-5 recorded that `observe_held` (`holder.c:839–850`, `sample_task` `:594`, `proc_pair` `:657`) and the holder’s `independent_held` path (`:2987–3004`) already supply the sample and the native-record check, so projecting them for the exit is not a new capability, and that the consume → authenticated return → independent reopen → one continuation order matches `g4-bind-design.md:164` and `protocol.md:212` at HEAD (`:216` after this filing). BR-6 recorded that every projected step is an existing function, that `bootstrap_step` refuses a post-exec child so the exit uses `subject_resume`, that “the existing journal fsync” is the fsync already required by `g4-bind-design.md:164` (the reader has none) and that the same-ptrace-attempt `resume` row is representable. BR-7 recorded the four anchors exact and no wire, tag, reason, channel or `_Static_assert` change. BR-8 recorded that the reducer scope is consistent with `prep_types.py:673–682` and the addendum 18 Round B-2 notes, that the vectors are complete for both orders and both routes, and that no existing vector changes. BR-9 recorded the residual as accurate, the form within limits and the owner sentence accurate. BR-10 recorded that no smaller option satisfies the clause: a conditional `PTRACE_CONT` needs a new filed sentence and loses post-exec coverage, reading the exit as the `execveat` entry’s “successful return” is forbidden by the addendum-7 r3 enumeration, dropping the close cut violates `:4003` and `g4-bind-design.md:174` when a close is scheduled, and refusing the exit blocks the close route on a delivering kernel. Decisions 1–2 are meaning amendments filed under the owner’s standing directive, reversible by veto; §10’s owner sentence is the change-control instrument. The parent applied the reviewed text: the record section was inserted after the addendum 21 section (after its Change control line `:860` at HEAD `86ab78fc`, before the blank `:861`), verbatim with the “> ” insertion markers removed and its “review pending” line included, this note being the disposition it announces; `protocol.md` gains the §D paragraph after `:157` and its blank `:158` and the §E paragraph after `:210` and its blank `:211` (432 → 436 lines; the milestone table at `:136–140`, the held schema at `:170` and the stop-ACK form at `:216` are unrevised); `g4-bind-design.md` gains the paragraph after `:180` and its blank `:181` (372 → 374 lines). The Round D sentence (§4 and §5) and the Round B-2 sentence (§5) bind those tasks when they are written. The Round C task edit (§6 consequence, the PROJECTIONS/DELTA statement, the task rules above, the SHOULD-1 qualification binding and the re-pinned line numbers) is applied with the task re-pin. Line numbers at HEAD `86ab78fc` are cited as such; after this filing every record line from `:862` through `:4601` shifts by 12 (the section) and the lines after `:4601` by 184 (12 for the section, 172 for the block below), every design line from `:182` by 2, every protocol line from `:159` through `:212` by 2 and every protocol line from `:213` by 4; the copy filed below shifts accordingly.

# B4 W3 · G4 reader binding · Addendum 23 (round A-24) · Release of the persistent custody service’s delivered `execveat` return · as filed (E/b4-w3-g4-bind-addendum-23-raw.md)

# B4 W3 · G4 reader binding · Addendum 23 (round A-24) · Release of the persistent custody service’s delivered `execveat` return

## 1. Gap confirmed

**The reader’s fsynced native `exec_return` should authorize one continuation of the service TID from that exit. This requires a meaning amendment.** At chain 88 the verified event already has its one release, and the registered service launch ends there. Attempt 34 identified the missing authority before editing. `record.md:4190–4192`, `b4-w3-g4-impl-c-attempt34-blocked.log:5462–5479`.

| Kernel order on the service TID | Filed release authority at chain 88 |
|---|---|
| 1. Newborn initial wait | “Only then release the child’s initial stop once.” First reconcile the holder’s creator event and return with the child wait and live handle. Fsync the join and register it against B. The holder’s three creating stops have separate originals. `record.md:4184–4187` |
| 2. `fcntl(4,F_SETFD,FD_CLOEXEC)` entry | Native `stop` records the exact entry and operands. “Each original authorizes one continuation of its own pending stop.” `record.md:4188`, `reader.c:2064–2074` |
| 3. Paired `F_SETFD` exit | The same sentence governs a second native `stop` linked to the entry, after checking `is_error=0` and `rval=0`. `record.md:4188`, `reader.c:2075–2082` |
| 4. `execveat` entry | Fsync the checked `exec_entry`. “Continue once to the kernel exec event.” `record.md:4189`, `reader.c:2102–2108` |
| 5. `PTRACE_EVENT_EXEC` | “Finalize the full §B birth durably before the one exec continuation.” Verify image, complete inventory and absent slot 6 on the joined handle. J2 targets `&event` for this resume. `record.md:4190`, `reader.c:2117`, `reader.c:2124` |
| 6. Paired `execveat` syscall exit, if delivered | No filed release. J2 reads the next stop, checks the exit result, records `exec_return` against `m->exec_ref`, resumes against the new reference and waits again. `reader.c:2125–2133` |
| 7. LV01 client’s creating entry | After completed service enrollment, A20 directs the reader to “release only this entry once toward the registered kernel event.” Authority is the checked, durable service-TID `clone_entry`. `protocol.md:155`, `record.md:4341–4345` |

A19 §4 has seven rows, with two distinct stops in the `F_SETFD` row. Its continuation, holder exception, scope, refusals and Round D sentence govern registered cuts. “Preserve a separately observed exec syscall return” requires evidence. “One linked actual resume per pending stop” specifies linkage. Neither registers the exit. `record.md:4182–4190,4192–4202,4244,4250`, `design.md:176`.

A20 starts at the creating entry. A21 projects syscall tracing on the exec’d service for a later creator pair. A22 registers the exit for designated clients, whose stops require holder consumption. The service’s creator is the holder, which supplies no launch-stop sample. `record.md:3982,4194,4351,4570,4663–4664,4676,4774`, `design.md:53`, `protocol.md:208,214`.

J2 contains one `exec_return` record site. The exact name is absent from the pinned protocol, design, reducer and test files. J2 can represent either kernel order. The filed service rules can preserve the observed return but cannot release it or distinguish both orders in the completion gate. `reader.c:2127–2133`, `record.md:4192,4244`.

Reachability is conditional. With `PTRACE_SYSCALL`, a delivered paired exit stops this TID before it can execute the new image’s creating call. A21’s projection supports the tracing primitive. It supplies no measurement of delivery at service exec. `reader.c:781`, `record.md:4570`.

## 2. Options evaluated

W denotes `checkpointed` with `active=None` and empty workload progress. N1 and N2 are the LV01 and LV02 request nonces. “Gate” means completed service enrollment before the A20 creator releases and the first client `held`.

| Option | §D arrow | §E row or bootstrap record | Reducer transition | Gate | Both nonces unspent? |
|---|---|---|---|---|---|
| i. Register native exit | W → W, A19 | Native `exec_return` and linked `resume` | Resolve delivered or direct branch | Yes, §4 | Yes |
| ii. Holder consumes service exit | W → W, extended to service consumption | Native exit plus new service use of §E `held/consume/resume` | Admit inactive service subject and validate A8 chain | Only after amended chain or covered direct passage | Yes, even if referenced |
| iii. Use `PTRACE_CONT` at event | W → W at event | Native event resume only | No covered transition to creating entry | Unproved | Yes |
| iv. Use event authority twice | W → W at event | Spent native `exec_event` | Would reuse cleared pending event | Invalid on delivery | Yes |
| v. Refuse delivered exit | W → W at event, halt at exit | Retain native observation | Block on delivery | Blocked on delivery | Yes |

| Option | Kernel-conditional case | Clause satisfied or breached | New surface | Verdict |
|---|---|---|---|---|
| i | Check the delivered exit or prove the direct successor | One native original per registered stop, as at `design.md:176` | Eighth A19 row and conditional completion | Adopt, meaning amendment |
| ii | Both orders expressible with independent direct evidence | Changes A19’s no-holder rule and the holder’s role at launch. A22’s client subject cannot authenticate a service stop. `record.md:4194,4682–4688` | Service §E registration, ACK, holder sample, consume, reopen and barrier | Reject meaning amendment |
| iii | Suppresses the observation | No filed stop restores syscall tracing before the required creating entry. A later creation event is too late. `reader.c:781`, `record.md:4343` | New intervening stop or weaker creator gate | Reject |
| iv | Delivered exit is a distinct pending stop. Direct branch needs no second release. | No filed sentence permits reuse. A19 forbids a second resume. `record.md:4192,4198` | Would change native reference and release cardinality | Reject meaning amendment |
| v | Halts safely on delivery. Direct passage still needs positive evidence. | Preserves one-use authority but blocks the required LV01 route on delivery. `protocol.md:153–155` | None for refusal | Valid refusal at HEAD, insufficient for admission |

## 3. Decisions

1. **Meaning amendment to A19 decision 1 and §4.** Extend the existing service-enrollment self-loop by the conditional eighth row in §4 below. Qualify A19’s §6 Exec bullet to require the observed return’s own durable original before its one release. “The one exec continuation” still means exactly one from the verified event. `record.md:4169,4189–4192,4244`, `design.md:176`.
2. **Meaning amendment to completion and A20 admission.** Supersede A19 §4’s unconditional completion at event resume. Require the resolved branch before admitting the creating entry for release. A20’s three creator continuations and durable join still precede the first client `held`. Require the completed pin again at request. `record.md:4170,4192,4343–4345`, `protocol.md:153–155`.
3. **Clarification of ownership.** Keep native service evidence outside §E. The holder consumes genesis and each designated client’s own held original under its filed rule. A22 decisions 1–2, the milestone pairs and both authenticated request spends retain their meanings. `record.md:4194,4663–4664`, `protocol.md:138–140,151,208,214`.
4. **Binding placement.** File the §4 sentence with Round D per-stop registration and release, and the §5 B-2 sentence with reducer and canonical-vector coverage. File the §5 insertions at their chain-88 anchors. `record.md:4172,4666`.

## 4. Service exec-return release

Require the qualified checkpoint pair, exact B, continuing enrolled native reader source, live reader, holder and joined service handle, and the registered launch. Require the checked `exec_entry`, its successful continuation, the verified slot-6-free `exec_event` on that join, durable full service birth and successful event-targeted resume. `record.md:4176–4180,4189–4194`.

| Eighth A19 §4 row, after Actual exec | Registered edge, phase, syscall, fd identity | `fd_slot` | `metadata` | Native authority |
|---|---|---|---|---|
| First post-event service wait, if paired syscall exit | `tree.exec,exit,322,null` | null | null | Fsynced service `exec_return` linked to its `exec_entry` across its verified `exec_event` |

At the first post-event service wait, verify TID, pinned post-exec task, live handle, tracer, wait status and syscall operation. For `PTRACE_SYSCALL_INFO_EXIT`, read `is_error` and `rval` and require both zero. Resolve 322 from the outstanding entry. The exit supplies the result. The event proves exec. The null descriptor operands require no slot sample. `record.md:4680`, `design.md:168`.

Finish and close applicable reads. Append and fsync the checked native `exec_return` with the entry reference, actual stop evidence, time and source position. Verify the event and its resume in the same continuous chain. Wait for local durability and applicable registered launch barriers. Immediately recheck the pending stop, handle, tracer, liveness, cursor, loss veto and frozen deadline.

That exit original supplies stop-specific authority for one `subject_resume` on the service TID with `PTRACE_SYSCALL`. Record the native `resume` targeting the exit original, with TID, request, timing, actual result and errno. Only recorded success advances the service. The holder supplies no sample, `held`, consume, ACK, return or A8 barrier. The cut occupies no §E position.

On direct passage, retain the successful event resume and the first actual service wait matched to the independently registered LV01 creating entry, including its native source position and durable `clone_entry`. Record the direct branch in enrollment replay from these originals and uninterrupted, loss-free coverage in the registered mode. Keep that same entry pending for its A20 release.

On that branch the event resume is the last launch continuation. Record no exit original, return value, resume or cursor increment for an omitted stop. A missing record, timeout, absence flag or later client observation cannot prove omission. On either branch a supplied service descriptor cannot establish completion. `record.md:4176,4258–4260,4690–4694`.

Complete the service pin on the qualified native launch through successful exit-targeted resume if delivered, or through positively evidenced direct passage. On the direct branch, observing and recording the pending creating entry establishes the successor before A20 authorizes its release. A20 then checks its own `clone_entry`, event, return and durable join. Neither branch spends N1 or N2.

Refuse an error or nonzero result, missing entry pair, wrong handle, wrong-TID exit at this cut before the client prefix, early, intervening, duplicate or late exec exit, or a second release under one registration. Refuse an unregistered successor, gap, stale cursor, failed sample or close, expiry, loss or missing durable link. A20’s separately paired `clone_return` retains its own authority.

Preserve the observed prefix on failed or uncertain resume. Block admission and never retry the stop. Latch inspection on loss or uncertain release. The exit grants no authority over another TID or workload step. `record.md:4196–4198`, `prep_types.py:750–774`.

**Binding Round D sentence**

> Register the service’s conditional syscall-322 exit after verified slot-6-free exec, require its fsynced entry-linked native `exec_return` for one exit-targeted continuation if delivered, and otherwise prove direct passage to the still-pending LV01 creating entry from continuous native evidence before authorizing that entry’s release.

## 5. Insertions

`record.md:872–874`, after blank line 873 and before “What acceptance does not change”.

> ## Addendum 23 · Release of the persistent custody service’s observed exec syscall return (round A-24)
>
> **Cause.** Attempt 34 stopped before editing. J2 can receive the service’s paired syscall exit after the verified exec event has used its one continuation and before the service reaches the LV01 creating entry.
>
> **Authoring.** Read-only design against chain 88, `95f785a1c1a2dd4269e1b99c8d9339f1bdd50b4d`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** Register the conditional eighth A19 §4 row for the service. Its checked, fsynced native `exec_return` authorizes one linked continuation. A continuously observed direct successor resolves the undelivered branch.
>
> **Change control.** This amends A19’s registered cut set, its completion at exec-event resume and A20’s completed-service gate. The event retains one release, A20 retains its three creator cuts, and A22 governs the client’s own exit. Owner veto stops Round C and reopens this decision.

`protocol.md:157–159`, §D after blank line 158.

> In the checkpointed service loop, resolve the first post-exec wait under addendum 23 §4. Require the delivered exit’s successful native continuation or continuous evidence of direct passage to the pending LV01 creating entry before releasing that entry under addendum 20. Keep the pin through client admission and request. Launch leaves workload empty and both nonces unspent.

`protocol.md:214–216`, §E after blank line 215.

> The service’s conditional `tree.exec,exit,322,null` cut has null `fd_slot` and null `metadata`. Its durable entry-linked native `exec_return` authorizes one native resume targeting that exit. Both occupy the enrolled reader’s native stream only. The holder supplies no sample, stop ACK or consume return. An undelivered exit occupies no position.

`design.md:182–183`, after blank line 183.

> Extend the native service-launch exception at :176 to the conditional exit in addendum 23 §4. Verify the service’s zero syscall result against its checked entry across verified slot-6-free exec. Release once on the exit’s own fsynced native original. Complete enrollment on its successful recorded resume or on continuous evidence of direct passage to the registered LV01 creating entry.

Round D per-stop registration and release, as placed in §3 decision 4.

> Register the service’s conditional syscall-322 exit after verified slot-6-free exec, require its fsynced entry-linked native `exec_return` for one exit-targeted continuation if delivered, and otherwise prove direct passage to the still-pending LV01 creating entry from continuous native evidence before authorizing that entry’s release.

Round B-2 reducer and canonical-vector coverage, as placed in §3 decision 4.

> Replay both service post-exec orders through the LV01 creating entry, creator join and releases, client prefix and authenticated request, and prove refusal on a bad, missing, wrong-TID or late exit pair, unsupported omission, incomplete service pin or second release under one registration.

## 6. Round C consequence

Project `wait_stop`, `reader_syscall`, the pinned task sample and `simple_stop(m,first,"exec_return",NULL,&m->exec_ref,&entry)` on the enrolled native reader stream. Here `entry` receives the new exit original’s reference. Bind that reference to the actual service TID. Use the journal fsync required by A19. `reader.c:1635,2125–2131`, `record.md:4180,4243–4244,4572`.

After durability, registered barriers and the §4 rechecks, project `subject_resume(...,first,&entry,"trace_step",...)` and record the result of that single ptrace attempt. Then wait for the creating entry. On direct passage hand the existing pending wait to A20. The pre-exec `bootstrap_step` guard rejects an exec’d child. `reader.c:717–733,781,1586–1592,2124–2133`, `record.md:4570`.

A19 §6 preservation gains release authority solely at the registered service exit. The holder’s independent sample and consume path remains for consume-gated cuts. No new key, syscall, refusal reason, channel, §E tag or `_Static_assert` enters the projected `reader.c`, `holder.c`, `PROJECTIONS.md` or `DELTA.md`. `holder.c:839–850,2987–3004`, `record.md:4245–4246,4572`.

**Statement for both `PROJECTIONS.md` and `DELTA.md`**

> Show the service’s checked syscall-322 entry, verified slot-6-free exec and event resume, then the fsynced paired native exit and its one linked actual resume or the covered direct creating entry. Show checked closes, native cursor continuity, the completed service pin and A20’s separate creator releases before the first client `held`, with each nonce spent only at its own authenticated request.

## 7. Round D scope

The §4 sentence binds Round D. Independently pin the launch profile, joined handle and full service identity, source and cursor, tracing mode, entry/event pairing, conditional successor, site, operands, barriers and deadlines. Register the actual stops as observed. Keep the first creating entry pending until the completed-service gate and its own release checks pass. `record.md:4180,4254,4343`.

## 8. Round B-2 scope

Extend A19’s native replay in `transition` while checkpointed and inactive. Event-resume success leaves branch resolution pending. Validate native originals and their source positions. Complete the pin by either §4 route. Require that pin at A20’s first release, first client `held` and request. Require exact equality with the independently verified service at request. `record.md:4258–4259`.

Native progress stays separate from §E sequence, pending consume, row subject, workload and `used`. A23 changes neither `_ingest`, `check_ack`, `check_context`, client `_at_stop`, milestone `ARROWS`, `_pair` nor checkpoint validation. A18–A22’s filed reducer work still applies. `prep_types.py:426–430,463–478,521–526,559–592,639–682,700–733,779–797,813–831`, `record.md:4260,4756–4758`.

**Positive vectors.** From the qualified checkpoint replay the service join and setup through event → paired exit → creating entry and event → creating entry. For both, verify the complete A20 creator/join sequence, A18/A22 client prefix and one accepted LV01 request. Check exact resume targets, continuous cursors, unchanged §E position during native steps and no synthetic exit on direct passage.

Assert `active=None`, empty workload and both nonces unspent until the first authenticated request. That request spends N1 alone. Preserve N2 for its own request. Existing request, ordinary interval, arm and descriptor vectors do not exercise these orders. `test_g4_protocol.py:115–133,154–160,252–263,598–618`.

**Refusal vectors.** Test error and nonzero results separately, unpaired, wrong-TID or early exit, late service exec exit after completion, two releases under either original, and failed or uncertain resume. Attempt omission with an exit present, a cursor gap or silence. Reject early creator release, first client `held` or request on an incomplete pin. Assert no new spend.

## 9. Residual

No G4 image has been executed. Delivery of the post-event syscall exit on the service TID is unmeasured. Attempt 34 issued no build. Source projection, function dispositions and builds remain unverified. Round B-2 tests branch resolution, gate order, one-use linkage and nonce effects from independent originals. Replay cannot establish live kernel delivery or fsync durability.

## 10. Owner sentence

Approve or veto freezing one reader-native release on the service’s own fsynced, entry-linked `exec_return`, with covered direct passage when undelivered, while preserving the event’s single release, the holder checkpoint, A20’s creator cuts, A22’s client consumes, §E wire forms and each nonce’s sole spend at its authenticated request.
```text
ADDENDUM_A24_START
HEAD=95f785a1c1a2dd4269e1b99c8d9339f1bdd50b4d
quotes_checked=84
files_written=0
ADDENDUM_A24_END
```

# B4 W3 · G4 reader binding · addendum 23 filing note (parent)

Addendum 23 (round A-24) was filed at chain 89 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 1, anchors_checked=81) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-23T17:48:25Z–17:54:19Z (`E/b4-w3-g4-bind-addendum-23-review-r1.log`, SHA-256 `5dbcef71639e1338bbd875c7fc091ac4cd15b137a1b086a1f48f9e27b06bf5a3`), on the author’s final message `E/b4-w3-g4-bind-addendum-23-raw.md` (157 lines, SHA-256 `a721177e59a36324111418e8024eb812d33a152d6df84e78d5682a1a643915d1`), copied by program from the echo copy of `E/b4-w3-g4-bind-addendum-23-attempt1.log:1402–1559`, which is identical to the stream copy at `:1242–1399` (both carry one blank line between the owner sentence and the status fence; the program dropped it and the echo copy’s trailing blank lines) (authored read-only by `codex gpt-6.2-astra`, attempt 1, 60,847 tokens, quotes_checked=84, files_written=0, 2026-12-23T17:39:08Z–17:43:31Z). The copy filed below is byte-identical to that file, status block included. There is no re-wrapped file form: no line exceeds the 400-character limit (the longest is exactly 400). The cause was Round C attempt 34 (`E/b4-w3-g4-impl-c-attempt34-blocked.log:5462–5479`): after the reader releases the persistent custody service’s verified `PTRACE_EVENT_EXEC` (addendum 19 §4’s “Actual exec” row and its one exec continuation), J2’s `clean_exec` waits once more and, on a syscall exit, records `exec_return` and issues a second continuation (`reader.c:2124–2131`) that no filed rule authorized for the service TID. Review dispositions. SHOULD-1 (the §D insertion order is non-monotonic) adopted at filing: §5 anchors the §D note after `protocol.md:157` and its blank `:158` at HEAD `95f785a1`, which would place the service exit note between addendum 21’s and addendum 22’s §D notes although it extends the addendum 19 service-launch note; the parent applied the reviewer’s primary correction and filed it after `protocol.md:153` and its blank `:154`, directly under the service-launch note it extends — the reviewed text is filed unchanged. BR-1 recorded that the gap is real (the seven-row addendum 19 §4 table `g4-bind-design-record.md:4182–4190` at HEAD `95f785a1`, the preservation-only sentence `:4244`, the linkage-form statement `:4250`, the design exception `g4-bind-design.md:176`), that J2 is described exactly (the event release at `reader.c:2124`, the new wait and `reader_syscall` at `:2125`, the conditional `exec_return` linked to `exec_entry` through `&m->exec_ref` at `:2127–2131`) and that kernel delivery of the exec syscall exit stays unmeasured. BR-2 recorded that decisions 1 and 2 are meaning amendments naming all three changed meanings (A19’s registered cut set, its completion at exec-event resume, A20’s completed-service gate), that decision 2 is consistent with addendum 20’s admission (`:4329`, `:4343–4345`), its §8 pin rule and the request transition (`prep_types.py:813–831`), and that decision 3 is a clarification. BR-3 recorded that `tree.exec,exit,322,null` with null `fd_slot`/`metadata` matches addendum 22’s row (`:4676`) and first-wait checks (`:4680`), that null operands select no sample (`g4-bind-design.md:168`), that the exit sample carries no syscall number (`reader.c:196–215`) but pairing through `&m->exec_ref` to the outstanding checked entry is sufficient (the exec event is delivered mid-`execveat`, so the only following syscall exit is its return), and that the native `exec_return` plus `resume` targeting the exit original is consistent with `protocol.md:208` and the continuation form `:4192`. BR-4 recorded that the direct branch is decidable by positive evidence (the next stop’s kind — a syscall entry matched to the registered LV01 creating entry — plus loss-free cursor continuity plus the creating entry’s durable `clone_entry`) and that keeping that entry pending for its addendum 20 release is consistent with `:4343`. BR-5 recorded that the no-holder rule matches addendum 19’s (`:4194`) and addendum 20’s (`:4351`), that the holder’s stream access and creator role are unchanged and that addendum 22’s client consume (`protocol.md:214` at HEAD) is untouched. BR-6 recorded that every projected step is an existing J2 function, that `bootstrap_step`’s post-exec guard (`reader.c:1586–1592`) routes the continuation through `subject_resume`, that “the journal fsync required by A19” is the design-level fsync (`g4-bind-design.md:164`; the reader has none) and that “`entry` receives the new exit original’s reference” is faithful to `reader.c:2129`. BR-7 recorded all four anchors exact, the Round D sentence quoted verbatim, no wire key, tag, reason, channel or `_Static_assert` change and no contradiction with the cited lines. BR-8 recorded that the reducer scope is consistent with `prep_types.py:673–682` and addendum 19’s Round B-2 notes, that the positive and refusal vectors cover both orders and that the existing vectors (`test_g4_protocol.py:115–133`, `:154–160`, `:252–263`, `:598–618`) do not exercise these orders. BR-9 recorded the residual as accurate, the form within limits and the owner sentence accurate. BR-10 recorded that no smaller option satisfies the clause: `PTRACE_CONT` at the event loses the syscall tracing addenda 20–21 need (`:4570`) with no filed stop to restore it, the `F_SETFD` sentence (`:4188`) is scoped to syscall-72 entry and exit, extending addendum 22’s row to the service forces a holder consume of a service stop against `:4194`, and refusing a delivered exit blocks the LV01 route on a delivering kernel. Decisions 1–2 are meaning amendments filed under the owner’s standing directive, reversible by veto; §10’s owner sentence is the change-control instrument. The parent applied the reviewed text: the record section was inserted after the addendum 22 section (after its Change control line `:872` at HEAD `95f785a1`, before the blank `:873`), verbatim with the “> ” insertion markers removed and its “review pending” line included, this note being the disposition it announces; `protocol.md` gains the §D paragraph after `:153` and its blank `:154` (review SHOULD-1, see above) and the §E paragraph after `:214` and its blank `:215` (436 → 440 lines; the milestone table at `:136–140`, the §I row table from `:171` and the service-launch note at `:153` are unrevised); `g4-bind-design.md` gains the paragraph after `:182` and its blank `:183` (374 → 376 lines). The Round D sentence (§4 and §5) and the Round B-2 sentence (§5) bind those tasks when they are written. The Round C task edit (§6 consequence, the PROJECTIONS/DELTA statement, the task rules above and the re-pinned line numbers) is applied with the task re-pin. Line numbers at HEAD `95f785a1` are cited as such; after this filing every record line from `:874` through `:4785` shifts by 12 (the section), every design line from `:184` by 2, every protocol line from `:155` through `:215` by 2 and every protocol line from `:216` by 4; the copy filed below shifts accordingly.

# B4 W3 · G4 reader binding · Addendum 24 (round A-25) · Release of the holder’s delivered `execveat` return before genesis · as filed (E/b4-w3-g4-bind-addendum-24-raw.md)

# B4 W3 · G4 reader binding · Addendum 24 (round A-25) · Release of the holder’s delivered `execveat` return before genesis

## 1. Gap confirmed

**The verified exec event and the delivered syscall exit are two stops on the same holder TID. The event original authorizes the first continuation. At chain 90, no filed holder-birth step authorizes the second.** This addendum registers the exit and makes its own fsynced, entry-linked native `exec_return` the authority for one continuation.

The G4 subject is the holder. A7 assigns the joined newborn, finalized payload image and `B.holder` to that role. The J2 mapping needs one qualification. `reader_create_helper` creates the helper. `clean_exec` runs on its followed child after `followed_birth` and `finish_helper`. `reader.c:2110` copies `m->subject.image.sha256`, while `:2176–2177` compare a sampled executable and birth to the holder pin.
The G4 holder projects J2’s followed-payload launch. The helper creation call alone cannot identify the holder. `reader.c:57,2064–2067,2107–2110,2176–2177,2273,2361`, `record.md:394–398,4144`, `design.md:63`.

| Order on the holder TID | Filed evidence and release at chain 90 |
|---|---|
| 1. Newborn initial wait | Retain the creator event, initial wait, pinned launcher identity and registered live handle. “Exactly one release of the newborn's initial stop after the durable join.” B is still absent. `record.md:394–395`, `reader.c:2064`. |
| 2. `fcntl(4,F_SETFD,FD_CLOEXEC)` entry | Check the TID, syscall and all three operands. The native `stop` authorizes one setup continuation under the enumeration at `record.md:395,2189`. `reader.c:2065–2074`. |
| 3. Paired `F_SETFD` exit | Check the same TID, entry link, `is_error=0` and `rval=0`. The successful return has its own `stop` and one continuation under `record.md:395,2189`. `reader.c:2075–2082`. |
| 4. `execveat` entry | Verify the entry and launcher operands. Record `exec_entry` in `m->exec_ref`. The last setup continuation targets that original and reaches the kernel event. `record.md:395,2189`, `reader.c:2084,2102,2107–2108`. |
| 5. `PTRACE_EVENT_EXEC` | Check former TID, start ticks, pinned payload stat and digest, and zero open slots. Finalize the registration image. The native `exec_event` is the target of the one event continuation. `record.md:396–397`, `design.md:63`, `reader.c:2110–2117,2124`. |
| 6. Paired syscall exit, if delivered | **No filed holder release.** The next wait can be `PTRACE_SYSCALL_INFO_EXIT`. J2 checks its result, records `exec_return` against `exec_entry`, then resumes against the new exit reference and waits again. `reader.c:2125–2133`. |
| 7. First post-launch holder observation | Retain the actual next holder wait for its own registered handling. The first filed §E milestone is reader `prep.arm` genesis followed by holder consumption. Genesis is a journal write, with no ptrace release attached. A later `held` requires its own stop-specific chain. `record.md:398,404–406`, `protocol.md:138,173–176`, `design.md:81,164`. |

A7 r3’s “no stop missing, none extra” ends at `exec_event`. “Resume once” covers the initial wait and three pre-exec setup stops. Image finalization changes the registered digest. “B and genesis” requires that finalized birth. None registers or releases a subsequent syscall exit. `record.md:395–398,2187–2189`.

A18 expressly preserves the holder bootstrap. A22 registers a **client** exit and requires holder consumption. A19 and A23 govern the **service** after the qualified checkpoint. A20 and A21 govern the service’s creator stops. The holder at stop 6 has yet to execute its independent checks or consume genesis. `record.md:3994,4181–4183,4206,4353–4357,4363,4582,4675–4676,4854`, `design.md:176,184`.

`protocol.md:138` therefore cannot authorize stop 6. `protocol.md:216` is the client paragraph and `:218` is the service paragraph. Among the pinned C, protocol, design, reducer and test inputs searched for the literal `exec_return`, the two occurrences are `reader.c:2129` and `protocol.md:218`. The filed record also contains the earlier addenda.

J2 represents both delivery orders. The filed holder rules cannot authorize both. If syscall tracing delivers the exit, the new image is stopped before its first user instruction and hence before its own image check or genesis consume. Actual kernel delivery on this TID is unmeasured. `reader.c:781,2124–2133`, `holder.c:4062–4078`, `record.md:404–406`.

## 2. Options evaluated

Both tables describe the same five options. “Gate” is the prerequisite for the reader to form B and publish genesis. Both request nonces are initially unspent.

| Option | Durable original and registration | Bootstrap record or §E form | Reducer transition | Gate | Both nonces unspent? |
|---|---|---|---|---|---|
| i. Register the holder exit | One fsynced `exec_return` for this holder’s paired exit | Native exit and exit-targeted `resume` | None before B | Successful recorded exit release or covered direct successor | Yes |
| ii. Require holder consumption | Would require an independently fsynced consume of an exit `held` on the stopped holder | Would require §E `held/consume/resume`, with B and a live consumer | Would require pre-B §E admission | Circular on delivery | Yes, blocked |
| iii. Use `PTRACE_CONT` at exec | Durable `exec_event` for its single event release | Native event resume only | None | Direct passage unproved in the registered mode | Yes |
| iv. Use event registration twice | Already-used `exec_event` for a distinct pending exit | Would target the event again or leave the exit without authority | None valid | Unmet on delivery | Yes |
| v. Generalize A23 to every native exec birth | Per-birth `exec_return` and separate registration would be necessary | Native exit and linked `resume` | None for holder, checkpointed self-loop for service | Would require distinct preconditions and successors per birth | Yes for these two launches |

| Option | Kernel-conditional case | Clause satisfied or breached | New surface and verdict |
|---|---|---|---|
| i | Sample a delivered exit. Prove omission from the actual covered successor. | Preserves A7’s per-stop release and `protocol.md:138`’s independent checkpoint pair. | One conditional holder cut and a completion gate. **Adopt as a meaning amendment.** |
| ii | The stopped holder cannot produce the proposed consume. A direct successor still needs evidence. | §E requires B, reader proof and independent holder consumption. `protocol.md:173–176`, `design.md:164`. | New pre-B row and consumer authority would be meaning amendments. Reject. |
| iii | Suppressing syscall stops cannot prove which stop the registered mode would deliver. | No filed intervening stop restores syscall tracing before the first required observation. `reader.c:781,2124–2127`. | A new tracing handoff or weaker coverage would be a meaning amendment. Reject. |
| iv | Delivery presents a second pending stop. Direct passage needs only the event continuation. | No sentence in `record.md:395–398,2187–2189` allows two releases on one registration. | Reusing event authority changes its cardinality and target. Reject as a meaning amendment. |
| v | Both branches would need positive evidence specific to the birth. | A23 requires exact B, a qualified pair, joined service and LV01 creating-entry successor. The holder precedes B. `record.md:4854,4858,4866,4870`. | Generalizing these conditions broadens A23 and the service exception. Reject as a wider meaning amendment. |

Option v would rewrite A19’s service-only enrollment and release at `record.md:4181–4182,4188,4202–4206,4214`, A23’s precondition, row, successor and Round D sentence at `record.md:4854,4858,4866–4870,4878`, and the service-specific text at `protocol.md:153,155,210,218` and `design.md:176,184`. A qualified checkpoint could then be only a **per-service-birth** condition. A22’s client exit would still require its own consume.

## 3. Decisions

1. **Meaning amendment to A7 r3.** Insert a sixth reader holder-birth step between image finalization and “B and genesis.” Register the first post-event wait if it is the paired syscall-322 exit. Give the verified event and the delivered exit one native release each on distinct originals. The three pre-exec setup stops retain their enumeration. `record.md:390–398,2187–2189`, `reader.c:2124–2131`.
2. **Meaning amendment to the B/genesis gate.** Resolve the first post-event branch before forming B. Accept a successful recorded exit-targeted continuation or positively evidenced direct passage on the event continuation. The holder’s later consume is necessary for checkpoint and cannot be a prerequisite for this release. `record.md:398,404–406`, `design.md:63,81`, `protocol.md:138`.
3. **Scope clarification.** Native holder launch evidence occupies no §E position and spends neither nonce. A23 §4 and `design.md:176` continue to require the qualified service launch. A22 continues to require the client’s holder-consumed exit. `record.md:4675–4676,4852–4858`, `protocol.md:155,216,218`, `prep_types.py:813–829`.
4. **Binding placement.** File the §4 sentence with Round D per-stop registration and release, and the §5 B-2 sentence with native replay and checkpoint vectors. This follows the separate task placements at `record.md:4878,4936–4942`.

## 4. Holder exec-return release

Require the durable two-half holder birth and live joined handle, continuing enrolled reader source, pinned launcher and payload, checked outstanding `exec_entry`, successful entry continuation, verified `exec_event`, finalized payload registration and successful event-targeted resume. Check the zero-open-slot inventory at the event. Keep the launcher digest in the immutable join original. B is absent.

| Conditional holder-birth cut | `edge,phase,syscall,fd_identity` | `fd_slot` | `metadata` | Stop-specific authority |
|---|---|---|---|---|
| First post-event wait on the same holder TID and handle, if paired syscall exit | `tree.exec,exit,322,null` | null | null | Reader’s fsynced native `exec_return` linked to that holder’s checked `exec_entry` across its verified `exec_event` |

At the first wait check TID, pinned post-exec task, live handle, tracer, actual wait status and syscall operation. For `PTRACE_SYSCALL_INFO_EXIT`, require `is_error=0` and `rval=0`. Resolve syscall 322 from the outstanding entry. The exit supplies the result and the event proves exec. The two null descriptor columns require no slot or `fdinfo` sample.

Close applicable reads. Append and fsync `exec_return` on the reader’s native stream with the actual stop, entry reference, time and source position. Verify continuity through the event and its resume. Wait for local durability and applicable registered launch barriers. Immediately before ptrace, recheck the exact pending stop, joined handle, tracer, liveness, deadline, cursor and loss veto.

**The fsynced exit original authorizes one `subject_resume` of this holder TID from this exit.** Record the native `resume` with the exit reference, actual TID, `PTRACE_SYSCALL`, timing, result and errno. Advance only on recorded success. The holder supplies no independent stop sample, `held`, consume, ACK, consume return or `pre_release` exchange at this cut. Neither original occupies a §E position.

On direct passage, retain the successful event-resume original and the **first actual non-exit holder wait**, with its kind, TID, handle, task, native source position and match to the independently registered first post-launch observation. Record absence in native replay from those originals and uninterrupted, loss-free syscall tracing. Keep that wait pending for its own handling.

On this branch the event continuation completes launch. Assign the omitted exit no original, return value, release or cursor position. Silence, elapsed time, an absence flag, a later `held` or a genesis line alone cannot distinguish omission from loss. The supplied holder rows name image derivation and registration comparison but fix no universal first post-launch syscall. Round D must pin the actual successor.

Refuse an error or nonzero return, missing entry pair, wrong handle, an exit on another TID before holder launch completes, early, intervening, duplicate or late `exec_return`, second release under one registration or unregistered successor. Refuse a gap, failed sample or close, expiry or missing durable link. Preserve the actual prefix on failure. Latch inspection on loss or uncertain release and never retry that stop.

After successful exit release or proved direct passage, form canonical B from the finalized holder birth and registered originals. Fsync the reader’s `prep.arm` genesis file and directory. The running holder independently derives its image, checks registration, reproduces B and durably consumes the exact LF-inclusive genesis proof against the fresh challenge. Only that pair qualifies `clean → checkpointed`. `protocol.md:138,173`.

**Binding Round D sentence**

> Register the holder’s conditional syscall-322 exit on its joined handle after verified exec, require its fsynced entry-linked native `exec_return` for one exit-targeted continuation if delivered, and otherwise prove direct passage to the registered first post-launch holder observation from continuous native evidence before forming B and publishing genesis.

## 5. Insertions

`record.md:884–886`, after the Addendum 23 change-control paragraph and blank line 885, before “What acceptance does not change”.

> ## Addendum 24 · Release of the holder’s delivered exec syscall return before genesis (round A-25)
>
> **Cause.** Attempt 35 stopped before editing. J2 can receive a paired syscall exit on the holder TID after the verified exec event has used its continuation and before the holder can verify B or consume genesis.
>
> **Authoring.** Read-only design against chain 90, `186fcac81d255803f9e809e64f9200bddf5c9b07`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** Register the conditional holder-birth cut in addendum 24 §4. Release a delivered exit once on its own fsynced, entry-linked native `exec_return`. Establish direct passage from the actual covered successor. Resolve the branch before forming B and publishing genesis.
>
> **Change control.** This amends A7 r3’s holder-birth cut set and B/genesis precondition. Its three pre-exec setup stops, the event’s one release, the independent checkpoint pair, the service and client rules and the authenticated request spends retain their filed meanings. Owner veto stops Round C and reopens this decision.

`protocol.md:155–157`, §D after blank line 156. Extend the first-post-exec-wait discussion directly below A23’s service paragraph with the earlier holder gate.

> Before reader genesis, resolve the holder’s first post-exec wait under addendum 24 §4. Require a successful recorded continuation from the delivered paired exit or continuous native evidence of direct passage to the registered successor before forming B. The holder’s independent durable genesis consume qualifies the checkpoint. Both request nonces remain unspent.

`protocol.md:218–220`, §E after the service native-stream paragraph and blank line 219, before “Stop ACK”.

> The holder’s pre-genesis `tree.exec,exit,322,null` cut has null `fd_slot` and null `metadata`. Its fsynced entry-linked native `exec_return` authorizes one native resume targeting that exit. The holder supplies no sample, ACK or consume. These originals occupy only the reader’s native stream. An undelivered exit occupies no position.

`design.md:184–185`, after the A23 service paragraph and blank line 185. This qualifies the holder bootstrap at `design.md:63`.

> For the holder’s own launch under addendum 24 §4, verify the paired zero exit across the checked entry and finalized exec event. Release the holder once on the exit’s own fsynced native original, or establish the covered direct successor if no exit is delivered. Form B and publish genesis after branch resolution. Require the holder’s independent durable consume for checkpoint.

Round D task, per-stop registration and release, as placed in §3 decision 4.

> Register the holder’s conditional syscall-322 exit on its joined handle after verified exec, require its fsynced entry-linked native `exec_return` for one exit-targeted continuation if delivered, and otherwise prove direct passage to the registered first post-launch holder observation from continuous native evidence before forming B and publishing genesis.

Round B-2 task, native replay and checkpoint vectors, as placed in §3 decision 4.

> Replay both holder post-exec orders from the joined birth through B, reader genesis and the holder consume, and prove refusal on an error or nonzero result, missing entry pair, wrong-TID or late exit, unsupported omission, second release under one registration or premature checkpoint, with both nonces unspent.

## 6. Round C consequence

Project `wait_stop`, `reader_syscall`, the pinned task sample and `simple_stop(m,first,"exec_return",NULL,&m->exec_ref,&entry)`. `m->exec_ref` identifies the original entry. `entry` receives the new exit reference. Use the native reader journal and the design-required fsync. `reader.c:1635,2102,2117,2124–2130`, `record.md:4862,4918`.

After durability, applicable barriers and §4 rechecks, project `subject_resume(&m->life,first,&entry,"trace_step",&returned)`. Record the result of that same ptrace attempt, then wait again. Direct passage retains the existing pending wait. `bootstrap_step` rejects the already-exec’d child. `reader.c:717–733,781,1586–1592,2124–2133`.

Project `record.md:395` as one initial release and three setup continuations. The finalized event has one release, and the conditional exit has its own release under §4 before `record.md:398`. Keep `holder.c:839–850,2987–3004,4062–4078` for the applicable independent checks. No new key, syscall, refusal reason, channel, §E tag or `_Static_assert` enters projected `reader.c`, `holder.c`, `PROJECTIONS.md` or `DELTA.md`.

**Statement for both `PROJECTIONS.md` and `DELTA.md`**

> Show the holder join, three setup continuations, verified zero-slot exec and event resume, then the fsynced entry-linked native exit and one actual exit-targeted resume or the covered direct successor. Show checked closes, continuous native positions, finalized-image B, fsynced reader genesis and the holder’s independent consume, with both request nonces unspent.

## 7. Round D scope

The §4 sentence binds Round D. Pin the native source and starting cursor, holder launch profile, joined identity, tracing mode, entry/event links, first post-launch successor, applicable barriers and deadlines. Match actual observations on the live handle. Keep the successor’s release under its own registration. The holder gate precedes B. A23’s service gate still starts from the qualified checkpoint.

## 8. Round B-2 scope

Validate the native holder-launch prefix before passing the resulting B and genesis originals to existing checkpoint replay. A native stop causes **no reducer transition**, including no `clean` self-loop. The checkpoint validator still requires the pair. `_ingest`, `check_ack`, `check_context`, `_at_stop`, `ARROWS`, `_pair` and `request` need no A24 change. `prep_types.py:426–430,463–478,521–526,559–592,645–682,777–831`.

**Positive vectors.** Replay join → three setup continuations → finalized event and its resume. Exercise both event → paired zero exit → exit-targeted resume → successor and event → directly observed successor. Form B and replay genesis → independent holder consume on both. Assert exact native references, continuous cursors, §E genesis at sequence 1, empty workload and both nonces unspent.

**Refusal vectors.** Inject `is_error` and nonzero `rval` separately, a missing entry, wrong TID, an exit before event release, or a purported holder `exec_return` after launch completes. Attempt two releases under the event or exit registration, omit a delivered exit, present a cursor gap as absence, or claim completion on a failed or uncertain resume. Each fails at the offending cut.

Reject B/genesis on an unresolved prefix and checkpoint on reader genesis alone or a mismatched holder consume. Preserve both nonce spends for their own authenticated requests. Existing vectors start with genesis, requests, ordinary `held` intervals or derived arm/descriptor cases. `test_g4_protocol.py:115–133,154–160,252–263,598–618`.

## 9. Residual

No G4 image has been executed. Delivery of the post-event `execveat` syscall exit on the holder TID is unmeasured. Attempt 35 issued no build. Native source projections, function dispositions, frame bounds and both builds remain unverified. Round B-2 tests the two evidence orders, one-use release, B/genesis gate and nonce effects. Replay cannot establish live kernel delivery or fsync durability.

The checkout and bundle heads matched, the tree was clean, and all supplied lengths and digest prefixes matched. The three raw addenda matched their filed copies byte for byte. The two final-message copies in the attempt-35 log also matched.

## 10. Owner sentence

Approve or veto freezing one release of the holder’s delivered exit on its own fsynced, entry-linked native `exec_return`, with covered direct passage when undelivered and branch resolution before B and genesis, while preserving the event’s single release, independent holder checkpoint consume, service and client rules, §E wire forms and each nonce’s sole spend at its authenticated request.
```text
ADDENDUM_A25_START
HEAD=186fcac81d255803f9e809e64f9200bddf5c9b07
quotes_checked=182
files_written=0
ADDENDUM_A25_END
```

# B4 W3 · G4 reader binding · addendum 24 filing note (parent)

Addendum 24 (round A-25) was filed at chain 91 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 2, anchors_checked=96) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-23T18:39:29Z–18:45:48Z (`E/b4-w3-g4-bind-addendum-24-review-r1.log`, SHA-256 `cfaf077a9d552d64975eb63fe1659036d734a8dd31f6223ea79aa966f5919121`), on the author’s final message `E/b4-w3-g4-bind-addendum-24-raw.md` (160 lines, SHA-256 `77bfa4482bf1948f198ebac0e7e75a5e6781b1045cb466aacc543c860c1ec54a`), copied by program from the echo copy of `E/b4-w3-g4-bind-addendum-24-attempt2.log:1698–1858`, which is identical to the stream copy at `:1535–1695` (the stream carries one blank line between the owner sentence and the status fence; the program dropped it and the echo copy’s trailing blank lines) (authored read-only by `codex gpt-6.2-astra`, attempt 2, 63,015 tokens, quotes_checked=182, files_written=0, 2026-12-23T18:28:41Z–18:32:05Z; attempt 1 (2026-12-23T18:26:41Z–18:27:44Z, 53,856 tokens) stopped on an error in the parent’s task — it quoted the attempt-35 echo copy as `:5313–5330` where the byte-identical copy is `:5313–5332` — and wrote nothing; its task, pre-hashes, cites and log are preserved as `E/b4-w3-g4-bind-addendum-24-task-attempt1.md`, `E/b4-w3-g4-bind-addendum-24-pre-hashes-attempt1.txt`, `E/b4-w3-g4-bind-addendum-24-task-attempt1-cites.txt` and `E/b4-w3-g4-bind-addendum-24-attempt1.log`; the corrected task is `E/b4-w3-g4-bind-addendum-24-task.md`, SHA-256 `2d51b63faa2fe89d7c3e93f355b5499c197a3ae7ec665b1dc9bfa575a2d2ae1a`). The copy filed below is byte-identical to that file, status block included. There is no re-wrapped file form: ten lines exceed the 400-character limit — raw lines 7 (407), 48 (427), 59 (405), 69 (403), 73 (414), 75 (423), 77 (433), 125 (421), 133 (404) and 137 (424) — all prose, none a table row and none an insertion line; the text is filed as reviewed. The cause was Round C attempt 35 (`E/b4-w3-g4-impl-c-attempt35-blocked.log:5291–5310`): after the reader releases the holder’s own verified `PTRACE_EVENT_EXEC` (addendum 7 r3’s image-finalization step, `g4-bind-design-record.md:397` at HEAD `186fcac8`), J2’s `clean_exec` waits once more and, on a syscall exit, records `exec_return` and issues a second continuation (`reader.c:2124–2131`) that no filed rule authorized for the holder TID — the third TID of the same kernel stop family after the designated client (addendum 22) and the custody service (addendum 23). Review dispositions. SHOULD-1 (the direct-passage successor is a forward reference) recorded, not substituted: no filed sentence registers the holder’s first post-launch observation (the native holder rows `g4-bind-design-record.md:404–406` at HEAD `186fcac8` are holder-side), so §4’s “independently registered first post-launch observation” and the §D note’s “registered successor” are satisfied only by the Round D sentence of §7 filed in this same change, which pins the first post-launch successor; the reviewer rated this SHOULD because that sentence binds Round D, and the parent filed the reviewed text unchanged rather than substitute its own wording in two places — the Round D task must register the successor on the holder’s joined handle before the direct branch is implemented, and the Round C task carries the same instruction. SHOULD-2 (the §D insertion order) recorded: the note is filed at its reviewed anchor, directly below addendum 23’s §D paragraph and above addendum 20’s, because it extends the first-post-exec-wait discussion and self-declares “Before reader genesis”; the chronological placement before the addendum 18 note at `protocol.md:151` at HEAD `186fcac8` that the reviewer mentioned was not applied (flagged only, called defensible). BR-1 recorded that the gap is real (`g4-bind-design-record.md:395` enumerates the initial release plus three pre-exec setup stops, `:397` finalizes the image, `:398` forms B and genesis, the r3 verdicts `:2187–2189` scope that enumeration, `g4-bind-design.md:63` forms B only after the exec stop), that the J2 qualification is right (`reader.c:57` creates the launcher helper, `clean_exec` runs on the followed child, `:2110` replaces the registration digest, `:2176–2177` compare against `m->holder_image`, `:2102` records `exec_entry` into `&m->exec_ref`, `:2124` resumes the event, `:2125` waits, `:2127–2131` conditionally record `exec_return` and issue the second `subject_resume`) and that under ptrace(2) execve delivers entry, `PTRACE_EVENT_EXEC` and syscall exit before the new image’s first instruction, with live delivery on this TID unmeasured. BR-2 recorded that decision 1 is a meaning amendment naming both changed meanings (A7 r3’s holder-birth cut set, the B/genesis precondition) and all it preserves, that decision 2 is consistent with `protocol.md:138` (the genesis-plus-consume pair is post-release; no filed sentence contradicted) and that decision 3 is a clarification (`g4-bind-design-record.md:390–398`, `protocol.md:210`, `g4-bind-design.md:176`), with the owner sentence accurate. BR-3 recorded that `tree.exec,exit,322,null` with null `fd_slot`/`metadata` matches addendum 22’s row (`:4688`) and addendum 23’s row (`:4858`) and the null-descriptor rule (`g4-bind-design.md:168`), that the exit sample carries only `is_error`/`rval` (`reader.c:196–215`) so linking through `&m->exec_ref` to the entry recorded at `:2102` resolves syscall 322, and that the native `exec_return` plus `resume` matches addendum 19’s continuation form (`:4204`) and `protocol.md:210`. BR-4 recorded that the branch is decidable from positive native-stream continuity (event resume to the successor with no gap or intervening stop) and validated by the Round B-2 native-prefix validator, not the reducer, and that keeping that wait pending is consistent with per-stop ownership. BR-5 recorded that the holder supplies nothing at this cut, that `_at_stop` requires an active nonce (`prep_types.py:673–674`) which the pre-genesis holder has none of, and that addendum 22’s client consume (`protocol.md:216`) and addendum 23’s service rule (`:218`) at HEAD `186fcac8` are untouched. BR-6 recorded that every projected step is an existing J2 function, that `bootstrap_step`’s post-exec guard (`reader.c:1586–1592`) routes the continuation through `subject_resume`, that the fsync is a projection settled like addendum 23’s (`:4918`), and that “one initial release and three setup continuations” matches `g4-bind-design-record.md:395`. BR-7 recorded all four anchors exact, the insertions quoted verbatim, no wire key, tag, reason, channel or `_Static_assert` change and no contradiction with the cited lines. BR-8 recorded that `transition` admits only `checkpoint` in the clean phase (`prep_types.py:777`), that there is no `clean` self-loop, that the native holder-launch prefix is validated by the Round B-2 validator before the resulting B and genesis originals reach the existing checkpoint replay, that the positive and refusal vectors cover both orders and that the existing vectors (`test_g4_protocol.py:115–133`, `:154–160`, `:252–263`, `:598–618`) do not change. BR-9 recorded the residual as complete, no insertion line over the limit and the owner sentence accurate. BR-10 recorded that no smaller option satisfies the clause: `PTRACE_CONT` at the event would suppress the exit with no filed stop restoring syscall tracing before the first required observation (`reader.c:781` fixes `PTRACE_SYSCALL` for `trace_step`), `g4-bind-design-record.md:395` enumerates only pre-exec stops, generalizing addendum 23 to both births needs per-birth preconditions and successors, refusing a delivered exit blocks the holder launch on a delivering kernel, and folding the exit into the B/genesis precondition without a cut leaves it with no registered authority. Decisions 1–2 are meaning amendments filed under the owner’s standing directive, reversible by veto; §10’s owner sentence is the change-control instrument. The parent applied the reviewed text: the record section was inserted after the addendum 23 section (after its Change control line `:884` at HEAD `186fcac8`, before the blank `:885`), verbatim with the “> ” insertion markers removed and its “review pending” line included, this note being the disposition it announces; `protocol.md` gains the §D paragraph after `:155` and its blank `:156` and the §E paragraph after `:218` and its blank `:219` (440 → 444 lines; the milestone table at `:136–140`, the §I row table from `:171`, the service-launch note at `:153` and addendum 23’s notes at `:155` and `:218` are unrevised); `g4-bind-design.md` gains the paragraph after `:184` and its blank `:185` (376 → 378 lines). The Round D sentence (§4 and §5) and the Round B-2 sentence (§5) bind those tasks when they are written. The Round C task edit (§6 consequence, the PROJECTIONS/DELTA statement, the task rules above and the re-pinned line numbers) is applied with the task re-pin. Line numbers at HEAD `186fcac8` are cited as such; after this filing every record line from `:886` through `:4961` shifts by 12 (the section), every design line from `:186` by 2, every protocol line from `:157` through `:219` by 2 and every protocol line from `:220` by 4; the copy filed below shifts accordingly.

# B4 W3 · G4 reader binding · Addendum 25 (round A-26) · Registration of the holder’s first post-launch successor · as filed (E/b4-w3-g4-bind-addendum-25-r2.md)

# B4 W3 · G4 reader binding · Addendum 25 (round A-26) · Registration of the holder’s first post-launch successor

## 1. Gap confirmed

At chain 92, A24 requires Round C to match the first actual non-exit holder wait before forming B. It assigns the successor pin to Round D, and its filing note requires that registration before C implements the branch.
D can specify an expectation from source, but its live match requires the observer C supplies. No filed holder registration identifies the expected syscall. `record.md:5047,5049,5109,5140`.

The holder stops occur in this order on the joined TID:

1. **`PTRACE_EVENT_EXEC`.** Verify former TID, unchanged start, payload stat and digest, and zero open slots. Finalize the registered image. The durable `exec_event` authorizes one event-targeted `trace_step`. The successful native `resume` identifies the start of the branch. `record.md:396–397,5035`, `reader.c:2108–2125`.
2. **Paired `execveat` exit, if delivered.** Resolve syscall 322 from the checked `exec_entry` across the event. Require `is_error=0` and `rval=0`. Its fsynced, entry-linked `exec_return` authorizes one exit-targeted `PTRACE_SYSCALL`. Only recorded success resolves this branch. `record.md:5039–5045`, `reader.c:2102,2127–2130`.
3. **First new-image syscall entry on successful startup.** The expected stop is `clock_gettime(CLOCK_MONOTONIC, …)`. On direct passage it is the first wait after the event resume. On delivery it follows the exit resume. A24 retains the successor for its own handling. At chain 92 no holder rule identifies or authorizes release of this entry. `record.md:5047–5053,5109`.
4. **First filed work as holder.** The holder derives its own executable digest, compares registration, reproduces B and durably consumes the exact reader genesis. Those are holder operations after publication. Genesis is a reader journal write and supplies no ptrace authority. `record.md:398,404–406,5053`, `design.md:63,81`, `protocol.md:138,175`.

The J2 mapping is to the followed payload. `reader_create_helper` creates its launcher helper. `clean_exec` follows birth and helper completion, waits and samples at `:2125`, conditionally records and releases the exit, then returns with `first` pending at `:2133`. On delivery, `:2130` obtains another wait whose syscall operation still needs sampling. `reader.c:57,2124–2133,2176–2177,2273,2361`.

`_start` calls `main` before its own exit syscall. `main` first calls `start_principal`. Argument checking and the auxv scan precede `take_clock`. With valid startup arguments and nonzero `AT_CLKTCK`, the first of its four clock reads passes `CLOCK_MONOTONIC` to `clock_word`. `K2` issues the raw syscall through `kernel_at`. `holder.c:39,52–61,84,233–235,303–306,330–338,4015–4023,7178–7185`.

The boot-ID read and `getpid` follow that call. Missing or zero `AT_CLKTCK` short-circuits the clock read and startup fails. The source therefore determines a successful-path expectation for this image. It cannot certify which wait occurred. `holder.c:439–465,4023–4037,7183–7185`.

The filed kernel rule places `PTRACE_EVENT_EXEC` inside successful exec. Under `PTRACE_SYSCALL`, the ordinary exec syscall-exit stop follows the event before the new image executes its first instruction.
If delivered in that order, the direct branch is unused. J2’s conditional accepts both orders. Neither J2 source nor the holder source measures delivery on this TID. `reader.c:781,2124–2133`, `record.md:5140`.

The precedents have different successors. The service reaches its registered LV01 **creator** entry, evidenced by the native `clone_entry` and released under A20 outside §E.
The client reaches its own registered close-entry if scheduled, or must establish continuous coverage through P:71. The client does not create itself. `record.md:4688,4714–4716,4878`, `protocol.md:159,163,214`, `design.md:174,178,184`.

## 2. Options evaluated

The two halves of the table use the same option numbers. “Entry” means the pinned holder’s monotonic clock entry specified in §4.

| Option | Registration record and form | Who writes it, when | What Round C matches |
|---|---|---|---|
| i. File the source expectation | §4 native launch-profile row, with identity references to join and exec | Design author specifies it. Parent files after review, before C. | First actual native `stop` and preceding successful event `resume` against the row |
| ii. Leave a slot | New externally fillable profile slot containing expectation and release | C implements the slot. D writes values later, before use. | Same two originals, only when a trusted slot is populated |
| iii. Register the observation | Copy the first wait into the expected tuple | Reader writes both sides after the wait | The native `stop` against a copy of itself |
| iv. Refuse direct passage | No C registration. D would later supply the missing row. | D after C, requiring later C implementation or a slot | Nothing on the direct branch. C retains the actual wait. |
| v. Run D first | Proposed live registration, or a prospective source row | D before C | Live version lacks the reader original. A source row could later be matched as in i. |

| Option | Successor’s release authority | Live run if actual wait differs | New surface | Verdict |
|---|---|---|---|---|
| i | Fsynced matched entry, once under its own §4 rule and D’s per-run checks | Refuse at first discrepancy under §4 | One normative native row and comparison | Adopt as a meaning amendment |
| ii | Populated slot must independently specify one release | Refuse mismatch. While empty, refuse unregistered successor and keep it pending. | Mutable input, validation and later C artifact update | Empty-slot refusal is filed. A data-only D edit and implementing C before the pin amend the filed rounds. Reject. |
| iii | No independent authority for this stop | Any observed syscall would match its own copy | Weaker comparison and effectively open release authority | Reject as a meaning amendment to A24 §4 |
| iv | None until later registration | Refuse even a correct direct wait | Removes a required C branch | A24 §4 permits refusal of an unregistered successor. Unconditional refusal after registration would amend `protocol.md:157`. Reject. |
| v | Live version has none. Source version needs the same stop-specific rule as i. | Live version cannot compare. Source version must refuse mismatch. | Earlier observer or reassigned design work | D cannot observe before C. A source-only D pass changes authorship and sequencing without adding evidence. Reject. |

## 3. Decisions

1. **Meaning amendment to A24 §4 and §7.** Give “independently registered” a prospective, image-specific referent. Filing §4 registers the expectation and release rule. D binds and verifies their live instance. This supersedes the requirement for a D-authored successor before C implementation. `record.md:5047,5049,5057,5109,5140`.
2. **Meaning amendment to successor release.** Give the matched clock entry one reader-native release on its own fsynced original after genesis publication. Waiting for holder consumption at this entry would prevent the holder from executing that consumption. The change specifies the successor handling left open by A24. `record.md:4994,5045,5047,5053,5109`.
3. **A7 and checkpoint clarification.** This specializes A7’s effective holder-birth sequence as amended by A24. The initial release, three setup continuations, image finalization, conditional exit and alternative B/genesis gates keep their order. The clock entry is a separate pending stop. Its release is outside the launch-completion test. `record.md:394–398,2199–2201,5028–5029,5053`.
4. **Scope clarification.** File the D sentence under per-stop registration and release, and the B-2 sentence under native-prefix replay before checkpoint validation. The service and client retain their own registrations. `record.md:4006,4193–4194,4687–4688,4878,5109,5113–5115`.

## 4. Successor registration

The following row is the registration of record. It lives in this filed section, referenced from protocol §D and the design. Its operands are references to independently established originals.
Filing fixes the comparison before Round C. The reader resolves run-specific identity from the durable join and verified exec before inspecting the successor. No future PID, digest or absolute cursor offset is predicted.

| Registered item | Required value |
|---|---|
| Subject | Holder leader TID and live handle from the two-half join, with the same boot, namespace, TGID and start ticks |
| Image | Verified post-exec payload stat and digest from the event and finalized registration. Retain launcher digest in the join. |
| Kind and operands | Actual syscall-entry wait, event zero, `PTRACE_SYSCALL_INFO_ENTRY`, pinned x86-64 `__NR_clock_gettime` (228), argument zero `CLOCK_MONOTONIC`. No descriptor operand or slot sample. |
| Source position | First actual holder wait on the continuing enrolled native source after the successful event-targeted resume on direct passage, or after the successful exit-targeted resume on delivery |
| Release | One `PTRACE_SYSCALL` of this pending entry targeting its own fsynced native `stop`, after durable genesis publication and the per-run release checks |

Require A24’s preconditions, including checked entry, finalized zero-slot exec, joined live holder handle and successful event continuation. Bind the native source, cursor predecessor and tracing mode from the launch prefix.
Verify actual source identity, sequence, byte length, previous digest and unchanged loss count through the wait. A source-code line identifies the expectation. Only the reader original supplies the actual native position.

**Direct passage.** Retain the event-targeted resume and sample the first actual wait in place. Check raw status, operation, syscall and clock ID, live handle, TID, tracer, pinned task and executable.
Close applicable reads. Append and fsync the native `stop` with its actual evidence, time, position and link to the resume. A continuous matching pair proves direct passage. Keep this same wait pending.

**B and genesis.** On delivery, A24’s successful recorded exit release qualifies formation of B. On direct passage, the durable match qualifies it. Form B from the finalized holder birth and registered originals, then fsync the reader’s `prep.arm` genesis file and directory. Assign an omitted exit no original, result, resume or cursor position. `record.md:5045–5053`, `protocol.md:138,157,175`.

**Release.** On either path, D’s per-run registration supplies the applicable native source, barriers and deadline for the filed entry release.
After publication, recheck the exact pending stop, durable target, live join, tracer, cursor, deadline and loss veto. The tracer may issue one `subject_resume` targeting the matched entry. Record actual TID, request, time, return and errno. Advance only on recorded success.

The event resume, exit resume and genesis proof cannot be reused to release the entry. Its release grants no authority over the clock return or later startup stops. Those remain subject to D’s registered traversal.
The running holder independently hashes its executable, checks registration, reproduces B and durably consumes the fresh challenge against the exact LF-inclusive genesis proof. Only the pair qualifies checkpoint.

**Refusal.** A fully observed different kind, syscall, clock ID, TID, handle or image fails the registered comparison with `packet_binding`. An absent registration, missing wait or link, gap, or unprovable first position fails with `reader_coverage_required`.
These apply existing reasons to A24’s “unregistered successor,” wrong-handle and coverage refusals. `record.md:405–406,5051`, `protocol.md:138`.

Preserve the actual prefix and pending stop. Never scan forward to a later matching clock call. Detected loss or an uncertain release latches inspection. A failed or uncertain continuation cannot be retried. Withhold direct-branch B and genesis on failed match. If genesis already exists on the delivered path, preserve it and withhold checkpoint. `record.md:5051–5053`, `protocol.md:165`.

**Binding Round D sentence**

> Bind the filed clock-entry registration to the live holder join, finalized payload, native source, tracing mode, barriers and deadline, verify the first actual wait in the observed order, and permit one entry-targeted continuation only on its own matched, fsynced native stop after durable genesis publication.

## 5. Insertions

`record.md:896–898`, after the Addendum 24 change-control paragraph and blank line 897, before “What acceptance does not change”.

> ## Addendum 25 · Registration of the holder’s first post-launch successor (round A-26)
>
> **Cause.** Attempt 36 stopped before editing. A24 required C to match a successor that D was to register using observations from C.
>
> **Authoring.** Read-only design against chain 92, `493adf244a5ba625999d97dd4ec94290539d12d8`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** Register the pinned holder’s first `clock_gettime(CLOCK_MONOTONIC, …)` entry under addendum 25 §4. C matches the native wait against this filed expectation. D verifies the live instance and its separate one-use release.
>
> **Change control.** This amends A24 §4’s successor registration and §7’s assignment to D. The A24 branch gates, event and exit releases, A7 setup order and independent checkpoint pair retain their filed meanings. Owner veto stops Round C and reopens this decision.

`protocol.md:157–159`, §D after blank line 158, extending A24’s pre-genesis holder paragraph.

> Addendum 25 §4 registers the pinned holder’s first monotonic `clock_gettime` entry before Round C. On direct passage, match the first actual wait on the joined handle to that registration and retain its fsynced native stop before forming B. Keep the entry pending through genesis publication. Round D verifies the live instance and its separate release.

`protocol.md:222–224`, §E after blank line 223, extending A24’s holder-native evidence paragraph before “Stop ACK”.

> The registered holder clock entry and its entry-targeted continuation occupy only the reader’s native stream. Its matched, fsynced stop authorizes one continuation after durable genesis publication and the registered release checks. The entry takes no §E position, stop ACK or holder consume.

`design.md:186–187`, after blank line 187, extending A24’s holder launch paragraph.

> Match the first post-launch holder wait to the source-derived clock-entry registration in addendum 25 §4 on the joined handle and finalized image. Direct passage requires the continuous event-resume and entry originals. Release the pending entry once on its own durable original after publishing genesis. The holder then performs its independent checkpoint work under the registered traversal.

Round D task, per-stop registration and release, per §3 decision 4.

> Bind the filed clock-entry registration to the live holder join, finalized payload, native source, tracing mode, barriers and deadline, verify the first actual wait in the observed order, and permit one entry-targeted continuation only on its own matched, fsynced native stop after durable genesis publication.

Round B-2 task, native-prefix replay and checkpoint vectors, per §3 decision 4.

> Replay both holder post-exec orders through B, durable genesis and independent consume, retain the matched first clock entry pending on direct passage, and prove refusal at the first wrong or missing wait, broken native link or unauthorized release with both request nonces unspent.

## 6. Round C consequence

Project §4’s fixed predicate into `reader.c` using the existing join and finalized image registration. No runtime table, writable registration slot or new input channel is needed. `wait_stop` and `reader_syscall` supply the direct wait at `reader.c:2125`. `:2133` returns it pending. Preserve its per-TID stop and durable reference through B and genesis, without a second wait or intermediate resume.

On match, use the native `stop` form and design-required fsync. On refusal, record the actual sampled stop and failed comparison through the native evidence and refusal path, preserving the last durable position if sampling or append fails.
A missing wait has no stop bytes to append. Keep any received wait pending. An absent registration refuses direct admission. Never append a fictitious `exec_return`, successful match or resume.

Use post-exec `subject_resume` for the separate authorized continuation. `bootstrap_step` guards against use on the exec’d child. The checked syscall number is an observation of the holder’s existing request.
No new key, issued syscall, refusal reason, channel, §E tag or `_Static_assert` enters projected `reader.c`, `holder.c`, `PROJECTIONS.md` or `DELTA.md`. `reader.c:717–733,781,1586–1592,1635,2073,2129–2130`.

Statement for both `PROJECTIONS.md` and `DELTA.md`:

> Show the joined holder, three setup continuations, finalized zero-slot exec and successful event resume. Show either the paired exit and its own release or the continuous match to the first registered clock entry. Identify the actual native cursors, checked closes, B/genesis gate, pending entry, separate one-use release and independent holder consume, with both request nonces unspent.

## 7. Round D scope

The §4 sentence binds D. Pin per-run identity from the actual join and exec, source and starting cursor, entry/event links, traversal, barriers and deadlines. Verify the first wait and its own release against the filed rule.
A different first syscall requires refusal, even if it occurs on the right image. D cannot redefine the expectation from that observation. The qualified checkpoint still precedes service enrollment.

## 8. Round B-2 scope

Extend the native-prefix validator ahead of checkpoint replay. No reducer transition changes and no `clean` self-loop is added. `_ingest`, `check_ack`, `check_context`, `_at_stop`, `ARROWS`, `_pair`, the checkpoint validator and `request` retain their contracts. `prep_types.py:426–430,463–478,521–526,559–592,645–682,700–733,777–794,813–831`, `record.md:5113–5119`.

- **Direct positive.** Replay join and setup → verified event and resume → first monotonic clock entry retained and matched → B and fsynced genesis. Assert the entry remains pending across publication, receives one separately targeted release, and the independent genesis consume qualifies checkpoint.
- **Delivered positive.** Replay event resume → paired zero exit → fsynced `exec_return` → successful exit-targeted resume. That success qualifies B. Check the subsequent clock entry and its distinct release, durable genesis before that release and the independent consume. Verify native references, genesis at §E sequence 1, empty workload and unspent nonces in both orders.
- **Refusals.** Present `getpid` first and the correct clock second. Refuse at `getpid`. Also substitute the clock ID, handle, TID or image, remove registration or a source link, introduce loss, reuse the event target, release before publication, or submit reader genesis alone.
  Assert the reason, retained prefix and absence of new spend. Existing fixtures do not exercise this gate. `test_g4_protocol.py:115–133,154–160,252–263,598–618`.

## 9. Residual

No G4 image has been executed. Attempt 36 issued no build. Delivery of the `execveat` exit on the holder TID, the actual successor, live handle continuity and fsync durability remain unmeasured.
D owns verification of the actual order and registered release. B-2 tests evidence, ordering and refusal by replay. Native projection conformance, function dispositions, frame bounds and both builds remain unverified.

Checkout and bundle matched chain 92, and the worktree was clean. Input lengths and digest prefixes matched. The A23 and A24 raw texts matched their filed copies byte for byte, as did the two attempt-36 final-message copies.

## 10. Owner sentence

Approve or veto filing the pinned holder’s first monotonic clock entry as C’s independent successor expectation, with D verifying the live match and one release on its own fsynced stop after genesis publication, while preserving A7 setup, A24’s two B/genesis gates, the holder’s independent checkpoint consume, service and client release rules, §E forms and authenticated request spends.

```text
ADDENDUM_A26_START
HEAD=493adf244a5ba625999d97dd4ec94290539d12d8
quotes_checked=156
files_written=0
ADDENDUM_A26_END
```

# B4 W3 · G4 reader binding · addendum 25 filing note (parent)

Addendum 25 (round A-26) was filed at chain 93 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 1, anchors_checked=96) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-23T19:43:30Z–19:49:51Z (`E/b4-w3-g4-bind-addendum-25-review-r1.log`, SHA-256 `893d5dd245f4962d75768cc3ae01d6dfb79ebf71b0980f3dc4313836cd77430c`), on the reviewed text `E/b4-w3-g4-bind-addendum-25-r2.md` (171 lines, SHA-256 `f688fa184b93dd8f068df17603b5ef15b8a30e4a9db7eca84ecc4f8aec71920b`). That text is the author’s form-only re-wrap r2 of its own final message `E/b4-w3-g4-bind-addendum-25-raw.md` (157 lines, SHA-256 `09608f54e5a9ef6ee31fe6441ab73d6c92f72c354e318a6d7aeb62680a10e99d`; copied by program from the last `codex` block of `E/b4-w3-g4-bind-addendum-25-attempt2.log`, the echo copy `:2330–2486`, identical to the stream copy at `:2171–2327`; `E/extract-raw-a26.py`). The raw had fourteen lines over the 400-character form limit — raw lines 5 (408), 20 (413), 22 (409), 53 (413), 63 (446), 65 (403), 69 (418), 71 (427), 73 (404), 121 (434), 123 (415), 131 (423), 139 (439) and 143 (412), all prose — so the same author re-wrapped only those lines read-only (`E/b4-w3-g4-bind-addendum-25-r2.log`, session `01a2a464-ae13-7581-90d9-26f266ec8fe7`, 14,838 tokens, quotes_checked=14, files_written=0, 2026-12-23T19:33:10Z–19:34:30Z) and the parent spliced its fourteen `L<N>:` replacement blocks by program (`E/splice-a26-r2.py`, `E/b4-w3-g4-bind-addendum-25-r2.diff`, SHA-256 `2239be731a651817b9549bf2d07fd299124bfc63d39bcba14748dd94a82d183b`), verifying whitespace-token identity of every replaced line against the raw before writing (re-verified at this filing); no other line changed and the longest r2 line is exactly 400 (`:128`). The raw was authored read-only by `codex gpt-6.2-astra`, attempt 2, 70,513 tokens, quotes_checked=156, files_written=0, 2026-12-23T19:27:21Z–19:30:25Z; attempt 1 (2026-12-23T19:23:42Z–19:24:37Z, 53,902 tokens) stopped on an error in the parent’s task — the task named `getpid` (`holder.c:4037`) as the holder’s first post-launch kernel request where the source issues `clock_gettime(CLOCK_MONOTONIC)` first (`holder.c:4023`→`:303–306`) — and wrote nothing; its task, pre-hashes and log are preserved as `E/b4-w3-g4-bind-addendum-25-task-attempt1.md`, `E/b4-w3-g4-bind-addendum-25-pre-hashes-attempt1.txt` and `E/b4-w3-g4-bind-addendum-25-attempt1.log`; the corrected task is `E/b4-w3-g4-bind-addendum-25-task.md`, SHA-256 `7f7c6c06d55ccd0b2070d93ce2d9b0afe73d4a2db0a32aaac5954e84c89cd47e`). The copy filed below is byte-identical to the r2 file, status block included (the §5 insertions carry none of it). The cause was Round C attempt 36 (`E/b4-w3-g4-impl-c-attempt36-blocked.log:5487–5504`): A24 §4 required C to match “the independently registered first post-launch holder observation” while A24 §7 assigned that registration to Round D, which was to use C’s own observations — no filed sentence named the expected syscall. Review dispositions. SHOULD-1 (§6 omits the delivered-path sampling) recorded, not substituted: on the delivered path the clock entry is the unsampled wait obtained at `reader.c:2130` after the exit-targeted resume at `:2129`, and §6 projects only the direct-path sample at `:2125`; the reviewer rated this SHOULD because §4’s “Kind and operands” and §1’s own flag make the step inferable and no false sentence is filed. The parent filed the reviewed text unchanged, and the Round C task re-pin carries the reviewer’s sentence verbatim as a binding step: “On the delivered path, sample the wait obtained at `reader.c:2130` with `reader_syscall` before matching §4’s clock-entry predicate.” BR-1 recorded that the gap is real (`g4-bind-design-record.md:5047` matches “the independently registered first post-launch observation”, `:5109` and `protocol.md:157` assign that registration to Round D, A24 row 7 at `:4994` retains without registering, A7 r3 at `:394–398` and the §E exit paragraph at `protocol.md:222` register no successor), that the derivation is right (`_start` at `holder.c:233–235`, `main` at `:7178,7183`, `start_principal` at `:4015`, the auxv scan at `:4019–4022`, `take_clock` at `:4023`, `clock_word` at `:303–306` issuing `K2(clock_gettime,…)`, then `boot_id` at `:4026` and `getpid` at `:4037`; no literal `K*` or `kernel_at(` between `:4016` and `:4036`), that the no-vDSO premise is right (`:39`, raw `syscall` at `:52–61`), that any other first stop is refused by §4’s `packet_binding` “different kind”, and that the delivery reading is right (`reader.c:781` fixes `PTRACE_SYSCALL` at the event release, so the delivered `execveat` exit precedes the new image’s first instruction; the direct branch fires only when that exit is undelivered; neither source measures delivery). BR-2 recorded that decision 1 is a meaning amendment to A24 §4/§7 whose Change control covers decisions 1 and 2 and preserves the branch gates, event and exit releases, A7 order and checkpoint pair, that decision 2’s reason is right (a holder stopped at the clock entry cannot execute its own genesis consume, which `protocol.md:138` requires; “outside the launch-completion test” matches A7 r3 “Resume once” at `:395,2199,2201`, which enumerates only the initial and three setup continuations) and that decisions 3–4 are clarifications supported by `:394–398,2199–2201,5028–5029` and A24’s own binding placement at `:5107–5119`. BR-3 recorded that the §4 table is implementable with existing J2 primitives (`wait_stop` and `reader_syscall` at `:2125`, the pending return at `:2133`, the entry sample at `:196–215`, the native `stop` at `:1822`/`:1635`, `subject_resume` at `:717–733`/`:781`), that `__NR_clock_gettime` (228) and `CLOCK_MONOTONIC` are checkable, that “no descriptor operand or slot sample” matches `g4-bind-design.md:168`, that the refusal mapping is consistent with `protocol.md:138,165` and A24 `:5051`, and that “never scan forward” with the pinned first actual wait prevents matching the fourth read. BR-4 recorded that on delivery A24 records `exec_return` at `:2128` and the `:2130` wait is unsampled (SHOULD-1), and that the delivered clock entry does receive the post-genesis release, consistent with A24 `:5053`. BR-5 recorded that every §6 step is an existing J2 function, that `bootstrap_step` refuses the exec’d child (`m->exec.event != 0`), that the fsync is the projected design-required fsync settled by A24 `:5097–5099`, that no new key or reason is introduced, and that the PROJECTIONS/DELTA statement is consistent with `protocol.md:210–222`. BR-6 recorded all four anchors exact, the insertions quoted verbatim, no wire key, tag, reason, channel or `_Static_assert` change, that §D’s “keep pending through genesis” contradicts neither A24 `:157` (which resolves the exit, a different stop) nor A23 `:155`, and that §E’s “no §E position, stop ACK or holder consume” agrees with `:222–224`. BR-7 recorded that `transition` (`prep_types.py:777`) admits only `checkpoint` in the clean phase with no self-loop, that `_pair` (`:645–682`) requires genesis and consume, that `_at_stop` (`:700–733`) requires an active nonce so native stops bypass the reducer, that the native-prefix validator is a non-transition validation ahead of checkpoint replay (as A24 `:5113–5119` established), that the §8 vectors are complete and that the existing fixtures (`test_g4_protocol.py:115–133,154–160,252–263,598–618`) do not exercise this gate. BR-8 recorded that §7 is consistent with the amended A24 §7 (`:5109`) and `g4-bind-design.md:81` (no future-PID prediction), that “different first syscall → refusal” is the source-derived expectation enforced by D binding and that §3 decision 4’s placement matches the record headings at `:5107–5119`. BR-9 recorded the residual as complete, all fourteen raw→r2 pairs token-identical, no r2 line over the limit and the owner sentence accurate. BR-10 recorded that no smaller option satisfies the clause: `PTRACE_CONT` at the event is wrong because the clock entry and later startup stops need `PTRACE_SYSCALL` (`reader.c:781`; A24 already rejected it), the slot rejection inverts C-before-D sequencing, unconditional refusal blocks the holder launch on a non-delivering kernel, and folding the entry into B/genesis without a registration leaves it no release authority. Decisions 1–2 are meaning amendments filed under the owner’s standing directive, reversible by veto; §10’s owner sentence is the change-control instrument. The parent applied the reviewed text: the record section was inserted after the addendum 24 section (after its Change control line `:896` at HEAD `493adf24`, before the blank `:897`), verbatim with the “> ” insertion markers removed and its “review pending” line included, this note being the disposition it announces; `protocol.md` gains the §D paragraph after `:157` and its blank `:158` and the §E paragraph after `:222` and its blank `:223` (444 → 448 lines; the milestone table at `:136–140`, the §I row table from `:171`, the service-launch note at `:153` and addendum 24’s notes at `:157` and `:222` are unrevised); `g4-bind-design.md` gains the paragraph after `:186` and its blank `:187` (378 → 380 lines). The Round D sentence (§4 and §5) and the Round B-2 sentence (§5) bind those tasks when they are written. The Round C task edit (§6 consequence, §8 vectors, the SHOULD-1 delivered-path sampling step, the task rules above and the re-pinned line numbers) is applied with the task re-pin. Line numbers at HEAD `493adf24` are cited as such; after this filing every record line from `:898` through `:5140` shifts by 12 (the section), every protocol line from `:159` through `:223` by 2 and every protocol line from `:224` by 4, every design line from `:188` by 2; the copy filed below is new.

# B4 W3 · G4 reader binding · Addendum 26 (round A-27) · Durability of the holder’s genesis consume · as filed (E/b4-w3-g4-bind-addendum-26-r3.md)

# B4 W3 · G4 reader binding · Addendum 26 (round A-27) · Durability of the holder’s genesis consume

## 1. Gap confirmed

At chain 94, no filed G4 original establishes that the holder’s genesis `consume` reached successful fsync. The pair requires two durable originals. Its second member targets the LF-inclusive reader **genesis** at sequence 1. At sequence 2 there is no §E `held`, so `loss.pending` is null. `protocol.md:138,157,177–179,183,226`.

The surviving reader’s observations, in order of increasing evidence, are these:

1. **No consume.** Genesis is the only complete original. Attempt 9 places reader-authored `holder-death` at sequence 2 targeting genesis. The checkpoint remains `clean`. `record.md:3011`, `protocol.md:138,245`.
2. **Torn consume.** Preserve the suffix beyond coverage. It occupies no complete sequence. With genesis still the only complete original, the same sequence-2 loss applies. `protocol.md:108,183`, `record.md:2757,3011`.
3. **Complete consume, no witness.** The same bytes can survive death before fsync or after its successful return. Attempt 9 cannot allocate sequence 2 again. The literal loss target is the consume, while
   the only filed checkpoint-pair path that ingests it also credits `checkpointed`. No filed genesis exception resolves this. `protocol.md:183`, `record.md:2757,2783,3011`, `prep_types.py:638–668,763–770`.
4. **Complete consume, witness in hand.** Before this amendment there is no such registered genesis witness. A8’s return names `H(held)` and requires the matching live stop. A10’s notice travels reader→holder. A11 confines
   `sync_proof` to the two seal cuts. Its item 7 describes the preceding `after` consume. The scope exclusion was explicit, the missing genesis qualification was an omission. `protocol.md:232–240`, `record.md:2763,2782`.

A7’s holder rows stop at B reproduction. A25 requires subsequent independent genesis consumption but registers no message, notice or proof after it. A8’s reader-owned `pre_release` belongs to `held → consume → resume`. A9
admits a controller frame only on actual complete, valid receipt. None assigns a genesis witness to the reader or an admission observation to the coordinator. `record.md:390–406,500–520,676–679`, `design.md:65,139,188`.

J2 does have a witness pattern. `consume_one_ack` separately resolves `arm` and `held`, records the challenge, publishes `consume_durable` with checked syncs and transmits the response. Its checks require the later receipt.
`held_entry` and `pre_release` bracket that exchange. These are projection precedents. J2 does not consume a G4 genesis. `holder.c:2773–2821,3079–3086,3125–3127,3141–3144,3173–3174,3193,6668–6677`, `reader.c:1299`.

The parent’s reducer reading holds with one line correction. The genesis comparison is at `prep_types.py:645–647`, the second `_ingest` at `:655`, and credit at `:665–670`. `_consume` checks target, challenge and interval. The held path additionally checks the ACK against the pending stop. Neither verifies genesis fsync. `:595–597,723–731`.

With `pending=None`, literal `loss.target=H(consume)` and `loss.target == state.tip` cannot both hold **with the checkpoint uncredited** on the filed path. L04 and L05 name the two surrounding cuts. The shutdown rule assigns duties but leaves this intermediate row unspecified. `prep_types.py:756–774`, `protocol.md:183,245,370–371`, `design.md:137,239`.

## 2. Options evaluated

The two tables share option numbers. **U** denotes the exact unconfirmed loss in §4. **W** denotes its witnessed counterpart. Both preserve the physical bytes, revoke rights and latch inspection. Options vi and vii decide survivor and admission ownership for option ii.

| Option | Witness and form | Who writes it, when | What admits the pair |
|---|---|---|---|
| i. Genesis return | A8-shaped datagram rebound to `seq=1`, `proof=H(genesis)`, matching consume time and digest | Holder sends after fsync and cutoff check | Reader authenticates while live and reopens both lines. Coordinator also needs evidence that the reader verified this particular return. |
| ii. Extend `sync_proof` | LF-inclusive consume plus `prefix,file,dir` targeting it | Holder appends the three stages immediately after consume under A11’s call and cutoff rules | Coordinator independently reopens both streams and validates the pair through `dir`. Reader applies the same local gate. |
| iii. Literal physical target | Complete LF-terminated consume alone | Holder writes sequence 2, possibly before fsync | Would require a new physical-only ingest path. Filed `_pair` credits as soon as its comparisons pass. The line supplies no later positive admission test. |
| iv. Reader fsync | Reader’s own sync result on reopen | Survivor would sync after death | Cannot attest the holder’s earlier return or cutoff. `record.md:2773`. |
| v. Both witnesses | Option i datagram plus option ii proof | Holder completes proof, then sends | Reader could verify the return and pair. Controller can already verify the proof independently. |
| vi. L02 twin | Same journal originals as ii | Holder writes while live. Controller alone writes `reader-death` | Controller reopens the cut under §4. A received frame proves only its actual contents. |
| vii. Admission ownership | Same journal originals as ii, registered checkpoint observation | Reader checks the local cut. Coordinator obtains its own originals | Round D coordinator invokes B-2 `checkpoint` once, after proof and all §D comparisons. |

| Option | Death without witness | Live run if holder dies after witness | New surface and verdict |
|---|---|---|---|
| i | U. A send or queued datagram cannot earn credit. | Verified live receipt plus reopen can retain checkpoint locally, loss at 3 targeting consume. Controller needs a registered reader observation. | New return cut and receipt evidence. Reject. A11’s coordinator objection applies here too. `record.md:2776–2778`. |
| ii | U, including partial proof at its actual positions | W, including recovery by the survivor from immutable originals | Three holder rows, qualified-target exception and proof-aware replay. Adopt as a meaning amendment. |
| iii | Proposed `clean` loss at 3 targeting consume, null pending, holder-death, other fields as U | No observation distinguishes the positive case. Either credit is unsound or successful work can never qualify. | Requires decoupled ingest even to withhold credit. Reject. A11 uses physical positions and a separately qualified target. |
| iv | U | A successful later sync still yields U. | Recovery write authority and different durability meaning. Reject. |
| v | U without journal proof | W on journal proof alone, or unnecessary loss of credit if both witnesses are mandatory | Adds the return, live receipt ordering and another failure cut to ii. Reject. |
| vi | Controller loss per §4, `clean` | Qualified pair retains `checkpointed` before the controller latches loss | Extend genesis recovery, preserve A9 controller ownership. Adopt. |
| vii | U on holder death | W with no continuation | Register an observation interval and assign the two checks. Adopt. No reader-authored claim substitutes for independent coordinator replay. |

## 3. Decisions

1. **Meaning amendment.** Extend A11 decision 1 to the holder’s `prep.arm` genesis consume. The complete terminal `dir` and its validated predecessors establish successful fsync and final cutoff check. Genesis itself retains its filed publication rule. `record.md:2782–2787,2791–2796`, `protocol.md:138,157,185`.
2. **Meaning amendment.** Assign live local validation to the native reader and checkpoint transition ownership to the independent Round D coordinator. Register the observation in §4 before the first request. Both request nonces remain unspent. `protocol.md:134,138,157–159`, `design.md:188`.
3. **Meaning amendment.** Extend the §E qualified-target exception to genesis and define affected-source coverage at this cut. Retain every attributable complete physical row. Only a proved consume advances the milestone. `protocol.md:108,183`, `record.md:2785,3011`, `prep_types.py:763–773`.
4. **Scope clarification and recovery amendment.** A9 still assigns L02 to the controller. A8’s L05 row for an outstanding `held` remains intact. Add genesis variants for the two survivors. A8’s return, barrier, and the registered-message set retain their filed forms and cuts. `record.md:503–511,666,676–679`, `protocol.md:228–245,368,370–371`.
5. **Meaning amendment to B-2.** Supersede A11 decision 6 and A25’s unchanged-checkpoint-validator statement only as to genesis-consume admission and loss replay. Place the binding D sentence under checkpoint observation and loss accounting, and the B-2 sentence under checkpoint-pair and loss replay. `record.md:2786–2787`, filed A25 `:145–152`, `prep_types.py:631–670,750–774`.

## 4. Genesis consume witness

Let `G` be the exact published reader genesis and `C` the holder consume targeting `H(G)`. Every line digest and length includes LF. Independently bind B, births, holder subject/TID and source, row, action, nonce, registered fresh challenge and consume interval. Require the existing §D manifest, baseline and genesis-cursor comparisons. The holder writes `C` once at global 2.

Apply filed A11 `:89–100` verbatim in form and call order to `C`. Global 3 `prefix` records the marker write, file fsync, directory fsync and pinned-prefix readback. Global 4 `file` records the prefix-row write and file fsync. Global 5 `dir` records the file-row write and directory fsync. Each row targets `H(C)` and extends the same registered holder source and per-TID sequence.

Check exact call arities, results, lengths, reconstructed prefix hash, identity, cursor links, ordered intervals and ends strictly before the registered cutoff. Require `dir` only after the final successful check. Its complete reopen terminates proof. Its own append requires no recursive fsync witness and supplies no time for its own completion. A partial sequence cannot qualify `C`.

Register observation from durable publication of `G` through the earliest applicable deadline, before service enrollment or the first §D request. During the registered native traversal the reader may revisit
the pinned read-only holder journal at its continuing cursor on bounded poll turns. Service separately authorized tracer waits throughout. Waiting for a stopped holder to produce its next row would deadlock.

The reader opens its local checkpoint gate only on a validated pair while live. The coordinator separately reopens both registered streams at the checkpoint cut and invokes `checkpoint` once on the two markers and three proof raws. It withholds the first request until admission. This observation requires no datagram, `pre_release` park or release byte. It grants no tracer continuation.

For holder death define `h0={source:registered holder source, seq:0, length:0, previous:H(empty), loss:0}`. At genesis the holder coverage boundary stays at `h0` until the proof qualifies. The physical holder cursor advances across each attributable complete canonical row, including unconfirmed `C`. Keep both positions. No sequence is allocated for torn bytes.

| Holder-death observation | Physical reader `loss.seq` | `loss.target` | Holder `last_covered` | Retained phase |
|---|---:|---|---|---|
| No `C` | 2 | `H(G)` | `h0` | `clean` |
| Torn `C`, preserve suffix in place | 2 | `H(G)` | `h0` | `clean` |
| U · Complete `C` only | 3 | `H(G)` | `h0` | `clean` |
| `C` and one or two complete proof stages | 4 or 5 | `H(G)` | `h0` | `clean` |
| W · Qualified `C` through `dir` | 6 | `H(C)` | Holder cursor after `dir` | `checkpointed`, credited once |

Every row has `pending:null`, `reason:holder-death`, actual boot-monotonic `detected_ns`, `unknown_from=last_covered.length` and `loss_count=last_covered.loss+1`. Thus U has `unknown_from:0, loss_count:1`. W has holder source sequence 4, length equal to the four holder lines, `previous:H(dir)`, `loss:0`, and `loss_count:1`. The reader extends its own writer cursor after `G`.

Veto immediately at detection. Revoke all pending permissions, including further workload release or private use. Preserve actual traversal releases already made. Account for any qualified milestone before committing
`inspection_only=true` in the same recovery operation. U uses L04 accounting with a physical sequence-2 consume. W is the genesis L05 variant. Neither manufactures an outstanding held right or earns a held-edge fixture result.

Poll the registered handle, peer and expiry through waits. Retain detector birth, last-live sample, poll return and detection time, any actual wait or release bounds, kill attempt/errno, terminal inspection and raw reap or
missing phase. If loss and readability coincide, take shutdown first. Reopen only for accounting. Preserve overlap or unknown ordering when samples cannot order events. A terminal proof cannot establish when death occurred.

**L02.** On reader death the controller closes gates, checks registered handles, accounts for the ACK leaf and writes on its own cursor. Preserve `G`, `C`, proof bytes and only frames actually received complete
and valid. Use a stable holder prefix at the veto cut. A dead holder’s closed prefix is reopenable. For a still-writing holder, require independent evidence that the complete proof was already present at the cut.

With `G` and unconfirmed `C` alone the controller writes global 3, `target:H(G)`, `reason:reader-death`, `pending:null`, `last_covered` the **reader** cursor after `G` (`seq:1, length:len(G), previous:H(G), loss:0`), `unknown_from:len(G)`, `loss_count:1`, and its actual `detected_ns`. Retain `clean` and latch inspection. With only `G` complete, use global 2.

On complete qualifying proof at the cut, credit once, target `H(C)` and retain `checkpointed`; the affected reader cursor still ends at `G`. Reconcile later attributable physical bytes before allocating
the controller’s next global sequence. Late proof cannot promote an already vetoed cut. An unreceived frame cannot authorize credit. Independent journal proof needs no frame or post-death holder action.

Missing proof at attempted admission refuses `reader_coverage_required`, wrong identity, target or binding refuses `packet_binding`, and expiry refuses `deadline`. An incomplete live prefix can be awaited within the registered
interval. Loss returns `inspection_only` even if the survivor’s row fails validation. Later checkpoint, request or resume attempts on the latch return `inspection_only`. `protocol.md:138,232,243,245`, `prep_types.py:750–774`.

## 5. Insertions

`record.md:908–910`, after the change-control paragraph and blank line 909, before “What acceptance does not change”.

> ## Addendum 26 · Durability of the holder’s genesis consume (round A-27)
>
> **Cause.** Attempt 37 stopped before editing. A complete sequence-2 consume survives on either side of fsync. The filed return authenticates a held stop, and A11 registered journal proof only at the seal cuts.
>
> **Authoring.** Read-only design against chain 94, `c8d7f1a0d533696eedfed8c968f41704dfa340b9`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** Apply A11’s three holder proof stages to the genesis consume. The reader checks the live cut. The coordinator independently admits the pair. On death, preserve physical sequence and target the consume only if qualified, otherwise genesis.
>
> **Change control.** This extends A11 decisions 1 and 6, §D checkpoint admission, §E proof scope and the loss-target exception, and supersedes A25's unchanged-checkpoint-validator statement (`record.md:5302`) only as to genesis-consume admission and loss replay. Addendum 26 §4 governs genesis coverage for both survivors.
> A8 held-stop handling, A9 controller ownership and A25 launch releases retain their filed meanings. Owner veto stops Round C and reopens this decision.

`protocol.md:157`, §D insert after the paragraph ending “Both request nonces remain unspent.” This extends the meaning of `:138`’s durability condition and `:157`’s qualification sentence.

> At checkpoint the holder qualifies its genesis consume by the three §E proof stages in addendum 26 §4. The native reader checks the pair during the registered checkpoint observation. Before the first request the independent coordinator reopens both streams and admits the checkpoint once on the complete proof and all existing §D comparisons.

`protocol.md:185`, §E replace the `sync_proof` row in place to keep the table contiguous.

> | sync_proof | reader for its seal, holder for its seal consume or genesis consume | `target:H,stage:prefix or file or dir,calls:array,read_bytes:U or null,read_sha256:H or null`, in that order. `target` in every stage is the digest of the exact marker including LF. |

`protocol.md:245`, §E insert after the loss-semantics paragraph. This expressly extends `:183`. The `consume` row at `:179` and messages at `:228–234` need no edit.

> At the genesis cut apply addendum 26 §4. Reconcile every attributable complete original at its physical position. Target the qualified consume or, without its complete proof, the published genesis. For holder death report holder coverage through the qualified proof or the registered empty holder cursor. For reader death report reader coverage. Preserve torn bytes. Pending is null at this cut.

`design.md:188`, insert after the paragraph ending “under the registered traversal.”

> The holder qualifies its independent genesis consume on its own journal. The reader observes that proof under the registered traversal and loss veto. The coordinator independently reopens the pair before checkpoint credit. At genesis loss each survivor follows addendum 26 §4, with the controller alone authoring reader-death.

Round D task, under checkpoint observation and loss accounting:

> Bind the checkpoint observation to the joined births, registered sources, traversal and cutoff, independently reopen genesis and the holder consume through its terminal proof, and verify admission, physical sequence, affected-source coverage and loss ownership at both death cuts.

Round B-2 task, under checkpoint-pair and loss replay:

> Require the three independently obtained holder proof raws at checkpoint, reconcile physical positions separately from the qualified target and affected-source coverage, and replay both survivors’ losses atomically through the inspection latch.

## 6. Round C consequence

Project `independent_held`’s independent image comparison and `resolve_original`/`check_remote`’s pinned-source reopen into the genesis path. Project `publish_receipt`’s measured sync, readback and cutoff checks into the existing
§E proof form. The reader observes the journal directly. The J2 response receive, `consume_durable_ref`, and holder-side barrier parks remain precedents for other cuts. `holder.c:2773–2821,2987–3004,3086,3193,6668–6677`.

Use bounded poll and the native detection samples at `reader.c:626–629,1331–1334,2189–2191`. Compare the reopened holder bytes at the continuing physical cursor. Keep the covered cursor and qualified target separately. Project
the `peer_loss_row` ordering and append pattern into the reader’s own §E loss, then perform and check the required journal fsync. Preserve failed writes or syncs as such. `reader.c:2644–2645`, `holder.c:5526–5566,7149`.

Keep `subject_resume` under the existing tracer, one-use and veto checks. No new key, syscall, reason, channel, tag, frame or `_Static_assert` enters the four files. Three existing-form records per successful checkpoint change journal bytes and all following global positions. `reader.c:717–733,781`, `protocol.md:185,226`.

Statement for both `PROJECTIONS.md` and `DELTA.md`:

> Show genesis at 1, consume at 2, and the holder’s checked prefix, file and directory proof at 3–5. Identify local observation and independent coordinator admission, actual encoded bounds, physical and covered cursors, survivor writer and qualified loss target, with both request nonces unspent.

## 7. Round D scope

The §5 Round D sentence binds the fixture. Register the observation interval and per-stop traversal before use. Exercise no consume, torn consume, complete pre-fsync consume, successful fsync without terminal
proof, partial stages and qualified proof. Use actual registered cuts and detector observations. Verify the L02 stable prefix, missing-frame case, bounded wait, shutdown ordering and absence of further release.

## 8. Round B-2 scope

The §5 Round B-2 sentence binds replay. Extend checkpoint `_pair` and its private evidence context with exactly three holder proof raws on success. Keep the two marker raws, A25 native-prefix checks, `_ingest`
continuity checks, `_consume`, `check_ack`, `check_context` and the `held/consume/resume` path. The checkpoint `_pair` admission gains the bounded proof check. Each attributable row advances physical state once.

For loss at this cut, validate `G` and the available physical prefix even from `clean`. Compare `target` to the qualified marker and `last_covered` to the independently derived affected-source boundary, including
its registered zero position. Ingest the survivor row at the next physical position before committing the latch. Preserve veto and validated prefix on invalid loss. `prep_types.py:559–597,631–670,750–774`.

Add U at 3, torn or absent `C` at 2, W at 6, incomplete stages at 4/5, and L02 with and without proof or frame. Assert exact bytes, writer and affected cursors, null pending, phase, latch, zero spends and refusal on retry. Reject U targeting `C`, sequence reuse, physical cursor substituted for covered cursor, wrong source, target, stage, order or digest, short calls and cutoff equality.

Update successful checkpoint fixtures and downstream positions. Preserve held ACK, optional LV02 arm and sealed-context checks. Synthetic replay supplies independent evidence bytes, never a Boolean standing for successful fsync. `test_g4_protocol.py:115–133,154–160,252–263,598–618`.

## 9. Residual

Checkout and bundle matched chain 94 and the worktree was clean. No G4 image has been executed. No fixture has produced a complete unconfirmed genesis consume. Round D owns live timing, source continuity, real
death cuts and admission observations. B-2 owns byte-level replay and refusal vectors. Native projections, function dispositions, encoded bounds, both builds, cross-family review and owner disposition remain open.

## 10. Owner sentence

Approve or veto the holder’s three-stage genesis-consume witness, independent coordinator admission and qualified loss target for both survivors, preserving the two durable checkpoint principals, A25 launch releases, A8 held-stop exchange, seal rules, tracer ownership and unspent request nonces.

```text
ADDENDUM_A27_START
HEAD=c8d7f1a0d533696eedfed8c968f41704dfa340b9
quotes_checked=135
files_written=0
ADDENDUM_A27_END
```

# B4 W3 · G4 reader binding · addendum 26 filing note (parent)

Addendum 26 (round A-27) was filed at chain 95 after cross-family review r2 ACCEPTED (MUST 0, SHOULD 0, anchors_checked=19) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-23T21:20:48Z–21:22:47Z (`E/b4-w3-g4-bind-addendum-26-review-r2.log`, SHA-256 `d98524182d4e31636df4d8ec1d7f46bac3e9fb5f53977c608a63be455be29390`), on the reviewed text `E/b4-w3-g4-bind-addendum-26-r3.md` (187 lines, SHA-256 `10d08319d4904288d4821ffe7dfd264323534374ca383d844eec40c0f93a0f77`). That text is the author’s form-only revision r3 of its re-wrap r2 `E/b4-w3-g4-bind-addendum-26-r2.md` (186 lines, SHA-256 `b32a3074624bf1b8f152a94ade4ce34e72d71a304abce774bff78900e2b5079f`): review r1 of the r2 returned WITHHELD (MUST 1, SHOULD 1, anchors_checked=112, 2026-12-23T21:01:02Z–21:10:55Z, `E/b4-w3-g4-bind-addendum-26-review-r1.log`, SHA-256 `f2b47f849be105d6d9d9b845adab10fcc11890f8ce194aaf34224ca503693216`), and the same author applied both findings read-only (`E/b4-w3-g4-bind-addendum-26-r3-task.md`, SHA-256 `b2827c0639d9986209079e857890a5842e1e2c41d297ba6fb3b45b118ecf48cd`; `E/b4-w3-g4-bind-addendum-26-r3.log`, 2026-12-23T21:15:59Z–21:16:58Z, 16,646 tokens, lines_opened=275, quotes_checked=15, files_written=0): MUST-1 — the §5 Change control line named only “A11 decisions 1 and 6” and did not record the supersession of A25’s unchanged-checkpoint-validator statement — the author adopted the reviewer’s required sentence verbatim, split into two blockquote lines at the sentence boundary (r2 line 114 → r3 lines 114–115); SHOULD-1 — §8’s “The checkpoint validator gains the bounded proof check” named the manifest/entry validator (`prep_types.py:781–792`, kept verbatim by A-6, A-7, A-8 and A11 decision 6) where §8 means the `_pair` admission — replaced by “The checkpoint `_pair` admission gains the bounded proof check.” (r2 line 162 → r3 line 163). The parent spliced the two `L<N>:` blocks by program (`E/splice-a27-r3.py`, `E/b4-w3-g4-bind-addendum-26-r3.diff`, SHA-256 `72f958f765b997f14d8d25664bee46d81c60e139379862279bcc16b9a57d19cf`), verifying by program that the :114 block is whitespace-token-identical to the reviewer’s r1 line 13, that the :163 paragraph differs from the r2 only in that sentence, and that every other line is identical to the r2 (re-verified at this filing). The r2 is the author’s re-wrap of its own final message `E/b4-w3-g4-bind-addendum-26-raw.md` (170 lines, SHA-256 `479c900d06f8c7e241bc74c6e9acd679bc899413fd8d726d3d63ac0303751996`; copied by program from the last `codex` block of `E/b4-w3-g4-bind-addendum-26-attempt2.log`, the echo copy `:1725–1894`, identical to the stream copy at `:1553–1722`; `E/extract-raw-a27.py`). The raw had sixteen lines over the 400-character form limit — raw lines 11 (407), 12 (440), 14 (441), 16 (438), 62 (415), 78 (443), 80 (446), 82 (423), 86 (405), 88 (452), 132 (450), 134 (446), 144 (419), 148 (413), 150 (418) and 158 (423), all prose (two numbered items of §1 and fourteen paragraphs) — so the author re-wrapped only those lines read-only (`E/b4-w3-g4-bind-addendum-26-r2.log`, 2026-12-23T20:50:11Z–20:51:24Z, 13,677 tokens, quotes_checked=16, lines_opened=179, files_written=0) and the parent spliced its sixteen two-line replacement blocks by program (`E/splice-a27-r2.py`, `E/b4-w3-g4-bind-addendum-26-r2.diff`, SHA-256 `ad67e116dc0dd2f71e65e6262a31c19d8c3bac022e0b5240f66ca2473dd222c5`), verifying whitespace-token identity of every replaced line against the raw before writing (re-verified at this filing); the longest r3 line is 397 and the filed text (r3 lines 1–179) is within the 180-line limit. The raw was authored read-only by `codex gpt-6.2-astra`, attempt 2, 56,091 tokens, quotes_checked=135, files_written=0, 2026-12-23T20:44:53Z–20:48:10Z, on the corrected task `E/b4-w3-g4-bind-addendum-26-task.md` (SHA-256 `8bc7e98b380b1e80b3879a5788d65a63a728acfed7b4134a49b77fc418e7a1a4`); attempt 1 (2026-12-23T20:29:43Z–20:30:33Z, 36,753 tokens) stopped on two errors in the parent’s task — the parent had treated A8’s consume return (`protocol.md:232`) as a witness for the genesis consume, and had miscited the HEAD line of the attempt-37 status block — and wrote nothing; its task, pre-hashes and log are preserved as `E/b4-w3-g4-bind-addendum-26-task-attempt1.md`, `E/b4-w3-g4-bind-addendum-26-attempt1-pre-hashes.txt` and `E/b4-w3-g4-bind-addendum-26-attempt1.log`. The copy filed below is byte-identical to the r3 file, status block included (the §5 insertions carry none of it). The cause was Round C attempt 37 (`E/b4-w3-g4-impl-c-attempt37-blocked.log:8119–8136`): the holder may die after writing a complete genesis `consume` at sequence 2 and before any proof of its fsync; the reader can reopen identical bytes whether the holder died before fsync or after its return; the checkpoint is qualified by “the holder’s independent durable genesis consume” (`protocol.md:157`) but the only registered holder→reader message authenticates an outstanding `held` (`:232`), A11’s `sync_proof` covered only the seal cuts (`:185`), and L04/L05 had no cell for “complete consume, durability unconfirmed”. Review r1 dispositions (on the r2; all on text unchanged in the r3 except the two replaced lines): BR-1 the gap is real and `loss.pending` is null at this cut (`_pair` requires `s.pending is None`), the attempt-9 rule places the loss at 3, the corrected reducer anchors and the J2 reading are exact; BR-2 decision 1 is a meaning amendment consistent with A11’s reasons, the three-stage form is applied verbatim, the holder’s cutoff is defined by the reducer’s consume interval, the `:185` replacement changes only the writer column and the reader’s own genesis needs no proof (durable by publication, `:398`); BR-3 the reader’s local gate has no §E effect and both nonces stay unspent; BR-4 the loss table is implementable — U’s `H(G)` is compared to the qualified marker with `h0` as the boundary because the pair was never ingested, W’s post-`dir` cursor is reachable after the `_pair` extension, “both positions” extends A11 decision 4 (defensible), no new §I row is needed; BR-5 L02 matches A9 and `:183`; BR-6 found MUST-1; BR-7 the `:756–774` loss branch must change for a clean-state loss and the vectors are complete; BR-8 all five anchors exact, no wire key, tag, reason, channel or `_Static_assert` change, `:183`’s “two seal cuts” may stand because the `:245` paragraph supplies the third-cut rule; BR-9 the projections split correctly between `holder.c` and `reader.c`, the reader journal fsync is the A24 “design-required fsync” precedent (`:5097`), no sequence expectation is broken, all sixteen raw→r2 pairs token-identical; BR-10 no simpler option satisfies the clause. The reviewer’s r1 anchors `record.md:1951` (a BR-18 answer) and `:5112` (blank) were wrong and no finding depended on them; the review r2 task corrected them and review r2 confirmed DR-1 MUST-1 resolved and the “A25 launch releases retain their filed meanings” sentence true, DR-2 every decision 1–5 under a named change-control item, DR-3 SHOULD-1 resolved, DR-4 the diff limited to the two hunks with BR-1 to BR-10 unaffected, DR-5 form. Decisions 1, 2, 3 and 5 are meaning amendments filed under the owner’s standing directive, reversible by veto; §10’s owner sentence is the change-control instrument. The parent applied the reviewed text: the record section was inserted after the addendum 25 section (after its Change control line `:908` at HEAD `c8d7f1a0`, before the blank `:909`), verbatim with the “> ” insertion markers removed and its “review pending” line included, this note being the disposition it announces; `protocol.md` gains the §D paragraph after `:157` and its blank `:158`, has its `sync_proof` row at `:185` replaced in place (table contiguous), and gains the §E paragraph after `:245` and its blank `:246` (448 → 452 lines; the milestone table at `:136–140`, the §E rows `:176–186` other than `sync_proof`, the §I row table from `:371` and the L04/L05 rows are unrevised); `g4-bind-design.md` gains the paragraph after `:188` and its blank `:189` (380 → 382 lines). The Round D sentence (§5) and the Round B-2 sentence (§5) bind those tasks when they are written. The Round C task edit (§6 consequence, §8 vectors, the task rules and the re-pinned line numbers) is applied with the task re-pin. Line numbers at HEAD `c8d7f1a0` are cited as such; after this filing every record line from `:909` shifts by 13 (the section) and the copy filed below is new; every protocol line from `:159` through `:185` shifts by 2, the `sync_proof` row is `:187`, every protocol line from `:186` through `:246` shifts by 2 and every protocol line from `:247` by 4; every design line from `:190` by 2.

# B4 W3 · G4 reader binding · Addendum 27 (round A-28) · Release of the designated client’s first post-exec entry on the no-close route · as filed (E/b4-w3-g4-bind-addendum-27-r2.md)

# B4 W3 · G4 reader binding · Addendum 27 (round A-28) · Release of the designated client’s first post-exec entry on the no-close route

## 1. Gap confirmed

A22 deliberately withholds release authority from an unregistered stop. The omission is the absence of a rule by which the no-close client can reach the authenticated request. Its future request cannot authorize a continuation the tracer must issue before the client can send it. `record.md:4739–4745,4823`

1. **Verified exec event.** The original five launch cuts comprise one `tree.birth` and four `tree.exec` rows. A18 assigns the three setup stops both §E tuples and §D admission. At verified exec, the holder consumes the slot-6 held original. The reader records the event and releases it once with `PTRACE_SYSCALL`. `record.md:4015,4031,4057–4066; reader.c:781,2102,2108,2117,2124`
2. **Paired `execveat` exit, if delivered.** The first wait must match the joined client, outstanding syscall 322 and successful zero return. Retain the entry-linked `exec_return`. The reopened holder consume of this exit’s own held line authorizes one continuation. `reader.c:2125–2131; record.md:4729–4737; protocol.md:222`
3. **First entry if the exit is undelivered.** A valid syscall-entry wait stops the client before execution. J2 classifies the wait and returns it pending. The non-exit arm issues no continuation. The cited J2 function establishes the handoff to its caller, with no generic release for an unmatched entry. `reader.c:196–217,2124–2134; record.md:4688,4739`
4. **Registered close-entry.** On the direct close route the first non-exit wait must match syscall 3, argument zero and the independently selected slot. Keep that very wait for its `cli.before` chain. A close elsewhere in the interpreter does not satisfy this cut. `record.md:4013,4017,4064,4680,4739`
5. **Unregistered close or other entry.** Before A27 neither has release authority on the no-close route. Continuing with syscall tracing would expose further entry/exit stops. The client checks fd 6 and opens the private socket. The sources establish neither the first interpreter syscall number nor a count through send. `record.md:4741; custody.py:206,917–940,1100; design.md:93,97;
   lane.py:1012–1020`
6. **Signal, group-stop, ptrace event or terminal wait.** These can intervene at any point. None qualifies as the first syscall entry. Preserve its actual wait status and apply the loss or termination rules. An unexpected event cannot stand for an omitted return. `reader.c:53,196–217; design.md:137; protocol.md:247`
7. **Request send and service receive.** Even a first entry at the send precedes transmission. P:71 admission requires actual peer authentication, independent context and registration checks, then the service’s one atomic spend. A22 names the boundary but supplies no reopenable pre-spend receive original. `protocol.md:120–130; design.md:94; record.md:4078,4741`

A22 rejected reader-only release **of a delivered exit**. Its objection to `PTRACE_CONT` **at the event** has two parts. Suppression destroys the delivery discriminator on either route. A registered close also requires entry tracing. The exact phrase “covered direct passage when it is undelivered” is in the owner sentence. The Round D sentence requires continuous reader evidence.
`record.md:4697–4706,4749,4823`

## 2. Options evaluated

| Option | Authorizing observation and form | Who releases, with which request | Verdict |
|---|---|---|---|
| i. Trace every transit stop | Independently registered traversal plus each fsynced same-TID entry or paired exit | Reader, one `PTRACE_SYSCALL` per native stop | Reject. No source establishes an adequate interpreter count |
| ii. Change request at first entry | No-close registration plus fsynced first-entry original linked to successful traced event release | Reader, one zero-signal `PTRACE_CONT` | **Adopt** |
| iii. Register send entry | Each transit original as in i, then registered send tuple and its own consume | Reader, `PTRACE_SYSCALL` through send | Reject. Does not remove transit or prove receipt |
| iv. `PTRACE_CONT` at exec | Existing event consume proves only the event | Reader, `PTRACE_CONT` before classification | Reject on both routes under A22 |
| v. Consume every transit stop | Per-stop registered `held`, authenticated ACK, reopened holder `consume` | Reader, one `PTRACE_SYSCALL` and §E `resume` per consume | Reject. No registered schedule or journal-byte bound for this traversal |
| vi. Mandate close | Actual registered `cli.before,entry,3,file` and its consume | Reader releases the matched close once | Reject. Requiring a close does not make it the first entry |

| Option | Coverage to P:71 | Count, TID or order deviation | New surface |
|---|---|---|---|
| i. Trace every transit stop | Continuous native waits and resumes plus authenticated service receive | Retain first excess, wrong or unpaired wait. Refuse coverage | Per-stop client exception, records and route-specific cap |
| ii. Change request at first entry | Native release, continuously supervised interval and reopened pre-spend receive | Retain offending wait, failed attempt or gap. Refuse under §4 | One native client release and one service receive gate |
| iii. Register send entry | Send entry still needs actual authenticated receive | Refuse excess, wrong caller, wrong socket or unmatched send | Adds a cut, syscall/slot registration, §E chain and transit cap |
| iv. `PTRACE_CONT` at exec | Event plus receipt leaves exit delivery indeterminate | Even perfect counts and matching TID cannot recover the suppressed observation | Would redefine omission by tracing policy |
| v. Consume every transit stop | All chains plus authenticated receive | Refuse excess, missing pair, wrong TID or cursor gap | Three canonical LF lines, ACK and return per stop, distinct challenges, nonces and reducer positions |
| vi. Mandate close | Still needs evidence to receipt. A prior interpreter entry remains stopped | Refuse if first entry differs. Continued syscall tracing also stops at close return | Changes client, protocol §C and A18’s conditional cut |

For i and iii a defensible cap would have to bound **actual waits**, including both halves of returning calls, for the pinned interpreter and route before launch. For v the byte cost is the sum of the actual three LF-inclusive line lengths at every successful cut, with three global increments and the respective writer increments. None of these rejected designs admits an unbounded fallback.

## 3. Decisions

1. **Meaning amendment to A22 §4.** Keep `PTRACE_SYSCALL` at the verified event. Register the first-entry observation described in §4 as one native release authority on the no-close route. Its independently matched original authorizes one `PTRACE_CONT` without a holder consume. The bound is one attempt per designated launch. `reader.c:717–733,781,2124–2132; record.md:4739–4745`
2. **Meaning amendment to §D prefix completion.** In either inactive waiting phase, require a service-owned pre-spend receive original and reader coverage through that occurrence. Add a native observation to direct-branch replay. The §E cut set, A18 decision 1 for every listed cut, and the milestone arrows retain their scope. `record.md:4031,4038,4076–4078,4712–4713; protocol.md:124,134`
3. **Release-mode decision.** A delivered exit and a registered close retain their own holder-consumed releases. Use `PTRACE_SYSCALL` when the registered close is still ahead. At the last consumed exit or close before a registered run to P:71, select `PTRACE_CONT` for that same authorized attempt. This fixes the request selector without granting a second release. `record.md:4735–4739,4791`
4. **Clarification of scope.** Protocol `:128` still governs fd 6 and both endpoints. Protocol `:222` still assigns the omitted exit zero §E positions. The native exception qualifies the general consume-before-continuation language only for the single observation in decision 1. File the binding sentences in §§7–8 with per-stop registration and reducer vectors respectively. `design.md:164,174;
   protocol.md:222,232–234`

## 4. Continuation and coverage

**Registration.** Before event release, bind B, phase, row, unspent stimulus nonce, successful prefix, full client birth and live handle, tracer and service births, native sources and cursors, pinned endpoint, route and earliest deadline. Register the discriminator as the *first actual amd64 syscall wait on that client after this event’s successful `PTRACE_SYSCALL`*. Its ordinal and source are
fixed independently of its syscall number.

Register which client cuts the tracing mode must observe. Select `PTRACE_CONT` only for a tail with no outstanding client syscall cut through receipt. If a later required cut on that TID needs syscall tracing, registration must identify an independently observable stop and authorized re-arm before it. Refuse an unsupported schedule before switching. Other TIDs retain their own tracing and stop
obligations.

**Authorizing original.** Reconcile from the event resume to the first wait under one wait owner. Check TID, pinned handle, stopped task, tracer, raw wait status, syscall-stop signal, event zero, complete syscall-info entry and amd64 architecture. An exit takes A22. A scheduled close takes A18. On the no-close route only, fsync the matched entry on the enrolled reader native stream before release.

Retain source position and predecessor, B and launch-registration reference, event-resume reference, birth/TID/handle reference, raw wait, classification, syscall-info length, architecture, operation, actual syscall number, task-sample reference, stop time and frozen deadline. Record no request body, arbitrary syscall operands or descriptor contents. An ordinary `close` can match the ordinal
without acquiring `cli.before` authority.

**One attempt.** The reader verifies the durable entry reference, exact pending wait, unused release position, `active=None`, unspent nonce and live coverage. Apply the reader’s controller barrier and repeat the veto checks on return. Issue `PTRACE_CONT` with signal zero. Record the entry target, TID, no-close purpose, actual request and signal, begin/end, result and errno on the native stream.
Persist success before credit.

Neither native original advances §E or the count of successful registered cuts. A missing attempt record after a possible release is uncertain release. Latch inspection. Never retry. The bound counts attempts, including failures. It places no invented limit on ordinary interpreter syscalls running under `PTRACE_CONT`.

**Boundary original.** Register a service-owned, read-only-to-the-reader native evidence source and its next position before launch. On the pinned §G receive, the service authenticates the actual peer and datagram, compares the exact ten P:71 fields, resolves the checked fd-6 context and ordered predecessors, and holds that occurrence before nonce consumption or job construction. Fsync its receive
observation there.

That original binds the service birth and source predecessor, receive occurrence and interval, endpoint identity, observed peer credentials and joined caller birth, B, phase, row, unspent nonce, and references to the exact received nonsecret request bytes and matching independent registration. Preserve framing and authentication results. Only the service owns this source. A registration, reply,
public receipt or client send observation cannot substitute.

The reader independently reopens that specific receive original and its scoped operands at the registered position. Compare the actual receive with the same caller, service, B, endpoint, request and nonce. Reconcile event release, first wait, actual continuation and all intervening reportable waits, native positions, handle/peer liveness, tracer, lease, deadline and loss observations through the
receive.

`PTRACE_CONT` suppresses ordinary syscall stops. Coverage here means the traced discriminator, successful switch, uninterrupted supervision of reportable events, and positive authenticated receipt on this registered tail. It makes no claim to have sampled intervening ordinary syscalls. A pending unexpected wait, missing interval or unreconciled source prevents boundary qualification.

Fsync the reader’s qualification targeting both the native release and the service receive. Keep the service occurrence pending until the admission gate independently reopens that qualification. Serialize its final live coverage and loss check with admission of this exact occurrence. Only the service’s atomic transition spends the nonce and activates the job. A crash between originals leaves the
request unspent. A later job failure preserves an actual spend.

**Close route.** If the exit is undelivered, retain the successful traced event release and match the first wait directly to the registered close. Keep the wait pending for its existing holder chain. An earlier unmatched entry refuses coverage. If the exit is delivered, complete its chain first. At a registered run-to-request tail, the final consumed cut supplies the release reference for the same
receipt check.

**Refusals.** Wrong birth, TID, handle, route, packet, endpoint or substituted target gives `packet_binding`. Excess attempt, duplicate source position, out-of-order or missing wait, unexpected signal/group-stop/event, dropped record or unprovable interval gives `reader_coverage_required`. Expiry gives `deadline`. Retain actual evidence, including a failed continuation’s errno. Loss or uncertain
release latches `inspection_only`.

Apply A26’s registered checkpoint observation before entering this prefix. It cannot certify later transit. During transit apply the ordinary survivor rule. Preserve physical positions, last complete §E tip, affected source cursor, first unknown byte, actual detector and time. The native entry creates no §E pending hash. Preserve native evidence separately, including any torn tail.
`protocol.md:159,185,247–249; record.md:918–921`

The holder can record its own observed peer loss and release ordering, including overlap or unknown. Only the surviving controller attributes `reader-death` and extends its own cursor. On holder death the surviving reader vetoes continuation. Never apply the genesis-specific target exception here. A pre-admission loss leaves this nonce unspent. `design.md:137–141,190; holder.c:5526–5566`

## 5. Insertions

`record.md` after `:921` and blank `:922`, before `:923`:

> ## Addendum 27 · First client syscall entry on the no-close route (round A-28)
>
> **Cause.** Attempt 38 stopped before editing. A22 retained the first post-event wait but gave an unmatched entry no release on the route to P:71.
>
> **Authoring.** Read-only design against chain 96, `406f72978ed4a6159fd0e4cf35f81d08b822ca01`.
>
> **Review.** Cross-family review pending at authoring. The parent records the disposition at filing.
>
> **Decision.** Keep syscall tracing through classification. On the registered no-close route, the fsynced first-entry observation authorizes one native `PTRACE_CONT`. Require continuous supervision and independent reopen of the service’s authenticated pre-spend receive under addendum 27 §4.
>
> **Change control.** This amends A22 §4, the client release selector and §D prefix completion. A18’s registered cuts retain their holder chains. The service spends the nonce once at authenticated admission. Owner veto stops Round C and reopens this decision.

`protocol.md` §D after `:161`:

> Before either request spend, apply addendum 27 §4. Match the registered final client release to the service’s actual authenticated pre-spend receive and the reader’s independently reopened coverage qualification. Keep the phase, workload and nonce state through this check. Admit the same pending occurrence once.

`protocol.md` §E after `:222`:

> On the registered no-close route the first syscall entry after the traced exec-event release may authorize one native continuation under addendum 27 §4. Its stop and continuation occupy only the reader’s native stream. The omitted exit occupies no position. Each registered client cut retains its own held, consume and resume.

`design.md` after `:174`:

> Keep syscall tracing through the first post-event classification. For the no-close direct branch, match and fsync the first entry, continue the client once with signal zero under `PTRACE_CONT`, and supervise it through the service’s authenticated receive. Reopen the service’s pre-spend original and qualify coverage before admitting that request under addendum 27 §4.

## 6. Round C consequence

Project `wait_stop`, `reader_syscall`, `sample_task`, `proc_pair`, `simple_stop` and the enrolled append/fsync path. Retain the entry/event/resume links. Add a bound of one to per-launch native reader state. Reserve it before attempting ptrace. Project a distinct `subject_resume` purpose and select the actual request explicitly. `reader.c:196–217,717–733,781,2102–2133; record.md:4789–4793`

Do not impersonate `exit_only` to obtain `PTRACE_CONT`. J2 also equates every close entry with `release_close` at `reader.c:730–733`. Distinguish a registered held close from an ordinary first-entry close by registration and target. Preserve disarm, holder veto, handle and deadline checks. Poll peer handles and waits throughout the receive gate. `design.md:65,137; holder.c:5526–5566,6668–6677`

The new surfaces are native evidence forms, scoped cross-reopen of the service receive and reader qualification, and a pre-spend admission gate. Budget those forms and file accesses explicitly. They require no new protocol key, syscall number, GATES reason, socket channel, §E tag or `_Static_assert` in `reader.c`, `holder.c`, `PROJECTIONS.md` or `DELTA.md`. J2 remains pinned.

Statement for both `PROJECTIONS.md` and `DELTA.md`:

> Show the traced event release, first-wait discriminator, exact authority and request for each continuation, native positions, one-attempt state, source and fd lifetimes, scoped reopens and closes, loss interval, frame bounds, pre-spend receive and atomic admission. Account separately for each existing §E chain and each new native original.

## 7. Round D scope

Binding insertion with per-stop registration and release:

> Register the route, first-wait predicate, tail tracing obligations, source positions, service receive gate and deadline for each client, verify the actual first wait and its single authorized continuation, and establish uninterrupted coverage through the independently reopened authenticated receive while its nonce remains unspent.

## 8. Round B-2 scope

Binding insertion with reducer and canonical-vector coverage:

> Replay each client’s traced exec-event release through the actual delivered or direct branch and authenticated pre-spend receive, require exactly the registered releases and continuous originals, and refuse excess, wrong-TID, signal, loss, replay and dropped-observation cases before any new nonce spend.

Extend the inactive prefix validator and `request` guard. Track unresolved delivery, qualified first entry, single native attempt and qualified receive by source position. Keep native replay separate from `_ingest`. The ordinary `loss` transition still vetoes unconditionally and retains the last validated prefix. Discard any outstanding eligibility to spend.
`prep_types.py:559–592,673–682,700–733,750–774; record.md:4805–4809`

A27 adds no wire change to `_ingest`, `check_ack` or `check_context`. A18’s existing join-aware work still applies. Preserve A26 checkpoint qualification. The vectors at `test_g4_protocol.py:115–133,154–160,252–263,598–618` do not exercise this gate.

For LV01 and LV02, test direct entry → native continuation → receive → qualification → one spend, including an ordinary first-entry close. Test delivered exit → registered close, direct registered close, and delivered exit on the no-close route. Check exact source positions, empty workload, registered prefix increments and unchanged `used` until admission. N1 remains spent throughout the LV02
prefix.

Inject a second attempt, wrong TID, signal/group-stop/event, failed or uncertain release, peer loss before/during/after release, duplicate native original, dropped wait, stale receive, premature spend and replayed request. Reject an event resumed with `PTRACE_CONT` offered as evidence of omission. Check each survivor’s cursor, target and pending field, including loss between receive and
qualification.

## 9. Residual

Checkout and bundle heads matched, the tree was clean, and the supplied lengths and digest prefixes matched. Raw A22 matched its filed copy. Attempt 38’s final message and status matched their echo. No G4 image has been executed and no fixture has produced an undelivered designated-client exit in the supplied evidence. `record.md:4815–4819; b4-w3-g4-impl-c-attempt38-blocked.log:8054–8065`

Native implementation, both builds, projection bounds, route eligibility, service staging and live loss ordering remain unverified. Round D owns live registration, observation and the pre-spend gate. Round B-2 owns replay, refusal and nonce-state tests. Synthetic direct-branch evidence cannot establish kernel delivery.

## 10. Owner sentence

Approve or veto one native `PTRACE_CONT` on the independently matched first entry of the designated no-close client, with continuous supervision and a reopened authenticated pre-spend receive, preserving every registered holder-consumed cut, the §E wire forms and the service’s sole atomic nonce spend.

```text
ADDENDUM_A28_START
HEAD=406f72978ed4a6159fd0e4cf35f81d08b822ca01
quotes_checked=136
files_written=0
ADDENDUM_A28_END
```

# B4 W3 · G4 reader binding · addendum 27 filing note (parent)

Addendum 27 (round A-28) was filed at chain 97 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 2, anchors_checked=60) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-23T22:20:26Z–22:27:35Z (`E/b4-w3-g4-bind-addendum-27-review-r1.log`, SHA-256 `ac26f0741a6bae0f26215a5015928084c4069ec550a5310563f8fefe9ad1bbfd`), on the reviewed text `E/b4-w3-g4-bind-addendum-27-r2.md` (171 lines, SHA-256 `443835f82a32fa275a53f7a1ebea2bbb1eae002e3325d8192d6803f73bdcc8b4`). That text is the author’s form-only re-wrap r2 of its own final message `E/b4-w3-g4-bind-addendum-27-raw.md` (145 lines, SHA-256 `4030e63ec79726aa807c71802ee2cc07d890d6c90a118ba027e095939bc21e8d`; copied by program from the last `codex` block of `E/b4-w3-g4-bind-addendum-27-attempt1.log`, the stream copy `:1605–1749` identical to the echo copy `:1752–1896`; `E/extract-raw-a28.py`). The raw had twenty lines over the 400-character form limit — raw lines 11 (404), 15 (414), 21 (421), 25 (439), 26 (404), 35 (420), 39 (439), 41 (409), 45 (436), 47 (428), 51 (419), 53 (458), 55 (407), 59 (462), 61 (415), 63 (433), 65 (433), 121 (429), 125 (403), 127 (404) (seventeen prose items and the seven-column §2 option table) — so the author re-wrapped those lines and split the table read-only (`E/b4-w3-g4-bind-addendum-27-r2-task.md`, SHA-256 `2392b4fe8a73148749004a0a6f7d93899841fd16d3f9d00d1958ec0e535695a0`; `E/b4-w3-g4-bind-addendum-27-r2.log`, 2026-12-23T22:06:58Z–22:08:36Z, 20,898 tokens, lines_opened=154, quotes_checked=66, files_written=0) and the parent spliced its seventeen prose continuation blocks and nine table lines by program (`E/splice-a28-r2.py`, `E/b4-w3-g4-bind-addendum-27-r2.diff`, SHA-256 `a7cf302ff167edf33f0970cde52dea9331aa90010d1486972e54563dd63550ea`), verifying whitespace-token identity of the prose outside the table and the verbatim cell mapping (Table A takes the original columns 1, 2, 3 and 7, Table B the columns 1, 4, 5 and 6; all 49 original header and body cells once, each option cell twice; re-verified at this filing); the longest r2 line is 400 and the filed text (r2 lines 1–164) is within the 180-line limit. The raw was authored read-only by `codex gpt-6.2-astra`, attempt 1, 65,487 tokens, quotes_checked=136, files_written=0, 2026-12-23T21:57:36Z–22:01:29Z, on the task `E/b4-w3-g4-bind-addendum-27-task.md` (SHA-256 `4b8486dbaacfde2c4c679f685a429210f80c0bd92d49612cf2e262604abd7930`). The copy filed below is byte-identical to the r2 file, status block included (the §5 insertions carry none of it). The cause was Round C attempt 38 (`E/b4-w3-g4-impl-c-attempt38-blocked.log:8048–8065`): the designated client’s `execveat` exit may be undelivered on the no-close route, A22 §4 retained the first post-event wait but gave an unmatched entry no release (`record.md:4739–4743` at HEAD), and the Python client’s first interpreter syscalls (fcntl/read on fd 6, `custody.py:917–940`) can never reach the registered P:71 send. Review r1 dispositions: BR-1 the gap is real, the J2 reading is right and the seven-stop list is complete; BR-2 the discriminator is exact, reader-native fsync is the filed A24/A25 projection requirement rather than a contradiction of §6, and the bound of one is implementable through a new `subject_resume` purpose and the existing `reader_coverage_required` refusal and `inspection_only` latch; BR-3 the service pre-spend hold before `consume(req)` is consistent with the one atomic spend, and the new cross-process dependency is named in §6 but not in §I (SHOULD-1); BR-4 the release selector is sound and the close-route undelivered case fails closed by design; BR-5 the coverage amendment is coherent and advances no §E or prefix position; BR-6 the A26 and A9 survivor statements are accurate; BR-7 the Round B-2 extension and vectors are complete; BR-8 all four anchors exact and the change control names A22 §4, the release selector and §D prefix completion; BR-9 the projections are all `reader.c`; BR-10 no simpler option is sound. SHOULD-1 — §I’s loss table does not name the new pre-spend receive gate; the reviewer suggested an L13 row for reader death between the service receive-fsync and the reader qualification (retain the pending occurrence, nonce unspent, `inspection_only`, surviving controller attributes `reader-death`) and judged §4 and §8 to specify the behavior, so this is not a MUST; recorded, not substituted, for the author’s next revision of §I. SHOULD-2 — the §D paragraph is anchored after `:161` (A25) rather than after `:167` (A22’s `execveat`-exit paragraph) that it qualifies; the paragraph is self-contained and defers to “addendum 27 §4”, so it is filed at the author’s anchor and the ordering note is recorded for the author. Decisions 1 and 2 are meaning amendments filed under the owner’s standing directive, reversible by veto; §10’s owner sentence is the change-control instrument. The parent applied the reviewed text: the record section was inserted after the addendum 26 section (after its Change control block `:920–921` at HEAD `406f7297`, before the blank `:922`), verbatim with the “> ” insertion markers removed and its “review pending” line included, this note being the disposition it announces; `protocol.md` gains the §D paragraph after `:161` and its blank `:162` and the §E paragraph after `:222` and its blank `:223` (452 → 456 lines; the milestone table `:136–141`, the §E rows, the §I rejection table from `:169` and every L row are unrevised); `g4-bind-design.md` gains the paragraph after `:174` and its blank `:175` (382 → 384 lines). The Round D sentence (§7) and the Round B-2 sentences (§8) bind those tasks when they are written. The Round C task edit (§6 consequence, §8 vectors, the task rules and the re-pinned line numbers) is applied with the task re-pin. Line numbers at HEAD `406f7297` are cited as such; after this filing every record line from `:922` shifts by 12 (the section) and the copy filed below is new; every protocol line from `:163` through `:223` shifts by 2 and every protocol line from `:224` by 4; every design line from `:176` by 2.

# B4 W3 · G4 reader binding · Addendum 28 (round A-29) · Custody service startup before the LV01 creating entry · as filed (E/b4-w3-g4-bind-addendum-28-r2.md)

# B4 W3 · G4 reader binding · Addendum 28 (round A-29) · Custody service startup before the LV01 creating entry

## 1. Gap confirmed

**Neither filed branch authorizes the first ordinary service syscall to continue.** A23 deliberately refuses an unregistered successor. Its omission is a traversal from verified exec to A20’s creating entry for the specified Python invocation. Attempt 39 stopped before editing or executing an image. `record.md:4915–4923,4969`; `design.md:79`; `b4-w3-g4-impl-c-attempt39-blocked.log:7162–7179`.

1. **Verified service exec.** A19 has seven table rows covering eight distinct stops because `F_SETFD` entry and exit share a row. “Each original authorizes one continuation of its own pending stop” appears in that row.
   The actual-exec row requires the joined handle, verified image, complete inventory, absent slot 6 and durable full birth before its one event-targeted resume. `record.md:4245–4253,4866`; `design.md:178`.
2. **Delivered order.** Event → successful `PTRACE_SYSCALL` → paired syscall-322 exit → successful `PTRACE_SYSCALL` → first startup entry. A23’s conditional eighth row requires the actual zero, non-error exit linked to the checked entry across exec.
   Its fsynced `exec_return` authorizes only the exit-targeted attempt. The filed next instruction is “Then wait for the creating entry.” `record.md:4905–4913,4969`.
3. **Undelivered order.** Event → successful `PTRACE_SYSCALL` → first startup entry. A23 requires the *first actual service wait* to match the LV01 creating entry. J2 classifies a non-exit first wait and returns it pending. Only the exit arm issues another resume. J2 supplies no generic release for that pending entry. `record.md:4915–4919,4927`; `reader.c:781,2124–2134`; `protocol.md:155`.
4. **Both orders.** Loader and interpreter calls, script access and imports, then any ordinary pre-creation service calls present an entry and, for each returning call, its paired exit.
   Each reached syscall stop needs a new continuation. The script must be accessed before its service code runs. Neither the first number nor the full sequence is established here. `design.md:79`; `custody.py:22,1484,2079–2089`.
5. **Creating-site correction.** The listener uses `socket`, `setsockopt`, `bind`, `chmod` and `listen`. The lock and listener are at `custody.py:1116`; `:1117` is `try:`.
   The nonce and fork at `:1120–1121` belong to `provision_child`, whose child calls `exec_g1` at `:1128` and whose caller renders `"provision"` at `:1431`. These are evidence about a job path, not a registration of the LV01 client site.
   Preparation excludes allocation and G1. The pinned lane entry refuses both preparation actions. The gap follows from interpreter startup alone. No pinned-build observation establishes a service at the LV01 creating entry, and the filed traversal cannot pass an intervening ordinary stop on either branch. `design.md:95–97`; `lane.py:1018–1019`; `record.md:4352,4398`.
6. **Interruptions.** A signal-delivery stop, group-stop, unexpected ptrace event, exit event or terminal wait can interrupt either order. Preserve its actual status and TID. None qualifies as a startup syscall or proves omission. Loss or termination closes this admission. `reader.c:52–53,196–217`; `record.md:4921–4923`; `design.md:137`.
7. **Creating entry and birth.** On the creator TID the order is matched `clone_entry` → `birth_event` → paired `clone_return`. A20 assigns one release to each original.
   The client’s initial wait is on another TID and may arrive before delivery of the creator event or return. Retain it stopped. Reconcile both IDs and the live handle, register the durable join, release the creator return, then apply A18 to the child’s own stop.
   A20 requires completed service enrollment before creator admission. A21 projects tracing for the later creator pair. Neither grants a startup release. A27’s one `PTRACE_CONT` belongs to the designated no-close **client**. Using it here could pass the required entry before the creation event. `record.md:4361,4390,4404–4414,4631,4696,4868,4890`; `protocol.md:165,220,226`.

## 2. Options evaluated

The two tables share option numbers. All attempts target the actual pending TID. Each rejected alternative would require separate authority before use.

| Option | Authorizing observation and form | Who releases, with which request |
|---|---|---|
| i. Bounded native transit | Independent traversal registration plus each fsynced matching entry or paired exit | Reader, one zero-signal `PTRACE_SYSCALL` per original |
| ii. Mode with deferred fsync | One registration, observations and attempt results buffered until A20 | Reader, repeated `PTRACE_SYSCALL` |
| iii. Seccomp creation trap | Event or exit original for departure, then installed filter and kernel `PTRACE_EVENT_SECCOMP` | Reader, `PTRACE_CONT`, then an amended event-targeted release |
| iv. Use creation event | Existing exec or exit original for departure, then kernel child-ID event | Reader, `PTRACE_CONT` to event |
| v. Create in native helper | Helper’s own creating observation and image | Reader, `PTRACE_SYSCALL` on helper |
| vi. Register every transit cut | Independently scheduled tuple and own durable original at each entry and exit | Reader, one `PTRACE_SYSCALL` per cut, after holder consume for a §E cut |

| Option | Coverage and enrollment |
|---|---|
| i. Bounded native transit | Gap-free stop/resume chain to pending A20 entry. First durable direct successor or successful paired-exit resume establishes enrollment. |
| ii. Mode with deferred fsync | A surviving complete batch could describe a successful run. Loss before flush can erase the first direct successor and all intervening release evidence. Delivered-exit enrollment alone cannot cover that tail. |
| iii. Seccomp creation trap | A correctly installed trap could precede creation. Installation after exec leaves an interval to prove. `CONT` at exec suppresses A23’s exit discriminator. Switching only at a delivered exit leaves the direct branch unresolved. |
| iv. Use creation event | Child already exists. No pending creating entry, pre-creation site/operand check or direct enrollment witness. |
| v. Create in native helper | Even if exec later preserves its TID, creation precedes the verified Python service image and completed service pin. A child of a separate helper also changes parentage. |
| vi. Register every transit cut | Exact schedule would carry coverage. Direct enrollment needs its first registered successor. Delivered enrollment uses the successful exit resume. |

| Option | Evidence on count, TID or order deviation | New surface | Verdict |
|---|---|---|---|
| i | Keep first excess, wrong or unpaired wait and last durable attempt. Refuse under §4. | Private per-launch cap, native stop class, direct successor and replay | **Adopt conditionally on a qualified profile.** |
| ii | After loss, only the durable prefix is certain. A survivor cannot reconstruct how many attempts ran or their targets. | Standing release permission and crash-volatile evidence | Reject. Mid-transit loss defeats A23’s loss-free proof. |
| iii | Retain actual event and syscall-info operation. A seccomp stop reports `SECCOMP`, not `ENTRY`. Wrong or missing trap cannot qualify A20. | Service/filter installation, `no_new_privs` or appropriate privilege, pinned filter bytes and inheritance, `PTRACE_O_TRACESECCOMP`, new classifier and branch rules | Reject. |
| iv | Child ID records the late event. It cannot recover a skipped entry on any TID. | Weakens A20 and redefines omission | Reject for A23’s filed reason. `record.md:4882,4890`. |
| v | Image, site, chronology or parent mismatch persists in birth and exec originals. | Changes launch, creator identity and A20 admission | Reject. `record.md:4352,4398,4404`. |
| vi | Retain first extra, missing, reordered or wrong-TID cut. For m ordinary returning calls there are 2m stops. Full §E chains add 6m canonical lines plus ACKs and returns. | Exact schedule, positions, byte and deadline budgets | Reject. The pinned sources supply no numeric m or complete schedule. |

For iii, the trap observation would be reader-native. Proof of the installed filter, activation before any eligible call, and coverage of all creating syscall variants would still be necessary.
Other matching calls, including process creation behind `subprocess.run`, need their own dispositions. J2’s options omit the seccomp event, and `reader_syscall` requires event zero. `custody.py:1706`; `reader.c:52–53,196–217`.

## 3. Decisions

1. **Meaning amendment to service release authority.** Keep A19/A23’s eight named launch rows. Add one independently registered, bounded class of native transit observations outside those rows. This widens the set of releasable service stops without holder consumption. It does not turn every occurrence into a named launch cut. `design.md:164,178,186`; `record.md:4241–4255,4905–4913`.
2. **Meaning amendment to enrollment and §D prefix replay.** Supersede A23 §4’s direct-successor restriction and §6’s instruction to wait straight through to creation.
   The first qualified durable entry after the event resolves direct passage. Every subsequent transit release needs its own original. The delivered-exit completion test stands. `record.md:4915–4919,4927,4969,4983`; `protocol.md:153–155`.
3. **Clarification of A20 ownership.** Its completed-pin predicate now resolves through decision 2. Its admission order, creating-site comparison, three releases, join and first client `held` retain their filed meanings.
   The §D milestone arrows and §E positions stand. File the binding sentences in §§7–8 with Round D registration and Round B-2 reducer vectors respectively. `record.md:4390,4404–4414`; `protocol.md:134,165,220`.

## 4. Service startup transit and enrollment

**Register before launch.** Against the A26-qualified checkpoint bind B, inactive LV01 `prepare-store`, both unspent nonces, service launch and image pins, interpreter/loader/script and route, native reader source and predecessor, sole wait owner, tracing mode, frozen earliest deadline, permitted ordinary startup syscall class, and A20’s independent creator/site/flags/parentage profile.
Resolve the actual birth and handle at join. Round D freezes a finite integer K for this profile before launch. It bounds **actual transit waits and attempted transit releases**, counting entry and exit separately, including failed attempts. The optional exec exit and the A20 entry have separate authorities.
Require evidence for the pinned build and route, journal-byte capacity and timing with durability enabled. A missing or unsupported cap refuses admission. A pinned fixture count is evidence for that execution. Freezing a qualified budget and refusing the first excess makes the permission bounded.
One count is no upper-bound proof for all interpreter paths. A27’s objection therefore stands for an unqualified profile. No number is established here. Charge samples, closes, stop and resume fsyncs, barriers and waits to the original deadline. Never extend it. `record.md:5575,5591`; `design.md:164`.

**Discriminate before release.** Start with the checked exec entry, verified slot-6-free event on the joined service, durable full birth and its successful traced event resume. Take the first actual service wait under the same wait owner. A first EXIT must satisfy A23’s entry-linked zero-result rule.
Its fsynced `exec_return` and successful recorded exit-targeted resume complete enrollment. A late exec exit refuses. On the undelivered branch, the first actual wait must be a qualified ENTRY. The fsynced first transit entry, linked continuously to the successful event resume and full birth,
**establishes completed service enrollment while that entry is pending**. If creation is immediate, the fsynced matched `clone_entry` remains A23’s direct witness. Emit no omitted-exit original, result, resume or position. Silence cannot establish enrollment.

At each entry test registered cuts and every process/thread-creating form before the ordinary-transit predicate. A matching LV01 creating entry ends transit. A creating call with a mismatched site, image, ABI,
TID, operands, flags or parentage cannot fall through as ordinary. A separately registered A19 infrastructure birth owes its own complete chain. Reject an incompatible schedule before entering this traversal.

**One original, one attempt.** Match the actual stopped service to its birth, handle, tracer, route, registered native predecessor and next legal operation. Require event zero, syscall-stop signal, full amd64 syscall-info and an allowed entry or the exit of the one outstanding, successfully continued transit entry.
Resolve the exit’s number from that entry. An ordinary `close` has no client close-release authority. Finish the stopped-task sample and checked closes. Fsync a native `stop` classified as service transit. Retain B/profile and birth/handle references, source position and predecessor, preceding resume, transit ordinal, actual TID,
raw wait/status/event, sample reference, time, deadline, syscall-info length, arch and op. Retain the entry number or the paired entry reference and actual exit result/error. Exclude arbitrary operands and payloads. Before ptrace, verify the exact pending original and unused attempt, apply registered reader barriers, and recheck handle,
tracer, peer/lease liveness, cursor, loss, cap and deadline. Reserve the attempt once. Only the reader issues `PTRACE_SYSCALL`, signal zero. Append and fsync native `resume` with stop reference, TID, purpose, actual request/signal, begin/end, return and errno. Credit only durable success. Never retry an uncertain attempt.

Keep syscall tracing continuously from event release through the matching A20 entry. Reconcile every actual wait, original and attempt at consecutive native positions under the loss veto.
At A20 retain **that same wait** and its full `clone_entry` pending. Check the completed service pin and entire traversal before A20’s one entry release. Transit grants zero releases on that entry, zero §E positions and zero nonce spends.

**Refuse at the first deviation.** Wrong birth, TID, role, handle, LV02 route or creating profile gives `packet_binding`. Excess, unsupported budget, missing/duplicate wait, unknown operation, wrong order, signal/group-stop/unexpected event, stale position, failed sample/close,
dropped original or unsupported coverage gives `reader_coverage_required`. Expiry gives `deadline`. Preserve the offending observation without releasing it. Loss or uncertain continuation latches `inspection_only`. Preserve failed attempts and errno, any torn tail and the last durable prefix.
A completed pin remains historical evidence but cannot admit a creator after loss. A26’s checkpoint observation ends at its registered boundary. A27 separately governs each designated client through its authenticated pre-spend receive. `protocol.md:159,187,226,251–253`; `record.md:5636–5642`.

At this cut use ordinary loss targeting: last complete §E session tip, affected source’s last covered cursor and first unknown byte, detector birth/time and actual physical positions.
Transit creates no outstanding §E `held`; `pending` is null. Preserve native pending-stop and release evidence separately. A live holder can record observed peer loss and before/after/overlap/unknown ordering. `holder.c:5526–5566`.

Only the surviving controller attributes `reader-death`, extends its own cursor and reports affected reader coverage. On holder death the surviving reader vetoes all pending releases.
Poll through waits and blocking work, disarm on loss, retain shutdown/reap evidence and treat uncovered effects as unknown. Neither survivor manufactures a reader record or applies the genesis-specific target. `design.md:137–141`; `protocol.md:187,251–253`.

## 5. Insertions

`record.md` after `:933` and blank `:934`, before `:935` “## What acceptance does not change”:

> ## Addendum 28 · Custody service startup before the LV01 creating entry (round A-29)
>
> **Cause.** Attempt 39 stopped before editing. Both service exec orders can leave the reader holding an interpreter syscall before A20’s creating entry.
>
> **Authoring.** Read-only design against chain 98, `0757d2350215ad8525f590fed0fac52b9fd95b49`.
>
> **Review.** Cross-family review pending at authoring. The parent records the disposition at filing.
>
> **Decision.** Register a bounded LV01 service traversal. Each matched, fsynced native transit stop authorizes one traced continuation of its own TID. On direct passage the first durable matched entry establishes the service pin. Require the complete chain to the still-pending creating entry.
>
> **Change control.** This widens native service release authority and amends A23 direct enrollment and §D prefix replay. A20 owns the creating entry, A18 owns the child’s initial release, and A27 owns its client traversal. Owner veto stops Round C and reopens this decision.

`protocol.md` §D after `:155`, which ends “Launch leaves workload empty and both nonces unspent.”:

> Apply addendum 28 §4 from the service’s traced exec release. Complete enrollment on the successful recorded paired-exit resume or on the first qualified, fsynced direct entry. Require continuous bounded native replay through the pending LV01 creating entry before its A20 release. Keep the qualified checkpoint, empty workload and both unspent nonces.

`protocol.md` §E after `:228`, which ends “An undelivered exit occupies no position.”:

> Each registered service transit occurrence before LV01 creation uses its own fsynced reader-native stop and one linked zero-signal `PTRACE_SYSCALL` attempt under addendum 28 §4. These originals occupy only the native stream. They produce no holder sample, stop ACK, consume, consume return or §E position. The creating entry takes its own addendum 20 release.

`design.md` after `:186`, which ends “continuous evidence of direct passage to the registered LV01 creating entry.”:

> During the registered LV01 service startup traversal, the reader may release each qualified ordinary syscall stop once on its own durable native original, within the frozen stop cap and deadline. On undelivered exec exit, the first matched entry establishes enrollment. Keep syscall tracing and reconcile all continuations before releasing the separate A20 creating entry.

The binding Round D and Round B-2 insertions are quoted in §§7–8 at the placements specified in §3.

## 6. Round C consequence

Project `wait_stop`, `reader_syscall`, stopped-task sampling, `simple_stop`/`bootstrap_record`, enrolled append/fsync and `subject_resume`. Select the actual service TID and registered transit purpose.
J2’s pre-exec `bootstrap_step` guard rejects the exec’d child. Its close-entry selector requires a registration-aware distinction for ordinary startup `close`. `reader.c:196–217,717–733,781,1586–1592,2064–2134`; `record.md:4967–4969,5676`.

Keep K, observed count, one-use pending reference, paired entry and attempt result in per-launch native state. Use the existing handle/peer, tracer, lease, cursor and deadline checks across waits and durability work.
The private profile gains the required cap and the native stream gains a transit classification. No new wire key, syscall, refusal reason, channel, §E tag or `_Static_assert` is required in the four Round C files.

Statement for both `PROJECTIONS.md` and `DELTA.md`:

> Show both exec orders, the direct enrollment original or successful exit-targeted resume, the frozen cap, every native stop/attempt pair, source and fd lifetimes, checked closes, durability and deadline costs, loss boundaries and frame bounds. Show the same pending A20 entry, its separate release, the durable child join and the first client consume before any request spend.

## 7. Round D scope

Binding insertion with per-stop registration and release:

> Before launch, qualify and freeze the LV01 service profile, actual-wait cap, byte budget, tracing mode, native source, creating predicate and deadline, then verify the observed exec branch, enrollment original, each one-use transit release and continuous coverage to the still-pending A20 creating entry.

Round D owns live identity and site matching, branch delivery, cap adequacy for the pinned route, actual fsync and timing, and survivor evidence. A source-level `os.fork()` or a synthetic replay cannot supply those observations.

## 8. Round B-2 scope

Binding insertion with reducer and canonical-vector coverage:

> Replay both service exec orders through bounded transit to the same pending LV01 creating entry, require the branch-specific enrollment proof and every linked successful release, and reject excess, misbound, interrupted, missing or replayed observations before creator admission or nonce spend.

Extend the inactive `checkpointed → checkpointed` service-prefix validator in `transition`. Track unresolved exec, branch-specific pin, native cursor, counter, outstanding pair, pending attempt and arrival at A20.
Require the pin plus complete transit at creator release and the same pin at first client `held` and request. Keep native progress outside `_ingest`, `check_ack`, `check_context`, workload state and milestone `_pair`.

The ordinary `loss` transition still vetoes unconditionally. Invalidate transit release and admission eligibility, retain the validated native prefix and independently validate any survivor row against the ordinary target. Preserve A26 checkpoint qualification and A27 client-prefix validation. `prep_types.py:559–592,631–682,700–733,750–774`; `record.md:4983–4989,5696–5699`.

Positive vectors cover event → transit → creating entry and event → exit → transit → creating entry, immediate creation on either branch, an ordinary close and exactly K transit stops.
Check every reference, both child-wait arrival orders, durable join, three A20 successes, first client consume and one authenticated LV01 spend. Native steps leave §E positions, `active=None`, workload and both unspent nonces intact.

Negative vectors cover K+1, missing cap, wrong TID/route, signal, group-stop, unexpected event, unregistered creating call, late exec exit, unpaired return, deadline, failed or uncertain attempt, reused stop, dropped wait/resume and cursor gap.
Inject loss before release, across ptrace and after success before durable credit. Check survivor cursor, target, null pending and no retry, creator release or new spend.

## 9. Residual

Checkout and bundle matched chain 98. The tree was clean, input lengths and digest prefixes matched, and attempt 39’s final message and status matched their echo. No G4 image has been executed.
No supplied fixture measures this interpreter’s startup stop count or establishes an adequate numeric cap, timely fsyncs or the actual LV01 creating site. A positive live traversal therefore remains unqualified.

Round C implementation, function dispositions, projections, frame bounds and both builds remain unverified. Round D owns live registration and coverage. Round B-2 owns synthetic branch, refusal, loss and nonce-state checks. The cited existing vectors exercise request and held-stop behavior. `test_g4_protocol.py:115–133,154–160,252–263,598–618`.

## 10. Owner sentence

Approve or veto one reader-native `PTRACE_SYSCALL` per qualified, fsynced service transit stop within the frozen LV01 cap and deadline, with direct enrollment at the first durable matched entry, preserving A20’s separate creating-entry release, holder and client consume chains, §E positions and each nonce’s sole spend at its authenticated request.

```text
ADDENDUM_A29_START
HEAD=0757d2350215ad8525f590fed0fac52b9fd95b49
quotes_checked=151
files_written=0
ADDENDUM_A29_END
```

# B4 W3 · G4 reader binding · addendum 28 filing note (parent)

Addendum 28 (round A-29) was filed at chain 99 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 3, anchors_checked=91) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-26T01:43:34Z–01:52:16Z (`E/b4-w3-g4-bind-addendum-28-review-r1.log`, SHA-256 `9e1db6bfcefb370b2d5c1bf2652ec1cfa09bd1890b856269d026c7480efaeff5`), on the reviewed text `E/b4-w3-g4-bind-addendum-28-r2.md` (180 lines, SHA-256 `7e586c5c14cb678d09e346867d3e28bf32e8e0a1f7c29cb447504621f44f669b`). That text is the author’s form-only revision r2 of its own final message `E/b4-w3-g4-bind-addendum-28-raw.md` (155 lines, SHA-256 `3b02544f4acc97549bc7a19c9ba44879fbd78089a9ed0b83f41e2aa125d3af71`; copied by program from the last `codex` block of `E/b4-w3-g4-bind-addendum-28-attempt1.log`, the stream copy `:2299–2453` identical to the echo copy `:2456–2610`; `E/extract-raw-a29.py`). The raw had twenty-nine lines over the 400-character form limit — raw lines 7 (423), 8 (412), 10 (411), 11 (406), 14 (430), 25 (420), 39 (420), 44 (403), 45 (429), 49 (434), 51 (423), 53 (445), 55 (419), 57 (435), 59 (418), 61 (418), 63 (445), 65 (446), 67 (426), 69 (435), 71 (430), 73 (415), 75 (441), 109 (441), 111 (434), 131 (431), 135 (422), 137 (419), 141 (405) (twenty-one prose paragraphs, seven numbered items and the iii row of the first §2 table) — and five lines with LaTeX-style marks (`\(K\)`, `\(K+1\)`, `\(m\)`, `\(2m\)`, `\(6m\)` at raw 37, 51, 111, 135, 137), and re-wrapping alone would have exceeded the 180-line limit, so the author re-wrapped those lines, split the first table into two, replaced each `\(x\)` by `x` and merged four adjacent paragraph groups (raw 49–53, 55–57, 61–65, 69–71; only the blank lines between them removed) read-only (`E/b4-w3-g4-bind-addendum-28-r2-task.md`, SHA-256 `f76c571b4bc33489e2ca7b2c479aea38ccdeedd4847a93a35ff69e17068dcc67`; `E/b4-w3-g4-bind-addendum-28-r2.log`, 2026-12-26T01:31:07Z–01:33:14Z, 26,332 tokens, lines_opened=164, quotes_checked=24, files_written=0) and the parent spliced its twenty-four blocks by program (`E/splice-a29-r2.py`, `E/b4-w3-g4-bind-addendum-28-r2.diff`, SHA-256 `9f6295fca41b5f8e875357ab1f981a6fce9faea678e4b8e21c707aa1260619fd`), verifying whitespace-token identity of every block after the `\(x\)` → `x` substitution, the blank-only merges and the verbatim cell mapping of the split table (Table A takes the original columns 1–3, Table B the columns 1 and 4; all original header and body cells once, each option cell of the first table twice; re-verified at this filing); the longest r2 line is 395 and the filed text (r2 lines 1–173) is within the 180-line limit. The raw was authored read-only by `codex gpt-6.2-astra`, attempt 1, 77,886 tokens, quotes_checked=151, files_written=0, 2026-12-26T01:18:56Z–01:23:05Z, on the task `E/b4-w3-g4-bind-addendum-28-task.md` (SHA-256 `58967b2bf0fbeba3be051aab8d348341ad45595dc888ce5f3845c6497398c7be`), which the author corrected in one place: the parent had cited the service’s lock and listener line as `custody.py:1117`; the author’s §1 item 5 gives `custody.py:1116` (the `with campaign_lock(registry.fd), private_listener(path) as listener:` line; `:1117` is `try:`), and the parent confirmed the author right. The copy filed below is byte-identical to the r2 file, status block included (the §5 insertions carry none of it). The cause was Round C attempt 39 (`E/b4-w3-g4-impl-c-attempt39-blocked.log:7162–7181`): the service is `/usr/bin/python3 -I scripts/b4/custody.py service` (`g4-bind-design.md:79` at HEAD), so after the verified exec event — or the paired `execveat` exit — is released with `PTRACE_SYSCALL` the first actual wait is an interpreter-startup syscall entry; A23 §4 required the first actual service wait to match the LV01 creating entry (`record.md:4915` at HEAD), §6 said “Then wait for the creating entry” (`record.md:4969`), and J2 returns a non-exit first wait pending with no release (`reader.c:2124–2134`). Review r1 dispositions: BR-1 the gap is real, the J2 reading is right and §1’s stop list is complete for both exec orders; BR-2 each transit original is exact and the per-stop reader-native fsync mirrors A24 and A27 §6, with the 2K fsyncs charged to the frozen deadline and their adequacy a Round D item; BR-3 a measured-then-frozen cap K answers A27’s objection for the pinned execution only, and the K+1 refusal is fail-closed; BR-4 enrolling the service at its first durable direct entry is sound and the late-exit refusal is right; BR-5 `reader_syscall` supplies the syscall number and operands for the creating-form test, and `provision_child` is the G1 job path, not the LV01 client site (Round D registers the site); BR-6 the three-reason partition matches `protocol.md:130` and A27 §4; BR-7 the Round B-2 validator extension and vectors are consistent and complete; BR-8 all four anchors exact; BR-9 the J2 claims (pre-exec `bootstrap_step` guard, close-entry selector) and the form invariants are confirmed; BR-10 no lighter option is sound (a seccomp stop would need a new classifier because `reader_syscall` requires event zero). SHOULD-1 — §4’s “A pinned fixture count is evidence for that execution” does not say which fixture and could be misread as the D3(a) measurement; the reviewer suggested adding “This count is a Round D registration measurement of the pinned interpreter’s startup stops, distinct from the D3(a) paid-call measurement, which is never re-run”; recorded, not substituted, for the author’s next revision. SHOULD-2 — no §I row names the transit cut (the same SHOULD A27’s review raised for its receive gate); the reviewer suggested an O-series/F-series §I row (count/order/coverage → `reader_coverage_required`, binding mismatch → `packet_binding`, expiry → `deadline`, loss → `inspection_only` with null pending) or an explicit statement that the transit cut reuses the ordinary loss row; recorded, not substituted. SHOULD-3 — the record insertion’s Change control names “A23 direct enrollment and §D prefix replay” but not A23 §6 (superseded at `record.md:4969`) and does not say A19’s eight launch rows are kept; the reviewer supplied a replacement line; the line is filed as the author wrote it and the completion is recorded for the author. Decisions 1 and 2 are meaning amendments and decision 3 a clarification, filed under the owner’s standing directive, reversible by veto; §10’s owner sentence is the change-control instrument. The parent applied the reviewed text: the record section was inserted after the addendum 27 section (after its Change control line `:933` at HEAD `0757d235`, before the blank `:934`), verbatim with the “> ” insertion markers removed and its “review pending” line included, this note being the disposition it announces; `protocol.md` gains the §D paragraph after `:155` and its blank `:156` and the §E paragraph after `:228` and its blank `:229` (456 → 460 lines; the milestone table, the §E rows, the §I rejection table and every L row are unrevised); `g4-bind-design.md` gains the paragraph after `:186` and its blank `:187` (384 → 386 lines). The Round D sentence (§7) and the Round B-2 sentences (§8) bind those tasks when they are written. The Round C task edit (§6 consequence, §8 vectors, the task rules and the re-pinned line numbers, including `custody.py:1116`) is applied with the task re-pin. Line numbers at HEAD `0757d235` are cited as such; after this filing every record line from `:934` shifts by 12 (the section) and the copy filed below is new (199 lines appended); every protocol line from `:157` through `:229` shifts by 2 and every protocol line from `:230` by 4; every design line from `:188` by 2.

# B4 W3 · G4 reader binding · Addendum 29 (round A-30) · Custody service transit from the LV01 creator return to the LV02 creating entry · as filed (E/b4-w3-g4-bind-addendum-29-r2.md)

# B4 W3 · G4 reader binding · Addendum 29 (round A-30) · Custody service transit from the LV01 creator return to the LV02 creating entry

## 1. Gap confirmed

**The LV01 `clone_return` uses `PTRACE_SYSCALL`. The next ordinary service stop has no filed release.** Attempt 40 read the selector correctly. In `subject_resume`, `exiting` means `purpose == "exit_only"`. That purpose requires a pending `PTRACE_EVENT_EXIT`. A syscall-info `EXIT` reporting the new child PID is a different observation. `reader.c:717–741,779–786`, `record.md:4418,4476–4478`.

1. **Departure.** A20 gives the creating entry, creation event and paired return one release each. The reader fsyncs the matched join against B before the return-targeted `trace_step`. The child remains stopped for its own A18 consume. The holder supplies no creator consume or barrier. `record.md:4414–4426`, `protocol.md:167,222`.
2. **First service wait.** On uninterrupted progress under that `trace_step`, the next syscall entry stops the service before the syscall executes, at latest at the syscall needed to receive the request. Its number is unknown. A8 already depends on traced continuation from `fcntl` entry to return and from that return to `execveat` entry. `reader.c:2064–2084`, `record.md:2209,4871–4873`.
3. **Ordinary calls.** Interpreter work, connection handling, peer checks, timeout setup and `recvmsg` can each entail syscalls. Each actual returning syscall presents an entry and paired exit under continued syscall tracing. A blocked receive may have its entry before the client can send and its exit afterward. Other TIDs can stop meanwhile. `custody.py:539–559,964–971,1442–1456`.
4. **Authenticated receive.** The service checks the actual peer, canonical datagram, ten P:71 fields, fd-6 context and ordered predecessors.
   A27 requires a service-owned receive original and successful fsync, reader reopen and fsynced qualification, then admission of that same pending occurrence. Neither a `recvmsg` exit nor an `fsync` exit proves the whole gate. `record.md:5631–5643`, `protocol.md:165`.
5. **LV01 work and reply.** The sole N1 spend precedes typed job construction. The success path dispatches, obtains the receipt proof and sends the reply. Then the request loop can advance.
   Syscalls for that work and preparation for the next creation can stop the service. LV01 workload cuts retain their own registrations. Only the qualified seal/consume pair establishes `LV01 verified`. `custody.py:974–980,1445–1456`, `protocol.md:139,250`.
6. **Possible other creation.** The lock/listener at `custody.py:1116`, nonce at `:1120`, fork at `:1121` and child `exec_g1` at `:1128` belong to the `"provision"` job at `:1431`. Neither this path nor `subprocess.run` at `:1706` establishes a preparation client site. The G1 provision fork is excluded in preparation. No supplied registration admits a counter subprocess here. `design.md:95–97`.
7. **Interruptions at any point.** Signal delivery, including a possible `SIGCHLD`, group-stop, unexpected ptrace event, service exit event or terminal wait can intervene.
   A child's exec, `PTRACE_EVENT_EXIT` and terminal wait belong to the child. A service exec or exit belongs to the service and interrupts this route. Preserve actual TID, status and order. `reader.c:52–53,196–217`, `protocol.md:204,255`.
8. **LV02 boundary.** After the qualified LV01 pair, the required service order is matched creating `ENTRY` → fork/vfork/clone event with child ID → paired positive return. The newborn wait can arrive early on its own TID.
   Join before return release. The LV02 client's launch, send and authenticated `admit-local` receive follow its birth. That request cannot authorize reaching the birth. `record.md:4571–4593`, `protocol.md:169,224`.

Under a hypothetical `PTRACE_CONT` at the LV01 return, ordinary entries **and exits** would be suppressed. The first service report would be the first actual reportable signal or event, if one occurs, or termination.
On a clean path with no earlier report it could be the LV02 creation event, already past entry. No particular earlier service stop or authorized re-arm is filed. `record.md:4902,5618–5619,5640`.

A28 deliberately ends at the LV01 entry. A20 and A21 deliberately cover three creator stops apiece. The uncovered interval between them is an omission. A27's `CONT` is client-specific.
An ordinary workload `held` needs an active row **and** the exact registered stop. N1 is inactive before admission and cleared at verification. Even while active it grants no blanket service release. `prep_types.py:668–678,700–720`.

As filed, the reader must hold or refuse the first unmatched service stop. No pinned-build observation reaches the LV02 entry. The lane entry refuses preparation, the session loop supplies no observed client-creating site, and attempt 40 built and executed nothing. `record.md:4529,5825–5826,5914`, `lane.py:1012–1020`, `E/b4-w3-g4-impl-c-attempt40-blocked.log:7211–7230`.

## 2. Options evaluated

| Option | Authorizing observation and form | Who releases and with which request | Coverage and tracing at LV02 |
|---|---|---|---|
| i. Bounded service transit | A20's durable return for departure, then each independently matched, fsynced ordinary entry or paired exit | Reader, one zero-signal `PTRACE_SYSCALL` per pending original | Actual stop/attempt chain on one enrolled TID to the still-pending A21 entry |
| ii. `CONT` and re-arm | Return for departure only. Would need an independently registered, fsynced service stop before creation | Reader, `PTRACE_CONT`, then `PTRACE_SYSCALL` at that stop | No deterministic earlier signal-delivery, group or seized-task stop, fork/vfork/clone, exec or exit event. Another TID's wait cannot re-arm this one |
| iii. Use creation event | Return for departure, then actual event/status and event-message child ID | Reader, `PTRACE_CONT` to event | The kernel has created the child. Tracing from the event can obtain a return but cannot recover the pending entry, site, operands and flags check |
| iv. Register receive | Return for departure, then proposed receive-entry original | Reader, `PTRACE_CONT` to proposed cut | `recvmsg` entry is suppressed. The service-owned authenticated receive is a later application original, with no ptrace stop at which to re-arm |
| v. Name every syscall cut | Exact independent schedule, actual original per cut, holder consume for each §E cut | Reader, one `PTRACE_SYSCALL` per authorized stop | A complete schedule could retain continuous tracing. For m ordinary returning calls it must cover 2m stops, plus separately governed cuts |

| Option | Evidence on deviation | New surface | Verdict |
|---|---|---|---|
| i | Preserve first excess, misbound or unpaired wait, last durable attempt and actual cursor | Separate window registration, cap and §D replay | Adopt conditionally for the window in §4 |
| ii | Preserve actual request, first reportable wait and missing interval. Injecting a reader or holder signal changes the subject schedule | Independent re-arm cut and release authority | Reject before switching. J2 options supply no such gate |
| iii | Preserve the late event and any auto-attached initial wait. The entry original is missing | Replacement of A21's pre-creation gate | Reject under A23's filed rationale |
| iv | Preserve actual service receive if reached. A successful reply still supplies no service entry wait | New cut and mechanism to stop at it | Reject |
| v | Refuse first extra, missing, reordered or misbound cut. Full §E treatment adds 6m canonical lines, ACKs and returns | Exact schedule, holder registrations, positions, bytes and time | Reject. No numeric m or complete schedule is supplied |

A27 rejected unbudgeted traced transit. A28 admitted a class only for a qualified profile. Deferred fsync loses evidence across a crash. A seccomp event supplies `SECCOMP` where `reader_syscall` requires event zero and `ENTRY`. Neither changes the verdict here. `record.md:4894,4902,5587,5603,5770,5788–5793`.

## 3. Decisions

1. **Meaning amendment to release authority.** Reuse A28's native stop and attempt predicates under a separate registration for this interval. The reader gains authority to continue ordinary service stops without a holder consume.
   A28's startup endpoint, enrollment rule and startup K keep their filed scope. No release follows merely from being between cuts. `design.md:164,188`, `record.md:5808–5811,5820–5826`.
2. **Meaning amendment to §D prefix admission.** Open the window on A20's successful recorded return release. Require its covered prefix through the A27 LV01 receive at spend, and the complete window at A21 entry admission.
   Carry it across the active LV01 work and qualified pair. A20 completion and the three releases at each birth keep their meanings. `protocol.md:165,167,169`, `record.md:4418,4571–4585`.
3. **Clarification of mode and ownership.** A27 continues to govern the client. A20's return and every service transit release here select `PTRACE_SYSCALL`. No re-arm is needed or authorized. The new registration adds a native release class. The named creator cuts, milestone arrows and §E positions retain their filed meanings. `protocol.md:222,224,228,232`, `reader.c:723,779–786`.
4. **Binding placement.** File §7 with Round D per-stop registration and release, and §8 with Round B-2 reducer and canonical-vector coverage. The §5 insertions supplement the existing A20, A21 and A28 notes at their chain-100 anchors. `record.md:5880–5895`.

## 4. Service transit after the creator return

**Register before launch.** Bind B, the qualified checkpoint, enrolled service birth, exact TID, live handle, image, interpreter/script, authorized route and ordinary syscall class, sole wait owner, native sources and predecessors, applicable barriers and earliest deadlines.
Bind the A20 departure, both request registrations, expected LV01 milestone proof and full A21 endpoint profile. Resolve future identities and proofs only when observed.

Freeze a finite window-specific K, native byte capacity and timing budget independently of A28's startup K. K bounds actual ordinary transit waits and separately bounds attempted transit releases, counting entry and exit separately and failed attempts once. The A20 departure and A21 endpoint have their own authorities. Keep one counter history across receive, spend, reply and LV01 verification.

Require a qualified budget before enabling the route. Each successful ordinary stop costs two reader-native fsyncs, one before ptrace and one for its result. For m returning ordinary calls that is 4m reader fsyncs, in addition to the service's receive fsync, reader qualification, workload and seal proofs. Charge actual bytes, samples, closes, waits, barriers, job work, reply and creation setup.

Apply the earliest applicable deadline throughout, including the request's two-second limit starting at `service_request`. Neither the window nor a phase change restarts that clock. No supplied count or timing establishes feasibility. Refuse an unsupported profile before launch and a late occurrence at its actual cut. `custody.py:967–980`, `design.md:164`, `record.md:5809–5811`.

**Open and discriminate.** Require A20's fsynced return, matching durable join and successful return-targeted traced resume. Keep the newborn pending. On the first service wait expect an entry. Thereafter require the next legal operation on this TID. Reconcile interleaved waits and originals from other registered TIDs at their physical positions and under their own authorities.

At every entry test registered cuts and *all* ABI process/thread creation forms before ordinary transit. Test site, image, syscall, operands, flags, TID, phase and parentage. A matching A21 entry ends transit. A wrong or premature creation, including the job fork or creation behind a subprocess, cannot fall through. This applies A28's exclusion to the new window. `record.md:4573–4581,5817–5818`.

A separately registered infrastructure birth or workload cut owes its complete filed chain. Refuse a profile whose intervening service cuts cannot be reconciled under their own authorities before departure.
If the kernel has already auto-attached an unexplained child, retain its initial wait and actual creator event/ID if available, keep it stopped, disarm siblings and account for shutdown and reap. Never run it to discover its role.

**One stop, one attempt.** Require the registered handle, tracer, stopped-task sample, event zero, `SIGTRAP|0x80`, sufficient amd64 syscall-info length and allowed `ENTRY`, or `EXIT` paired to the one outstanding successfully continued entry. Finish applicable reads and checked closes. Fsync a reader-native `stop` before release. `reader.c:196–217`, `record.md:5820–5823`.

Retain B/window, service birth/handle, native position and predecessor, preceding service resume, ordinal, raw TID/status/event, sample reference, stop time, deadline, syscall-info length/arch/op, entry number or paired entry reference and actual return/error.
Exclude arbitrary arguments and payloads. A named creating entry retains its own full A21 operands. An ordinary `close` acquires no held-close authority.

Recheck the exact pending durable original, unused attempt, count, handle, tracer, live peers, lease, native cursor, barriers, loss veto and deadline immediately before ptrace. Reserve once.
Only the reader issues zero-signal `PTRACE_SYSCALL`. Append and fsync `resume` naming the stop, TID, purpose, actual request/signal, begin/end, return and errno. Credit only durable timely success. Never retry an uncertain release.

**Coverage and handoff.** Maintain syscall tracing continuously on the service. Reopen and reconcile every stop and attempt from the spent A20 return, including interleaved registered originals.
At the LV01 spend require the service prefix through the authenticated receive and A27's independent client-release/receive qualification. Enforce the service's pending-occurrence gate before consumption or construction. `record.md:5631–5643`.

After the qualified LV01 pair require `active=None`, empty new-row work, N1 spent and N2 unspent. Retain the *same* actual LV02 creating wait and fsynced `clone_entry` pending.
Verify the whole traversal and all A21 predicates before A21's one entry release. Transit issues zero attempts on that entry. This registration ends there and grants no open-ended tail after the LV02 return. `protocol.md:169,224`.

**Refusal and loss.** Wrong TID offered as service evidence, wrong birth, role, site, flags, route, parentage or creation profile gives `packet_binding`.
A missing or unsupported cap, K+1, signal/group-stop, unexpected event, unsupported operation, unpaired exit, missing endpoint or original, duplicate/replayed position, failed sample/close or unproved tracing gives `reader_coverage_required`. Expiry gives `deadline`.
Preserve the offending wait and last durable prefix. Refuse an early LV02 entry even if a seal appears later. A failed attempt retains its errno and closes admission. Loss or uncertainty across ptrace or its result fsync latches `inspection_only`.
Disarm, preserve torn bytes and actual spends, and leave effects beyond coverage unknown. A late original cannot repair a gap. `record.md:4591–4593,5648–5654,5828–5836`.
A26 ends at its checkpoint observation. For ordinary transit loss use the last complete §E tip, actual detector birth/time, affected source's last covered cursor and first unknown byte. Transit creates no §E pending hash.
Use null when none exists and preserve an independently outstanding §E `held` hash when one does. Keep the native pending stop and attempt separately. At an actual seal cut apply its filed target rule.

A live holder records the peer loss and before/after/overlap/unknown ordering it can establish. Only the surviving controller attributes `reader-death`, extends its own cursor and reports affected reader coverage. On holder death the surviving reader vetoes release. Preserve actual shutdown, terminal and reap evidence. `holder.c:5526–5566`, `design.md:137–141`, `protocol.md:189,252–257`.

## 5. Insertions

`docs/acceptance/b4/w3/g4-bind-design-record.md` after `:945` and blank `:946`, before `:947` “## What acceptance does not change”.

> ## Addendum 29 · Custody service transit between client births (round A-30)
>
> **Cause.** Attempt 40 stopped before editing. The LV01 creator return spends its traced release before the service can authenticate and durably record the request. A21 later requires the LV02 creating entry.
>
> **Authoring.** Read-only design against chain 100, `36c3f809d883d3e2d6b6d8cb3d8a948926bffe77`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** Under addendum 29 §4, register the interval from the successful LV01 creator-return release to the pending LV02 creating entry. Each matched, fsynced ordinary service stop authorizes one traced attempt within its own window budget. Require continuous replay through the LV01 receive and through arrival at A21.
>
> **Change control.** This widens native service release authority and amends §D prefix admission. Each creator, client, request and seal retains its filed authority. Owner veto stops Round C and reopens this decision.

`scripts/b4/g4/protocol.md` §D after `:169`, ending “the LV01 nonce spent and the LV02 nonce unspent.”

> From the successful LV01 creator-return release, reconcile the service’s separately bounded native traversal under addendum 29 §4. Require coverage through the authenticated LV01 receive before spend. Carry the native position across the qualified LV01 pair and require complete replay to the pending LV02 creating entry before its addendum 21 release.

`scripts/b4/g4/protocol.md` §E after `:232`, ending “The creating entry takes its own addendum 20 release.”

> Between the LV01 creator return and the LV02 creating entry, each qualified ordinary service stop takes one reader-native, zero-signal `PTRACE_SYSCALL` on its own fsynced original under addendum 29 §4. Fsync its linked attempt. These originals occupy no §E position and obtain no holder sample, consume, ACK or consume return. The matched creating entry takes its own addendum 21 release.

`docs/acceptance/b4/w3/g4-bind-design.md` after `:188`, ending “before releasing the separate A20 creating entry.”

> Keep syscall tracing on the enrolled service from its released LV01 creator return to the registered LV02 creating entry. Within the independently frozen window cap and deadline, the reader may continue each qualified ordinary stop once on its own durable original.
> Reconcile the LV01 receive and spend under addendum 27 and hand the pending creating entry to addendum 21 after the qualified LV01 pair.

The binding Round D and Round B-2 insertions are quoted in §§7–8 at the placements specified in §3.

## 6. Round C consequence

Project `wait_stop`, `reader_syscall`, stopped-task sampling, `simple_stop`/`bootstrap_record`, enrolled append/fsync and `subject_resume` for the actual enrolled service TID. Use its traced purpose on entries and exits.
Distinguish registered `release_close` from an ordinary close. The pre-exec `bootstrap_step` guard is unsuitable for the exec'd service. `reader.c:717–741,779–786,1586–1592`, `record.md:5870–5874`.

Keep K in private Round D registration and counts, outstanding pair, pending target and reserved attempt in native window state. Poll registered handles, peer, tracer, lease, waits and deadlines across blocking work and durability.
Preserve the holder's existing consume path at its own cuts. No new wire key, syscall, GATES reason, channel, §E tag or `_Static_assert` enters the four Round C files. J2 stays pinned.

Statement for both `PROJECTIONS.md` and `DELTA.md`:

> Show A20's exact return target and traced request, the window cap and counters, native stop/attempt links, interleaved cuts, fd lifetimes and checked closes, byte/frame and fsync/deadline budgets, A27 receive qualification, survivor positions and the same pending A21 entry. Show separate creator, child and workload releases and the actual nonce state at each boundary.

## 7. Round D scope

Binding insertion with per-stop registration and release:

> Before launch, qualify and freeze the service window, actual-wait and attempt cap, byte and deadline budgets, tracing mode, source and LV02 creating predicate, then verify each durable release, the covered LV01 receive and qualified pair, loss boundaries and the handoff of the still-pending entry to A21.

## 8. Round B-2 scope

Binding insertion with reducer and canonical-vector coverage:

> Replay the traced LV01 creator return through bounded service transit, authenticated receive, sole N1 spend and qualified LV01 pair to the pending LV02 creating entry, and refuse excess, misbound, interrupted, untraced, missing or replayed observations before crediting the affected release or admission.

Extend the native prefix validator in `transition`. A20 birth completion still requires the durable join and three successes before the first LV01 client `held`. Its final success seeds the window.
Track native source, per-TID pending pair, ordinal, cap and one-use attempt across inactive admission, active LV01 and `verify-store`. Gate the `LV01 verified` creator self-loop on the complete window and predecessor pair.

Native steps alone advance no §E cursor, phase, workload, `active` or `used`. Keep `_ingest`, `check_ack`, `check_context`, `_at_stop`, milestone `ARROWS`, `_pair` comparisons and checkpoint validation.
The `loss` branch still vetoes unconditionally. Invalidate release/spend eligibility and retain the last validated native prefix even with an unusable survivor row. `prep_types.py:559–592,631–682,700–733,750–774`.

Positive vectors include an ordinary close, a blocked receive interleaved with client progress, service fsync and reader qualification before spend, exactly K stops, reply and qualified seal, then the same pending A21 entry, both child-wait orders and one subsequent N2 spend. Check native positions across phase changes, distinct pending TIDs and zero §E increments from transit.

Negative vectors include absent cap, K+1, wrong TID, signal/group-stop/event, provision fork, premature/late/missing LV02 entry, `PTRACE_CONT` offered as re-arm, unpaired exit, dropped/replayed stop or resume, stale cursor, second attempt and expiry.
Inject loss before ptrace, across ptrace and after success before fsync. Check survivor target, cursor, pending hash and N1 on both sides of its spend.

## 9. Residual

Checkout and bundle heads matched chain 100. The worktree was clean. Input lengths and digest prefixes matched, as did the attempt-40 final/status copies. No G4 image has been executed. No supplied fixture measures the service stop count in this window, identifies the actual LV02 creating site or establishes timely durability. Positive live admission remains unqualified.

Round C's native implementation, function dispositions, fd/syscall projections, bounds and builds remain unverified. Round D owns profile adequacy, live identity/site, durability, deadlines and survivor evidence.
Round B-2 owns independent-original replay, refusal and nonce-state vectors. The existing request, held and optional-arm tests do not establish those live facts. `test_g4_protocol.py:115–133,154–160,252–263,598–618`.

## 10. Owner sentence

Approve or veto freezing one zero-signal `PTRACE_SYSCALL` per independently matched, fsynced ordinary service stop within the separately qualified LV01-return-to-LV02-entry cap and deadline, preserving both creator chains, the client's own consumes, A27's pre-spend qualification, the milestone pairs, §E positions and each nonce's sole authenticated spend.

```text
ADDENDUM_A30_START
HEAD=36c3f809d883d3e2d6b6d8cb3d8a948926bffe77
quotes_checked=188
files_written=0
ADDENDUM_A30_END

# B4 W3 · G4 reader binding · addendum 29 filing note (parent)

Addendum 29 (round A-30) was filed at chain 101 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 4, anchors_checked=56) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-26T02:46:30Z–02:56:22Z (`E/b4-w3-g4-bind-addendum-29-review-r1.log`, SHA-256 `51d6a4e7857530da9c2d4b5c072c831394269ddd2c4d47fffdddd4bf030274a5`), on the reviewed text `E/b4-w3-g4-bind-addendum-29-r2.md` (180 lines, SHA-256 `86ae7f7aa5101fd95baec437df27e2668fa8e8b6f3eff3e5eb963963c068db51`). That text is the author’s form-only revision r2 of its own final message `E/b4-w3-g4-bind-addendum-29-raw.md` (158 lines, SHA-256 `df3ca85390e80eb4a5fadb998f2464473dc0426d71f178c8be11a37491ab3463`; copied by program from the last `codex` block of `E/b4-w3-g4-bind-addendum-29-attempt1.log`, the stream copy `:2524–2681` identical to the echo copy `:2685–2842`). The raw had twenty-four lines over the 400-character form limit — raw lines 10 (408), 11 (444), 13 (407), 14 (435), 16 (411), 18 (417), 44 (413), 45 (408), 51 (445), 63 (437), 67 (414), 69 (422), 71 (438), 73 (407), 75 (421), 77 (417), 79 (423), 109 (404), 115 (418), 117 (416), 135 (420), 137 (416), 141 (402), 147 (429) (seventeen prose paragraphs, six numbered items and the §4 blockquote; the §2 table rows were within the limit) — and the author re-wrapped those lines and merged one adjacent paragraph group (raw 75–79; only the blank lines between them removed) read-only (`E/b4-w3-g4-bind-addendum-29-r2-task.md`, SHA-256 `dd6db26b7134d5c8752a00f5744b751bf2bbe703b699e3a6aeb8bddae638de24`; `E/b4-w3-g4-bind-addendum-29-r2.log`, 2026-12-26T02:34:31Z–02:36:13Z, 16,968 tokens, lines_opened=180, quotes_checked=24, files_written=0) and the parent spliced its twenty-two blocks by program (`E/splice-a30-r2.py`, `E/b4-w3-g4-bind-addendum-29-r2.diff`, SHA-256 `b49b6ae09e916edbf9bced87983b6e256993cb112577b97460b43d52dbef4c7f`), verifying whitespace-token identity of every block, the blank-only merge and the verbatim carry of both tables (fourteen rows; no table split this round; the §4 blockquote, raw 109, is one paragraph re-wrapped into the two r2 lines 124–125 and is filed into `g4-bind-design.md` as one line); re-verified at this filing. The longest r2 line is 398 and the filed text (r2 lines 1–173) is within the 180-line limit. The raw was authored read-only by `codex gpt-6.2-astra`, attempt 1, 84,691 tokens, quotes_checked=188, files_written=0, 2026-12-26T02:28:15Z–02:31:55Z, on the task `E/b4-w3-g4-bind-addendum-29-task.md` (SHA-256 `ace112a363f69aa09fdae0836505a01662355b70e5a798c176c2ce32599d2fc2`). The author corrected the parent in one place and the Round C author in another, and the parent confirmed both corrections: in J2 `subject_resume` the `exiting` flag is `purpose == "exit_only"` (`reader.c:722–723`, the `PTRACE_EVENT_EXIT` path), so the LV01 `clone_return` — purpose `"trace_step"` — is released with `PTRACE_SYSCALL` (`reader.c:781`), not `PTRACE_CONT`; the parent’s C-40 verification had described `reader.c:781` as picking `PTRACE_CONT` at a syscall-exit stop, which was wrong, while the C-40 author’s remark that the last continuation uses `PTRACE_SYSCALL` was right and its question stands: the next ordinary service syscall entry (at latest the authenticated receive, `custody.py:539–541`) has no filed release. A8 already presupposes the premise (`record.md:2209`, `reader.c:2064–2134`: a `trace_step` release at the `execveat` exit yields the next entry). Review r1 dispositions: BR-1 the gap is real, the correction is right and §1 is complete except for interpreter thread creation (SHOULD-4), and “deliberately … an omission” fairly reads A28 and A20/A21; BR-2 each ordinary-stop original is exact and enforceable, the holder-consume-free release follows the exception chain `g4-bind-design.md:164→178→188`, and the per-stop two-fsync (4m) cost with “refuse an unsupported profile before launch” is A28’s exact posture — a complete disposition, not a deferral; BR-3 decision 2 is consistent (window opens on A20’s recorded return, requires the covered prefix through the A27 receive at spend, complete at A21 admission; “carry” is a separate native prefix cross-checked only by the predecessor-pair gate, zero §E increments); BR-4 confirmed (`record.md:5688` “Do not impersonate `exit_only` to obtain `PTRACE_CONT`” is the client rule A29 preserves by keeping syscall tracing on the service); option ii’s rejection is right under the traced options at `reader.c:52–53`; BR-5 `reader_syscall` supplies the number and operands at entry (`reader.c:207,2074`), “all ABI forms” = clone/fork/vfork/clone3 with `unshare` correctly excluded, the refusal is `packet_binding`, and the provision fork is excluded in preparation (`g4-bind-design.md:95–97`); BR-6 the three-reason partition matches `protocol.md:130` and A28’s refusals; BR-7 §8 is consistent with A23 §8, A27’s validator, A28’s §8 and `prep_types.py:559–592,631–682,750–774`; BR-8 all four insertions are anchored exactly and classified native (no wire key, tag, reason, channel or `_Static_assert` change); BR-9 the form invariants are confirmed and §6’s projections stay inside J2’s function/syscall set; BR-10 no lighter option is sound (deferred fsync fails on A28’s filed loss ground; one shared cap would amend A28’s filed K scope; registering the receive leaves no stop to re-arm; holder-owned continuations are rejected by A20’s enrollment meaning; the request cannot be queued before birth). SHOULD-1 — the record insertion’s Change control line names “A28 §4 scope re-registered under a separate window registration”, “A20’s three releases” and “A21’s entry release” less explicitly than its predecessor names its retained owners, and §3 decision 1 cites `:5808–5811,5820–5826` without `:5817–5818` (the creating-form exclusion); the reviewer supplied an extension; recorded, not substituted. SHOULD-2 — no §I row names the transit window’s loss rule (the same SHOULD the A27 and A28 reviews raised); the reviewer suggested an O-series/F-series row or an explicit statement that the window reuses the ordinary loss row; recorded, not substituted. SHOULD-3 — the §8 negative vectors omit four cases the parent listed (an A28-window record replayed into this window, a creating call with a matched site but wrong flags, a holder consume offered at a transit stop, an interleaved client cut under its own authority mid-window); recorded, not substituted; the Round B-2 task lists them when written. SHOULD-4 — §1 item 6 should name interpreter thread creation (`clone` with `CLONE_THREAD`/`CLONE_VM`, `clone3`) among the creation forms the predicate must catch; §4’s “all ABI process/thread creation forms” covers it defensively; recorded, not substituted. The reviewer also noted that the §D note sits after `:169` (the LV02 admission paragraph) rather than between `:167` and `:169`; the author’s §5 anchor is applied as written and the note is self-contained. One citation-checker artifact is recorded: on r2 line 14 the checker binds the bare cites `:1120`, `:1121`, `:1128`, `:1431` to the last explicit file on that line (`g4-bind-design.md:95–97`) and reports four RANGE rows; the parent verified the real anchors in `custody.py` (`:1116` lock and listener, `:1120` nonce, `:1121` fork, `:1128` `exec_g1`, `:1431` the provision job, `:1706` `subprocess.run`). Decisions 1 and 2 are meaning amendments and decision 3 a clarification, filed under the owner’s standing directive, reversible by veto; §10’s owner sentence is the change-control instrument. The parent applied the reviewed text: the record section was inserted after the addendum 28 section (after its Change control line `:945` at HEAD `36c3f809`, before the blank `:946`), verbatim with the “> ” insertion markers removed and its “review pending” line included, this note being the disposition it announces; `protocol.md` gains the §D paragraph after `:169` and its blank `:170` and the §E paragraph after `:232` and its blank `:233` (460 → 464 lines; the milestone table, the §E rows, the §I rejection table and every L row are unrevised); `g4-bind-design.md` gains the paragraph after `:188` and its blank `:189` (386 → 388 lines). The Round D sentences (§7) and the Round B-2 sentences (§8) bind those tasks when they are written. The Round C task edit (§6 consequence, §8 vectors, the task rules and the re-pinned line numbers) is applied with the task re-pin. Line numbers at HEAD `36c3f809` are cited as such; after this filing every record line from `:946` shifts by 12 (the section) and the copy filed below is new (187 lines appended); every protocol line from `:171` through `:233` shifts by 2 and every protocol line from `:234` by 4; every design line from `:190` by 2.

# B4 W3 · G4 reader binding · Addendum 30 (round A-31) · Custody service transit from the LV02 creator return to the service exit stop · as filed (E/b4-w3-g4-bind-addendum-30-r2.md)

# B4 W3 · G4 reader binding · Addendum 30 (round A-31) · Custody service transit from the LV02 creator return to the service exit stop

## 1. Gap confirmed

**Each ordinary service stop needs its own authorizing original. The proposed authority ends at the enrolled service TID’s classified `PTRACE_EVENT_EXIT` wait.** The reader fsyncs that wait, event message and permitted inventory for the filed exit-only release. The subsequent terminal inspection and raw reap establish how the service ended. `protocol.md:190,206–210`.

The following is kernel order *on each TID*, with the application dependencies shown. The inputs establish neither a total order across TIDs nor a fixed interpreter syscall list.

1. **Service departure.** A21 gives the creating entry, creation event and positive paired `clone_return` one release each. The last waits for the B-registered durable join matching the event ID, return PID and initial-wait TID. Its `trace_step` targets the return and leaves the child pending. `record.md:4583–4599,4649–4655,4687`, `protocol.md:169,226`.
2. **Next service wait.** J2 selects `PTRACE_SYSCALL` for `trace_step`. On uninterrupted progress the next syscall entry stops before execution. Connection, interpreter, timeout and peer work can precede `recvmsg`.
   Each returning traced call has an entry and paired exit. A blocked receive can straddle the client send. The creator return has spent its release. `reader.c:196–217,722–723,779–786`, `custody.py:539–559,964–971`.
3. **Client on its own TID.** Its initial wait can arrive before the creator return. Its first release requires A18 consumption after A21 completion. Setup, exec, conditional delivered return and any registered close retain their own chains.
   A27 selects the final client release for the registered route and supervises through receipt. Client send, exec, exit event and reap authorize zero service releases. `protocol.md:220,226–230`, `record.md:5630–5641,5657–5658`.
4. **Authenticated `admit-local`.** The service checks peer, actual datagram, credentials, framing, schema and context. A27 additionally requires the service-owned pre-spend original and its fsync, independent reader reopen and fsynced qualification, then admission-gate reopen on the same pending occurrence.
   The implementation seam is between context comparison and `consume(req)`. `custody.py:539–559,968–975`, `record.md:5643–5655`, `protocol.md:165`.
5. **Spend, work, reply and seal.** The service alone spends N2 once, then dispatches through prerequisites, lease check, `private_job` and `run_bound_action`. Successful dispatch supplies the proof for the reply.
   LV02 requires its registered before/after, four F steps, registered Git steps, receipt and qualified seal/consume pair. Reconcile reply and peer proofs in observed order. `custody.py:972–980,1445–1456`, `protocol.md:124,130,140,248–257`.
6. **After the pair.** The attained milestone is **`LV02 sealed`**. The pair clears `active`. The service loop can wait for another connection. A permitted `close` dispatch returns `session.disarm_and_reconcile()` to `service_request`, which still sends a reply.
   There is no `break` there. Iterator exhaustion and context teardown let `serve_bound` return. Normal `main` then writes its result and returns zero. `prep_types.py:645–670`, `custody.py:1442–1456,2083–2102`.
7. **Interruptions at any position.** Attribute signal delivery, including possible `SIGCHLD`, group/seized stops, creation, exec, exit events and terminal waits to the actual TID. A child’s exit event belongs to the child.
   An unexpected service event or signal interrupts ordinary transit. A creating entry is visible before its event under syscall tracing. `reader.c:52–53,196–217`, `record.md:5955–5959,6011–6014`.
8. **Service termination.** A terminating syscall can present its entry followed by the service exit event without a returning syscall exit. The exit-stop original permits one exit-only continuation.
   Terminal inspection and the applicable consuming wait and real-parent group reap follow. A23 concerns a delivered *exec syscall return* and supplies no process-exit authority. `protocol.md:190,206–210`, `reader.c:735–741,779–786`, `record.md:4929–4937`.

A21 deliberately ends its three releases at the return. A29 deliberately ends at the LV02 **creating entry**. A27’s `PTRACE_CONT` is client-specific. The exit rule starts at the exit event.
Their intervening service stops are uncovered by omission. `_at_stop` requires an active row, and even then `held` must equal the exact registration. `record.md:5630–5631,6027–6028`, `prep_types.py:673–682,700–720`.
The campaign needs the **same live service through any required custody bind** and actual terminal accounting for orderly teardown. Holding it at the pair cannot complete that route. The cited code establishes neither an inevitable `close` nor a clean exit on this build.
Local safety disarm is available pre-PD. A public G3 `close` needs its own phase and grammar. The pinned lane refuses preparation before opening the manifest. `protocol.md:141,208–210`, `design.md:94–97`, `lane.py:1018–1019`.

## 2. Options evaluated

| Option | Authorizing observation and form | Who releases, with which request | Coverage to end and later cuts |
|---|---|---|---|
| i. Bounded second window | A21 return for departure, then each independently matched, fsynced ordinary service entry or paired exit | Reader, one zero-signal `PTRACE_SYSCALL` per stop | Continuous service tracing through A27, N2, work, pair and teardown to the pending service exit event |
| ii. End at pair | Same native originals until the qualified pair only | Reader traces until pair, then holds the next ordinary stop | Pair proves sealing. No authority reaches subsequent service work, orderly close or exit |
| iii. `CONT` and re-arm | Would replace A21’s traced departure and require a separately fsynced service stop before the first required syscall cut | Reader, `PTRACE_CONT`, then `PTRACE_SYSCALL` at the proposed stop | No deterministic signal, group/seized stop, fork/vfork/clone or exec event intervenes. Exit event is observable but too late. Another TID’s wait cannot re-arm the service |
| iv. Register receive and later calls | Would need a matched wait, operands and release authority at each named cut | Proposed reader `PTRACE_CONT` between cuts suppresses their syscall waits | A27’s service original is available after authentication. Neither it nor reader reopen stops the service at a syscall entry |
| v. Trace to exit without a cap | Each actual ordinary stop could be fsynced and paired to one attempt | Reader, repeated `PTRACE_SYSCALL` | Preserves syscall visibility but permits arbitrarily many releases, including in a persistent request loop |
| vi. Share A29’s class | Reuse its stop predicates and durable forms under two independent registrations | Reader, traced at each window’s own stop | Valid with distinct departures, endpoints, counters and budgets. A21 owns all three intervening creator releases |

| Option | Evidence on count, identity or order deviation | New surface | Verdict |
|---|---|---|---|
| i | Preserve offending wait, last durable attempt, native cursor and actual spend | New private registration and §D validation | Adopt conditionally under §4 |
| ii | Retain pair, first uncovered stop and missing terminal evidence | Would require a separate tail to complete teardown | Reject |
| iii | Retain actual request, next reportable wait and missing interval | New service stop and re-arm authority. Injecting a signal changes the schedule | Reject before switching |
| iv | Preserve first missing or misbound cut. Compare actual endpoint, caller and operands independently | Naming m returning calls under tracing needs 2m stops. Full `held/consume/resume` costs 6m §E lines plus ACKs and returns | Reject. No complete schedule, re-arm or qualified budget |
| v | Preserve actual counts and gaps. There is no first excess against a frozen limit | Unbounded release, byte and timing authority | Reject |
| vi | Preserve separate positions, budgets and endpoint evidence | Shared implementation only | Adopt the class reuse in i. Keep A29’s text and endpoint |

A27 rejects an unbudgeted interpreter traversal. A29 rejects both suppressed receive entries and reliance on a later event to reconstruct an earlier cut. A service-owned receive strengthens authentication here but supplies no re-arm. `record.md:5599–5615,5973–5987`.

## 3. Decisions

1. **Meaning amendment to release authority.** Add a separately registered class of ordinary service occurrences from A21 departure to the service’s own exit stop. Each gains one native release without holder consumption. A29’s first window, including its endpoint, stands as filed. `design.md:164,190`, `record.md:5991,5998–6009,6028`.
2. **Meaning amendment to §D prefix admission.** Require the covered service prefix through A27 receipt before spending N2. Carry the same position and counters through `seal-admission`, any required same-session bind and teardown.
   Validate the observed prefix at each gate. Future exit is a requirement for terminal completion, never a prerequisite for spend or seal. `protocol.md:134,140–141,165,169,171,209`.
3. **Clarification of cut ownership.** A21 §4 and `protocol.md:169,226` still govern birth. A27’s selector at `record.md:5630` still governs the client. `protocol.md:171,236` still describe A29 alone.
   Registered workload stops and seal proofs retain their releases and positions. The filed `exit` forms, terminal evidence and existing §E positions stand. Ordinary transit adds zero §E positions. `protocol.md:187–193,206–210,248–257`.
4. **Binding placement.** File §7 with Round D per-stop registration and release, and §8 with Round B-2 reducer and canonical-vector coverage. Insert §5 at the specified chain-102 anchors. `record.md:5996,6068,6082–6092`.

## 4. Service transit after the LV02 creator return

**Register before launch.** Bind the qualified checkpoint and LV01 pair, B, A21 departure profile, service birth, exact TID, live handle, image/interpreter/script, route, permitted ordinary syscall class, sole wait owner, native sources and predecessors.
Bind A27’s LV02 request, registered work and seal cuts, remaining service obligations, authorized teardown, exit scope, barriers and earliest deadlines. Resolve future births, proofs and waits when observed.
Freeze a finite private window cap K independently of A28 and A29. Bound actual ordinary waits and attempted transit releases separately by K. Count entry and exit separately, including a failed attempt once.
One history spans the whole window. Creator releases, other registered cuts and exit-only release have separate accounting. Preserve the first excess wait and issue zero transit attempts on it.
Qualify native byte capacity and elapsed time before enabling the profile. Two reader fsyncs per successful transit stop cost 4m for m returning ordinary calls.
Include nonreturning entries, samples, checked closes, barriers, blocking waits, service receive fsync, reader qualification, job, seal, reply, bind if required and teardown. Apply each earliest deadline, including the two seconds from `service_request` through its reply. `custody.py:967–980`.
**Open and classify.** Require the fsynced A21 `clone_return`, matched durable join and successful recorded return-targeted `PTRACE_SYSCALL`. N1 is spent, N2 unspent, `active=None`, new-row work empty.
The joined client retains its pending stop. Expect an entry at the first uninterrupted service syscall wait. Attribute interleaved waits to their actual owners and reconcile them at physical positions.
At each wait classify terminal status, ptrace events, signals and registered cuts before ordinary transit. At each entry discriminate every ABI process/thread creation form using site, image, operands, flags, TID, parentage and phase.
A registered cut takes its full filed chain. Exclude the provision-job `os.fork()` and creation behind an unregistered subprocess. Preserve any unexplained attached child stopped, disarm siblings and account for reap. `custody.py:1112–1135,1431,1706`.
**One stop, one attempt.** Match the exact pending wait to the registered service handle, stopped-task sample, tracer, source predecessor and next legal operation.
Require event zero, `SIGTRAP|0x80`, sufficient amd64 syscall-info length and an allowed `ENTRY`, or `EXIT` paired to the outstanding successfully continued entry on that TID. Complete applicable reads and checked closes. Fsync the reader-native `stop` before ptrace.
Retain B/window, service birth and handle reference, native position and predecessor, preceding service resume, ordinal, actual TID, raw wait/status/event, sample reference, time, deadline, info length, architecture and operation.
Retain entry number, or entry reference and actual exit result/error. Derive the exit’s number from the entry. Exclude arbitrary arguments, payloads and descriptor contents. An ordinary `close` acquires no held-close authority.
Recheck exact durable target, unused attempt, cap, handle, tracer, live peers, lease, barriers, cursor, deadline and loss veto immediately before ptrace. Reserve once. Only the reader issues `PTRACE_SYSCALL` with signal zero.
Append and fsync native `resume` with stop reference, TID, purpose, actual request/signal, begin/end, return and errno. Credit only timely durable success. Never retry an uncertain attempt. `record.md:6016–6022`.
**Carry coverage through admission.** Independently reopen each service stop and linked attempt from the spent A21 return. Preserve the client’s separate final release.
Match A27’s service-owned receive position, predecessor, interval, endpoint, peer credentials and joined caller, B, row, phase, unspent nonce, exact ten-field request reference, fd-6 context, ordered operands, registration and authentication results. `protocol.md:120–128`, `record.md:5643–5655`.
Require successful service fsync and the reader’s fsynced qualification targeting the client release and that receive, with continuous service replay through receipt.
Keep the occurrence pending until the admission gate reopens the qualification and serializes its final liveness/loss check with the sole N2 spend. A `recvmsg` return, `fsync` return, send, reply or registration alone cannot qualify it. Preserve N2 after admitted failure.
Across active work, hand each matched workload stop to its own registration and consume-before-release chain. Transit issues zero attempts on that stop. Maintain service syscall tracing on every returning service release that owes a later syscall cut.
Reject an incompatible schedule before departure. Reconcile the reader seal and holder consume, both proof sequences and receipt at their actual positions. The notice grants no continuation. `protocol.md:248–257`.
Carry the native prefix across the qualified pair with `active=None`, workload cleared and both nonces spent. Reconcile reply, permitted session work, any required two-sided bind and authorized disarm/teardown in observed order.
Each operation still needs its own application authority. A pending iterator wait remains bounded by the registered deadline. Neither `close`, iterator exhaustion, a seal notice nor the pair ends transit.
**End original.** The first actual classified `PTRACE_EVENT_EXIT` wait on this service birth/TID ends ordinary authority immediately, including on early exit. Retain that same pending raw wait, trap/status, event message, handle identity and permitted inventory.
Reconcile the entire prefix for successful handoff. A registered terminating entry can lead directly to this event. Invent no syscall-exit original. Transit issues zero attempts on the event.
Under `protocol.md:190,206–210`, fsync exit-stop evidence before the reader’s single zero-signal `PTRACE_CONT` with purpose `exit_only`.
Target that pending event, record the result, then require matching terminal inspection and consuming raw wait at scope, including the holder’s independent real-parent group reap for the service leader. A trapped wait or EOF proves neither terminal status nor zero exit.
Append and fsync `exit` only on the filed evidence. Use the birth target and omit STEP for the joined service owing no scheduled result. If a step exit applies, require its same-step result target.
Never convert interrupted work to a birth exit. Apply pre-bind enrollment attribution or the verified bind tuple at orderly post-bind teardown, retaining historical B and actual phase/PD. One actual line advances its existing positions once.
**Refusal and loss.** `packet_binding` covers a substituted TID, birth, handle, role, endpoint, operands, route or creating profile.
`reader_coverage_required` covers an unsupported cap, K+1, unpaired or missing wait, unregistered signal/group-stop/event, failed sample/close, unproved mode, dropped, stale, duplicate or replayed native evidence, or a missing endpoint. Expiry gives `deadline`. Preserve actual waits, attempts, errno and last durable positions.
An early service exit before spend, pair or another owed service obligation ends the window and refuses successful completion for missing coverage. Preserve actual N2 and attained milestones. Account for the exit under its filed terminal or shutdown rule.
An abnormal outcome stays abnormal. A service that keeps waiting reaches the deadline even at a constant stop count. Disarm and retain actual shutdown evidence or the missing phase. Never fabricate a clean exit.
Loss or uncertainty across ptrace or result fsync latches `inspection_only`. Preserve torn bytes, pending native target and attempt, actual spends and independently reopened effects. A26 ended at checkpoint.
At ordinary transit or exit loss use the last complete §E tip, affected source’s covered cursor/first unknown byte, detector birth/time and actual positions. `pending` is null unless an independent §E `held` is outstanding. `protocol.md:191,259–261`.
At a seal cut target the qualified consume, else qualified seal, else preceding established tip. Preserve physical sequence through complete originals. A live holder records observed peer loss and provable before/after/overlap/unknown ordering.
Only the surviving controller attributes `reader-death` and extends its own cursor. Holder death vetoes further ordinary releases. Retain actual kill attempt/errno, terminal inspection, raw reap or missing phase. `design.md:137–141`, `holder.c:5526–5566`.

## 5. Insertions

`docs/acceptance/b4/w3/g4-bind-design-record.md` after `:957` and blank `:958`, before `:959` “## What acceptance does not change”.

> ## Addendum 30 · Custody service transit through LV02 and orderly exit (round A-31)
>
> **Cause.** Attempt 41 stopped before editing. The LV02 creator return spends its release before authenticated receipt, and the service can present further ordinary stops through teardown.
>
> **Authoring.** Read-only design against chain 102, `aa110dc074591673bc9699e009e8b9e9e101925b`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** Under addendum 30 §4, each independently matched, fsynced ordinary service stop after the released LV02 creator return authorizes one traced attempt within a separate window cap and deadline. Require service coverage at N2 admission and through the qualified LV02 pair to the service’s classified exit-stop wait. That event takes the filed exit-only release.
>
> **Change control.** This adds native service release authority and amends §D prefix admission. Creator and client releases, authenticated spends, workload and seal proofs, bind, terminal evidence and §E positions retain their filed meanings. Owner veto stops Round C and reopens this decision.

`scripts/b4/g4/protocol.md` §D after `:171`, ending “before its addendum 21 release.”, and blank `:172`.

> From the successful LV02 creator-return release, reconcile the service’s separately bounded native traversal under addendum 30 §4. Require the covered service prefix and addendum 27 qualification before the sole N2 spend.
> Carry coverage across the qualified LV02 pair and remaining registered service obligations to the service’s own exit-stop wait. Credit terminal completion on the filed exit evidence.

`scripts/b4/g4/protocol.md` §E after `:236`, ending “its own addendum 21 release.”, and blank `:237`.

> After the LV02 creator return, each qualified ordinary service stop authorizes one zero-signal `PTRACE_SYSCALL` on its own fsynced native original under addendum 30 §4. Fsync its linked attempt.
> Transit occupies no §E position and obtains no holder sample, ACK, consume or return. Registered cuts keep their releases. The service’s classified exit-stop original takes the single filed exit-only continuation.

`docs/acceptance/b4/w3/g4-bind-design.md` after `:190`, ending “after the qualified LV01 pair.”, and blank `:191`.

> Keep syscall tracing on the enrolled service after its released LV02 creator return. Within a separate frozen cap and deadline, continue each qualified ordinary stop once on its own durable original. Reconcile the authenticated receive, spend, qualified LV02 pair and remaining service work. End ordinary authority at the service’s classified exit event and apply the filed terminal rule.

The binding Round D and Round B-2 insertions are quoted in §§7–8 at the placements specified in §3.

## 6. Round C consequence

Project `wait_stop`, `reader_syscall`, `sample_task`, `simple_stop`/`bootstrap_record`, enrolled append/fsync and `subject_resume` onto the actual enrolled service TID. Adapt J2’s fixed-child and `release_close` guards to discriminate registered held close from ordinary close.
Preserve the pending-event and one-attempt guards for `exit_only`. Pre-exec `bootstrap_step` is unsuitable for the exec’d service. `reader.c:196–217,717–741,779–786,1586–1592`.
Keep K in private Round D registration. Keep counters, outstanding entry, native cursor, pending target and reserved attempt in reader state. Poll registered handles, waits, peer, tracer, lease and deadlines across blocking work and durability.
Preserve holder consume at its own cuts. No new key, syscall, GATES reason, channel, §E tag or `_Static_assert` enters the four Round C files. J2 stays pinned. `record.md:4655–4657,6070–6076`.

Statement for both `PROJECTIONS.md` and `DELTA.md`:

> Show the A21 return target, separate K and counters, actual stop/attempt links, fd lifetimes and checked closes, frame/byte/fsync/deadline budgets, client and service receive evidence, N2 state, interleaved workload and seal proofs, survivor positions, and the service exit-event handoff through exit-only result, terminal inspection, real-parent reap and correctly targeted §E exit.

## 7. Round D scope

> Before launch, qualify and freeze the LV02 service window, wait and attempt cap, byte and time budgets, route, tracing, sources and exit scope, then verify actual per-stop releases, A27 admission, workload and pair, remaining same-session work, survivor boundaries and the exit-stop handoff through terminal accounting.

## 8. Round B-2 scope

> Replay the A21 return through bounded service transit, authenticated LV02 receive, sole N2 spend, qualified pair and authorized teardown to the service exit event and terminal originals, refusing excess, misbinding, interruption, early exit, missing coverage and replay at the first affected gate.

Extend `transition`’s native prefix validator across inactive, active, sealed and applicable bound phases. A21 birth completion still requires the join and three successes before the first client `held`.
Its final success seeds the window. Gate `request` on the covered receive. At `seal-admission` require coverage to that cut and retain the window across the filed pair. Only the terminal branch closes successful participation.
Keep `_ingest`, `check_ack`, `check_context`, `_at_stop`, checkpoint validation, milestone `ARROWS` and `_pair` comparisons. Native transit changes no §E position, workload, nonce or milestone. `loss` still vetoes unconditionally, revokes outstanding eligibility and retains the validated native prefix even if a survivor row is unusable. `prep_types.py:559–597,631–682,700–733,750–774`.
Positive vectors cover both birth-wait orders, blocked receive interleaved with client launch, an ordinary close, service fsync and reader qualification before spend, exactly K waits, registered work, qualified pair,
reply and continued loop, authorized teardown and terminal entry → event → exit-only result → inspection/reap → one `exit`. Check bind attribution where applicable and separate native and §E positions.
Negative vectors cover absent cap, K+1, wrong TID, signal/group-stop/event, job fork, `PTRACE_CONT` offered as re-arm, unpaired exit, stale cursor, dropped/replayed stop or resume, second attempt, premature spend, stale receive, failed fsync and expiry while blocked.
Test exit before spend, after spend before pair, and before an owed bind. Reject child exit, `close`, pair or reap substituted for the service exit stop.
Inject loss before ptrace, across ptrace, after success before result fsync, across receive qualification, at seal and between exit stop and reap. Check survivor target, cursor, pending hash, actual nonce state and missing terminal phase.
A later proof cannot repair an earlier gap. Existing request, held and arm-confirmation vectors do not exercise this traversal. `test_g4_protocol.py:115–133,154–160,252–263,598–618`.

## 9. Residual

Checkout and bundle heads matched chain 102. The worktree was clean and input lengths and supplied digest prefixes matched. No G4 image has been executed.
No supplied fixture measures this window’s stop count, establishes timely durability, or observes service exit. The request iterator and code branches alone establish no successful campaign trace. `E/b4-w3-g4-impl-c-attempt41-blocked.log:5923–5934`.

Round C’s implementation, function dispositions, projections, bounds and builds remain unverified. Round D owns profile adequacy, actual waits, receipt, durability, deadlines and terminal evidence. Round B-2 owns independent-original replay, refusal, survivor and nonce-state vectors. Positive live admission remains conditional on the qualified registration.

## 10. Owner sentence

Approve or veto one zero-signal `PTRACE_SYSCALL` per independently matched, fsynced ordinary service stop within the separate LV02-return-to-service-exit-event cap and deadline, preserving A21’s three releases, A29’s endpoint, A27’s pre-spend gate, the sole N2 spend, workload and bind proofs, §E positions and the filed exit-only release and terminal accounting.

```text
ADDENDUM_A31_START
HEAD=aa110dc074591673bc9699e009e8b9e9e101925b
quotes_checked=185
files_written=0
ADDENDUM_A31_END
```

# B4 W3 · G4 reader binding · addendum 30 filing note (parent)

Addendum 30 (round A-31) was filed at chain 103 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 2, anchors_checked=54) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-26T03:59:26Z–04:07:58Z (`E/b4-w3-g4-bind-addendum-30-review-r1.log`, SHA-256 `5a484ef87d3b07870d26623e6eb9c28c80c435adf6cf58e5f5cf7bb68d65e292`), on the reviewed text `E/b4-w3-g4-bind-addendum-30-r2.md` (180 lines, SHA-256 `36e26712db95989a35fdab7a2419226c15dc2459c7d0f4b2887536e30054da25`). That text is the author’s form-only revision r2 of its own final message `E/b4-w3-g4-bind-addendum-30-raw.md` (165 lines, SHA-256 `e53423c67578ddeb1bcf34ff879b55c0d44785f11b166ee0a101114539681753`; copied by program from the last `codex` block of `E/b4-w3-g4-bind-addendum-30-attempt2.log`, the stream copy `:2350–2514` identical to the echo copy `:2517–2681`). The raw had thirty-nine lines over the 400-character form limit — raw lines 10 (427), 11 (467), 12 (455), 13 (451), 14 (470), 15 (417), 16 (453), 18 (405), 20 (497), 47 (411), 48 (434), 53 (462), 55 (402), 57 (455), 59 (403), 61 (486), 63 (430), 65 (458), 67 (438), 69 (465), 71 (439), 73 (465), 75 (433), 77 (454), 79 (407), 81 (439), 83 (461), 85 (467), 87 (458), 89 (500), 109 (406), 113 (410), 123 (454), 125 (437), 139 (430), 143 (418), 145 (421), 147 (421), 151 (404) (twenty-eight prose paragraphs, nine numbered items and two blockquotes; the §2 table rows were within the limit) — and the author re-wrapped those lines and merged four adjacent paragraph groups (raw 18–20, 53–89, 123–125 and 139–147; twenty-eight paragraphs, only the blank lines between them removed) read-only (`E/b4-w3-g4-bind-addendum-30-r2-task.md`, SHA-256 `be41bbe7829870d3419bbbc63f274a9e26aedcc8729ab7e4a0b007740049e07e`; `E/b4-w3-g4-bind-addendum-30-r2.log`, 2026-12-26T03:40:33Z–03:43:01Z, 33,566 tokens, lines_opened=174, quotes_checked=2, files_written=0) and the parent spliced its sixteen blocks by program (`E/splice-a31-r2.py`, `E/b4-w3-g4-bind-addendum-30-r2.diff`, SHA-256 `e3f1952dfd92c696b55e368add705827668f76d64993338be8dfca0336a5bd65`), verifying whitespace-token identity of every block (for raw 109 and 113 after the `> ` prefixes), the blank-only merges and the verbatim carry of both tables (sixteen rows; no table split this round; the §5 blockquotes, raw 109 and 113, are one paragraph each re-wrapped into two r2 lines and are filed into `protocol.md` as one line each; the design blockquote, raw 117, was within the limit and is carried verbatim); re-verified at this filing. The longest r2 line is 390 and the filed text (r2 lines 1–173) is within the 180-line limit. The raw was authored read-only by `codex gpt-6.2-astra`, attempt 2, 77,559 tokens, quotes_checked=185, files_written=0, 2026-12-26T03:33:04Z–03:36:37Z, on the task `E/b4-w3-g4-bind-addendum-30-task.md` (SHA-256 `94dcea50ca7bd4a22b90f74c7502faa8b979a6b6531c9f514e3323508c5e8c9e`). Attempt 1 (`E/b4-w3-g4-bind-addendum-30-attempt1.log`, 2026-12-26T03:29:58Z–03:30:47Z, 27,051 tokens) stopped on a parent task error and wrote nothing: the task labelled `protocol.md:224` as the LV02 creator-release rule under addendum 21 §4; at this HEAD `:224` governs the LV01 client’s birth under addendum 20 §4 and `:226` the LV02 client’s birth under addendum 21 §4. The author was right to stop; the parent corrected the task and bound the label–line pairing in its verifier before attempt 2. The cause is Round C attempt 41 (`E/b4-w3-g4-impl-c-attempt41-blocked.log`, final message `:5915–5934`): after the reader releases the LV02 `clone_return` with A21’s third creator continuation (`reader.c:781` selects `PTRACE_SYSCALL`), the service’s next syscall stop has no filed release — A29 ends at the LV02 creating entry and grants no open-ended tail (`record.md:6028`), A27’s `PTRACE_CONT` is the client’s (`record.md:5630`), and the next filed rule is the `exit` row. Review r1 dispositions: BR-1 the gap is real and §1’s stop list is complete (thread creation and `clone3` under “every ABI process/thread creation form”, signals and child exit events under item 7, blocked `recvmsg` under item 2, the auto-attached child under item 7 and §4, the exit-less terminating entry under item 8), “uncovered by omission” is fair, `serve_bound` has no `break` and no inevitable `close`, and A23’s eighth row is the `exec_return`, not process exit; BR-2 each ordinary-stop original is exact and enforceable (`reader.c:196–217`), the end original binds the existing `exiting` branch (`reader.c:722–735`, `PTRACE_CONT` at `reader.c:781`), TID scoping separates a child’s `PTRACE_EVENT_EXIT`, the exit-only projection matches `protocol.md:190,206–210`, and the third cap follows A28’s and A29’s independent-K pattern (the in-body “no number established” caveat is SHOULD-2); qualify-before-enable is the established A28/A29 division of rule and numbers, not a deferral; BR-3 decision 2 is consistent with `protocol.md:165,169,171,139` and the reducer’s arrows, “validate the observed prefix at each gate” is native-stream replay reconciled at the registered cuts that alone carry §E positions, and “future exit is a requirement for terminal completion, never a prerequisite for spend or seal” holds; BR-4 confirmed; BR-5 confirmed (`reader_syscall` supplies number and operands at entry, `unshare` is not a creation form and is correctly ordinary, the provision fork and the counter `subprocess.run` are excluded in preparation); BR-6 confirmed except the §I row (SHOULD-1); BR-7 §8 is consistent with A29’s §8, A27’s validator and `prep_types.py`, “loss vetoes unconditionally” confirmed, the vectors are essentially complete; BR-8 all four insertions are anchored exactly and classified native (no wire key, tag, reason, channel or `_Static_assert` change) and the owner sentence is accurate; BR-9 the form invariants are confirmed and §6’s projections stay inside J2’s function/syscall set; BR-10 no lighter option is sound (per-stop fsync is forced by the filed loss rule; a shared lifetime cap would amend A28/A29; ending at the pair holds the service until `EXITKILL`; `PTRACE_CONT`-to-exit reintroduces the re-arm problem; ending at the `close` dispatch misses exit-less terminations; holder ownership contradicts A20’s enrollment meaning). SHOULD-1 — no §I row (protocol.md:341–375, F/D/O) names this window’s refusal/loss points (K+1 in the second window, early exit before spend/pair/bind, a non-service TID’s exit event offered as the end original, `close` disarming before workload completion, a second connection mid-window); the same SHOULD the A27, A28 and A29 reviews raised; the reviewer suggested a §I row, an explicit §8 statement, or a note why the generic rows suffice; recorded, not substituted. SHOULD-2 — §4 omits the self-contained feasibility caveat A28 (`record.md:5823`) and A29 (`record.md:6003`) carry in their §4 bodies (“No supplied count or timing establishes feasibility”); the disposition (“Qualify … before enabling the profile / Refuse an unsupported cap”) is present and the caveat sits in §9 residual; recorded, not substituted. Decisions 1 and 2 are meaning amendments and decision 3 a clarification, filed under the owner’s standing directive, reversible by veto; §10’s owner sentence is the change-control instrument. The parent applied the reviewed text: the record section was inserted after the addendum 29 section (after its Change control line `:957` at HEAD `aa110dc0`, before the blank `:958`), verbatim with the “> ” insertion markers removed and its “review pending” line included, this note being the disposition it announces; `protocol.md` gains the §D paragraph after `:171` and its blank `:172` and the §E paragraph after `:236` and its blank `:237` (464 → 468 lines; the milestone table, the §E rows, the §I rejection table and every L row are unrevised); `g4-bind-design.md` gains the paragraph after `:190` and its blank `:191` (388 → 390 lines). The Round D sentences (§7) and the Round B-2 sentences (§8) bind those tasks when they are written. The Round C task edit (§6 consequence, §8 vectors, the task rules and the re-pinned line numbers) is applied with the task re-pin. Line numbers at HEAD `aa110dc0` are cited as such; after this filing every record line from `:958` shifts by 12 (the section) and the copy filed below is new (187 lines appended); every protocol line from `:173` through `:237` shifts by 2 and every protocol line from `:238` by 4; every design line from `:191` by 2.

# B4 W3 · G4 reader binding · Addendum 31 (round A-32) · Holder transit from the released first clock entry to the holder’s exit stop · as filed (E/b4-w3-g4-bind-addendum-31-r2.md)

# B4 W3 · G4 reader binding · Addendum 31 (round A-32) · Holder transit from the released first clock entry to the holder’s exit stop

## 1. Gap confirmed

**The first uncovered stop is the paired clock return. Each ordinary holder stop needs its own durable reader-native original. The end original is the holder’s own classified `PTRACE_EVENT_EXIT` wait.** The checkpoint proof establishes a milestone. It supplies neither a ptrace release nor a reason to stop tracing the holder.

Kernel order below is per holder TID on uninterrupted progress. Each returning syscall presents an entry and a paired exit. Helper names establish source order, not a measured count of their internal calls.

1. A24 resolves the exec-return branch. A25 matches the first `clock_gettime(CLOCK_MONOTONIC)` entry, publishes genesis `G`, then permits one entry-targeted `PTRACE_SYSCALL`. Its recorded success leaves the clock return as the next syscall wait. A25 explicitly excludes that return. `protocol.md:159,163,242,244`, `record.md:5277–5281,5291–5295`, `reader.c:779–786`.
2. The first clock exit is followed by entry/exit pairs for `CLOCK_REALTIME`, `CLOCK_BOOTTIME`, then `CLOCK_MONOTONIC`. Next come the boot-ID open, read and close, `getpid`, `getppid`, a second four-clock sample, the `rt_sigaction` query and its completion sampling. No filed holder release covers these waits. `holder.c:330–345,4023–4049`.
3. Task-directory open, first process stat, status read, PID- and mount-namespace stats, executable stat/open, image hash reads and close follow. Slot inventory, last process stat and enumerator close precede the final identity comparison. Preserve every actual helper syscall pair. Image size, read results and error branches affect the traversal. `holder.c:4049–4091`.
4. The enrollment precedent samples clocks, obtains and checks `getrandom`, samples again and emits the registration. G4 requires independent root and image checks, registration comparison, reproduction of B and challenge consumption against `H(G)`.
   J2 startup and enrollment are precedents for the projection. Neither supplies a G4 wait transcript. `holder.c:4105–4147,7183–7219`, `design.md:61–63`, `record.md:5295`.
5. The holder writes `C` at global 2. The `prefix` at 3 attests the marker write, file sync, directory sync and pinned readback. `file` at 4 attests the prefix write and file sync.
   `dir` at 5 attests the file-row write and directory sync. The complete `dir` append ends proof without recursive proof of that append. The underlying calls and clock samples still present native stops. `record.md:5454–5458`.
6. J2 names an `awaiting_checkpoint` park. Its `await_release` can return immediately, sample the clock, enter `ppoll`, retry on `EINTR`, or observe peer loss or input readiness.
   A blocking poll must first be continued **at entry** to enter the kernel. On wake, its paired return precedes any ensuing checkpoint-row read and subsequent holder calls. Each delivered wait needs its own handling. `holder.c:4231–4262,6582`.
7. The proposed G4 checkpoint release at that park has no filed original. A26 requires independent journal reopen and explicitly grants no continuation, datagram, `pre_release` park or release byte. A8’s return names an outstanding `held`.
   The reader owns that barrier and resumes the named tracee. G4 does not prescribe a holder-side checkpoint-row read from a barrier pipe. `record.md:2398,5460–5463`, `design.md:65`, `protocol.md:250`.
8. At any position, distinguish signal delivery, group/seized stop, fork/vfork/clone, exec or exit event, and actual terminal status. Another TID’s wait stays with its owner. A startup check can return 2 from `main` before `C`.
   A terminating syscall may go from entry directly to the holder’s exit event. Only the subsequent terminal evidence establishes the outcome. `reader.c:52–53,196–217`, `holder.c:7183–7185,7214–7220`, `protocol.md:208–212`.

A25 deliberately spends its release at entry. A26 deliberately separates journal observation from tracer authority and assigns registration to D. The missing per-stop authority is an omission.
`_at_stop` requires an active row, then the exact registered `held` and its own consumption. Startup has no active row. Later activity confers no blanket authority either. `record.md:5294,5461–5463,5543,5551`, `prep_types.py:673–682,700–730`.
A28–A30 register the service TID only. The campaign needs the live holder after checkpoint to verify and consume actual held originals, return their references, qualify seal consumes and participate through required session work and teardown. A parked holder cannot perform those duties. `protocol.md:153,189–190,236–244,248–260`, `design.md:137–141,164`.

## 2. Options evaluated

| Option | Authorizing observation and form | Who releases, with which request | Coverage to endpoint and later cuts |
|---|---|---|---|
| i. Startup window to park | Each independently matched, fsynced holder stop up to a specifically registered poll entry | Reader, one zero-signal `PTRACE_SYSCALL` per ordinary stop | A pending poll entry needs authority to enter the poll. A26 supplies none. A separate registration would also have to cover its return and the entire tail. |
| ii. Bounded holder run | A25 release for departure, then each independently matched, fsynced entry or paired exit | Reader, one zero-signal `PTRACE_SYSCALL` per ordinary stop | Continuous holder tracing across checkpoint, later cuts and teardown to the same holder’s exit-event wait. Filed cuts take their own releases. |
| iii. `CONT` and re-arm | Would replace A25’s request and require a separately registered, observed holder stop before the first required cut | Reader, `PTRACE_CONT`, then `PTRACE_SYSCALL` at that stop | Ordinary clock, journal and poll waits disappear. No signal, group-stop, creation or exec event must precede `C` or the park. Exit is too late. Another TID cannot re-arm this one. |
| iv. Exact source schedule | Independent ordered site, number, permitted operands and actual durable original for every entry and exit | Reader, one `PTRACE_SYSCALL` per matched wait | Could maintain tracing with a complete schedule. The source gives seven further waits in the successful first clock sample, not an exact count through hash, inventory, journal I/O and polling. |
| v. Unbounded tracing | Each observed ordinary stop could have a durable original | Reader, repeated `PTRACE_SYSCALL` | Syscall visibility continues, including indefinitely in a poll loop. No enforceable release or storage limit. |

| Option | Evidence on count, TID or order deviation | New surface | Verdict |
|---|---|---|---|
| i | Keep first excess or misbound wait, last attempt and cursor. A readable proof cannot supply the missing park release. | New park predicate, handoff, second budget and tail authority | Reject as a complete rule. No mandatory G4 park. |
| ii | Keep first excess, wrong or unpaired wait, actual request/result, last durable cursor and any missing phase. | One holder registration, private cap and native-prefix admission | Adopt conditionally. Share the service classifier and record forms only. |
| iii | Retain actual request and next reportable wait. The suppressed interval stays uncovered. | New re-arm cut and authority. Injecting a signal changes the schedule. | Reject. A27 option ii was adopted for a particular no-close **client**. Its send and exec alternatives and A29’s re-arm analysis supply no holder cut. |
| iv | Refuse the first missing, extra or misbound occurrence. For m returning calls expect 2m stops. | Exact route and operand schedule, plus 6m §E lines if every stop were a held chain. A holder stopped at its own entry cannot write its own consume. | Reject. No complete schedule or qualified count. |
| v | Retain wrong waits and gaps. There can be no first excess without a frozen cap. | Unbounded attempts, bytes and durability time | Reject under A27 and A29. |

The precedents distinguish a qualified bounded class from an inferred syscall count, and an authenticated application original from a stop on which ptrace can act. `record.md:5611–5615,5627,5832–5835,5985–5999,6012–6019,6203–6208`.

## 3. Decisions

1. **Meaning amendment to release authority.** Register ordinary occurrences on the joined holder from A25’s successful traced departure to its own exit event. Each qualified stop gains one continuation without a consumed original.
   This extends the registered cut set and the exception to `design.md:164`. A28–A30 retain their service registrations, caps and endpoints. `record.md:5294,5832–5834,6040,6227–6229`.
2. **Meaning amendment to §D prefix admission.** Require continuous native holder evidence through the checkpoint observation and at each later gate through its actual cut. Carry one counter history across milestones.
   Checkpoint still requires `G`, `C` and all three proof raws. A future poll return or exit cannot be a prerequisite for checkpoint. `protocol.md:134,138,161`, `record.md:5454–5463,6194–6198`.
3. **Clarification of ownership.** A25 §4, `protocol.md:163,244` retain their one-entry meaning. A26 §4 retains proof qualification, observation and survivor accounting. This filing supplies the traversal assigned by A26 §7.
   Neither `C` nor a proof row has a tracer release to preserve. The §E `resume` and its `consumption:H` keep their exact form and positions. `record.md:5294,5463,5475,5551`, `protocol.md:189–190,204–206,250`.
4. **Binding placement.** File §7 under Round D holder per-stop registration and release. File §8 under Round B-2 native-prefix, checkpoint and loss replay. The §5 notes belong immediately after the holder-specific anchors stated there. `record.md:5358–5359,5551–5564,6278–6279,6291–6295`.

## 4. Holder startup transit after the clock entry

**Register before launch.** D freezes a holder-specific private profile for the pinned build and route.
Bind the expected launch, finalized image, B, holder leader birth/TID and live handle, sole wait owner, tracer mode, sources and predecessors, allowed syscall sites/classes and safe operand checks by phase, later cuts, termination profile, applicable barriers and earliest deadlines. Resolve run-specific identities from independent originals.
Freeze one finite integer K for the **whole holder run**, independently of the three service budgets. Bound actual ordinary waits and attempted ordinary releases separately by K. Count entry and exit separately and a failed attempt once. A25 departure, separately registered tracer cuts and exit-only release have their own accounts. Never reset K at proof, poll, request, seal or bind.
Qualify native byte capacity and elapsed time with durability enabled. Charge two reader-native fsyncs per successful ordinary stop, hence 4m for m returning calls, plus samples, checked closes, blocking time, application proof and interleaved work.
Preserve first-refusal capacity. Apply the earliest existing deadline throughout. A missing or unsupported budget refuses the route before launch. No numeric K is established here.

**Open and classify.** Seed the outstanding entry from the actual A25 clock stop and its successful, fsynced entry-targeted resume after durable `G`. Require the first uninterrupted holder wait to be its paired exit. Derive syscall 228 from that entry and retain the actual return/error. A failed clock result cannot establish a successful clock sample. Never scan ahead to a later monotonic clock.
Dispatch each wait to its actual owner. On the holder, classify terminal status, events, signals and separately registered cuts first. At entry test every ABI process/thread creation form, exec form and terminating call before ordinary matching.
Check phase, site, image, permitted operands and obligations. A registered terminating entry may lead directly to the exit event. An unregistered creating, exec or terminating entry cannot fall through.

**One stop, one attempt.** Match exact pending TID, joined handle, tracer, task sample, route and native predecessor. Require event zero, `SIGTRAP|0x80`, sufficient `PTRACE_GET_SYSCALL_INFO` length, `AUDIT_ARCH_X86_64`, and allowed `ENTRY` or `EXIT` paired to the sole successfully continued entry on that TID. Close applicable reads and fsync the classified reader-native `stop` before ptrace.
Retain B/profile and birth/handle references, source identity, sequence, byte position/length, predecessor digest and loss count, preceding holder resume, ordinal, raw TID/status/event, task-sample reference, time, deadline, syscall-info length/arch/op, and entry number or paired entry reference with actual return/error.
Retain only registered nonsecret comparisons. Exclude buffer contents, arbitrary arguments and payloads.
Immediately before ptrace, recheck the same durable pending target, unused attempt, counts, handle, tracer, peers, lease, barriers, cursor, loss veto and deadline. Reserve once. Only the reader issues `PTRACE_SYSCALL` with signal zero on that TID.
Append and fsync native `resume` naming the stop, TID, purpose, actual request/signal, begin/end, return and errno. Credit timely durable success only. Never retry an uncertain attempt.

**Carry coverage across checkpoint.** Independently reopen stop/attempt links from A25 at consecutive native positions, reconciling interleaved originals under their own owners.
During A26’s bounded journal polls, service eligible tracer waits even while the next holder row is absent. The holder’s marker and proof syscalls take ordinary transit unless an independently registered tracer cut matches that very wait.
The live reader checks `G`, `C`, `prefix`, `file`, `dir` and the native prefix through the observation, including any still-pending wait as pending. The coordinator independently reopens both journals and the native prefix before crediting once.
Both request nonces remain unspent. A visible write, a successful ptrace result, or even a successful holder fsync return cannot replace the complete proof.
If a registered route includes a park, its ordinary `ppoll` entry takes its own traced attempt. A wake permits the kernel to deliver the paired return. That return, the first ensuing read entry, its paired return and later calls each use their own originals.
A controller/application release changes readiness only. On the filed G4 route a validated checkpoint opens the gate without a release byte. Neither path resets the budget.

**Later cuts and end original.** Maintain holder tracing during ACK verification, holder consumes and returns, seal proofs, peer waits, required same-session bind and teardown. Each actual registered tracer cut takes its filed release and zero transit attempts.
A holder verifying another TID’s `held` must run under its own authority while that subject stays pending. Reject a profile whose returning holder release would suppress a later required wait.
The **first actual classified `PTRACE_EVENT_EXIT` wait on this holder birth/TID** ends ordinary authority immediately, including on early exit. Keep that same event pending. Transit issues zero attempts on it.
Fsync the raw wait/status, event message, handle and permitted inventory. Under the filed terminal rule reserve the single zero-signal `PTRACE_CONT` with purpose `exit_only` against that event and record its result.
Require terminal inspection, matching consuming raw wait and independent real-parent group reap at their actual owners for the holder leader. Append and fsync the filed `exit` only on the applicable evidence.
Use the birth target without STEP only if no scheduled result is owed, with genesis attribution before bind or verified bind attribution at orderly post-bind teardown. Preserve interrupted obligations and abnormal outcomes. `protocol.md:208–212`.

**Refusal and loss.** A substituted TID, handle, birth, image, site, operand or creating/exec/termination profile gives `packet_binding`. An independently registered other TID is serviced under its own rule. Keep any unexplained attached child stopped, retain its initial wait and the creator event/message if observed, disarm siblings and account for shutdown.
K+1, unpaired or missing wait, signal/group-stop or unexpected event, unsupported operation, failed sample/close, unproved tracing, stale, dropped or replayed original, missing proof or endpoint gives `reader_coverage_required`.
Preserve the first offending observation and issue no transit attempt on it. Expiry gives `deadline`, including a holder blocked without presenting another wait. Preserve a failed attempt and errno.
An observed early exit ends transit even if `C` was never written. Refuse the missing obligation, preserve actual status, milestones and spends, and use filed terminal or shutdown accounting.
Do not predict exit 2 from a failed check or manufacture an exit event after refusing a terminating entry. Loss or uncertainty across ptrace or result fsync revokes rights and latches `inspection_only`. Shutdown takes priority over simultaneous journal readability.

At genesis loss use A26. Preserve physical positions for all attributable complete rows and torn suffix bytes separately. With absent/torn `C`, complete `C` alone, or one/two proof stages, target `H(G)` and retain `clean`.
With proof qualified at the cut, credit once, target `H(C)` and retain `checkpointed`. The next physical global sequence is respectively 2, 3, 4/5 or 6. A later proof cannot promote a vetoed cut.
On holder death the reader reports the registered empty holder cursor until qualification, then the holder cursor after `dir`. On reader death only the surviving controller writes `reader-death` on its own cursor, reporting affected reader coverage after `G` and requiring a stable at-cut prefix.
At genesis `pending:null` even with a native stop pending. Preserve that native target, reserved attempt and last durable result separately.
Use actual detector birth/time, `unknown_from=last_covered.length`, incremented loss count, kill attempt/errno, terminal inspection and reap or explicitly missing phase.
At later ordinary loss use the last complete §E tip and actual affected cursor, preserving any independently outstanding `held` hash. At a seal cut use its qualified consume, else qualified seal, else preceding established tip. `protocol.md:193,260–265`, `record.md:5465–5492`.

## 5. Insertions

`docs/acceptance/b4/w3/g4-bind-design-record.md` after `:969` and blank `:970`, before `:971` “## What acceptance does not change”.

> ## Addendum 31 · Holder transit after the first clock entry (round A-32)
>
> **Cause.** Attempt 42 stopped before editing. The first clock entry spends its release before the holder can finish startup, write its genesis consume or qualify it.
>
> **Authoring.** Read-only design against chain 104, `ce0ef9bcaeae1d64477e0f3e5ce8eea4d6d64a70`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** Under addendum 31 §4, continue each qualified ordinary holder stop once on its own fsynced native original within the holder’s separately frozen run cap and deadline. Carry coverage across checkpoint and later cuts to the holder’s own classified exit event. Apply the filed exit-only rule at that event.
>
> **Change control.** This adds native holder release authority and amends §D prefix admission. A25 departure, A26 proof and survivor boundaries, held-stop releases, service registrations, terminal accounting and §E positions retain their filed meanings. Owner veto stops Round C and reopens this decision.

`scripts/b4/g4/protocol.md` §D after `:163`, ending “its separate release.”, and blank `:164`.

> From the successful holder clock-entry release, reconcile the separately bounded native holder traversal under addendum 31 §4. Require its prefix through the checkpoint observation alongside the addendum 26 proof. Carry the same position and counts through later registered cuts and authorized teardown to the holder’s classified exit event.

`scripts/b4/g4/protocol.md` §E after `:244`, ending “stop ACK or holder consume.”, and blank `:245`.

> Each qualified ordinary holder entry or paired exit authorizes one reader-issued, zero-signal `PTRACE_SYSCALL` on its own fsynced native stop under addendum 31 §4. Fsync the linked attempt. Transit occupies only the native stream. Registered cuts retain their releases. The holder’s own exit-event wait takes the filed exit-only continuation.

`docs/acceptance/b4/w3/g4-bind-design.md` after `:196`, ending “under the registered traversal.”, and blank `:197`.

> Keep syscall tracing on the joined holder after its first clock-entry release. Within its independently frozen run cap and deadlines, continue each qualified ordinary stop once on its own durable reader-native original. Reconcile transit through genesis proof, checkpoint and later holder obligations. Hand the holder’s classified exit event to the filed terminal rule.

The binding Round D and B-2 insertions are quoted in §§7–8 at the placements in §3 decision 4.

## 6. Round C consequence

Project `wait_stop`, `reader_syscall`, `sample_task`, `simple_stop`/`bootstrap_record`, enrolled append/fsync and `subject_resume` onto the joined holder.
Adapt J2’s fixed-child and `release_close` discrimination so an ordinary holder close cannot acquire or require a registered held-close release. Preserve `exit_only`’s pending-event and one-attempt guards. `reader.c:196–217,717–741,779–786,1586–1592,2124–2133`.

Keep K in private D registration. Keep counts, outstanding entry, native cursor, pending target and reserved attempt in reader state. Poll registered handles, peer, tracer, lease, waits and expiry across durability and blocking work.
Preserve actual loss ordering or uncertainty. J2 stays pinned. No new key, syscall, GATES reason, channel, §E tag, frame or `_Static_assert` enters the four Round C files.

Statement for both `PROJECTIONS.md` and `DELTA.md`:

> Show the A25 departure and paired return, holder K and both counters, native stop/attempt links, fd lifetimes, checked closes and byte/fsync/time budgets. Show `G`, `C` and proof positions, gate ownership, any poll and return, later cut handoffs, survivor cursors and the holder exit-event handoff through exit-only result, terminal inspection and real-parent reap.

## 7. Round D scope

> Before launch, qualify and freeze the holder route, K, byte and time budgets, cuts, wait owner and terminal scope, then verify actual traced waits and attempts from A25 through genesis proof, checkpoint, later holder duties and exit, including blocked polls, first refusal, both survivor boundaries and the exit-only handoff.

## 8. Round B-2 scope

> Replay independent holder-native originals from the spent clock entry across the A26 proof, checkpoint and later gates to the holder exit event and terminal evidence, rejecting the first excess, misbinding, interruption, missing link or replay and committing survivor accounting with the unconditional loss veto.

Extend `transition`’s private native-prefix validator across inactive, active, sealed and applicable bound phases. Checkpoint admission gains the holder-prefix check through the observed cut.
Preserve A26’s two marker raws, three proof raws, challenge, interval and pair comparisons. The loss branch retains the validated native prefix and revokes further attempts even if the survivor row is unusable.

Keep `_ingest`, `_consume`, `check_ack`, `check_context`, `_at_stop`, milestone arrows and canonical §E encodings. Native transit advances no §E cursor, workload, milestone or nonce. Existing request, held, checkpoint and optional-arm fixtures do not establish this traversal. `prep_types.py:559–597,631–682,700–733,750–774`, `test_g4_protocol.py:115–133,154–160,252–263,598–618`.

Positive vectors cover both A24 orders, A25 entry → paired return → transit → `C` → proofs 3–5 → checkpoint, exactly K, and a registered poll route with entry release → block → wake → paired return → read.
Also admit checkpoint directly on qualified proof. Continue through interleaved held and seal duties, expected terminating entry → exit event → exit-only result → terminal inspection/reap → filed exit.

Negative vectors cover absent cap, K+1, wrong TID, signal/group-stop, unexpected event, clone/exec/terminating entry, `PTRACE_CONT` offered as re-arm, unpaired exit, dropped/replayed stop or attempt, duplicate release, failed fsync, deadline while blocked, early exit before `C`, and substitution of `C`, `dir`, poll readiness or A8 return for a native stop.

Inject loss before ptrace, across ptrace, before result fsync, at absent/torn/complete `C`, partial and qualified proof, later seal and exit before reap. Check physical sequence, qualified target, affected cursor, null or independently outstanding `pending`, surviving writer, phase, actual spends and latch. Test stable and late proof on reader death. No later observation repairs an earlier gap.

## 9. Residual

Checkout, bundle and attempt-42 heads match. The worktree was clean, the supplied lengths and digest prefixes matched, and the A29/A30 evidence copies matched the filed text. No G4 image has been executed. No supplied fixture measured the holder startup stop count on the pinned build or established a timely whole-run K. Round C’s projections, bounds and builds remain unverified.

Round D owns live profile qualification, observed order, durability, deadlines, death cuts and terminal evidence. Round B-2 owns independent-original replay, refusal and survivor vectors. Positive admission remains conditional on the qualified profile. Cross-family review and owner disposition remain open.

## 10. Owner sentence

Approve or veto one zero-signal `PTRACE_SYSCALL` per independently matched, fsynced ordinary holder stop within a separately frozen clock-entry-to-holder-exit-event cap and deadline, preserving A25’s entry release, A26’s checkpoint proof and survivor rules, registered cut releases, service budgets, request spends, §E positions and the filed exit-only handoff.

```text
ADDENDUM_A32_START
HEAD=ce0ef9bcaeae1d64477e0f3e5ce8eea4d6d64a70
quotes_checked=141
files_written=0
ADDENDUM_A32_END
```

# B4 W3 · G4 reader binding · addendum 31 filing note (parent)

Addendum 31 (round A-32) was filed at chain 105 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 2, anchors_checked=58) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-26T04:59:26Z–05:09:37Z (`E/b4-w3-g4-bind-addendum-31-review-r1.log`, SHA-256 `d9ecd8556e1b9cd6305975ef1ec1adea3cf9be74ce1e1cbad902a28774ae469c`), on the reviewed text `E/b4-w3-g4-bind-addendum-31-r2.md` (180 lines, SHA-256 `bcd5c8543850b748f39b946768533c15f1c7b57ed4d497232c86f91153d662fe`). That text is the author’s form-only revision r2 of its own final message `E/b4-w3-g4-bind-addendum-31-raw.md` (165 lines, SHA-256 `4de5ff341d83ca03e6f81e12888643549d91229f78197e8b668809343426ddaa`; copied by program from the last `codex` block of `E/b4-w3-g4-bind-addendum-31-attempt1.log`, the stream copy `:2777–2941` identical to the echo copy `:2944–3108`). The raw had twenty-nine lines over the 400-character form limit — raw lines 12 (418), 13 (405), 14 (420), 15 (438), 16 (448), 18 (435), 44 (412), 45 (408), 46 (431), 51 (447), 55 (430), 59 (448), 63 (427), 65 (433), 67 (416), 69 (402), 71 (431), 73 (454), 75 (425), 77 (455), 81 (427), 83 (457), 85 (418), 87 (437), 89 (447), 123 (416), 125 (405), 139 (402), 143 (407) (twenty-one prose paragraphs and eight numbered items; the §2 table rows were within the limit) — and the author re-wrapped those lines and merged eight adjacent paragraph groups (raw 18–20, 51–55, 57–59, 61–65, 67–71, 73–77, 79–83 and 85–89; twenty-eight paragraphs, fourteen blank lines between them removed) read-only (`E/b4-w3-g4-bind-addendum-31-r2-task.md`, SHA-256 `35aaba651ac01a1de99b25066a0079a99443e2dbb8b82405a4f6f3104afbb943`; `E/b4-w3-g4-bind-addendum-31-r2.log`, 2026-12-26T04:43:32Z–04:45:38Z, 20,353 tokens, lines_opened=183, quotes_checked=60, files_written=0) and the parent spliced its twenty blocks by program (`E/splice-a32-r2.py`, `E/b4-w3-g4-bind-addendum-31-r2.diff`, SHA-256 `82d108410687b54cfd0117c4eee739f633128465c1feaed38f441d6115ca0b97`), verifying whitespace-token identity of every block, the blank-only merges and the verbatim carry of both tables (fourteen rows; no table or blockquote line was over the limit or touched); re-verified at this filing. The longest r2 line is 398 and the filed text (r2 lines 1–173) is within the 180-line limit. The raw was authored read-only by `codex gpt-6.2-astra`, attempt 1, 68,017 tokens, quotes_checked=141, files_written=0, 2026-12-26T04:36:52Z–04:40:30Z, on the task `E/b4-w3-g4-bind-addendum-31-task.md` (SHA-256 `606c113294ab348ec2adb8e2fc8e33ffca7d24564d41b2377e9af36b045f39e1`). The cause is Round C attempt 42 (`E/b4-w3-g4-impl-c-attempt42-blocked.log`, final message `:6652–6671`): after the reader releases the holder’s first `clock_gettime` entry with A25’s entry-targeted `PTRACE_SYSCALL` (`reader.c:781`), the holder’s next wait is the paired clock return, which A25 excludes (`record.md:5294`), A26 grants no continuation for (`record.md:5460–5463`) and A26 §7 assigns the per-stop traversal registration to Round D (`record.md:5551`) — and the holder must stay live past the checkpoint for its held consumes and returns. Review r1 dispositions: BR-1 the gap is real, the stop list (§1 items 1–8) matches `holder.c:330–345`, `holder.c:4023–4091`, `holder.c:4105–4147`, `holder.c:4231–4262,6582` and `holder.c:7183–7185,7214–7220`, “omission” is fair because A25’s release is deliberately `PTRACE_SYSCALL`, and the holder is live after checkpoint; BR-2 each ordinary-stop original is exact and enforceable, the fourth cap follows the A28/A29/A30 per-window-K pattern (K counts stops, not time), the end original is classified by the registered exit-event reference and holder TID (`reader.c:735–741`), and the exit-only projection is `protocol.md:208–212`; BR-3 decision 2 mirrors A30’s decision 2 (`protocol.md:173`), the checkpoint credits while the next holder wait is still pending, and the G4 holder does not park on a barrier pipe (`design.md:65`); BR-4 confirmed — `C` and the proof rows have no tracer release, and A8’s “fsyncs its one-use marker before any tracer continuation” governs the reader’s held-cut release, not the holder’s own journal writes; BR-5 confirmed (`reader_syscall` supplies number and operands at entry, `unshare` is not a creation form, a reparented-but-never-attached grandchild is not a tracee and falls under the subreaper shutdown accounting A29/A30 file); BR-6 confirmed except the §I row (SHOULD-1); BR-7 §8 mirrors A30’s and A26’s §8, `prep_types.py:774` is the inspection return and the loss veto is at `prep_types.py:750–773`; BR-8 all four insertions are anchored exactly and classified (no wire key, tag, reason, channel or `_Static_assert` change) and the owner sentence is accurate; BR-9 the form invariants are confirmed and §6’s projections stay inside J2’s function/syscall set (`reader.c:717–741,779–786,1586–1592,2124–2133`); BR-10 no lighter option is sound (deferred fsync is rejected by A28’s loss rule and the genesis spend inside the window; `PTRACE_CONT`-to-exit is rejected by A27 because later held cuts need ptrace stops; the G4 route has no mandatory park; sharing A30’s class would rewrite TID-specific text; self-stops add signal surface; a source schedule has no qualified count). SHOULD-1 — the §I rejection table (protocol.md §D “§I rows F01–F10, D01–D14 and O01–O10”) still catalogues no native-transit refusal; §4’s “Refusal and loss” prose is the operative rule; the same SHOULD the A27, A28, A29 and A30 reviews raised; recorded, not substituted. SHOULD-2 — §8’s negative vectors do not name four edge cases the predicates cover: an exit event from a different holder birth/TID, a second holder instance offered as the holder, K exhausted exactly at the classified exit-event wait (exit-only still applies), and a park that never wakes after qualified `C` (deadline); the reviewer recommended adding them to the list; recorded, not substituted. Decisions 1 and 2 are meaning amendments and decision 3 a clarification, filed under the owner’s standing directive, reversible by veto; §10’s owner sentence is the change-control instrument. The parent applied the reviewed text: the record section was inserted after the addendum 30 section (after its Change control line `:969` at HEAD `ce0ef9bc`, before the blank `:970`), verbatim with the “> ” insertion markers removed and its “review pending” line included, this note being the disposition it announces; `protocol.md` gains the §D paragraph after `:163` and its blank `:164` and the §E paragraph after `:244` and its blank `:245` (468 → 472 lines; the milestone table, the §E rows, the §I rejection table and every L row are unrevised); `g4-bind-design.md` gains the paragraph after `:196` and its blank `:197` (390 → 392 lines). The Round D sentences (§7) and the Round B-2 sentences (§8) bind those tasks when they are written. The Round C task edit (§6 consequence, §8 vectors, the task rules and the re-pinned line numbers) is applied with the task re-pin. Line numbers at HEAD `ce0ef9bc` are cited as such; after this filing every record line from `:970` shifts by 12 (the section) and the copy filed below is new (187 lines appended); every protocol line from `:165` through `:245` shifts by 2 and every protocol line from `:246` by 4; every design line from `:198` by 2.

# B4 W3 · G4 reader binding · Addendum 32 (round A-33) · The designated client’s birth under `vfork` · as filed (E/b4-w3-g4-bind-addendum-32-r2.md)

# B4 W3 · G4 reader binding · Addendum 32 (round A-33) · The designated client’s birth under `vfork`

## 1. Gap confirmed

**Both designated births have the cycle.** A20 and A21 require the creator’s positive return to form `birth_join`, the durable join to release that return, and three successful creator continuations before the first client `held`. That first `held` belongs to the **newborn’s initial stop**. The exec entry is a later cut. `record.md:4407–4409,4452–4460,4615–4625`, `protocol.md:169–171,224–230`.

The following orders are per TID. The reader preserves actual delivery order across TIDs. `TRACEFORK`, `TRACEVFORK`, `TRACECLONE`, `TRACEEXEC` and `TRACEEXIT` follow the child under `SEIZE`. Syscall tracing must be selected separately at each applicable resume. `reader.c:52–53,100`, `design.md:67`, `w2-protocol.md:83,89`.

1. **Plain fork or registered fork-equivalent clone, creator TID.** Creating syscall `ENTRY` → creator creation event and kernel child ID → paired syscall `EXIT` with positive child ID. Each of the first two stops needs its own continuation to reach the next. The reader holds the return until the join. `record.md:4452–4456,4615–4619`.
2. **Same birth, newborn TID.** The seized child presents its initial `PTRACE_EVENT_STOP`. Its wait may be collected before the creator event, between event and return, or while the observed return is pending. It stays stopped. Once the join is durable and the third creator continuation succeeds durably, that same initial wait supplies the first `held`. `record.md:4407–4409,4572,4621–4625`.
3. **Subsequent client stops.** Initial consume and resume → each registered launcher setup entry and paired return → checked exec entry → successful exec event with verified image on the same handle → paired exec return if delivered. Each delivered launch cut takes its own filed release. `protocol.md:224,228–232`, `design.md:184`, `record.md:6164–6165`.
4. **J2’s example.** `reader.c:2064` releases an **already collected** initial stop. The wait at `:2065` is for the `fcntl` entry. `:2073–2084` records `F_SETFD`, its successful zero return and the next exec entry. `:2102–2117` records the exec entry and event. This illustrates stop shape, without establishing either client’s setup schedule or authorizing J2 bootstrap releases on it.
5. **`vfork(2)` 58.** If the entry is continued, the creator presents `PTRACE_EVENT_VFORK` with the child ID. Continuing that event leaves the creator waiting in the kernel.
   The child presents its initial stop. Successful launch would require the child to pass that stop, any registered setup pair and the exec entry before exec can release the creator’s wait. Child exit is the other completion path.
6. **`clone` 56 or `clone3` 435 with `CLONE_VFORK`.** The same creator event and dependency apply. Test the `CLONE_VFORK` bit independently of `CLONE_VM`. On successful exec there can be a child exec-event wait and a creator positive-return wait. Their delivery has no required cross-TID order. A failed exec entry alone cannot satisfy the dependency. `design.md:67`, `w2-protocol.md:83,89`.
7. **Interruptions.** Signal delivery, including `SIGCHLD`, a group-stop, unexpected event, exit event or terminal wait can intervene on its actual TID. A child’s exit can unblock a creator while destroying the required live client join. Record the observed wait and apply §4. J2 enables no `TRACEVFORKDONE` stop on which this design could rely. `reader.c:52–53`, `record.md:5980–5983,6359–6360`.

`design.md:67` and `w2-protocol.md:83` identify the need to schedule a vfork child. Neither supplies a durable release original for these designated children. `record.md:394–395` describes a pre-B bootstrap whose initial release itself follows a durable join. A18 supplies a joined client subject. A20 and A21 release the **service TID**. An early child wait supplies evidence only.

The ordinary chain cannot break the cycle. `_at_stop` requires an active row and requires consumption for `resume`. A18’s pre-request self-loop permits the registered inactive client cut only with its joined identity. The holder must consume the exact pending `held`. `prep_types.py:673–678`, `record.md:4098,4109,4623–4625`, `protocol.md:190–192`.

A29 names fork/vfork/clone at the LV02 boundary. The option tables at `record.md:5998,6188` enumerate observable events in re-arm alternatives. A31’s classifier at `:6405–6406` applies to the **holder**.
The corresponding service discriminator is at `:6035–6038`. W1 requires birth coverage for every actual descendant, including a refused vfork child. It confers no right to complete that launch. `w1-contract.md:197`.

`custody.py:669–672` pins a private executable and uses `subprocess.run`. `:1274–1277` launches an observer with `Popen`. Both set `close_fds=True`. The `os.fork()` at `:1121` belongs to provisioning and is excluded here.
None identifies a designated client site. A service can provide a registered fork-form launch, but these sources establish neither client’s actual creating syscall. `record.md:5979,5991`.

The host probe shows syscall 58, the child entering `execve`, then the parent returning before the child’s exec return is printed. It establishes neither service-image behavior nor ptrace wait delivery for G4. `E/b4-w3-g4-vfork-probe-20261226.txt:1–5`.

## 2. Options evaluated

The two tables share option numbers. “Traced attempt” means one reader-issued, zero-signal `PTRACE_SYSCALL` against the exact pending original.

| Option | Authorizing observation and form | Who releases, with which request | Coverage to join and first `held` |
|---|---|---|---|
| i. Restrict registration | Exact fork-form entry, matching event, paired positive return | Reader, one traced attempt per fsynced creator original, third after join | Continuous native prefix, live child join and three successes lead to A18 at the pending initial stop. |
| ii. Child first | Would need a registered finite count and separate fsynced child originals for the initial stop, each setup entry/exit and exec entry | Reader would issue a traced attempt per child original before join and hold at exec event | Would need pre-exec identity captured before exec, child-to-event links, then creator return, durable join and third release. |
| iii. Refuse at event | Actual `PTRACE_EVENT_VFORK`, status and child ID | Reader issues zero launch attempts at the event or on the child | Preserves both birth halves as observed. Cannot recover the pre-creation gate. |
| iv. Service change only | A build or source promise of `fork` | No observation in the promise authorizes ptrace | Supplies an expected profile. Actual entry, event, return, join and child wait are still owed. |
| v. Join on early child wait | `birth_stop` and creator event, with return still absent | No filed request releases the child on these two originals | Missing `return_ref` prevents the A18 subject and first ACK. |

| Option | Evidence on form, TID, count or order deviation | New surface | Verdict |
|---|---|---|---|
| i | Retain first mismatched entry or wait, actual owner, last durable attempt and cursor. Apply §4. | Narrower registration and §D entry predicate | Adopt for LV01 and LV02. |
| ii | Would need each actual stop, reserved attempt, result, count, pre-exec sample and first excess or missing link | New unconsumed child releases, join across exec, changed first `held`, ACK subject and launch prefix | Reject. A18 cannot start `admit-local` at the exec event under its filed meaning. |
| iii | Preserve event/message and any early or later initial wait at actual positions. Account for both tasks. | Existing unexpected-event and loss handling | Adopt as containment after an anomalous birth. Entry remains the primary refusal point. |
| iv | A correct image can still present a different syscall or flags. Retain the actual entry. | Service launch qualification | Accept only with i. |
| v | Preserve the early wait and missing return. A later return cannot validate an earlier release. | Would remove a required join member and move the release boundary | Reject. |

## 3. Decisions

1. **Meaning amendment to designated-birth admission.** Narrow A20 §4 and A21 §4 to §4’s fork forms. Qualify A29 item 8 accordingly. Its event vocabulary remains available for detection. The general vfork scheduling sentence in `design.md:67` supplies no exception at either designated birth. `record.md:4446,4452,4609,4615,5982`.
2. **Clarification of release ownership.** Keep the three creator releases, join before return release, first `held` at the initial stop and A18’s per-stop consume. Pre-join child attempts permitted: zero. Moving `held` to exec or adding even one native child continuation without its consume would be a separate meaning amendment. `record.md:4098,4109,4454–4460,4617–4625`.
3. **Clarification of wire and phase effects.** The added predicate qualifies the births in `design.md:180,182` and `protocol.md:169,171`. The release rules there and at `protocol.md:228,230` stand. A18 §4, `held`, `resume`, ACK, checkpoint proof, milestone arrows, spends and all §E positions retain their filed meanings. `protocol.md:183,190–195,224–232`.
4. **Binding placement.** File §5’s Round D sentence with per-stop registration and release, and its Round B-2 sentence with reducer and canonical-vector coverage. Their respective authorities are `record.md:4466–4468,4502–4504,4631–4633,4667–4669`.

## 4. The designated client birth under vfork

**Register one exact form independently per client before launch.** For LV01 bind `prepare-store,N1` to B, qualified checkpoint and completed service enrollment. For LV02 bind `admit-local,N2` to the same B, service pin and qualified LV01 pair. The following are the permitted amd64 registration choices. Each row’s registration selects exactly one. Runtime fallback is forbidden.

| Creating syscall | Exact permitted flag form | Required event |
|---|---|---|
| `fork` 57 | No flags operand. Do not interpret unused argument registers as flags. | `PTRACE_EVENT_FORK` |
| Legacy `clone` 56 | Full flags word equals `SIGCHLD` alone, including the low-byte exit signal. | `PTRACE_EVENT_FORK` |
| `clone3` 435 | Full flags field equals zero, separate `exit_signal=SIGCHLD`, exact registered size and fork-equivalent operands. | `PTRACE_EVENT_FORK` |

These deliberately narrow clone profiles create a separate process with the service as real parent. Additional flag bits require a different approved profile. For `clone3`, qualify the actual bounded argument block and its stability through kernel use from existing pinned observations. Pointer and size alone cannot prove flags. If the image cannot supply that proof, the form is unavailable.

**At entry.** Classify every creation form before ordinary transit. Match phase, predecessor, service birth, live handle, exact TID, image, instruction site, syscall, full registered operands, flags, parentage and launcher.
A known forbidden profile fails registration. An observed 58 or `CLONE_VFORK` at the designated entry gives `packet_binding` before ptrace. The creator remains stopped and this call has created no child.
A different proved form, flag word, site or substituted TID also gives `packet_binding`. Incomplete syscall information, unreadable operands or unproved stability gives `reader_coverage_required`.
Preserve the offending native observation at its actual position. The service must provide a qualifying launch at the registered site to participate. The tracer cannot rewrite flags, switch creation calls or retry through another site.

**At the three creator cuts.** Finish the applicable reads and checked closes. At each stop fsync raw wait/status, TID, event, stopped-task sample, time, applicable syscall/event evidence and continuing source position in its native original. At entry retain `clone_entry` with creator birth, site mapping and checked operands. Only its exact match authorizes the first traced attempt.
At the expected event retain `birth_event`, its `GETEVENTMSG` child ID, matching entry and successful entry attempt. Fsync before the second traced attempt. At the paired exit retain `clone_return`, entry reference and actual positive child ID. Match that ID to the event and initial-wait TID. Keep the return pending.

Record and fsync the actual child `birth_stop`, live `handle` and `birth_join` against B. The join retains `child,creator,fork_ref,handle_ref,initial_ref,return_ref,task`. Verify boot, namespace, TGID, TID, start, real parent, tracer and launcher on the stopped child. Preserve its original stop time. Only the durable matched join permits the third traced attempt, targeting `clone_return`.

Before each attempt recheck the original, TID, handle, tracer, live peers, lease, barrier, cursor, deadline and veto. Reserve once. Fsync the linked native `resume` with target, request, signal, timing, actual return and errno. Only timely durable success advances that TID. Reconcile interleaved originals at physical positions under their actual owners. `record.md:4448–4464,4611–4629`.

**First client release.** Resolve the six-member pre-exec subject from the still-stopped joined child. Emit `before,LV01,prepare-store,N1` or `before,LV02,admit-local,N2`, `step=row`, unique registered step nonce, `tree.birth,birth,null,null`, null slot and metadata. The holder verifies the 21-key ACK and independent child sample, fsyncs its consume and returns its reference.
The reader verifies the return, reopens the consume, passes `pre_release` and rechecks vetoes before one child resume. At verified exec link the full birth on the same handle. Creator stops occupy only the native stream. `protocol.md:190–192,224,228–232`, `record.md:4460,4623–4625`.

**Prefix.** LV01 keeps `checkpointed`, `active=None`, empty work and both nonces unspent. LV02 keeps `LV01 verified`, `active=None`, empty new-row work, N1 spent and N2 unspent.
Require A28’s covered arrival at LV01 and A29’s covered arrival at LV02. The successful return releases seed A29 and A30 respectively. Only the subsequent authenticated request can spend its nonce. `protocol.md:153–175`, `custody.py:964–980`.

**Refusal after birth.** An unexpected `PTRACE_EVENT_VFORK`, including one presented without a covered entry, gives `reader_coverage_required`.
Retain the actual creator stop and event ID, collect any auto-attached initial wait under its own TID, hold both for shutdown, disarm siblings and latch `inspection_only` on lost coverage. W1 following, terminal inspection and actual-owner reap still apply. No discovery resume.
A fourth creator attempt, a pre-join child attempt, an exceeded transit cap, signal/group-stop interrupting this chain, unexpected event, failed sample/close, missing initial wait, dropped or replayed native original, or an unpaired exit gives `reader_coverage_required`.
Preserve a failed attempt and errno. Expiry gives `deadline`, including while a task is blocked. `record.md:6035–6038,6054–6061,6428–6432`.
An exec event before the initial `held` proves a broken stop sequence. Refuse coverage there and preserve the actual image; a substituted image at an otherwise valid identity comparison gives `packet_binding`.
Newborn exit before `held` or creator death while blocked leaves an owed join or continuation missing. Refuse coverage, preserve actual exit-event, terminal and reap evidence or its missing phase. Never synthesize a return.

**Loss.** On loss or uncertain continuation/result fsync, close gates, revoke pending releases and latch `inspection_only`. Preserve native pending targets, attempts, durable prefix, torn suffix, attained milestones and actual spends. No retry or credit from later evidence. Effects beyond coverage remain unknown. `design.md:137–141`, `protocol.md:195,260–267`.

Use the last complete §E tip at ordinary loss, the affected source’s actual covered cursor, `unknown_from=last_covered.length`, incremented loss count and detector birth/time. `pending` names an independently outstanding §E `held`, otherwise null. At a seal cut target qualified consume, else qualified seal, else preceding established tip. Preserve physical sequence and cursors.
Only the surviving controller attributes `reader-death` on its own cursor. Holder death vetoes release. Preserve actual kill attempt/errno, terminal inspection and raw reap or explicitly missing phase. A refused entry with intact coverage does not manufacture a loss row. `protocol.md:195,264–267`, `record.md:6058–6061,6438–6439`.

## 5. Insertions

`docs/acceptance/b4/w3/g4-bind-design-record.md` after `:981` and blank `:982`, before `:983` “## What acceptance does not change”.

> ## Addendum 32 · Designated client creation under vfork (round A-33)
>
> **Cause.** Attempt 43 stopped before editing. A vfork creator cannot supply the return required by the client join while the newborn remains at its initial stop.
>
> **Authoring.** Read-only design against chain 106, `e952d7594cf22bbf9c6ef6f338b2960c8789d697`.
>
> **Review.** Cross-family review pending at authoring. The parent records its disposition at filing.
>
> **Decision.** Apply addendum 32 §4 at both designated client births. Register one exact fork form per client. Refuse `vfork` or `CLONE_VFORK` at the creating entry. Account for an unexpected followed birth through shutdown.
>
> **Change control.** This narrows A20/A21 creation-profile admission and qualifies A29 item 8. The three creator releases, return-linked join and newborn’s initial consume retain their filed meanings. Owner veto stops Round C and reopens this decision.

`scripts/b4/g4/protocol.md` §D after `:171`, ending “the LV02 nonce unspent.”, and blank `:172`.

> At each designated client’s creating entry require the single fork form registered under addendum 32 §4. Compare the actual service syscall and full flag form before entry release. Refuse `vfork` or `CLONE_VFORK` with `packet_binding`. Require the covered three creator continuations and return-linked join before the client’s initial `held`.

`scripts/b4/g4/protocol.md` §E after `:228`, ending “its own addendum 18 §4 `held/consume/resume`.”, and blank `:229`.

> For both designated births the native `clone_entry` must establish the admitted form before its one service-TID attempt. An unexpected vfork event takes the coverage refusal in addendum 32 §4. Preserve the event and any newborn wait for shutdown. The first client `held` names its still-pending initial stop.

`docs/acceptance/b4/w3/g4-bind-design.md` after `:182`, ending “The newborn requires its own verified consume.”, and blank `:183`.

> The vfork scheduling rule in §3 explains why the designated LV01 and LV02 profiles require a fork form under addendum 32 §4. Refuse a suspended-parent form at entry. If a vfork birth is already observed, retain each task’s actual wait and account for shutdown. Designated client release begins at the joined newborn’s initial stop.

Round D, per-stop registration and release.

> Freeze one exact §4 syscall and flag form separately for LV01 and LV02 against their respective predecessors and service sites, verify it from each actual creating entry, and require the matching event, return-linked join and three durable service successes before the newborn’s initial consume chain.

Round B-2, reducer and canonical-vector coverage.

> Read each actual creation form from the independently reopened service-image `clone_entry` and its bound operands, compare it with that client’s frozen profile before crediting entry release, and replay the join, first `held`, refusal and survivor cuts under addendum 32 §4.

## 6. Round C consequence

Project `wait_stop`, `birth_notification`, `sample_task`, `literal_at` and `reader_syscall` onto the enrolled TID. Require event zero, `SIGTRAP|0x80`, sufficient `PTRACE_GET_SYSCALL_INFO` length, amd64 arch and correct op. Put the form check at creating-entry dispatch before ordinary matching or any `subject_resume`. `reader.c:196–217`, `record.md:4510–4514,4675–4679`.
Use `reader_event` for event/message, `bootstrap_record` and enrolled append/fsync for originals, `join_birth` and live-handle checks for the join.
Project `subject_resume` with exact owner and pending target; `reader.c:781,786` selects the traced request and zero signal. Use `clean_exec`’s task, fd and image observations at A18 cuts. Its unchecked-by-holder bootstrap continuations supply no client authority.

Keep independent creator/child pending states and the three one-use creator attempts in native state. There is no child-first counter. Poll registered handles, waits, peer, tracer, lease, cursor and deadlines through blocking work and fsync. Preserve J2. No new key, syscall, reason, channel, §E tag or `_Static_assert` enters projected `reader.c`, `holder.c`, `PROJECTIONS.md` or `DELTA.md`.

Statement for both `PROJECTIONS.md` and `DELTA.md`:

> Show each frozen and actual creating form, operand evidence, first refusal, both wait orders, native stop/attempt links, fd lifetimes and checked closes, byte/fsync/deadline bounds, return-linked join, first initial-stop `held` and separate survivor positions. Show zero pre-join child attempts and actual nonce state at each handoff.

## 7. Round D scope

Apply §5’s binding sentence. Pin the service image/interpreter, role, exact site/TID, handle, real parent, client launcher, exec image, setup cuts, fd inventory, native source, budgets and earliest deadline.
Resolve future identities only at their observed stops. If the pinned launch uses vfork, that route cannot qualify. A service-side fork-form launch must itself meet the complete registration. No tracer substitution.

## 8. Round B-2 scope

Apply §5’s binding sentence. Strengthen `transition`’s private native birth-prefix validation at A20/A21 entry and event. Gate the existing first-`held` transition on that validated prefix, durable join, three successes and same pending child.
Keep join-aware `_ingest`, `check_ack`, `_at_stop`, checkpoint validator, milestone comparisons and §E prefix/position rules. `record.md:4530–4534,4693–4701,6118–6122`.

**Positive vectors.** For both clients replay each qualified fork encoding, child-wait-first and creator-event-first, including return pending for the child wait. Require entry → event → positive return → join → third success → initial `held/consume/resume`. Continue through the full A18 prefix and one authenticated spend. Assert actual nonce state and zero creator increments to §E.

**Negative vectors.** Reject registration of 58 and `CLONE_VFORK` in 56 or 435. Present each at a fork-registered site and require entry refusal with zero attempts.
Exercise a vfork flag without `CLONE_VM`, `CLONE_VM` alone, extra flag bits, wrong `clone3` size or unproved argument bytes. Present a bare `PTRACE_EVENT_VFORK` and one contradicting an admitted entry. Preserve any early child wait and refuse both releases.
Also test wrong TID/site, signal/group-stop, bound exceed, first `held` moved to exec, wrong-image exec before `held`, premature child exit, creator exit while blocked, dropped initial stop, replayed child record, missing/duplicate attempt and deadline.
Inject loss before ptrace, across ptrace and before result fsync. Check veto, reason, surviving writer, cursor, pending hash, actual spends and missing terminal phases.

## 9. Residual

Checkout and bundle heads match chain 106. The tree was clean, the supplied lengths and digest prefixes matched, and both precedent files matched their filed copies. Attempt 43 issued no build and executed no image. No G4 image has been executed. Neither designated service-image creation form, site or live stop schedule has been measured. `E/b4-w3-g4-impl-c-attempt43-blocked.log:7281–7290`.

Round C’s four deliverables, function dispositions, frame bounds and builds remain unverified. Round D owns actual form, operand stability, live identity, timing, durability and shutdown qualification. Round B-2 owns independent replay, refusal, cursor and nonce vectors. Cross-family review and owner disposition remain open.

## 10. Owner sentence

Approve or veto freezing one exact fork form per designated LV01 and LV02 client, refusing `vfork` and `CLONE_VFORK` before entry release and accounting for any unexpected birth through shutdown, while preserving the three creator continuations, return-linked join, initial-stop `held`, per-client consume, §E positions and sole nonce spend at authenticated request.

```text
ADDENDUM_A33_START
HEAD=e952d7594cf22bbf9c6ef6f338b2960c8789d697
quotes_checked=108
files_written=0
ADDENDUM_A33_END
```

# B4 W3 · G4 reader binding · addendum 32 filing note (parent)

Addendum 32 (round A-33) was filed at chain 107 after cross-family review r1 ACCEPTED (MUST 0, SHOULD 3, anchors_checked=68) by `deepseek/deepseek-v4-pro` (omp read,grep,glob, thinking high), 2026-12-26T06:08:57Z–06:20:16Z (`E/b4-w3-g4-bind-addendum-32-review-r1.log`, SHA-256 `4966994640e5579817360014c9de5e5d0106a23a2cab541219ef48a44a727d62`), on the reviewed text `E/b4-w3-g4-bind-addendum-32-r2.md` (180 lines, SHA-256 `1a9b0609423fccfb90280646f3df08b86bed6269a51b8dac0a50bd3116927feb`). That text is the author’s form-only revision r2 of its own final message `E/b4-w3-g4-bind-addendum-32-raw.md` (172 lines, SHA-256 `b3cb57b053407a2a2f35cabb03e2345d0b082759cd43c97c7e2df4274db6024d`; copied by program from the last `codex` block of `E/b4-w3-g4-bind-addendum-32-attempt1.log`, the stream copy `:1884–2055` identical to the echo copy `:2058–2229`). The raw had fourteen lines over the 400-character form limit — raw lines 13 (401), 21 (419), 23 (409), 66 (427), 68 (432), 81 (420), 83 (422), 85 (411), 87 (433), 134 (412), 144 (423), 148 (412), 152 (422), 154 (422) (thirteen prose paragraphs and one numbered item, §1 item 5; the three tables and every blockquote line were within the limit) — and the author re-wrapped those lines and merged six adjacent paragraph groups (raw 66–68, 70–72, 83–87, 132–134 and 152–154; eleven paragraphs, six blank lines between them removed at raw 67, 71, 84, 86, 133 and 153) read-only (`E/b4-w3-g4-bind-addendum-32-r2-task.md`, SHA-256 `6454227a8b5ca5bf0aef42aeee815c8f5cb9edac9baf297fedc5fb50c816e784`; `E/b4-w3-g4-bind-addendum-32-r2.log`, 2026-12-26T05:52:35Z–05:54:13Z, 22,210 tokens, lines_opened=192, quotes_checked=50, files_written=0) and the parent spliced its eleven blocks by program (`E/splice-a33-r2.py`, `E/b4-w3-g4-bind-addendum-32-r2.diff`, SHA-256 `2104a6f7b4a466fb520e9156a2c0be1a32f2975d032b1158df15dad84dbd605b`), verifying whitespace-token identity of every block, the blank-only merges and the verbatim carry of all three tables (nineteen rows; no table or blockquote line was over the limit or touched); re-verified at this filing. The longest r2 line is 396 and the filed text (r2 lines 1–173) is within the 180-line limit. The raw was authored read-only by `codex gpt-6.2-astra`, attempt 1, 73,326 tokens, quotes_checked=108, files_written=0, 2026-12-26T05:45:45Z–05:49:57Z, on the task `E/b4-w3-g4-bind-addendum-32-task.md` (SHA-256 `7e401a53c6074459d073d7fc9fedcfb9e72c0a88ca0112a3c1aaedb5a1c2331e`); its first launch failed before the log with exit 126 (a launcher copy in mode 600) and was relaunched with the copy in mode 700. The cause is Round C attempt 43 (`E/b4-w3-g4-impl-c-attempt43-blocked.log`, final message `:7280–7291`): “LV02 vfork child release requires a creator return that cannot occur until the child runs”. A20 §4 and A21 §4 require the creator’s positive return to form `birth_join`, the durable join to release that return and three successful creator continuations before the first client `held`, which is the newborn’s initial stop (`record.md:4454–4460`, `record.md:4617–4625` at HEAD `e952d759`); under `vfork` the creator cannot return while the newborn is held. A29 item 8 names vfork at the LV02 boundary (`record.md:5982`), design §3 schedules the child without a release original (`g4-bind-design.md:67`) and W1 requires birth coverage for every descendant (`w1-contract.md:197`). Review r1 dispositions: BR-1 the gap is real at both designated births (A20 and A21 are structurally symmetric), no filed text authorizes a pre-join child release, the kernel claims are correct and the host probe is honestly labelled; BR-2 the form table is exact (57, 56 with flags `SIGCHLD` alone and 435 with flags zero plus `exit_signal=SIGCHLD` all yield `PTRACE_EVENT_FORK`), the narrowing is consistent with A20/A21 profile matching, “meaning amendment” is defensible though near a clarification because Round D could register a fork profile — the addendum adds the closed list, the explicit FORK-event requirement and the containment rule — and clone3’s stability proof is implementable through the projected `literal_at` read; BR-3 decision 2 is consistent with A18 and A20/A21 and option ii is rightly rejected; BR-4 the predicate leaves the §E rows and the design paragraphs intact and the reason split matches A29; BR-5 `reader_syscall` supplies number and operands at entry and the form check sits before matching and `subject_resume`, consistent with A29 and A31; BR-6 the post-birth refusals, blocked-expiry deadline, never-synthesize-a-return and loss paragraphs are faithful to A29, A31 and the §E loss rules except the §I row (SHOULD-1); BR-7 §8 mirrors A20/A21/A29 §8 and `prep_types.py:774` is the inspection return (SHOULD-3); BR-8 all four insertions are anchored exactly and classified (no wire key, tag, reason, channel or `_Static_assert` change) and the owner sentence is accurate; BR-9 the form invariants are confirmed and §6’s projections stay inside J2’s function/syscall set; BR-10 no lighter option is sound (Round-D-only registration omits the containment rule; dropping `TRACEVFORK` violates W1 birth coverage; child-first violates A18’s consume; join-on-event lacks the stopped child’s handle; a service-side fork still needs tracer verification of the actual entry). SHOULD-1 — the §I case registry (`protocol.md` §D) still has no row for this refusal/loss class; the reviewer proposed an O-series row text; the same SHOULD the A27–A32 reviews raised; recorded, not substituted. SHOULD-2 — a refused entry’s terminality is implicit (the creator stays stopped, no same-site retry, held for shutdown under the filed terminal rules); the reviewer proposed a sentence after §4’s “retry through another site”; recorded, not substituted. SHOULD-3 — §8’s negative vectors do not name `CLONE_THREAD` or `CLONE_PARENT` at the designated site, a refused entry followed by a same-site retry or a second designated birth on the same service TID; the reviewer proposed extending the list; recorded, not substituted. One parent correction is carried in the filed text: the parent’s authoring task called `reader.c:2065` the initial-stop wait; the author showed (r2 §1 item 4) that `reader.c:2064` releases an already collected initial stop and `reader.c:2065` waits for the `fcntl` entry, and the parent confirmed it against the checkout. Decision 1 is a meaning amendment (a narrowing of A20/A21 creation-profile admission with A29 item 8 qualified) and decisions 2 and 3 are clarifications, filed under the owner’s standing directive, reversible by veto; §10’s owner sentence is the change-control instrument. The parent applied the reviewed text: the record section was inserted after the addendum 31 section (after its Change control line `:981` at HEAD `e952d759`, before the blank `:982`), verbatim with the “> ” insertion markers removed and its “review pending” line included, this note being the disposition it announces; `protocol.md` gains the §D paragraph after `:171` and its blank `:172` and the §E paragraph after `:228` and its blank `:229` (472 → 476 lines; the milestone table, the §E rows, the §I rejection table and every L row are unrevised); `g4-bind-design.md` gains the paragraph after `:182` and its blank `:183` (392 → 394 lines). The Round D sentences (§7) and the Round B-2 sentences (§8) bind those tasks when they are written. The Round C task edit (§6 consequence, §8 vectors, the task rules and the re-pinned line numbers) is applied with the task re-pin. Line numbers at HEAD `e952d759` are cited as such; after this filing every record line from `:982` shifts by 12 (the section) and the copy filed below is new (187 lines appended); every protocol line from `:172` through `:229` shifts by 2 and every protocol line from `:230` by 4; every design line from `:184` by 2.
