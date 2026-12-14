# B4 W2-2d · Custodian preparation with synthetic operands

The two store readers, concealed terminal reader, child environment builder and counter qualifier are implemented. The public arm command still stops before opening a store. The parent recorded four passing offline checks on the pre-correction host run. The R1 sandbox rerun passed the crash-cut check and encountered EPERM on three socket operations.

## Contract and implementation

The execution plan requires differently formatted synthetic stores and deliberate failures before W3. G3 fixes the arm command and private-terminal boundary. The design assigns parsing to custody and the environment handoff to the broker child. See [.hermes/plans/b4-execution-plan.md, line 48](../../../../.hermes/plans/b4-execution-plan.md), [w1-contract.md, line 33](../w1-contract.md) and [b4-live-release-qualification.md, lines 99–103](../../../design/b4-live-release-qualification.md).

Source references in this paragraph use the accepted W2-2c line numbers. The new store reader reuses the descriptor walk and bounded read at custody.py lines 104–150. The compatibility path retains the fixture parser at lines 740–744 and the campaign pin, terminal and issuance handoff at lines 1321–1349. The counter metadata check and the command/receipt conventions come from lines 1520–1560 and 1852–1900. The tests extend the pin-walk and legacy-refusal cases at test_custody.py lines 94 and 634. The resulting entry points are [key_store_open](../../../../scripts/b4/custody.py#L787), [arm_controller](../../../../scripts/b4/custody.py#L1459), [qualify_counter](../../../../scripts/b4/custody.py#L1678) and [PREPARATION](../../../../scripts/b4/custody.py#L2050).

## Store and terminal evidence

Each store was created at mode 0600 inside a fresh private temporary directory under a trusted ancestor, then removed. The two layouts were `synthetic-members` (one assignment to `SYNTHETIC_MEMBER` followed by LF) and `synthetic-value` (only the marker, with no final LF). The selector comes from explicit format/member metadata. Custody parses bytes directly, without shell interpretation or expansion.

| Predicate | Result and test |
|---|---|
| Absolute literal path, no symlink at leaf or in ancestors | Relative path gives `path`. Both formats refuse either symlink as `io_unavailable` at the CLI. A writable ancestor gives `directory_identity`. See `test_pin_walk`, `test_key_store_symlink_refused`, `test_check_key_store_cli`. |
| Owned, regular, single-link leaf at exactly 0600 | The existing walk checks owner, type and links. The new leaf check rejects 0400 as well. 0644, 0400, 0666 and 0700 give `file_identity` before the read, even with malformed bytes. See `test_key_store_mode_refused`. Foreign ancestor ownership is the predicate in `test_key_store_owner_refused`. Foreign ownership remains unmeasured on the host. |
| Store size 1–4096 bytes | Empty and 4097-byte files give `key_format` before reading. Growth past the cap during the bounded read also gives `key_format`. See `test_key_store_size_refused`. |
| Env grammar | NAME matches `[A-Z][A-Z0-9_]{0,63}`. Each line is NAME=VALUE, with 1–1024 visible ASCII value bytes excluding single and double quotes. One final LF is optional. Blank lines, comments, export prefixes, surrounding spaces, CR, other controls, non-ASCII and invalid member names give `key_format`. See `test_key_store_env_positive`, `test_key_store_format_grammar`. |
| Exactly one selected member | Any different valid name gives `unknown_field`. A repeated member gives `duplicate_field`. See `test_key_store_unknown_field`, `test_key_store_duplicate_field`. |
| Raw grammar | One line of 1–1024 bytes in `[!-~]`, with one optional final LF. A second line or out-of-range value gives `key_format`. See `test_key_store_raw_positive`, `test_key_store_format_grammar`. |
| Public `check-key-store --path P --format env\|raw [--member NAME]` | Env requires a member and raw forbids one. Unknown format or an invalid combination gives `key_format`. Success exposes only version, status, path, format, member, byte count, mode and uid. Refusal emits only version, status and reason. Both outputs exclude the value. See `test_check_key_store_cli`. |
| Concealed input | The PTY reader disables and checks the echo flags, reads through LF with a 1024-byte default and restores the original attributes on success, refusal or read exception. A pipe or failed terminal setup gives `owner_terminal_required`. Empty, over-limit and control-byte lines give `key_format`. The PTY master received zero echo bytes. See `test_concealed_input_reads_without_echo`, `test_concealed_input_refuses_non_terminal`, `test_concealed_input_grammar`, `test_concealed_input_restores_on_refusal`. |
| Arm gates and argv | A path exceeding 256 bytes or outside the renderer’s closed absolute-path grammar gives `argument`. Piped input/output gives `owner_acceptance_required`. On a PTY, the only output was the `reader_required` receipt. The store's deliberately old access time remained unchanged and the captured streams excluded its value. See `test_arm_path_only_argv`, `test_arm_refuses_without_terminal`, `test_arm_at_private_terminal`, `test_legacy_cli_refusals`. |
| Tracing | Trace/profile hooks, verbose/inspect flags, or the presence of PYTHONINSPECT, PYTHONVERBOSE, PYTHONSTARTUP, PYTHONPATH, PYTHONBREAKPOINT, PYTHONHOME or PYTHONTRACE give `tracing_detected` before store access. On a PTY, PYTHONINSPECT changed arm's refusal from `reader_required` to `tracing_detected`. See `test_tracing_detected`, `test_check_key_store_cli`. |
| Authenticated selection | The controller requires a fixture campaign before opening any store. A fixture double exercises env, raw, legacy marker, stale pin (`pin_changed`) and nonfixture refusal. See `test_campaign_selects_pinned_store`. |

The broker reads FOUNDRY_PROVIDER_KEY and gives its counter only PATH. The builder creates a new two-name dictionary. An isolated Python child reported both exec-time names and a digest match. A second child reported only PATH, and the parent environment stayed unchanged. The children inspected their own initial Linux environment because CPython can add LC_CTYPE during startup. See `test_broker_child_environment_exact`, `test_child_separation` and [deploy/broker.py, lines 491 and 509](../../../../deploy/broker.py#L491).

There is no live reader, authenticated campaign, issuance, real store access or real handoff in this stage. A real campaign with key_format set cannot currently exist. The public arm proof ends at its reader refusal. One-use consumption belongs to the campaign and remains unimplemented here. Concealed input is tested separately and has no arm selector.

## Counter qualification

The command `qualify-counter --counter PATH --max-input N --probe FILE` runs one absolute executable twice. Each run receives the same probe bytes on stdin, only PATH=/usr/bin:/bin, captured streams, a four-second timeout and checked exit status. The receipt includes executable SHA-256, size, mode and uid, probe SHA-256 and size, result, cap, run count, longest elapsed milliseconds and total stderr bytes across both runs. It excludes subprocess output. The broker supplies compact request bytes and enforces the input cap at the call site. See [deploy/broker.py, lines 485–494](../../../../deploy/broker.py#L485) and [line 387](../../../../deploy/broker.py#L387).

| Predicate | Result and test |
|---|---|
| Executable identity | W2-2c preflight permits root or current owner and any executable mode without group/other write. Qualification reuses that metadata/hash check and additionally requires effective uid, one link and exactly 0500 or 0700. Other modes, special bits and extra links give `counter_mode`. Symlinks give `io_unavailable`. Invalid modes and links produced no execution side effect. See `test_qualify_counter_mode`, `test_qualify_counter_positive`. |
| Operand bounds and stability | Cap is an integer in 1–65536 (`integer_range`). Probe is a private regular operand of 1–65536 bytes (`length`). A relative counter gives `path`, a FIFO gives `counter_mode`, and a counter changing its own mode gives `counter_changed`. See `test_counter_operand_bounds`. |
| Valid output | Stdout must full-match `(0\|[1-9][0-9]{0,9})\n?` and the integer must lie in 1–N. A 17-byte probe gave 17 twice under cap 20, with two stderr bytes across both runs. Cap 10, zero, leading zero, extra text, excess digits and empty stdout gave `counter_output`. See `test_qualify_counter_positive`, `test_qualify_counter_over_cap`, `test_qualify_counter_garbage`. |
| Process and repeatability | Exit 1 gives `counter_exit`. A six-second sleeper gives `counter_timeout`. Two different valid counts give `counter_nondeterministic`. The environment-count fixture reported one and checked the exact PATH. See `test_qualify_counter_garbage`, `test_qualify_counter_nondeterministic`, `test_qualify_counter_env`. |

## Limits

Only synthetic executables ran. The historical counter named in the design was never opened. Accepted 2c preflight uses a broader executable-mode predicate. Qualification adds effective uid, one link and exactly 0500 or 0700. Two equal results on one probe establish neither a conservative tokenizer bound nor suitability for an actual model. Execution follows the broker's pathname convention. Identity checks bound the observations around each run. They cannot establish host exclusivity against concurrent same-UID replacement.

## Verification and W3 decisions

| Verification | Result |
|---|---|
| Full discovery with `/usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests -p 'test_*.py' -v` | Before, 168 ran, 167 ok, 0 failed, 1 skipped. In the first draft reviewed at R1, 196 ran, 193 ok, 1 failing method, 2 skips. Only `test_parent_components` failed, on the two expected custody SHA-256 subtests. Every other executed test passed. |
| Foreign-UID skips | Existing `test_foreign_owner` and new `test_key_store_owner_refused` both encountered EINVAL on chown. No foreign-owner success is claimed. |
| Missing operands | No arguments gave `action_required`. Bare `check-key-store` and `qualify-counter` each gave `argument`. All three exited 2 with exactly one JSON line and empty stderr. |
| `bash scripts/b4/tests/offline.sh` | 1/4 passed (`test_process_crash_cuts`). EPERM blocked SO_PASSCRED in `test_credentials_and_rights`, inherited socket reconstruction in `test_exec_slots`, and TCP socket creation in `test_real_sendfile`. The R1 sandbox rerun gave the same per-check results. The parent’s pre-correction host run passed 4/4, recorded in `E/b4-w2-2d-host1/2c-regression/offline.log`. Foreign-owner refusal remains unmeasured on the host because root was unavailable. |
| Interpreter | All verification used system Python 3.13.7. The default 3.14 lacks the fcntl lease constant required by custody. |
| Worktree | `git diff --check` clean. Status has the original 15 paths plus this report. Comparing baseline digests isolates changes to custody.py and tests/test_custody.py among the 15. The new report is untracked and therefore absent from ordinary `git diff --stat`. No bytecode under scripts/b4. |

The hashes for correction 1, submitted for R2, are `4f2e99a76e338707c8c887e4ca7cdb4007745c8681597ca86c853970444b2fe5` for custody.py and `33f65fe198c92abf8dfbfa8b6e84e4125d80bea82ebb9604a3b6202d72f2cc49` for tests/test_custody.py. Re-pin after review and rerun discovery and the four host checks on the qualifying host.

For W3, bind the approved path, format and exact env member (null for raw) to the authenticated campaign. G3 at contract line 33 requires refusal of any other dotenv member. Recommend the file path for the current packet. An owner choice to offer concealed input requires wiring that path through the same campaign gates first. Keep the arm process short-lived and terminate it after handoff or refusal. Python cannot guarantee erasure of immutable strings, so treat the value as present until process exit. The owner packet still needs an independent model-specific counter bound.

## Corrections

### Correction 1 after review R1

1. Store reads and counter qualification inspect the leaf relative to the checked parent before a read-open. The descriptor must match the inspected device, inode, uid, gid and mode before reading or hashing. The unreadable-mode tests cover mode 0000, mode 0100, FIFOs with three-second timeouts and a directory store. Replacement between inspection and open gave `io_unavailable` for both readers. The metadata-only walk retained `file_identity` for a symlink.
2. Store path, identity and size checks precede format/member selection and parsing. Mixed-fault CLI tests confirm the exact path, mode, symlink and selector receipts.
3. The parent corrected the tracing specification to include PYTHONTRACE. A private-terminal subprocess with this variable alone gave `tracing_detected` and preserved the store’s access time.
4. The parent adopted the renderer’s closed ASCII path alphabet for arm. Tests cover punctuation, non-ASCII, empty and dot components, plus the 256-byte acceptance and 257-byte refusal boundaries.
5. Closing the last master produced an empty read and `key_format`. Linux returns EIO when restoring or querying attributes after hangup. The test records the full restoration request there and compares every saved attribute after an injected empty read on a live PTY. The pipe test detects any termios call. Missing operands for both commands produced exact exit-2 `argument` receipts.
6. The limits section removes the historical path and distinguishes accepted preflight from stricter qualification. Verification history records the sandbox and parent host runs separately, including the foreign-owner coverage limit.

For correction 1, submitted for R2, the custody suite ran 117 tests, with 116 passing and one skip. The skip was `test_key_store_owner_refused` with reason “foreign directory UID assignment unavailable (Invalid argument)”.

For correction 1, submitted for R2, full discovery ran 200 test methods. Of these, 197 passed and two skipped. The additional skip was `test_foreign_owner` with reason “sandbox cannot assign a foreign UID (Invalid argument)”. The one failing method, `test_parent_components`, reported the two expected pin subtest failures for custody.py and tests/test_custody.py.

The env and raw store probes each exited 0 and excluded the value from both streams. Render exited 0 with 476 bytes and SHA-256 `a23f0e58d779de90ed44483a3358e77ce80a333d97044d5c3b970ad761408c88`. Broker verification exited 0 with 13 of 13 rows passing. Disposable preflight exited 0. Regression probes reproduced `path`, `template_shape`, `file_identity`, `io_unavailable` and `pin_changed`.

### Correction 2 after review R2

R2 accepted 19 of 21 rows. The legacy fixture arm path opened a 0400 store for reading before refusing it. The formatted arm path returned `file_identity` when a store pinned at 0600 changed to 0400.

1. For a read-open, `opened()` inspects the leaf relative to the checked parent without following links. A symlink takes the ELOOP path to `io_unavailable`. File type, effective uid and single-link checks precede appending the inspected identity to the chain.
2. The chain comparison now gives `pin_changed` before the caller’s mode check. A matching pin with a disallowed mode gives `file_identity`. Both arm branches pass the 0600 rule into the walk. After the mode check, the read-open uses the checked parent and the descriptor must match the inspected identity and still have one link. Counter qualification enforces its own modes before open with `counter_mode`.
3. `test_arm_fixture_store_0400_refused_before_open`, `test_arm_pinned_store_mode_changed` and `test_opened_mode_before_open` record opens and check the refusal reasons. The direct test also reads a 0400 operand with default modes. Two subtests of `test_key_store_env_positive` verify the complete value around an embedded equals sign, with and without a final LF.

Both suites ran with `/usr/bin/python3 -I -B`. Custody ran 120 methods with 119 passed, zero failures and one skip (`test_key_store_owner_refused`). Full discovery ran 203 methods with 200 passed, one failing method and two skips. Both failing subtests of `test_parent_components` compare the parent’s pins for `custody.py` and `tests/test_custody.py`. The skips were `test_key_store_owner_refused` and `test_foreign_owner` because the sandbox rejected foreign UID assignment. After acceptance, the parent should update both pins and rerun discovery.

### Correction 3 after review R3

Correction 2 made default-mode readers report `pin_changed` when a leaf pinned at 0600 became 0644. Now `opened()` checks the inspected leaf against the custody modes (0400 or 0600) before comparing the pin. An out-of-set leaf gives `file_identity`. For a custody leaf, the pin comparison precedes the caller’s mode check. Both checks precede the leaf read-open.

`test_opened_default_mode_outside_custody_set_before_pin` records zero leaf read-opens for all three default-mode refusals. A 0644 leaf gives `file_identity` with a 0600 pin or without a pin. A 0400 leaf with the same 0600 pin gives `pin_changed`. All three correction 2 mode-order tests passed unchanged.

Custody discovery ran against byte-identical scratch copies to keep temporary operands outside the worktree. The first run encountered refusals on symlinked inputs. With regular-file copies, 121 tests ran, 120 passed, zero failed and one skipped. The skip was `test_key_store_owner_refused` because foreign UID assignment returned EINVAL. After acceptance, update both parent pins and rerun full discovery and the four offline checks on the host.

Correction 3 SHA-256 values follow. The report digest covers every byte before its final line, including the preceding LF.

- `scripts/b4/custody.py` — `a196adb85dab20feb1031a562a1f2be8f92c7ef0df3ea419f2514b0b43027278`
- `scripts/b4/tests/test_custody.py` — `f6dabfa6ab20c93887b8b0fe8f1dbfe52d43e58730940b874528496dfc6cd062`
- `docs/acceptance/b4/w2/w2-2d-report.md` (preceding bytes) — `f6a8e40e6015cab854ecc2dbf0bf996a92f3b6f8d05ef7e606a99a36bcdabcea`
