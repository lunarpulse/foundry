# G4 reader binding · implementation record

Parent-issued record of the implementation rounds for the accepted design
`docs/acceptance/b4/w3/g4-bind-design.md` (design v2, `c5ad50baf1b621b14f5bd6bea5be066d2843dd29a2d07db761e048c9e6d1e9cd`,
accepted at chain 33 `8dda94b8`). Each round is authored by one model family and reviewed by
another, read-only, against a rubric frozen in the round's task before authoring. Full review texts,
bindings and logs live under `.hermes/evidence/plan-review-20261129/` (prefix `b4-w3-g4-impl-`).
The live entry `scripts/b4/custody.py:884` (`reader_required`) is unchanged by every row below.

## Round B — protocol and types

Scope (design §10 row B): versioned G4 preparation protocol specification, pure-Python types and
validators, synthetic schema vectors and their tests. No wiring into `observe.py`, `custody.py` or
`lane.py`; no C; no measurement, socket, native subject, lease, listener or provider operation.

| Step | Result |
|---|---|
| B (author) | 101 new files, no tracked change. `scripts/b4/g4/protocol.md` (310 lines), `scripts/b4/g4/prep_types.py` (881), `scripts/b4/g4/vectors/` (97 vectors + `SHA256SUMS`), `scripts/b4/tests/test_g4_protocol.py` (13 tests OK). |
| Review r1 (PR-1…PR-8) | **WITHHELD — MUST 1.** PR-1…PR-7 TRUE, PR-8 FALSE: the round set `schema_version` **2** on the B record and every §E journal tag, contradicting P:21 ("schema_version integer 1 on documents and journal envelopes", `w2-protocol.md:21`), and the departure was unlisted. P:71/P:77/§F packets are shape-governed IPC packets, so a different value there would be a design question, but B and journal envelopes are governed by P:21. SHOULD none. Mechanism-growth none. |
| Parent decision | **Conform, do not amend.** P:21 stays frozen; every preparation document, journal envelope and packet carries `schema_version` 1, as the live decoders require (`custody.py:896`, `observe.py:128`). The protocol is distinguished from v1 traffic by the `b` reference, the closed preparation tag set and the explicit `pd:null, allocation:null` fields. |
| B-1 (author) | Version digit and its prose only; three wrong-version negatives added (`request/006`, `genesis/002`, `success/002` → `channel_frame`); `SHA256SUMS` regenerated (100). No tracked change; 104 untracked files. |
| Review r2 (PR-1…PR-8, B1-1…B1-5) | **ACCEPTED — MUST 0, SHOULD 0.** All rows TRUE; MUST-1 closed byte-for-byte; no other bytes changed. Mechanism-growth none. |
| Parent verification | Tracked change 0; 104 untracked files all under `scripts/b4/g4/` and the one test file; no bytecode files; test file re-run `Ran 13 tests … OK`; `sha256sum -c SHA256SUMS` 0 non-OK of 100; no `schema_version` 2 outside the three negatives and the test's negative assertion. |

Accepted bytes (SHA-256, read from the files at acceptance):

- `scripts/b4/g4/protocol.md` — c0bd7bd0c1d75a516e506b18ece6e631e0332b4db8d1937360da5470e3f15765
- `scripts/b4/g4/prep_types.py` — c3a6886e334a6e9c05e442a58e7930b54226f785a7fba28d47846199bed359a7
- `scripts/b4/g4/vectors/SHA256SUMS` (100 entries) — c439276fda0eee4e1a0b7d8a7eafa3807d038e6deb52147020fdbaaf9006e666
- `scripts/b4/tests/test_g4_protocol.py` — 666f7b62af0552c7bd81f88e9f70d4c5d033b32492cc269ddbc201a7b3445fb7

### Open departure carried to round D

**fd 6 field-set extension (P:69).** The eleven-key v1 context gains explicit `allocation` (twelfth)
and `b` reference (thirteenth) in the preparation context, per design §4 ("CONTEXT 12 keys plus B
reference") and C:34. This is the only proposed departure from P:69–77 and **requires approval
before round D wires any live transport** (design §10: "Resolve any proposed departure from
P:69–77 before live transport work"). It is listed in `protocol.md` §J "Proposed departures".

### Owner-vetoable interpretations this record relies on

Unchanged from the design record (`g4-bind-design-record.md`): DR-1 "owned process" = holder
birth-and-below; "listener" = the campaign listener only. Nothing in round B touches either.

## Round C — not started

Round D — not started. Round E — not started. LV01/LV02 remain NOT-RUN.
