# B4 W2-2b implementation report · 2026-12-14

Added the ten-section `docs/acceptance/b4/runbook.md` for the parent, custodian and owner. It covers offline checks, LV01/LV02, A1, owned launch and closure, scoped inspection and A2, the later created-only Track Q extraction and A3. It distinguishes available offline commands from the future supervised child commands.

Appended one dated line immediately after the original inventory sentence. `sha256:0e9902…` identifies the local base. LV02 uses the full `sha256:a2aa7a…` sealed product index ID and checks the ten base diff IDs against the start of its 17-layer sequence. Both full IDs appear in the correction. [docs/acceptance/b4/w1/source-review.md:20–23; docs/acceptance/b4/w1-contract.md:152]

## Command sources

C is `docs/acceptance/b4/w1-contract.md`. Plan is `.hermes/plans/b4-execution-plan.md`. Parser lines refer to the working versions in `scripts/b4`.

| Runbook section | Source of printed commands |
|---|---|
| 2 | Conditional administrator command verbatim from `docs/design/b4-live-release-qualification.md:105`, also C:33. |
| 3 | Baseline from Plan:45. Example argv from C:23 and `docs/acceptance/b4/w1/amendments.md:396–404` (D1). Registry build pin from amendments:13–17,402, C:23,50 and `crates/foundry/examples/b4-provision.rs:65–68`. A1 at amendments:406–412 adds the sealed POST descriptor. |
| 4 | Unit discovery from `docs/acceptance/b4/w2/w2-1bc-report.md:39`. Host entry point from `scripts/b4/tests/offline.sh:1–4`. Task-repo and executable flags from `lane.py:816–834`. |
| 5 | Indexed prepare-store/admit-local and LV01 observer verification from C:32,34,223,269,273 and `lane.py:20–32,126–134`, `observe.py:63–85`. Arrays and LV01 private argv verbatim from C:226–227,231–236. Serve/broker children from C:250,33. Custody service, arm, validate and issue from `custody.py:23,1327–1349`. Child order from `custody.py:1236–1242,1274–1291`. |
| 6–7 | Custody close/export-accounting from `custody.py:23,1327–1345` and C:33,74. Disarm/drain from `w2-protocol.md:71,111`, C:74,319 and `custody.py:1299–1308`. Human argv verbatim from C:256–258, with read and decision intervals at C:301,305–307. |
| 8 | Image inspect C:351, extraction C:358–366, private retention C:369. Verifier proposal C:112–115 and Plan:111. Controller/stock/signed-object comparisons C:373,377,381. Offline custody parser `custody.py:23,1327–1345`. Both renders C:389. Indexed selector grammar C:32,223 and `lane.py:20–32,126–134`. |

The contract specifies trusted ancestors but leaves the exact `/run/foundry` owner/group and mode for host verification. The runbook marks those fields, the concrete private config path (C:33), package filename (C:115) and signed-object/signature/public-key file bindings (C:381) with `$UNDEFINED_IN_CONTRACT`. The public meaning of each operand is given. LV02 hashes remain placeholders for independent measurement. The main-checkout inventory was outside the permitted read boundary. Its cited discrepancy was checked against the in-worktree sources.

## Verification

Read the graph report first. Confirmed branch `w3-integration` and HEAD `9123b391e90f11768ae189f493631a1547a7d011`. The following grammar probes supplied no operative operands. In the table, each suffix is a separate invocation after `python3 -I scripts/b4/` and the named script.

| Script | Suffixes checked | Actual exit |
|---|---|---|
| lane.py | `verify-task-repo --help`, `describe-executable --help` | 2 each. Help is disabled. Required-argument usage listed `--repo --pack --expect` and `--path --source-commit --expect-sha256` respectively. |
| lane.py | no arguments, `prepare-store --help`, `admit-local --help` | 2 each, `action_required`. The register parser requires manifest, index and verb in that order. |
| observe.py | no arguments, `verify --help` | 2 each, `argument`. The parser requires five positionals. |
| custody.py | no arguments, and each of `service`, `arm`, `validate`, `issue`, `close`, `export-accounting`, `verify-offline` followed by `--help` | 1 each with the default interpreter. Its fcntl module lacks F_SEAL_SEAL at line 29. |
| custody.py, same eight probes with `/usr/bin:/bin` as PATH | no arguments and the same seven action/help pairs | 2 each. No arguments gave `action_required`. Each recognized action gave `packet_required`. This parser has no help listing. Lines 23,1327–1338 confirm `--packet` immediately after each action and `--key-store` only after the arm digest. |
| scripts/check-deploy.py | `python3 -B scripts/check-deploy.py --help` | 0. Listed both render flags. |

Source reads, W2-2a SHA-256 comparisons and branch/HEAD checks exited 0. A filename search for the external inventory within `.hermes` returned 1 (no match). The first static checker exited 1 because its flag matcher excluded digits in the SHA-256 option. After correcting the matcher, the check exited 0 across 49 command lines and 26 shell blocks, the section and line limits, whitespace and the exact one-line inventory change.

Scanned both new files and the inventory insertion for credential-like patterns and monetary literals. No matches. The only long hexadecimal strings are the two public Git IDs and the two image IDs cross-checked against source review.

`git diff --check` and `git status --porcelain=v1 --untracked-files=all` exited 0. The inventory diff has one insertion and no deletions. Worktree paths at handoff:

| Ownership | Paths |
|---|---|
| W2-2b | `docs/acceptance/b4/runbook.md` (new), `docs/acceptance/b4/w2/w2-track-q-inventory.md` (modified), `docs/acceptance/b4/w2/w2-2b-report.md` (new) |
| Pre-existing W2-2a, modified | `scripts/b4/lane.py`, `scripts/b4/tests/test_lane.py` |
| Pre-existing W2-2a, untracked | `docs/acceptance/b4/w2/w2-2a-report.md`, `docs/acceptance/b4/w2/w2-preparation-manifest.template.json`, `docs/acceptance/b4/w2/w2-task-repo-expect.template.json` |

The first W2-2a comparison exited 1 on a mistyped expected test-file digest. Rechecking the original hash output and repeating the comparison confirmed that all five files retain their initial SHA-256 and porcelain entries. No suite, build, preparation, live command or extraction ran. Git operations were read-only.

**Recommendations.** For later offline qualification, pin the system interpreter and obtain the trusted host record for `/run/foundry`. Keep launch gated on a demonstrated pre-LV01 reader, continuity into A1, one-use handoff and witnessed close. Carry missing release originals, independent fingerprint and verifier approval in the single W3 annex.

## Correction 1

Accepted all four R2 Part B findings and the B1–B8 qualifications. The line references below address the corrected 311-line runbook. This correction changes only the runbook and this report appendix.

| Finding | Runbook lines | Resolution and source check |
|---|---|---|
| MUST D · LV01 | 112–119 | The independent reader arms for LV01, witnesses and durably acknowledges the manifest, version, index, roots, boot, births and first cursor checkpoint before the first owned process. Checked the explicit arm order and reader-owned checkpoint against P:73–75 and the witnessed release rule at C:186,223. The missing pre-PD transition stops preparation. |
| MUST D · LV03 | 159–178 | Custody renders and compares the POST and accepted terms, seals the POST, pins the open identities and persists both digests before allocation. Checked C:60,156,277 and P:75 against the custody.py issue action. It calls `compare_operands`, `sealed_body`, `pins_with_body` and `bind_body_alias` before entering `allocate`. Under the lock, `allocate` appends the operands before the claim, then creates the ticket. `Journal.append` fsyncs the file and parent. `provision_child` designates G1, then `check_receipt_and_readiness` precedes the issued transition. |
| MUST E · LV02 | 84–106, 139–145 | The parent uses a disposable fixture destination. The actual path stays absent until the bound `admit-local` selector creates the repository inside the LV02 before/after interval. An out-of-interval repository is discarded and refusal evidence retained. Checked the bracket, five Git operations and selector against C:223,238–243,273 and the observer interval against P:73–75. |
| MUST F · A2 | 199, 203–221 | The owner starts `human-decision` from the witnessed private login. The approval branch grants, approves, reopens one operation, compares receipt bytes, obtains the owner's attestation and re-reads the evaluation and retrospective. Pending or declined retains the observed state and permits only eligible reads and restart checks. Checked the owner and receipt sequence against C:305–307,311 and the replay eligibility test against C:317–321. |
| SHOULD · operands, citations and handoffs | 7–45, 59–106, 114–120, 147–182, 186–199, 203–221, 251–286, 297 | Section 2 types the manifest and index and names suppliers for host paths, observed values and root-relative paths. The literal gap marker stops the dependent step. The fixture expectation explains the `_comment` rule. The A1 service block identifies the existing service, LV04 requires separate dispatch authority, LV08 gates inspection, closure drains only owned broker handlers and DQ06 obtains a fresh export in its own interval. Each handoff names the stop and evidence to retain. Checked P:11–17,71–75,111 and C:74,281,297,385. |

**Citation corrections.** In the runbook, selector, action and function names replace all moving lane, custody and observer line numbers. This note supersedes the parser offsets in the original report's command-source table and probe notes. The lane references are `verify-task-repo`, `describe-executable`, `prepare-store`, `admit-local` and the indexed main selector. The observer references are `parse`, `main` and the LV01 `verify` action. For custody use the `service`, `arm`, `validate`, `issue`, `close`, `export-accounting` and `verify-offline` actions. Runbook lines 71 and 92–96 identify the amendment clauses and independent source-review rows behind the build and fixture pins.

**Residuals and recommendation.** R2 withheld acceptance. The corrected procedure supplies no live evidence. Keep the two reported frozen-pin discovery failures and the pre-LV01 reader, continuous service handoff and witnessed closure open pending independent qualification. Retain the established registry record and certified terms, key-store selection and Q dependencies in the single A1 packet. At W5, missing originals, verifier approval or fingerprint evidence block the affected Q comparison. No owner decision or paid order was made in this correction.

**Verification.** All 26 fenced shell blocks (50 command or declaration lines) passed individual `bash -n` checks. The runbook is 311 lines against the 340-line limit. Across both documents, printed the full source lines for every static citation, expanded ranges, and checked each citation group against its statement. The 124 groups cover 249 distinct source lines. Counts by source, in groups/lines, were contract 82/157, protocol 17/21, plan 12/29, design 3/10, amendments 4/21 and source review 6/11. The citation changes are listed above.

`git diff --check` passed. Both documents also passed direct whitespace checks, including their untracked contents. `git status --porcelain=v1 --untracked-files=all` matched the initial eight paths and statuses exactly. The original 6,626 report bytes retained their initial SHA-256. Credential-pattern scans of both complete files returned zero matches. All verification was static.
