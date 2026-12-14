# B4 W2-2a · offline preparation tools

Implemented against `9123b391e90f11768ae189f493631a1547a7d011` using synthetic operands. The two commands have separate entry points from the public selector. The expectation template cites the published pack, objects, members, package and lock. The preparation template uses version 1, indexed identities and working roots, a separate evidence root, and private references by name. All owner-supplied values are null.

## CLI

```sh
python3 -I scripts/b4/lane.py verify-task-repo --repo "$TASK_REPO" --pack "$QUAL_PACK" --expect "$EXPECT_JSON"
python3 -I scripts/b4/lane.py describe-executable --path "$EXE" --source-commit SHA --expect-sha256 HEX
```

Both emit a JSON receipt on success or refusal. Exit 0 means verified or matching, 3 means refused or mismatching, and malformed CLI usage exits 2. The executable receipt binds metadata and SHA-256 to the same open regular file. It echoes the supplied 40-hex source revision. Independent build evidence must establish that revision's relationship to the file.

## Repository check order

1. Validate the complete typed expectation, unique object IDs and paths, commit and blob references, and package fields. Walk input paths without following symlinks. Check a fresh destination under an owned directory. Check pack ownership, length and SHA-256 before creating anything. Keep the measured bytes in memory.
2. Create the 0700 directory. The immediate parent must exist. Creating missing intermediate parents would write outside the repository and a post-creation refusal would need those parents to retain the receipt.
3. Run the following in order. The five numbered contract commands are from [the frozen contract](../w1-contract.md#exact-command-vocabulary).

```sh
git --version                                                    # verifier
git init "$TASK_REPO"                                            # 239
git -C "$TASK_REPO" index-pack --stdin --strict                   # 240, original measured bytes on stdin
# Record the returned pack name and compare installed pack length and SHA-256.
git -C "$TASK_REPO" verify-pack -v "$IDX"                        # verifier, compare full typed inventory and count
git -C "$TASK_REPO" checkout --detach "$BASE"                     # 241
git -C "$TASK_REPO" rev-parse HEAD                               # verifier, require BASE
git -C "$TASK_REPO" status --porcelain=v1 --untracked-files=all  # verifier, require empty
git -C "$TASK_REPO" fsck --strict                                # 242, require empty output and exit 0
git -C "$TASK_REPO" ls-tree -r --full-tree "$BASE"               # 243, compare every path, mode and blob ID
```

4. Read the root Cargo.toml and Cargo.lock as regular files. Compare package name, version, zero dependencies, absent or empty workspace, and lock length and SHA-256.
5. The receipt retains expectations, measured operands, booleans for attempted checks, argv, role, exit, stdout and stderr. Before creation, refusals go to stdout alone. After creation, the repository retains refused.json. A checkout member occupying that name is preserved under .git.
6. Each Git child receives an allowlisted environment with isolated global/system config, system attributes disabled, prompts and optional locks disabled, repository-parent ceiling, automatic GC disabled, and an empty template and hooks directory inside .git.

## Verification

| Suite | Before | Final |
|---|---|---|
| Original selector/evidence and custody | 30 passed (17 + 13) | 30 passed |
| test_lane.py alone | 17 passed | 42 run, 41 passed, 1 skipped |
| Full discovery, system Python | 45 passed | 70 run, 68 passed, 1 skipped, 1 test with 2 failed subtests |
| offline.sh host checks | 4 run, 1 passed, 1 failure, 2 errors | Same counts and causes |

The foreign-owner fixture skipped because chown to a different UID returned EINVAL. The host crash cuts passed. EPERM prevented inherited-socket inspection after exec, SO_PASSCRED for peer/SCM_RIGHTS/KCMP checks, and IPv4 socket creation for loopback sendfile. Full discovery's two mismatches are the historical byte pins for lane.py and test_lane.py in the read-only observer test. The other observer tests passed.

The positive fixture built a three-member Git repository under a temporary directory. Tests exercised corrupted bytes, replacement after measurement, malformed expectations, path and ownership guards, worktree cleanliness, tree differences, dependencies, workspace, lock and executable receipts. Bare invocation and bare arm both produced action_required and exit 2. An in-process audit counted zero events across 25 public calls.

## Command ledger

Commands below ran in the integration worktree except for Git fixture commands and the CLI test children. Repeated invocations are grouped. Here L means scripts/b4/lane.py, T means scripts/b4/tests, W means docs/acceptance/b4/w2, C means docs/acceptance/b4/w1-contract.md and U means unittest discover -s scripts/b4/tests.

| Commands | Exit and observation |
|---|---|
| `cat graphify-out/GRAPH_REPORT.md` | 0, first read |
| `cat L`, `cat T/test_lane.py`, `cat T/offline.sh`, `cat T/host_checks.py` | 0 each |
| `nl -ba C` with `sed -n '32,62p;228,253p'` and `'35,49p;211,227p'` | 0 each |
| `nl -ba docs/acceptance/b4/w1/source-review.md` with `sed -n '35,53p'`, and `nl -ba .hermes/plans/b4-execution-plan.md` with `sed -n '40,53p'` | 0 each |
| `sed -n '1,235p;455,510p' L`, `tail -n 10 T/test_lane.py`, `sed -n '325,355p' T/test_observe.py` | 0 each |
| `rg --files W`, `rg --files T`, `rg -n 'class \|def test_\|__main__' T/test_lane.py`, `rg -n '30 tests\|Ran 30\|unittest' W` | 0 each |
| `rg -n 'def measure_package\|def verifying\|def verify\(\|git_version\|def run\(\|def describe_executable\|path.encode' L` | 0 |
| `ls -ld .git scripts/b4/__pycache__`, `ls -l /usr/bin/git`, `git show -s --format=%H HEAD`, `git diff --stat` | 0 each |
| Local `python3 -` editing heredocs, `cat >` / `cat >>` heredocs and patch edits | Completed. Removed temporary source snippet after insertion. |
| `python3 -I -B -m U -p 'test_lane*.py'` with and without `-v` | Baseline 0. First implementation run 1 (38 run, unhandled chown EINVAL). Revised runs 0 (41, then 42 run, one skip each). |
| `python3 -I -B -m U -v` | Baseline 1. Default Python lacks fcntl.F_SEAL_SEAL, so custody could not import (32 passed, one loader error). |
| `/usr/bin/python3 -I -B -m U -v` | Baseline 0. During implementation 1 (69 run), final 1 (70 run), both with the two historical pin mismatches and one skip. |
| `/usr/bin/python3 -I -B -m U -k test_lane.SelectorTest -k test_lane.EvidenceTest -k test_custody` | 0, all 30 original tests passed |
| `bash T/offline.sh` | 1 each time, three sandbox-limited host checks |
| `python3 -I L`, `python3 -I L arm`, `python3 -I L verify-task-repo`, `python3 -I L describe-executable` | 2 each, last two missing required flags |
| Fixture Git: init, add ., commit -m fixture, rev-parse HEAD and HEAD:path, pack-objects --revs --stdout, rev-list --objects HEAD, cat-file -t OID | 0. Tests built and removed disposable source and destination repositories only under mkdtemp in /tmp. |
| Fixture CLI and verifier Git | Positive CLI 0, negative CLI 3, legacy selector 2. Individual Git exits are in each verifier receipt, including the intentional index-pack failure. |
| `python3 -I -B -` template and selector audit heredocs | 0 each. Both templates parsed, all fields had source comments, all owner leaves were null. |
| `git diff --check`, `git status --porcelain=v1 --untracked-files=all`, report length and whitespace checks | 0 each. Initial status clean. Final five paths listed below. |
| `rg -n --pcre2 '(?<![A-Za-z0-9])s[k]-\|A[K]IA\|BEGIN .* PRIVATE [K]EY\|g[h]p_' <five paths>` | 1, zero credential-like matches. The token boundary excludes the word “task” in the required command and filenames. |

## Changed paths and handoff

- `scripts/b4/lane.py`
- `scripts/b4/tests/test_lane.py`
- `docs/acceptance/b4/w2/w2-task-repo-expect.template.json`
- `docs/acceptance/b4/w2/w2-preparation-manifest.template.json`
- `docs/acceptance/b4/w2/w2-2a-report.md`

All five paths are allowed. Actual LV01/LV02 preparation, the real pack and executables, owner values, and register changes were outside this run. For independent review, reconcile the two frozen observer pins against this candidate, then repeat the host checks and the foreign-UID fixture on a capable host. For preparation, supply the owned parent and fill the templates from the frozen sources and separately retained build receipts.

## Correction 1

**Sandbox, corrected implementation.** These findings supersede the earlier descriptions of destination handling, installed-pack comparison and receipt contents.

| Finding | Change and regression evidence (sandbox) |
|---|---|
| MUST 1 · Destination | Record device, inode, UID and mode from root through the owned parent. Require protected or sticky ancestors. Rewalk before creating, before and after Git, before filesystem writes and at completion. Hold parent and repository descriptors through receipt emission. Use descriptor-relative file operations and exclusive, numbered refusal receipts. Tests cover writable ancestors initially and mid-run, parent rename, final leaf substitution and two occupied receipt names with both originals intact. |
| MUST 2 · Installed pack | Reopen each component from the repository descriptor, read the regular pack and compare directly with the original input bytes. Record input_sha256 and installed_sha256. Altering only the installed pack after index-pack leaves the input check true and refuses installed_bytes before verify-pack. |
| MUST 3 · Early refusals | Require mode 100644 for both root Cargo files and the empty digest for a zero-byte lock. Each negative checks the exact reason (members or lock) and an absent destination. |
| MUST 4 · Disclosure | Drop comments throughout the validated expectation. Schema failure emits only the refusal result, a schema-owned field name and its fixed reason. Git steps retain argv, role, exit, stream sizes and hashes, with shape-checked values for version, pack name, commit/HEAD and object count. Git-quoted paths are published only after member equality. Test markers cover commit subject, author, comment, unexpected key/list element, free-form package version and failing stderr across stdout and on-disk receipts. |
| SHOULD 1 · Parsing | Apply literal to all three original operand strings before file access. Tests intercept opens for relative, doubled separator, trailing slash, dot and parent components. Parse complete Cargo.toml with tomllib. A stray carriage return refuses record_schema. |
| SHOULD 2 · Evidence | Tests assert all 26 positive check names and values, frozen argv/order, verifier labels, exact child environment and exact malformed-member reasons while retaining the Cargo members. Negatives cover absent/tree bases, swapped existing object types, wrong measured HEAD, nonempty fsck, quoted member equality/inequality, FIFO and stat/open replacement (file_changed). |
| Item 8 · Template | Eight comment edits identify normalized organization and provider, executable hashes and source-tree hashes. Contract line 43 gives no normalization algorithm. Reverse-substituting just these comments reproduces the prior file digest. |

**Sandbox residual.** Frozen Git argv uses a pathname. An owner or root can rename a directory between the check and the child's lookup. The next check detects a persisting change. The before-checkout rename fixture left the moved repo initialized with its indexed pack and no checkout. The replacement parent remained empty. A failed identity check prohibits the disk receipt write, so stdout carries the refusal. The final-leaf fixture retained the completed checkout under the moved name.

**Parent host, pre-correction only.** SUMMARY.md reports a real-pack success (25 checks), ten refusals (exit 3), executable exits 0/3/3, three byte-identical selectors, and offline 4/4. Full discovery ran 70 with 68 passes, one foreign-UID skip and one test with two frozen-pin failures. The host wrapper exited 0 on reaching its end. Sandbox SHA-256 measurements for the five starting files and the qualification pack agree with all six full review hashes and the host summary's abbreviated hashes. The full parent checksum record was outside the permitted reads.

**Sandbox command ledger.** Repeated runs are grouped. L, T, W, C and U have the meanings in the earlier ledger. Custody and offline ran from byte-for-byte copies of their four scripts under mkdtemp in writable scratch with TMPDIR there. The custody pin-walk creates a fixture alongside its script.

| Commands | Sandbox exit and observation |
|---|---|
| cat graph report first, task, host summary, L, T/test_lane.py, custody tests, offline scripts, templates and report. sed review lines 6166–6251, C lines 38–46/238–243 and source ranges. rg declarations, fixture usage, comments and checks. stat temp roots. git show HEAD source/tests and commit ID. sha256sum candidate files and qualification pack. | 0 each. Correct base 9123b391. |
| Local python3 editing/verification heredocs, cat append, wc -l and git diff --stat | 0. Four correction paths. Earlier report bytes retained. Manifest JSON and its eight comment-only differences checked. |
| /usr/bin/python3 -I -B -m U -p 'test_lane.py' (also with -v) | Before 0, 42 run/41 passed/1 skip. Intermediate 1, 56 run with one fixture error writing Git's read-only pack. After fixture chmod, 0 for 56 and finally 58 run/57 passed/1 skip. Foreign UID unavailable (chown EINVAL). |
| git show HEAD:T/test_lane.py and named /usr/bin/python3 -I -B -m U -v -p 'test_lane.py' selection (-k per fully qualified HEAD test) | 0. Both original test classes match HEAD source exactly. All 17 passed independently before and after correction (prior baseline above). |
| /usr/bin/python3 -I -B -m U -p 'test_custody.py' and bash T/offline.sh | 0 for custody (13/13 before and after). Offline 1 (1/4 before and after). Crash cuts passed. EPERM blocked inherited socket inspection, SO_PASSCRED for credential/rights checks and IPv4 socket creation for sendfile. |
| python3 -I -B L and git show HEAD:L piped to python3 -I -B - with identical arguments | Each child exited 2 for no args, arm and 7 arm LV05 verify-reservations. Python comparison exited 0 for byte-identical stdout and stderr. Reasons were action_required, action_required and argument. |
| Fixture Git and verifier commands in the preceding ledger, synthetic operands under mkdtemp | Setup and positive Git steps exited 0. Refusal CLI exited 3, including the deliberately corrupted index-pack case. The rename interceptor prevented child startup at checkout. |
| git diff --check, git status --porcelain=v1 --untracked-files=all, whitespace/prefix audit and credential-pattern rg scan over the five candidate paths | 0 for Git and audit. rg exited 1 with zero credential prefixes, using the earlier token-boundary pattern to exclude the ordinary word task. |
| Sandbox status | Modified L, T/test_lane.py and pre-existing W/w2-track-q-inventory.md. Untracked W/w2-2a-report.md, both W templates, docs/acceptance/b4/runbook.md and W/w2-2b-report.md. Only L, the lane tests, this appended section and the preparation-template comments changed in Correction 1. |

**Recommendation.** Independently review and hash the corrected files, rerun the real-pack cases and offline suite on the host, and exercise foreign ownership where chown is available. After acceptance, update the two frozen observer pins separately. Have the identity owner cite the normalization algorithm when providing normalized values. Actual LV01/LV02 preparation and register status remain outside this correction.

## Correction 2

**2026-12-14 · sandbox.** This note supersedes Correction 1 lines 93 and 101 on when the held leaf is trustworthy and when a refusal can write to disk. It also supersedes line 96 on disclosure and version evidence. The earlier marker tests covered malformed input and child diagnostics. A successful version command previously could leave the version unrecorded. At line 115, Git failed to start because its working directory had disappeared after the verifier's pre-launch check.

| R2 finding | Implementation and sandbox regression evidence |
|---|---|
| MUST A · Destination identity | `lane.py:708`, `lane.py:729` check the local no-follow, directory-only, close-on-exec descriptor against both the pre-open and post-open names, require the current UID and mode 0700, then rewalk every ancestor and check the named leaf. Failed acquisition closes the local descriptor. Later identity or policy failure revokes verification. The single disk-refusal call at `lane.py:950` requires a verified destination. `test_lane.py:843`, `:861` and `:874` cover leaf substitution, readable mode 0500, and a moved ancestor with the original leaf still held. One variant restores the original parent beneath a replacement ancestor, so the absolute leaf also has the original inode. Both locations remain free of verifier writes. |
| MUST B · Disclosure | `lane.py:648`, `:823`, `:920`, `:928` retain fixed-shape expectation fields and the three caller-supplied input paths. Until the corresponding comparison succeeds, member paths and package strings appear under suffixed keys as SHA-256 of UTF-8. Measured package strings follow the same rule. Workspace content is rejected before publication. Schema failures retain the field-only diagnostic. Stdout and disk use the same receipt data. `test_lane.py:1037` checks a path marker and a valid SemVer suffix in four unrelated failures (input pack digest before creation, typed inventory after creation). `test_lane.py:1071` checks disclosure after members match and the package differs. The suffix fixture uses `0.1.0+MARKER-X9` because the existing SemVer grammar excludes underscores. |
| MUST C · Git version | `lane.py:798`, `:857` require exit 0 and a full ASCII line match before marking the version check true. The probe runs in the checked parent before destination creation. The grammar bounds the numeric components, printable suffix (32 characters), line ending (one LF) and total length (64 bytes). `test_lane.py:623` checks an unrecognized line with a marker, a nonzero exit with valid text, and numeric, suffix, control-byte and multiline bounds. `test_lane.py:645` verifies and records the Windows-style suffix through a complete run. |
| SHOULD · Distinguishing guards | `test_lane.py:426` asserts the expected exclusive filename and collision flag. `:699` preserves both occupied names. `:910` forces the required receipt open to fail and checks exit 3, the original reason plus `receipt_failed`, and an empty destination. `:931` observes the launcher's actual missing-cwd exception at checkout. `:680`, `:988`, `:1037` and `:1071` assert the expected disk file exists before marker scans. |

**Residuals.** `mkdir` returns no leaf descriptor. Only the owner with rename authority or root can substitute the fresh entry in a protected parent. If a same-UID mode-0700 directory takes its place before the first stat, every observation can agree on the substitute. Subsequent Git operations and receipts can then use that directory. The no-follow first open excludes links and non-directories. The surrounding comparisons detect observed inode changes, a foreign owner, a wrong mode and a persisting ancestor replacement. A process without rename authority in the protected parent cannot replace the newly created entry there. The frozen Git argv still requires pathname lookups. A rename restored between checks can escape detection, and a later refusal cannot undo a child write.

**Sandbox verification.** Below, U expands to `/usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests`. Custody and offline ran from identical script copies in private mkdtemp scratch directories because custody creates a fixture beside its script.

| Command | Before | After |
|---|---|---|
| U -p 'test_lane.py' | Exit 0, 58 run, 57 passed, 1 skipped | Exit 0, 66 run, 65 passed, 1 foreign-UID skip. Intermediate run also exited 0 (65 run, 1 skip). |
| U -v -p 'test_lane.py' with one -k per fully qualified test from `git show HEAD:scripts/b4/tests/test_lane.py` | Exit 0, 17/17 | Exit 0, 17/17. All 17 method bodies match HEAD. |
| U -p 'test_custody.py' | Exit 0, 13/13 | Exit 0, 13/13 |
| bash scripts/b4/tests/offline.sh | Exit 1, 1/4 | Exit 1, 1/4. Crash cuts passed. EPERM blocked inherited-socket inspection, SO_PASSCRED and IPv4 socket creation. |
| `/usr/bin/python3 -I -B scripts/b4/lane.py` and `git show HEAD:scripts/b4/lane.py` piped to the same interpreter | HEAD exited 2 each | Candidate exited 2 each. Byte comparison of separate stdout and stderr plus status exited 0 for no arguments, `arm` and `7 arm LV05 verify-reservations`. |
| `git diff --check`, report-prefix/whitespace audit, `git status --porcelain=v1 --untracked-files=all` | Starting status already included eight paths | Exit 0 each. Correction 2 edited only the lane, lane tests and report. The whole status also includes the two prior templates and the three concurrent W2-2b paths. Report lines 1–119 retain their starting SHA-256. |
| Credential-prefix rg scan over all three authorized files, with the token boundary from the earlier ledger | — | Exit 1, zero matches. |

**Parent host evidence and recommendation.** Host run 2 predates these edits. It recorded 26 true checks for the real pack and offline 4/4. Its two observer-pin mismatches remain pending acceptance. Independently review these bytes, repeat the real-pack and offline checks on the host, and exercise foreign ownership there before remeasuring the frozen pins. This sandbox run used synthetic fixtures.

## Correction 3

**2026-12-14 · sandbox · R3 A-2 and A-11.** On a post-creation `package` refusal, changing the leaf from 0700 to 0755 after the receipt closed made the final identity check add `destination_changed` and omit the published name on stdout. The disk JSON already recorded the name and only the original reason.

**Publication rule.** At `scripts/b4/lane.py:764` the exclusive open reserves the name and the shared data dict receives `receipt` with its name and collision flag before serialization. The identity check at line 769 precedes the write. Successful close of the writer makes the disk and stdout record final. Stdout serializes that same dict at line 971.

**Before publication.** At `scripts/b4/lane.py:772` a failure moves the name and collision flag to `receipt_reserved`. Stdout carries the identity reason or `receipt_failed`. The reserved file stays empty. A write or close failure can leave bytes to discard, so rollback truncates through a descriptor for the exclusively opened inode. The verifier never removes the reservation by name, since that name could already resolve elsewhere. A failed exclusive open reserves no name.

**Regressions.** Both tests force an ordinary `package` refusal using a marker in an unconfirmed package version and assert exit 3. At `scripts/b4/tests/test_lane.py:1085`, chmod immediately after close leaves only `package`, the actual filename and identical parsed JSON, with zero marker hits on disk and stdout. At line 1109, chmod immediately after exclusive open leaves an empty file, its name only under `receipt_reserved`, and stdout reasons `package` and `destination_changed`.

**Sandbox verification.** U expands to `/usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests`. Custody and offline used byte-identical script copies under private `tempfile.mkdtemp()` scratch with TMPDIR there. Lane Git fixtures used disposable mkdtemp directories.

| Command | Before | After |
|---|---|---|
| U -v -p test_lane.py | Exit 0, 65 passed of 66 | Exit 0, 67 passed of 68. Both runs skipped foreign ownership (chown EINVAL). |
| U -v -p test_lane.py with one -k per fully qualified original test from HEAD | Exit 0, 17/17 | Exit 0, 17/17. All 17 method ASTs matched HEAD. |
| U -v -p test_custody.py | Exit 0, 13/13 | Exit 0, 13/13 |
| bash scripts/b4/tests/offline.sh | Exit 1, 1/4 | Exit 1, 1/4. Crash cuts passed. The sandbox denied inherited-socket inspection, SO_PASSCRED and IPv4 socket creation with EPERM. |
| U -v -p test_lane.py -k leaf_mode_changed_after_receipt | Exit 1 on reviewed code, both regressions reproduced | Exit 0 with the collision and failed-open tests also selected, 4/4. A separate Python I/O fault after flush also verified exit 3 and an empty reservation (driver exit 0). |
| `/usr/bin/python3 -I -B scripts/b4/lane.py` versus `git show HEAD:scripts/b4/lane.py` fed to the same interpreter | HEAD exited 2 for each | Candidate exited 2 for each. Comparator exited 0 for byte-identical stdout and stderr with no arguments, `arm`, and `7 arm LV05 verify-reservations`. |
| `git diff --check`, report prefix and whitespace check, `git status --porcelain=v1 --untracked-files=all`, credential-pattern rg from line 75 over the three files | Eight starting W2 paths | Git and report checks exited 0. The first 146 lines retain their starting digest. Status contains the same eight paths. The scan exited 1 with zero matches. |

**Residual and recommendation.** The window between the last identity check and the receipt write has the same owner-or-root limitation as the mkdir window in Correction 2. For A-8, the parent should rerun the standalone host fixture with both required Cargo entries present and the marker on the src/main.rs expectation. Require a post-creation `members` refusal, a disk receipt and zero marker hits in both outputs. Correct the host summary to reflect that additional valid members are allowed. Repeat the socket and foreign-UID checks on the host and remeasure the candidate before updating observer pins after acceptance.
