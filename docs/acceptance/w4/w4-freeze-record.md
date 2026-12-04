# W4 freeze record — owner decision 2026-12-04

**Frozen for W41/W42 execution.**

- **Owner**: `lunarpulse_` (Discord), approval anchor `1578423326353916017`
  ("승인", 2026-12-04), following the scope-acceptance decision for the W33
  I02 row (anchor `1578276353625686071`).
- **Release candidate**: `w3-integration` @ `6ac87462d3541a7b21f5f0f37a84a4d18d5f2c5a`
  (pushed; chain head of the eleven-commit B2 acceptance chain).
- **Frozen documents** (copied verbatim from the w4-prep worktree @
  `5174225abc8eb98efbcb7f40fb90fa5528be6eea`):
  - `w41-regression-list.md` — SHA-256 `c5faf59d4e1214779e395782…`
  - `w42-evidence-matrix.md` — SHA-256 `68b60b34b75c7d6c4f170763…`
  - `w4-entry-exit.md` (entry/exit criteria reference)
- **Applicable allowances** (actual delta of the release candidate versus the
  inspected source `5174225`): `deploy/broker.py` only — host-side
  provider-dialect normalization (OpenAI usage-key translation, tool_calls
  index excision, config-gated `disable_thinking` injection, strict
  duplicate-key config rejection), accepted by adjudication cycles 4–15 and
  the real W23 runs (`w3-1b71f1c3…`, `w3-8c14beb9…`). No `crates/` production
  code, no schema, no frozen image, `model-client.py`, rustain, oracle or
  manifest change. Wire allowance is limited to the host broker↔provider
  protocol. Documentation deltas under `docs/acceptance/w3/` are acceptance
  evidence (15 seals, 15 adjudications, W33 aggregate with final
  dispositions I01/I03/I04/I05/I06 PASS and I02 PARTIAL under the recorded
  owner scope).
- **Preserved standing dispositions**: original P07 two-cell BLOCKED,
  original P08 FAIL, A01 nonowned-directory IGNORED, same-ID successor and
  cross-lifecycle replay DEFERRED, B0 VFS DEFERRED, operational DB transition
  closed, M9 command 7 original NOT-RUN with owned-resource substitute
  evidence, M9 command 6 interface gap (predicted argparse exit 2 as written).
- **W41 execution parameters** (frozen): `cargo test --locked --offline`,
  `CARGO_BUILD_JOBS=1`, `CARGO_INCREMENTAL=0`, private `TMPDIR`, per-lane
  recording of argv, features, exit, pass/fail/ignore counts and logs under
  the evidence root. W42 independent adjudication follows W41 completion.

## Correction (2026-12-05, parent transcription error)

The release-candidate full hash on line 8 was transcribed incorrectly by
the parent when this record was written. The verified full hash of the
release candidate `6ac87462` is
`6ac87462e7666b07c09b9231ba89eb4f32b8a16a` (confirmed by
`git rev-parse 6ac87462` on 2026-12-05). The W42 adjudicator detected
the discrepancy, verified the parent hash, and used the verified value
for the verdict. No other field of this record is affected.
