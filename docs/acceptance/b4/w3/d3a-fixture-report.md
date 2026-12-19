# B4 W3 D3(a) fixture report

**Round thirteen. Measurement NOT-RUN.** The reader key-order fix is installed. Controls exited 2 with 694 of 706 cases successful. The single full suite exited 1. The round-thirteen section at D1795 records the failures, the corrected isolated handoff test, and the installed pins. Earlier build and closure sections describe their respective rounds.

## Design and authority bindings

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| b4-w3-d3a-fixture-design-v7.md | 109580 | `85bcf3b56d4b709f9a5f416c04061999c69fb3ab5fff8c8ea97e2c471d68dd32` |
| b4-w3-d3a-design-v7-review.md | 6033 | `1073e1d54b63992a943c13946abbe28dae28ed4ca6fff306fbdeebd9fd8c2194` |
| b4-w3-d3a-design-adoption-v7.md | 2140 | `032e80ef2ae23cead815be132466119bf4072e15d33cc6e7bfe301053afc3d7e` |
| b4-w3-d3a-owner-decision-v7-final-round.md | 1125 | `ceba65d72dfd94b0fab7797a4e41872e350ac164531331594e601e0f8842f7b4` |

Owner message `1582362394288455771` adopted v7 on 2026-12-15. The final independent review was WITHHELD, with two MUST findings and zero SHOULD findings. All prior findings closed. D-6 is false. The remaining nine rubric rows are true. The owner-override projection has SHA-256 `3dcdcdb70bf2fc04e70ee14d21d5631cc1053bd5ed310d8897a4001fcaf3abf7`. The one-edge authority is recorded in `b4-w3-preparatory-authorization.md` under message `1582309940456849501`.

## Build pins

Installed `prepare` exited 0 in the same shell and mount namespace as `controls`. All four ELF digests match the round-six scratch link, including the frozen launcher and subject.

| Installed file | Bytes | Mode | SHA-256 |
|---|---:|---|---|
| `reader` | 331,968 | 0700 | `45ea71695c477b88de031904245c549e95bbf322301f3cc8167f4de6b9929528` |
| `holder` | 269,832 | 0700 | `a8573bb428916650fbca5129ccaf6d676beaa0c1fde8d8a1204b8d88fad6e8c9` |
| `launcher` | 9,304 | 0700 | `4f5bcb5ba81cb72398af9d0a8fb4317b7020522960de8a8325d3dd4589478f93` |
| `subject` | 9,216 | 0700 | `962d03fc1019db82034e4b65c9304ee546e6854a794528b2402151a33c266b84` |
| `manifest.json` | 15,264 | 0600 | `3bb396e196ebf1e5c5595b0b3cb8ea8727f2e95b46f08f39b4c2ba4e6c3cc9bd` |

Compiler `gcc (Ubuntu 15.2.0-4ubuntu4) 15.2.0`. All four compile and link invocations used the following flags in order. `prepare` records each full argv, compiler/readelf versions, file lengths and digests. It unlinks stale outputs, exclusively creates replacements, verifies the linker retained each inode and syncs each replacement and its directory.

```text
-std=gnu11 -O2 -Wall -Wextra -Werror -fno-pie -no-pie -static -fno-stack-protector -fcf-protection=none -Wl,--build-id=none -Wl,-z,noexecstack -ffreestanding -nostdlib -Wl,-e,_start
```

## Controls closure

Installed `controls` exited 0. The exclusive 0600 original `J/controls/results.json` contains 1,635 chained rows and 706 unique case results. All 706 have `case_rc=0`. The canonical hex array is 8,178,690 bytes, SHA-256 `fafab71ad7a2d5e57aba05218bc0f93f70f85f76c3c5257d6bc5eba57450e5d6`.

Prepare and controls observed identical mount IDs for each file. The journal build and design inputs reported 2200, worktree sources and fixture 2189, and the three tools 2120. The cross-stage comparison retains both mount observations alongside the file comparisons. Same-run custody still checks mount identity.

The `frozen_inventory` function in `parent.py:1010` takes the installed manifest and adopted design. It projects every pin, checks any supplied baseline, and expands the §8 table. Controls, preflight and the test loader share this derivation. The four recipes yield 223 sorted names. The 260 other pairs plus two missing sides for each name give 706. Each of the six additional recipe words accounts for two cases relative to the 217-name manifest. IMPL injections remain separate verifier tests.

| Class | Cases | Closed with case_rc=0 | Direct passes | Comparator lines in parent.py |
|---|---:|---:|---:|---|
| B1 | 479 | 479 | 479 | 2075, 2326, 2545, 2846 |
| B2 | 21 | 21 | 21 | 1965, 2244, 2326, 2671, 2727 |
| B3 | 18 | 18 | 18 | 2305, 2846 |
| B4 | 16 | 16 | 16 | 2372, 2438 |
| F1 | 36 | 36 | 36 | 2018, 2100, 2188, 2201, 2740 |
| F2 | 15 | 15 | 15 | 1965, 2758 |
| F3 | 33 | 33 | 33 | 1882, 1933, 2120, 2244, 2758 |
| F4 | 33 | 33 | 33 | 1860, 1912, 2155, 2299, 2545 |
| F5 | 33 | 33 | 33 | 1882, 2054, 2120, 2545, 2846 |
| F6 | 22 | 22 | 22 | 1221, 2033, 2155, 2794 |

The 16 B4 results retain the injected gate, birth, release and teardown observations. The comparator reads release completion and loss intervals separately. The overlapping holder-loss case retains one proved release with unknown ordering. An unreturned release remains unknown. The mixed F6 cases retain both component refusals. For false-control injections the reported inner operands and replayed outer counts are stored separately.

## Measurement results

| Row | Predicate | Result | Source reference |
|---|---|---|---|
| R1 | Scope and pins | PASS | `E/b4-w3-d3a-fixture-2/review/result.json`, `result_review.verdict_ref.dispositions.R1` (verdict `66013a94`) |
| R2 | Clean boundary | PASS | `E/b4-w3-d3a-fixture-2/review/result.json`, `result_review.verdict_ref.dispositions.R2` (verdict `66013a94`) |
| R3 | Birth | PASS | `E/b4-w3-d3a-fixture-2/review/result.json`, `result_review.verdict_ref.dispositions.R3` (verdict `66013a94`) |
| R4 | File lifetime | PASS | `E/b4-w3-d3a-fixture-2/review/result.json`, `result_review.verdict_ref.dispositions.R4` (verdict `66013a94`) |
| R5 | Held sample | PASS | `E/b4-w3-d3a-fixture-2/review/result.json`, `result_review.verdict_ref.dispositions.R5` (verdict `66013a94`) |
| R6 | One-use release | PASS | `E/b4-w3-d3a-fixture-2/review/result.json`, `result_review.verdict_ref.dispositions.R6` (verdict `66013a94`) |
| R7 | Return and death | PASS | `E/b4-w3-d3a-fixture-2/review/result.json`, `result_review.verdict_ref.dispositions.R7` (verdict `66013a94`) |
| R8 | Coverage | PASS | `E/b4-w3-d3a-fixture-2/review/result.json`, `result_review.verdict_ref.dispositions.R8` (verdict `66013a94`) |
| R9 | Refusals | PASS | `E/b4-w3-d3a-fixture-2/review/result.json`, `result_review.verdict_ref.dispositions.R9` (verdict `66013a94`) |
| R10 | Independent disposition | ACCEPTED (PASS) | `E/b4-w3-d3a-result-review-2.md` (`4624acb2`), answer 7 |

This table describes attempt 2 in `E/b4-w3-d3a-fixture-2`, and the round twenty closure records attempt 1's dispositions.

The five HELD points are DB visibility before first frame, accepted broker frame, provider POST, ACK and collection. All 21 LV/DQ rows retain NOT-RUN. No G4 call or A1 affirmative occurred.

## Override obligations

All five tests exercised `verify_original_bytes` and asserted the R9 decision, refusal cut and retained operands. Each passed using the installed manifest’s name set. The synthetic transcripts establish the five comparator outcomes. Independent discharge remains pending.

| Obligation | Synthetic test identifier | Observed refusal |
|---|---|---|
| IMPL-1(a) | `test_impl1_baseline_name` | FAIL at `baseline_pin_names` |
| IMPL-1(b) | `test_impl1_projection_absent` | BLOCKED at `design_projection` with both pins available |
| IMPL-1(c) | `test_impl1_projection_digest` | FAIL at `design_projection_digest` with unchanged length |
| IMPL-2(a) | `test_impl2_lookup_absent` | BLOCKED at `evidence_lookup` with the unresolved full Ref |
| IMPL-2(b) | `test_impl2_result_multiplicity` | FAIL at `result_multiplicity` with two original and copy positions |

## Offline test results

One run of `/usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests -p 'test_d3a_fixture.py'` ran 1,444 tests in 46.637 seconds. Exit 0. Passed 1,444, failed 0, errors 0. The run comprised 32 individual checks, 706 direct adapters and 706 checks against the closed original. All existing tests were retained.

### Individual tests

| Test | Result |
|---|---|
| `test_barrier_transcript` | PASS |
| `test_canonical_bytes` | PASS |
| `test_chain_row_and_prefix` | PASS |
| `test_clock_inclusive_limits` | PASS |
| `test_close_departure_selects_driver_for_each_owner` | PASS |
| `test_deadline_pending_and_completed` | PASS |
| `test_design_binding` | PASS |
| `test_disarm_published_between_entry_and_adoption` | PASS |
| `test_exit_selected_across_exec_and_pid_reuse` | PASS |
| `test_frozen_map_expansions` | PASS |
| `test_impl1_baseline_name` | PASS |
| `test_impl1_projection_absent` | PASS |
| `test_impl1_projection_digest` | PASS |
| `test_impl2_lookup_absent` | PASS |
| `test_impl2_result_multiplicity` | PASS |
| `test_installed_controls_copy` | PASS |
| `test_late_shutdown_preserves_sealed_handoff` | PASS |
| `test_loss_order_from_original_operands` | PASS |
| `test_origin_order_for_deferred_samples` | PASS |
| `test_peer_credentials_each_direction` | PASS |
| `test_r2_departure_absent` | PASS |
| `test_r2_handoff_absent` | PASS |
| `test_r9_absent_result` | PASS |
| `test_r9_copy_positive_input` | PASS |
| `test_row_bytes_boundaries` | PASS |
| `test_sealed_handoff_and_separate_verify_stage` | PASS |
| `test_shutdown_counts_on_partial_sources` | PASS |
| `test_source_binding_across_mount_namespaces` | PASS |
| `test_spent_claim_survives_competing_opener` | PASS |
| `test_stream_excess_preserves_measured_bound` | PASS |
| `test_takeover_inherits_earlier_cutoff` | PASS |
| `test_verify_synthetic_absent_streams_and_precedence` | PASS |

### Frozen matrix with per-test results

The loader derives both columns from the installed manifest and authenticated §8 inventory. The expected path is the disposition of the injected measurement path. The status is the unittest outcome.

| Frozen identifier | Expected path | Direct adapter test | Status | Original-dependent test | Status |
|---|---|---|---|---|---|
| `B1/missing_predecessor.design_review` | BLOCKED | `test_adapter_B1__missing_predecessor__design_review` | PASS | `test_B1__missing_predecessor__design_review` | PASS |
| `B1/missing_predecessor.prepare` | BLOCKED | `test_adapter_B1__missing_predecessor__prepare` | PASS | `test_B1__missing_predecessor__prepare` | PASS |
| `B1/missing_predecessor.controls` | BLOCKED | `test_adapter_B1__missing_predecessor__controls` | PASS | `test_B1__missing_predecessor__controls` | PASS |
| `B1/missing_predecessor.implementation_review` | BLOCKED | `test_adapter_B1__missing_predecessor__implementation_review` | PASS | `test_B1__missing_predecessor__implementation_review` | PASS |
| `B1/missing_acceptance.design` | BLOCKED | `test_adapter_B1__missing_acceptance__design` | PASS | `test_B1__missing_acceptance__design` | PASS |
| `B1/missing_acceptance.implementation` | BLOCKED | `test_adapter_B1__missing_acceptance__implementation` | PASS | `test_B1__missing_acceptance__implementation` | PASS |
| `B1/missing_pin.0.expected` | BLOCKED | `test_adapter_B1__missing_pin__0__expected` | PASS | `test_B1__missing_pin__0__expected` | PASS |
| `B1/missing_pin.0.actual` | BLOCKED | `test_adapter_B1__missing_pin__0__actual` | PASS | `test_B1__missing_pin__0__actual` | PASS |
| `B1/missing_pin.1.expected` | BLOCKED | `test_adapter_B1__missing_pin__1__expected` | PASS | `test_B1__missing_pin__1__expected` | PASS |
| `B1/missing_pin.1.actual` | BLOCKED | `test_adapter_B1__missing_pin__1__actual` | PASS | `test_B1__missing_pin__1__actual` | PASS |
| `B1/missing_pin.2.expected` | BLOCKED | `test_adapter_B1__missing_pin__2__expected` | PASS | `test_B1__missing_pin__2__expected` | PASS |
| `B1/missing_pin.2.actual` | BLOCKED | `test_adapter_B1__missing_pin__2__actual` | PASS | `test_B1__missing_pin__2__actual` | PASS |
| `B1/missing_pin.3.expected` | BLOCKED | `test_adapter_B1__missing_pin__3__expected` | PASS | `test_B1__missing_pin__3__expected` | PASS |
| `B1/missing_pin.3.actual` | BLOCKED | `test_adapter_B1__missing_pin__3__actual` | PASS | `test_B1__missing_pin__3__actual` | PASS |
| `B1/missing_pin.4.expected` | BLOCKED | `test_adapter_B1__missing_pin__4__expected` | PASS | `test_B1__missing_pin__4__expected` | PASS |
| `B1/missing_pin.4.actual` | BLOCKED | `test_adapter_B1__missing_pin__4__actual` | PASS | `test_B1__missing_pin__4__actual` | PASS |
| `B1/missing_pin.5.expected` | BLOCKED | `test_adapter_B1__missing_pin__5__expected` | PASS | `test_B1__missing_pin__5__expected` | PASS |
| `B1/missing_pin.5.actual` | BLOCKED | `test_adapter_B1__missing_pin__5__actual` | PASS | `test_B1__missing_pin__5__actual` | PASS |
| `B1/missing_pin.6.expected` | BLOCKED | `test_adapter_B1__missing_pin__6__expected` | PASS | `test_B1__missing_pin__6__expected` | PASS |
| `B1/missing_pin.6.actual` | BLOCKED | `test_adapter_B1__missing_pin__6__actual` | PASS | `test_B1__missing_pin__6__actual` | PASS |
| `B1/missing_pin.7.expected` | BLOCKED | `test_adapter_B1__missing_pin__7__expected` | PASS | `test_B1__missing_pin__7__expected` | PASS |
| `B1/missing_pin.7.actual` | BLOCKED | `test_adapter_B1__missing_pin__7__actual` | PASS | `test_B1__missing_pin__7__actual` | PASS |
| `B1/missing_pin.8.expected` | BLOCKED | `test_adapter_B1__missing_pin__8__expected` | PASS | `test_B1__missing_pin__8__expected` | PASS |
| `B1/missing_pin.8.actual` | BLOCKED | `test_adapter_B1__missing_pin__8__actual` | PASS | `test_B1__missing_pin__8__actual` | PASS |
| `B1/missing_pin.9.expected` | BLOCKED | `test_adapter_B1__missing_pin__9__expected` | PASS | `test_B1__missing_pin__9__expected` | PASS |
| `B1/missing_pin.9.actual` | BLOCKED | `test_adapter_B1__missing_pin__9__actual` | PASS | `test_B1__missing_pin__9__actual` | PASS |
| `B1/missing_pin.10.expected` | BLOCKED | `test_adapter_B1__missing_pin__10__expected` | PASS | `test_B1__missing_pin__10__expected` | PASS |
| `B1/missing_pin.10.actual` | BLOCKED | `test_adapter_B1__missing_pin__10__actual` | PASS | `test_B1__missing_pin__10__actual` | PASS |
| `B1/missing_pin.11.expected` | BLOCKED | `test_adapter_B1__missing_pin__11__expected` | PASS | `test_B1__missing_pin__11__expected` | PASS |
| `B1/missing_pin.11.actual` | BLOCKED | `test_adapter_B1__missing_pin__11__actual` | PASS | `test_B1__missing_pin__11__actual` | PASS |
| `B1/missing_pin.12.expected` | BLOCKED | `test_adapter_B1__missing_pin__12__expected` | PASS | `test_B1__missing_pin__12__expected` | PASS |
| `B1/missing_pin.12.actual` | BLOCKED | `test_adapter_B1__missing_pin__12__actual` | PASS | `test_B1__missing_pin__12__actual` | PASS |
| `B1/missing_pin.13.expected` | BLOCKED | `test_adapter_B1__missing_pin__13__expected` | PASS | `test_B1__missing_pin__13__expected` | PASS |
| `B1/missing_pin.13.actual` | BLOCKED | `test_adapter_B1__missing_pin__13__actual` | PASS | `test_B1__missing_pin__13__actual` | PASS |
| `B1/missing_pin.14.expected` | BLOCKED | `test_adapter_B1__missing_pin__14__expected` | PASS | `test_B1__missing_pin__14__expected` | PASS |
| `B1/missing_pin.14.actual` | BLOCKED | `test_adapter_B1__missing_pin__14__actual` | PASS | `test_B1__missing_pin__14__actual` | PASS |
| `B1/missing_pin.15.expected` | BLOCKED | `test_adapter_B1__missing_pin__15__expected` | PASS | `test_B1__missing_pin__15__expected` | PASS |
| `B1/missing_pin.15.actual` | BLOCKED | `test_adapter_B1__missing_pin__15__actual` | PASS | `test_B1__missing_pin__15__actual` | PASS |
| `B1/missing_pin.16.expected` | BLOCKED | `test_adapter_B1__missing_pin__16__expected` | PASS | `test_B1__missing_pin__16__expected` | PASS |
| `B1/missing_pin.16.actual` | BLOCKED | `test_adapter_B1__missing_pin__16__actual` | PASS | `test_B1__missing_pin__16__actual` | PASS |
| `B1/missing_pin.17.expected` | BLOCKED | `test_adapter_B1__missing_pin__17__expected` | PASS | `test_B1__missing_pin__17__expected` | PASS |
| `B1/missing_pin.17.actual` | BLOCKED | `test_adapter_B1__missing_pin__17__actual` | PASS | `test_B1__missing_pin__17__actual` | PASS |
| `B1/missing_pin.18.expected` | BLOCKED | `test_adapter_B1__missing_pin__18__expected` | PASS | `test_B1__missing_pin__18__expected` | PASS |
| `B1/missing_pin.18.actual` | BLOCKED | `test_adapter_B1__missing_pin__18__actual` | PASS | `test_B1__missing_pin__18__actual` | PASS |
| `B1/missing_pin.19.expected` | BLOCKED | `test_adapter_B1__missing_pin__19__expected` | PASS | `test_B1__missing_pin__19__expected` | PASS |
| `B1/missing_pin.19.actual` | BLOCKED | `test_adapter_B1__missing_pin__19__actual` | PASS | `test_B1__missing_pin__19__actual` | PASS |
| `B1/missing_pin.20.expected` | BLOCKED | `test_adapter_B1__missing_pin__20__expected` | PASS | `test_B1__missing_pin__20__expected` | PASS |
| `B1/missing_pin.20.actual` | BLOCKED | `test_adapter_B1__missing_pin__20__actual` | PASS | `test_B1__missing_pin__20__actual` | PASS |
| `B1/missing_pin.21.expected` | BLOCKED | `test_adapter_B1__missing_pin__21__expected` | PASS | `test_B1__missing_pin__21__expected` | PASS |
| `B1/missing_pin.21.actual` | BLOCKED | `test_adapter_B1__missing_pin__21__actual` | PASS | `test_B1__missing_pin__21__actual` | PASS |
| `B1/missing_pin.22.expected` | BLOCKED | `test_adapter_B1__missing_pin__22__expected` | PASS | `test_B1__missing_pin__22__expected` | PASS |
| `B1/missing_pin.22.actual` | BLOCKED | `test_adapter_B1__missing_pin__22__actual` | PASS | `test_B1__missing_pin__22__actual` | PASS |
| `B1/missing_pin.23.expected` | BLOCKED | `test_adapter_B1__missing_pin__23__expected` | PASS | `test_B1__missing_pin__23__expected` | PASS |
| `B1/missing_pin.23.actual` | BLOCKED | `test_adapter_B1__missing_pin__23__actual` | PASS | `test_B1__missing_pin__23__actual` | PASS |
| `B1/missing_pin.24.expected` | BLOCKED | `test_adapter_B1__missing_pin__24__expected` | PASS | `test_B1__missing_pin__24__expected` | PASS |
| `B1/missing_pin.24.actual` | BLOCKED | `test_adapter_B1__missing_pin__24__actual` | PASS | `test_B1__missing_pin__24__actual` | PASS |
| `B1/missing_pin.25.expected` | BLOCKED | `test_adapter_B1__missing_pin__25__expected` | PASS | `test_B1__missing_pin__25__expected` | PASS |
| `B1/missing_pin.25.actual` | BLOCKED | `test_adapter_B1__missing_pin__25__actual` | PASS | `test_B1__missing_pin__25__actual` | PASS |
| `B1/missing_pin.26.expected` | BLOCKED | `test_adapter_B1__missing_pin__26__expected` | PASS | `test_B1__missing_pin__26__expected` | PASS |
| `B1/missing_pin.26.actual` | BLOCKED | `test_adapter_B1__missing_pin__26__actual` | PASS | `test_B1__missing_pin__26__actual` | PASS |
| `B1/missing_pin.27.expected` | BLOCKED | `test_adapter_B1__missing_pin__27__expected` | PASS | `test_B1__missing_pin__27__expected` | PASS |
| `B1/missing_pin.27.actual` | BLOCKED | `test_adapter_B1__missing_pin__27__actual` | PASS | `test_B1__missing_pin__27__actual` | PASS |
| `B1/missing_pin.28.expected` | BLOCKED | `test_adapter_B1__missing_pin__28__expected` | PASS | `test_B1__missing_pin__28__expected` | PASS |
| `B1/missing_pin.28.actual` | BLOCKED | `test_adapter_B1__missing_pin__28__actual` | PASS | `test_B1__missing_pin__28__actual` | PASS |
| `B1/missing_pin.29.expected` | BLOCKED | `test_adapter_B1__missing_pin__29__expected` | PASS | `test_B1__missing_pin__29__expected` | PASS |
| `B1/missing_pin.29.actual` | BLOCKED | `test_adapter_B1__missing_pin__29__actual` | PASS | `test_B1__missing_pin__29__actual` | PASS |
| `B1/missing_pin.30.expected` | BLOCKED | `test_adapter_B1__missing_pin__30__expected` | PASS | `test_B1__missing_pin__30__expected` | PASS |
| `B1/missing_pin.30.actual` | BLOCKED | `test_adapter_B1__missing_pin__30__actual` | PASS | `test_B1__missing_pin__30__actual` | PASS |
| `B1/missing_pin.31.expected` | BLOCKED | `test_adapter_B1__missing_pin__31__expected` | PASS | `test_B1__missing_pin__31__expected` | PASS |
| `B1/missing_pin.31.actual` | BLOCKED | `test_adapter_B1__missing_pin__31__actual` | PASS | `test_B1__missing_pin__31__actual` | PASS |
| `B1/missing_pin.32.expected` | BLOCKED | `test_adapter_B1__missing_pin__32__expected` | PASS | `test_B1__missing_pin__32__expected` | PASS |
| `B1/missing_pin.32.actual` | BLOCKED | `test_adapter_B1__missing_pin__32__actual` | PASS | `test_B1__missing_pin__32__actual` | PASS |
| `B1/missing_pin.33.expected` | BLOCKED | `test_adapter_B1__missing_pin__33__expected` | PASS | `test_B1__missing_pin__33__expected` | PASS |
| `B1/missing_pin.33.actual` | BLOCKED | `test_adapter_B1__missing_pin__33__actual` | PASS | `test_B1__missing_pin__33__actual` | PASS |
| `B1/missing_pin.34.expected` | BLOCKED | `test_adapter_B1__missing_pin__34__expected` | PASS | `test_B1__missing_pin__34__expected` | PASS |
| `B1/missing_pin.34.actual` | BLOCKED | `test_adapter_B1__missing_pin__34__actual` | PASS | `test_B1__missing_pin__34__actual` | PASS |
| `B1/missing_pin.35.expected` | BLOCKED | `test_adapter_B1__missing_pin__35__expected` | PASS | `test_B1__missing_pin__35__expected` | PASS |
| `B1/missing_pin.35.actual` | BLOCKED | `test_adapter_B1__missing_pin__35__actual` | PASS | `test_B1__missing_pin__35__actual` | PASS |
| `B1/missing_pin.36.expected` | BLOCKED | `test_adapter_B1__missing_pin__36__expected` | PASS | `test_B1__missing_pin__36__expected` | PASS |
| `B1/missing_pin.36.actual` | BLOCKED | `test_adapter_B1__missing_pin__36__actual` | PASS | `test_B1__missing_pin__36__actual` | PASS |
| `B1/missing_pin.37.expected` | BLOCKED | `test_adapter_B1__missing_pin__37__expected` | PASS | `test_B1__missing_pin__37__expected` | PASS |
| `B1/missing_pin.37.actual` | BLOCKED | `test_adapter_B1__missing_pin__37__actual` | PASS | `test_B1__missing_pin__37__actual` | PASS |
| `B1/missing_pin.38.expected` | BLOCKED | `test_adapter_B1__missing_pin__38__expected` | PASS | `test_B1__missing_pin__38__expected` | PASS |
| `B1/missing_pin.38.actual` | BLOCKED | `test_adapter_B1__missing_pin__38__actual` | PASS | `test_B1__missing_pin__38__actual` | PASS |
| `B1/missing_pin.39.expected` | BLOCKED | `test_adapter_B1__missing_pin__39__expected` | PASS | `test_B1__missing_pin__39__expected` | PASS |
| `B1/missing_pin.39.actual` | BLOCKED | `test_adapter_B1__missing_pin__39__actual` | PASS | `test_B1__missing_pin__39__actual` | PASS |
| `B1/missing_pin.40.expected` | BLOCKED | `test_adapter_B1__missing_pin__40__expected` | PASS | `test_B1__missing_pin__40__expected` | PASS |
| `B1/missing_pin.40.actual` | BLOCKED | `test_adapter_B1__missing_pin__40__actual` | PASS | `test_B1__missing_pin__40__actual` | PASS |
| `B1/missing_pin.41.expected` | BLOCKED | `test_adapter_B1__missing_pin__41__expected` | PASS | `test_B1__missing_pin__41__expected` | PASS |
| `B1/missing_pin.41.actual` | BLOCKED | `test_adapter_B1__missing_pin__41__actual` | PASS | `test_B1__missing_pin__41__actual` | PASS |
| `B1/missing_pin.42.expected` | BLOCKED | `test_adapter_B1__missing_pin__42__expected` | PASS | `test_B1__missing_pin__42__expected` | PASS |
| `B1/missing_pin.42.actual` | BLOCKED | `test_adapter_B1__missing_pin__42__actual` | PASS | `test_B1__missing_pin__42__actual` | PASS |
| `B1/missing_pin.43.expected` | BLOCKED | `test_adapter_B1__missing_pin__43__expected` | PASS | `test_B1__missing_pin__43__expected` | PASS |
| `B1/missing_pin.43.actual` | BLOCKED | `test_adapter_B1__missing_pin__43__actual` | PASS | `test_B1__missing_pin__43__actual` | PASS |
| `B1/missing_pin.44.expected` | BLOCKED | `test_adapter_B1__missing_pin__44__expected` | PASS | `test_B1__missing_pin__44__expected` | PASS |
| `B1/missing_pin.44.actual` | BLOCKED | `test_adapter_B1__missing_pin__44__actual` | PASS | `test_B1__missing_pin__44__actual` | PASS |
| `B1/missing_pin.45.expected` | BLOCKED | `test_adapter_B1__missing_pin__45__expected` | PASS | `test_B1__missing_pin__45__expected` | PASS |
| `B1/missing_pin.45.actual` | BLOCKED | `test_adapter_B1__missing_pin__45__actual` | PASS | `test_B1__missing_pin__45__actual` | PASS |
| `B1/missing_pin.46.expected` | BLOCKED | `test_adapter_B1__missing_pin__46__expected` | PASS | `test_B1__missing_pin__46__expected` | PASS |
| `B1/missing_pin.46.actual` | BLOCKED | `test_adapter_B1__missing_pin__46__actual` | PASS | `test_B1__missing_pin__46__actual` | PASS |
| `B1/missing_pin.47.expected` | BLOCKED | `test_adapter_B1__missing_pin__47__expected` | PASS | `test_B1__missing_pin__47__expected` | PASS |
| `B1/missing_pin.47.actual` | BLOCKED | `test_adapter_B1__missing_pin__47__actual` | PASS | `test_B1__missing_pin__47__actual` | PASS |
| `B1/missing_pin.48.expected` | BLOCKED | `test_adapter_B1__missing_pin__48__expected` | PASS | `test_B1__missing_pin__48__expected` | PASS |
| `B1/missing_pin.48.actual` | BLOCKED | `test_adapter_B1__missing_pin__48__actual` | PASS | `test_B1__missing_pin__48__actual` | PASS |
| `B1/missing_pin.49.expected` | BLOCKED | `test_adapter_B1__missing_pin__49__expected` | PASS | `test_B1__missing_pin__49__expected` | PASS |
| `B1/missing_pin.49.actual` | BLOCKED | `test_adapter_B1__missing_pin__49__actual` | PASS | `test_B1__missing_pin__49__actual` | PASS |
| `B1/missing_pin.50.expected` | BLOCKED | `test_adapter_B1__missing_pin__50__expected` | PASS | `test_B1__missing_pin__50__expected` | PASS |
| `B1/missing_pin.50.actual` | BLOCKED | `test_adapter_B1__missing_pin__50__actual` | PASS | `test_B1__missing_pin__50__actual` | PASS |
| `B1/missing_pin.51.expected` | BLOCKED | `test_adapter_B1__missing_pin__51__expected` | PASS | `test_B1__missing_pin__51__expected` | PASS |
| `B1/missing_pin.51.actual` | BLOCKED | `test_adapter_B1__missing_pin__51__actual` | PASS | `test_B1__missing_pin__51__actual` | PASS |
| `B1/missing_pin.52.expected` | BLOCKED | `test_adapter_B1__missing_pin__52__expected` | PASS | `test_B1__missing_pin__52__expected` | PASS |
| `B1/missing_pin.52.actual` | BLOCKED | `test_adapter_B1__missing_pin__52__actual` | PASS | `test_B1__missing_pin__52__actual` | PASS |
| `B1/missing_pin.53.expected` | BLOCKED | `test_adapter_B1__missing_pin__53__expected` | PASS | `test_B1__missing_pin__53__expected` | PASS |
| `B1/missing_pin.53.actual` | BLOCKED | `test_adapter_B1__missing_pin__53__actual` | PASS | `test_B1__missing_pin__53__actual` | PASS |
| `B1/missing_pin.54.expected` | BLOCKED | `test_adapter_B1__missing_pin__54__expected` | PASS | `test_B1__missing_pin__54__expected` | PASS |
| `B1/missing_pin.54.actual` | BLOCKED | `test_adapter_B1__missing_pin__54__actual` | PASS | `test_B1__missing_pin__54__actual` | PASS |
| `B1/missing_pin.55.expected` | BLOCKED | `test_adapter_B1__missing_pin__55__expected` | PASS | `test_B1__missing_pin__55__expected` | PASS |
| `B1/missing_pin.55.actual` | BLOCKED | `test_adapter_B1__missing_pin__55__actual` | PASS | `test_B1__missing_pin__55__actual` | PASS |
| `B1/missing_pin.56.expected` | BLOCKED | `test_adapter_B1__missing_pin__56__expected` | PASS | `test_B1__missing_pin__56__expected` | PASS |
| `B1/missing_pin.56.actual` | BLOCKED | `test_adapter_B1__missing_pin__56__actual` | PASS | `test_B1__missing_pin__56__actual` | PASS |
| `B1/missing_pin.57.expected` | BLOCKED | `test_adapter_B1__missing_pin__57__expected` | PASS | `test_B1__missing_pin__57__expected` | PASS |
| `B1/missing_pin.57.actual` | BLOCKED | `test_adapter_B1__missing_pin__57__actual` | PASS | `test_B1__missing_pin__57__actual` | PASS |
| `B1/missing_pin.58.expected` | BLOCKED | `test_adapter_B1__missing_pin__58__expected` | PASS | `test_B1__missing_pin__58__expected` | PASS |
| `B1/missing_pin.58.actual` | BLOCKED | `test_adapter_B1__missing_pin__58__actual` | PASS | `test_B1__missing_pin__58__actual` | PASS |
| `B1/missing_pin.59.expected` | BLOCKED | `test_adapter_B1__missing_pin__59__expected` | PASS | `test_B1__missing_pin__59__expected` | PASS |
| `B1/missing_pin.59.actual` | BLOCKED | `test_adapter_B1__missing_pin__59__actual` | PASS | `test_B1__missing_pin__59__actual` | PASS |
| `B1/missing_pin.60.expected` | BLOCKED | `test_adapter_B1__missing_pin__60__expected` | PASS | `test_B1__missing_pin__60__expected` | PASS |
| `B1/missing_pin.60.actual` | BLOCKED | `test_adapter_B1__missing_pin__60__actual` | PASS | `test_B1__missing_pin__60__actual` | PASS |
| `B1/missing_pin.61.expected` | BLOCKED | `test_adapter_B1__missing_pin__61__expected` | PASS | `test_B1__missing_pin__61__expected` | PASS |
| `B1/missing_pin.61.actual` | BLOCKED | `test_adapter_B1__missing_pin__61__actual` | PASS | `test_B1__missing_pin__61__actual` | PASS |
| `B1/missing_pin.62.expected` | BLOCKED | `test_adapter_B1__missing_pin__62__expected` | PASS | `test_B1__missing_pin__62__expected` | PASS |
| `B1/missing_pin.62.actual` | BLOCKED | `test_adapter_B1__missing_pin__62__actual` | PASS | `test_B1__missing_pin__62__actual` | PASS |
| `B1/missing_pin.63.expected` | BLOCKED | `test_adapter_B1__missing_pin__63__expected` | PASS | `test_B1__missing_pin__63__expected` | PASS |
| `B1/missing_pin.63.actual` | BLOCKED | `test_adapter_B1__missing_pin__63__actual` | PASS | `test_B1__missing_pin__63__actual` | PASS |
| `B1/missing_pin.64.expected` | BLOCKED | `test_adapter_B1__missing_pin__64__expected` | PASS | `test_B1__missing_pin__64__expected` | PASS |
| `B1/missing_pin.64.actual` | BLOCKED | `test_adapter_B1__missing_pin__64__actual` | PASS | `test_B1__missing_pin__64__actual` | PASS |
| `B1/missing_pin.65.expected` | BLOCKED | `test_adapter_B1__missing_pin__65__expected` | PASS | `test_B1__missing_pin__65__expected` | PASS |
| `B1/missing_pin.65.actual` | BLOCKED | `test_adapter_B1__missing_pin__65__actual` | PASS | `test_B1__missing_pin__65__actual` | PASS |
| `B1/missing_pin.66.expected` | BLOCKED | `test_adapter_B1__missing_pin__66__expected` | PASS | `test_B1__missing_pin__66__expected` | PASS |
| `B1/missing_pin.66.actual` | BLOCKED | `test_adapter_B1__missing_pin__66__actual` | PASS | `test_B1__missing_pin__66__actual` | PASS |
| `B1/missing_pin.67.expected` | BLOCKED | `test_adapter_B1__missing_pin__67__expected` | PASS | `test_B1__missing_pin__67__expected` | PASS |
| `B1/missing_pin.67.actual` | BLOCKED | `test_adapter_B1__missing_pin__67__actual` | PASS | `test_B1__missing_pin__67__actual` | PASS |
| `B1/missing_pin.68.expected` | BLOCKED | `test_adapter_B1__missing_pin__68__expected` | PASS | `test_B1__missing_pin__68__expected` | PASS |
| `B1/missing_pin.68.actual` | BLOCKED | `test_adapter_B1__missing_pin__68__actual` | PASS | `test_B1__missing_pin__68__actual` | PASS |
| `B1/missing_pin.69.expected` | BLOCKED | `test_adapter_B1__missing_pin__69__expected` | PASS | `test_B1__missing_pin__69__expected` | PASS |
| `B1/missing_pin.69.actual` | BLOCKED | `test_adapter_B1__missing_pin__69__actual` | PASS | `test_B1__missing_pin__69__actual` | PASS |
| `B1/missing_pin.70.expected` | BLOCKED | `test_adapter_B1__missing_pin__70__expected` | PASS | `test_B1__missing_pin__70__expected` | PASS |
| `B1/missing_pin.70.actual` | BLOCKED | `test_adapter_B1__missing_pin__70__actual` | PASS | `test_B1__missing_pin__70__actual` | PASS |
| `B1/missing_pin.71.expected` | BLOCKED | `test_adapter_B1__missing_pin__71__expected` | PASS | `test_B1__missing_pin__71__expected` | PASS |
| `B1/missing_pin.71.actual` | BLOCKED | `test_adapter_B1__missing_pin__71__actual` | PASS | `test_B1__missing_pin__71__actual` | PASS |
| `B1/missing_pin.72.expected` | BLOCKED | `test_adapter_B1__missing_pin__72__expected` | PASS | `test_B1__missing_pin__72__expected` | PASS |
| `B1/missing_pin.72.actual` | BLOCKED | `test_adapter_B1__missing_pin__72__actual` | PASS | `test_B1__missing_pin__72__actual` | PASS |
| `B1/missing_pin.73.expected` | BLOCKED | `test_adapter_B1__missing_pin__73__expected` | PASS | `test_B1__missing_pin__73__expected` | PASS |
| `B1/missing_pin.73.actual` | BLOCKED | `test_adapter_B1__missing_pin__73__actual` | PASS | `test_B1__missing_pin__73__actual` | PASS |
| `B1/missing_pin.74.expected` | BLOCKED | `test_adapter_B1__missing_pin__74__expected` | PASS | `test_B1__missing_pin__74__expected` | PASS |
| `B1/missing_pin.74.actual` | BLOCKED | `test_adapter_B1__missing_pin__74__actual` | PASS | `test_B1__missing_pin__74__actual` | PASS |
| `B1/missing_pin.75.expected` | BLOCKED | `test_adapter_B1__missing_pin__75__expected` | PASS | `test_B1__missing_pin__75__expected` | PASS |
| `B1/missing_pin.75.actual` | BLOCKED | `test_adapter_B1__missing_pin__75__actual` | PASS | `test_B1__missing_pin__75__actual` | PASS |
| `B1/missing_pin.76.expected` | BLOCKED | `test_adapter_B1__missing_pin__76__expected` | PASS | `test_B1__missing_pin__76__expected` | PASS |
| `B1/missing_pin.76.actual` | BLOCKED | `test_adapter_B1__missing_pin__76__actual` | PASS | `test_B1__missing_pin__76__actual` | PASS |
| `B1/missing_pin.77.expected` | BLOCKED | `test_adapter_B1__missing_pin__77__expected` | PASS | `test_B1__missing_pin__77__expected` | PASS |
| `B1/missing_pin.77.actual` | BLOCKED | `test_adapter_B1__missing_pin__77__actual` | PASS | `test_B1__missing_pin__77__actual` | PASS |
| `B1/missing_pin.78.expected` | BLOCKED | `test_adapter_B1__missing_pin__78__expected` | PASS | `test_B1__missing_pin__78__expected` | PASS |
| `B1/missing_pin.78.actual` | BLOCKED | `test_adapter_B1__missing_pin__78__actual` | PASS | `test_B1__missing_pin__78__actual` | PASS |
| `B1/missing_pin.79.expected` | BLOCKED | `test_adapter_B1__missing_pin__79__expected` | PASS | `test_B1__missing_pin__79__expected` | PASS |
| `B1/missing_pin.79.actual` | BLOCKED | `test_adapter_B1__missing_pin__79__actual` | PASS | `test_B1__missing_pin__79__actual` | PASS |
| `B1/missing_pin.80.expected` | BLOCKED | `test_adapter_B1__missing_pin__80__expected` | PASS | `test_B1__missing_pin__80__expected` | PASS |
| `B1/missing_pin.80.actual` | BLOCKED | `test_adapter_B1__missing_pin__80__actual` | PASS | `test_B1__missing_pin__80__actual` | PASS |
| `B1/missing_pin.81.expected` | BLOCKED | `test_adapter_B1__missing_pin__81__expected` | PASS | `test_B1__missing_pin__81__expected` | PASS |
| `B1/missing_pin.81.actual` | BLOCKED | `test_adapter_B1__missing_pin__81__actual` | PASS | `test_B1__missing_pin__81__actual` | PASS |
| `B1/missing_pin.82.expected` | BLOCKED | `test_adapter_B1__missing_pin__82__expected` | PASS | `test_B1__missing_pin__82__expected` | PASS |
| `B1/missing_pin.82.actual` | BLOCKED | `test_adapter_B1__missing_pin__82__actual` | PASS | `test_B1__missing_pin__82__actual` | PASS |
| `B1/missing_pin.83.expected` | BLOCKED | `test_adapter_B1__missing_pin__83__expected` | PASS | `test_B1__missing_pin__83__expected` | PASS |
| `B1/missing_pin.83.actual` | BLOCKED | `test_adapter_B1__missing_pin__83__actual` | PASS | `test_B1__missing_pin__83__actual` | PASS |
| `B1/missing_pin.84.expected` | BLOCKED | `test_adapter_B1__missing_pin__84__expected` | PASS | `test_B1__missing_pin__84__expected` | PASS |
| `B1/missing_pin.84.actual` | BLOCKED | `test_adapter_B1__missing_pin__84__actual` | PASS | `test_B1__missing_pin__84__actual` | PASS |
| `B1/missing_pin.85.expected` | BLOCKED | `test_adapter_B1__missing_pin__85__expected` | PASS | `test_B1__missing_pin__85__expected` | PASS |
| `B1/missing_pin.85.actual` | BLOCKED | `test_adapter_B1__missing_pin__85__actual` | PASS | `test_B1__missing_pin__85__actual` | PASS |
| `B1/missing_pin.86.expected` | BLOCKED | `test_adapter_B1__missing_pin__86__expected` | PASS | `test_B1__missing_pin__86__expected` | PASS |
| `B1/missing_pin.86.actual` | BLOCKED | `test_adapter_B1__missing_pin__86__actual` | PASS | `test_B1__missing_pin__86__actual` | PASS |
| `B1/missing_pin.87.expected` | BLOCKED | `test_adapter_B1__missing_pin__87__expected` | PASS | `test_B1__missing_pin__87__expected` | PASS |
| `B1/missing_pin.87.actual` | BLOCKED | `test_adapter_B1__missing_pin__87__actual` | PASS | `test_B1__missing_pin__87__actual` | PASS |
| `B1/missing_pin.88.expected` | BLOCKED | `test_adapter_B1__missing_pin__88__expected` | PASS | `test_B1__missing_pin__88__expected` | PASS |
| `B1/missing_pin.88.actual` | BLOCKED | `test_adapter_B1__missing_pin__88__actual` | PASS | `test_B1__missing_pin__88__actual` | PASS |
| `B1/missing_pin.89.expected` | BLOCKED | `test_adapter_B1__missing_pin__89__expected` | PASS | `test_B1__missing_pin__89__expected` | PASS |
| `B1/missing_pin.89.actual` | BLOCKED | `test_adapter_B1__missing_pin__89__actual` | PASS | `test_B1__missing_pin__89__actual` | PASS |
| `B1/missing_pin.90.expected` | BLOCKED | `test_adapter_B1__missing_pin__90__expected` | PASS | `test_B1__missing_pin__90__expected` | PASS |
| `B1/missing_pin.90.actual` | BLOCKED | `test_adapter_B1__missing_pin__90__actual` | PASS | `test_B1__missing_pin__90__actual` | PASS |
| `B1/missing_pin.91.expected` | BLOCKED | `test_adapter_B1__missing_pin__91__expected` | PASS | `test_B1__missing_pin__91__expected` | PASS |
| `B1/missing_pin.91.actual` | BLOCKED | `test_adapter_B1__missing_pin__91__actual` | PASS | `test_B1__missing_pin__91__actual` | PASS |
| `B1/missing_pin.92.expected` | BLOCKED | `test_adapter_B1__missing_pin__92__expected` | PASS | `test_B1__missing_pin__92__expected` | PASS |
| `B1/missing_pin.92.actual` | BLOCKED | `test_adapter_B1__missing_pin__92__actual` | PASS | `test_B1__missing_pin__92__actual` | PASS |
| `B1/missing_pin.93.expected` | BLOCKED | `test_adapter_B1__missing_pin__93__expected` | PASS | `test_B1__missing_pin__93__expected` | PASS |
| `B1/missing_pin.93.actual` | BLOCKED | `test_adapter_B1__missing_pin__93__actual` | PASS | `test_B1__missing_pin__93__actual` | PASS |
| `B1/missing_pin.94.expected` | BLOCKED | `test_adapter_B1__missing_pin__94__expected` | PASS | `test_B1__missing_pin__94__expected` | PASS |
| `B1/missing_pin.94.actual` | BLOCKED | `test_adapter_B1__missing_pin__94__actual` | PASS | `test_B1__missing_pin__94__actual` | PASS |
| `B1/missing_pin.95.expected` | BLOCKED | `test_adapter_B1__missing_pin__95__expected` | PASS | `test_B1__missing_pin__95__expected` | PASS |
| `B1/missing_pin.95.actual` | BLOCKED | `test_adapter_B1__missing_pin__95__actual` | PASS | `test_B1__missing_pin__95__actual` | PASS |
| `B1/missing_pin.96.expected` | BLOCKED | `test_adapter_B1__missing_pin__96__expected` | PASS | `test_B1__missing_pin__96__expected` | PASS |
| `B1/missing_pin.96.actual` | BLOCKED | `test_adapter_B1__missing_pin__96__actual` | PASS | `test_B1__missing_pin__96__actual` | PASS |
| `B1/missing_pin.97.expected` | BLOCKED | `test_adapter_B1__missing_pin__97__expected` | PASS | `test_B1__missing_pin__97__expected` | PASS |
| `B1/missing_pin.97.actual` | BLOCKED | `test_adapter_B1__missing_pin__97__actual` | PASS | `test_B1__missing_pin__97__actual` | PASS |
| `B1/missing_pin.98.expected` | BLOCKED | `test_adapter_B1__missing_pin__98__expected` | PASS | `test_B1__missing_pin__98__expected` | PASS |
| `B1/missing_pin.98.actual` | BLOCKED | `test_adapter_B1__missing_pin__98__actual` | PASS | `test_B1__missing_pin__98__actual` | PASS |
| `B1/missing_pin.99.expected` | BLOCKED | `test_adapter_B1__missing_pin__99__expected` | PASS | `test_B1__missing_pin__99__expected` | PASS |
| `B1/missing_pin.99.actual` | BLOCKED | `test_adapter_B1__missing_pin__99__actual` | PASS | `test_B1__missing_pin__99__actual` | PASS |
| `B1/missing_pin.100.expected` | BLOCKED | `test_adapter_B1__missing_pin__100__expected` | PASS | `test_B1__missing_pin__100__expected` | PASS |
| `B1/missing_pin.100.actual` | BLOCKED | `test_adapter_B1__missing_pin__100__actual` | PASS | `test_B1__missing_pin__100__actual` | PASS |
| `B1/missing_pin.101.expected` | BLOCKED | `test_adapter_B1__missing_pin__101__expected` | PASS | `test_B1__missing_pin__101__expected` | PASS |
| `B1/missing_pin.101.actual` | BLOCKED | `test_adapter_B1__missing_pin__101__actual` | PASS | `test_B1__missing_pin__101__actual` | PASS |
| `B1/missing_pin.102.expected` | BLOCKED | `test_adapter_B1__missing_pin__102__expected` | PASS | `test_B1__missing_pin__102__expected` | PASS |
| `B1/missing_pin.102.actual` | BLOCKED | `test_adapter_B1__missing_pin__102__actual` | PASS | `test_B1__missing_pin__102__actual` | PASS |
| `B1/missing_pin.103.expected` | BLOCKED | `test_adapter_B1__missing_pin__103__expected` | PASS | `test_B1__missing_pin__103__expected` | PASS |
| `B1/missing_pin.103.actual` | BLOCKED | `test_adapter_B1__missing_pin__103__actual` | PASS | `test_B1__missing_pin__103__actual` | PASS |
| `B1/missing_pin.104.expected` | BLOCKED | `test_adapter_B1__missing_pin__104__expected` | PASS | `test_B1__missing_pin__104__expected` | PASS |
| `B1/missing_pin.104.actual` | BLOCKED | `test_adapter_B1__missing_pin__104__actual` | PASS | `test_B1__missing_pin__104__actual` | PASS |
| `B1/missing_pin.105.expected` | BLOCKED | `test_adapter_B1__missing_pin__105__expected` | PASS | `test_B1__missing_pin__105__expected` | PASS |
| `B1/missing_pin.105.actual` | BLOCKED | `test_adapter_B1__missing_pin__105__actual` | PASS | `test_B1__missing_pin__105__actual` | PASS |
| `B1/missing_pin.106.expected` | BLOCKED | `test_adapter_B1__missing_pin__106__expected` | PASS | `test_B1__missing_pin__106__expected` | PASS |
| `B1/missing_pin.106.actual` | BLOCKED | `test_adapter_B1__missing_pin__106__actual` | PASS | `test_B1__missing_pin__106__actual` | PASS |
| `B1/missing_pin.107.expected` | BLOCKED | `test_adapter_B1__missing_pin__107__expected` | PASS | `test_B1__missing_pin__107__expected` | PASS |
| `B1/missing_pin.107.actual` | BLOCKED | `test_adapter_B1__missing_pin__107__actual` | PASS | `test_B1__missing_pin__107__actual` | PASS |
| `B1/missing_pin.108.expected` | BLOCKED | `test_adapter_B1__missing_pin__108__expected` | PASS | `test_B1__missing_pin__108__expected` | PASS |
| `B1/missing_pin.108.actual` | BLOCKED | `test_adapter_B1__missing_pin__108__actual` | PASS | `test_B1__missing_pin__108__actual` | PASS |
| `B1/missing_pin.109.expected` | BLOCKED | `test_adapter_B1__missing_pin__109__expected` | PASS | `test_B1__missing_pin__109__expected` | PASS |
| `B1/missing_pin.109.actual` | BLOCKED | `test_adapter_B1__missing_pin__109__actual` | PASS | `test_B1__missing_pin__109__actual` | PASS |
| `B1/missing_pin.110.expected` | BLOCKED | `test_adapter_B1__missing_pin__110__expected` | PASS | `test_B1__missing_pin__110__expected` | PASS |
| `B1/missing_pin.110.actual` | BLOCKED | `test_adapter_B1__missing_pin__110__actual` | PASS | `test_B1__missing_pin__110__actual` | PASS |
| `B1/missing_pin.111.expected` | BLOCKED | `test_adapter_B1__missing_pin__111__expected` | PASS | `test_B1__missing_pin__111__expected` | PASS |
| `B1/missing_pin.111.actual` | BLOCKED | `test_adapter_B1__missing_pin__111__actual` | PASS | `test_B1__missing_pin__111__actual` | PASS |
| `B1/missing_pin.112.expected` | BLOCKED | `test_adapter_B1__missing_pin__112__expected` | PASS | `test_B1__missing_pin__112__expected` | PASS |
| `B1/missing_pin.112.actual` | BLOCKED | `test_adapter_B1__missing_pin__112__actual` | PASS | `test_B1__missing_pin__112__actual` | PASS |
| `B1/missing_pin.113.expected` | BLOCKED | `test_adapter_B1__missing_pin__113__expected` | PASS | `test_B1__missing_pin__113__expected` | PASS |
| `B1/missing_pin.113.actual` | BLOCKED | `test_adapter_B1__missing_pin__113__actual` | PASS | `test_B1__missing_pin__113__actual` | PASS |
| `B1/missing_pin.114.expected` | BLOCKED | `test_adapter_B1__missing_pin__114__expected` | PASS | `test_B1__missing_pin__114__expected` | PASS |
| `B1/missing_pin.114.actual` | BLOCKED | `test_adapter_B1__missing_pin__114__actual` | PASS | `test_B1__missing_pin__114__actual` | PASS |
| `B1/missing_pin.115.expected` | BLOCKED | `test_adapter_B1__missing_pin__115__expected` | PASS | `test_B1__missing_pin__115__expected` | PASS |
| `B1/missing_pin.115.actual` | BLOCKED | `test_adapter_B1__missing_pin__115__actual` | PASS | `test_B1__missing_pin__115__actual` | PASS |
| `B1/missing_pin.116.expected` | BLOCKED | `test_adapter_B1__missing_pin__116__expected` | PASS | `test_B1__missing_pin__116__expected` | PASS |
| `B1/missing_pin.116.actual` | BLOCKED | `test_adapter_B1__missing_pin__116__actual` | PASS | `test_B1__missing_pin__116__actual` | PASS |
| `B1/missing_pin.117.expected` | BLOCKED | `test_adapter_B1__missing_pin__117__expected` | PASS | `test_B1__missing_pin__117__expected` | PASS |
| `B1/missing_pin.117.actual` | BLOCKED | `test_adapter_B1__missing_pin__117__actual` | PASS | `test_B1__missing_pin__117__actual` | PASS |
| `B1/missing_pin.118.expected` | BLOCKED | `test_adapter_B1__missing_pin__118__expected` | PASS | `test_B1__missing_pin__118__expected` | PASS |
| `B1/missing_pin.118.actual` | BLOCKED | `test_adapter_B1__missing_pin__118__actual` | PASS | `test_B1__missing_pin__118__actual` | PASS |
| `B1/missing_pin.119.expected` | BLOCKED | `test_adapter_B1__missing_pin__119__expected` | PASS | `test_B1__missing_pin__119__expected` | PASS |
| `B1/missing_pin.119.actual` | BLOCKED | `test_adapter_B1__missing_pin__119__actual` | PASS | `test_B1__missing_pin__119__actual` | PASS |
| `B1/missing_pin.120.expected` | BLOCKED | `test_adapter_B1__missing_pin__120__expected` | PASS | `test_B1__missing_pin__120__expected` | PASS |
| `B1/missing_pin.120.actual` | BLOCKED | `test_adapter_B1__missing_pin__120__actual` | PASS | `test_B1__missing_pin__120__actual` | PASS |
| `B1/missing_pin.121.expected` | BLOCKED | `test_adapter_B1__missing_pin__121__expected` | PASS | `test_B1__missing_pin__121__expected` | PASS |
| `B1/missing_pin.121.actual` | BLOCKED | `test_adapter_B1__missing_pin__121__actual` | PASS | `test_B1__missing_pin__121__actual` | PASS |
| `B1/missing_pin.122.expected` | BLOCKED | `test_adapter_B1__missing_pin__122__expected` | PASS | `test_B1__missing_pin__122__expected` | PASS |
| `B1/missing_pin.122.actual` | BLOCKED | `test_adapter_B1__missing_pin__122__actual` | PASS | `test_B1__missing_pin__122__actual` | PASS |
| `B1/missing_pin.123.expected` | BLOCKED | `test_adapter_B1__missing_pin__123__expected` | PASS | `test_B1__missing_pin__123__expected` | PASS |
| `B1/missing_pin.123.actual` | BLOCKED | `test_adapter_B1__missing_pin__123__actual` | PASS | `test_B1__missing_pin__123__actual` | PASS |
| `B1/missing_pin.124.expected` | BLOCKED | `test_adapter_B1__missing_pin__124__expected` | PASS | `test_B1__missing_pin__124__expected` | PASS |
| `B1/missing_pin.124.actual` | BLOCKED | `test_adapter_B1__missing_pin__124__actual` | PASS | `test_B1__missing_pin__124__actual` | PASS |
| `B1/missing_pin.125.expected` | BLOCKED | `test_adapter_B1__missing_pin__125__expected` | PASS | `test_B1__missing_pin__125__expected` | PASS |
| `B1/missing_pin.125.actual` | BLOCKED | `test_adapter_B1__missing_pin__125__actual` | PASS | `test_B1__missing_pin__125__actual` | PASS |
| `B1/missing_pin.126.expected` | BLOCKED | `test_adapter_B1__missing_pin__126__expected` | PASS | `test_B1__missing_pin__126__expected` | PASS |
| `B1/missing_pin.126.actual` | BLOCKED | `test_adapter_B1__missing_pin__126__actual` | PASS | `test_B1__missing_pin__126__actual` | PASS |
| `B1/missing_pin.127.expected` | BLOCKED | `test_adapter_B1__missing_pin__127__expected` | PASS | `test_B1__missing_pin__127__expected` | PASS |
| `B1/missing_pin.127.actual` | BLOCKED | `test_adapter_B1__missing_pin__127__actual` | PASS | `test_B1__missing_pin__127__actual` | PASS |
| `B1/missing_pin.128.expected` | BLOCKED | `test_adapter_B1__missing_pin__128__expected` | PASS | `test_B1__missing_pin__128__expected` | PASS |
| `B1/missing_pin.128.actual` | BLOCKED | `test_adapter_B1__missing_pin__128__actual` | PASS | `test_B1__missing_pin__128__actual` | PASS |
| `B1/missing_pin.129.expected` | BLOCKED | `test_adapter_B1__missing_pin__129__expected` | PASS | `test_B1__missing_pin__129__expected` | PASS |
| `B1/missing_pin.129.actual` | BLOCKED | `test_adapter_B1__missing_pin__129__actual` | PASS | `test_B1__missing_pin__129__actual` | PASS |
| `B1/missing_pin.130.expected` | BLOCKED | `test_adapter_B1__missing_pin__130__expected` | PASS | `test_B1__missing_pin__130__expected` | PASS |
| `B1/missing_pin.130.actual` | BLOCKED | `test_adapter_B1__missing_pin__130__actual` | PASS | `test_B1__missing_pin__130__actual` | PASS |
| `B1/missing_pin.131.expected` | BLOCKED | `test_adapter_B1__missing_pin__131__expected` | PASS | `test_B1__missing_pin__131__expected` | PASS |
| `B1/missing_pin.131.actual` | BLOCKED | `test_adapter_B1__missing_pin__131__actual` | PASS | `test_B1__missing_pin__131__actual` | PASS |
| `B1/missing_pin.132.expected` | BLOCKED | `test_adapter_B1__missing_pin__132__expected` | PASS | `test_B1__missing_pin__132__expected` | PASS |
| `B1/missing_pin.132.actual` | BLOCKED | `test_adapter_B1__missing_pin__132__actual` | PASS | `test_B1__missing_pin__132__actual` | PASS |
| `B1/missing_pin.133.expected` | BLOCKED | `test_adapter_B1__missing_pin__133__expected` | PASS | `test_B1__missing_pin__133__expected` | PASS |
| `B1/missing_pin.133.actual` | BLOCKED | `test_adapter_B1__missing_pin__133__actual` | PASS | `test_B1__missing_pin__133__actual` | PASS |
| `B1/missing_pin.134.expected` | BLOCKED | `test_adapter_B1__missing_pin__134__expected` | PASS | `test_B1__missing_pin__134__expected` | PASS |
| `B1/missing_pin.134.actual` | BLOCKED | `test_adapter_B1__missing_pin__134__actual` | PASS | `test_B1__missing_pin__134__actual` | PASS |
| `B1/missing_pin.135.expected` | BLOCKED | `test_adapter_B1__missing_pin__135__expected` | PASS | `test_B1__missing_pin__135__expected` | PASS |
| `B1/missing_pin.135.actual` | BLOCKED | `test_adapter_B1__missing_pin__135__actual` | PASS | `test_B1__missing_pin__135__actual` | PASS |
| `B1/missing_pin.136.expected` | BLOCKED | `test_adapter_B1__missing_pin__136__expected` | PASS | `test_B1__missing_pin__136__expected` | PASS |
| `B1/missing_pin.136.actual` | BLOCKED | `test_adapter_B1__missing_pin__136__actual` | PASS | `test_B1__missing_pin__136__actual` | PASS |
| `B1/missing_pin.137.expected` | BLOCKED | `test_adapter_B1__missing_pin__137__expected` | PASS | `test_B1__missing_pin__137__expected` | PASS |
| `B1/missing_pin.137.actual` | BLOCKED | `test_adapter_B1__missing_pin__137__actual` | PASS | `test_B1__missing_pin__137__actual` | PASS |
| `B1/missing_pin.138.expected` | BLOCKED | `test_adapter_B1__missing_pin__138__expected` | PASS | `test_B1__missing_pin__138__expected` | PASS |
| `B1/missing_pin.138.actual` | BLOCKED | `test_adapter_B1__missing_pin__138__actual` | PASS | `test_B1__missing_pin__138__actual` | PASS |
| `B1/missing_pin.139.expected` | BLOCKED | `test_adapter_B1__missing_pin__139__expected` | PASS | `test_B1__missing_pin__139__expected` | PASS |
| `B1/missing_pin.139.actual` | BLOCKED | `test_adapter_B1__missing_pin__139__actual` | PASS | `test_B1__missing_pin__139__actual` | PASS |
| `B1/missing_pin.140.expected` | BLOCKED | `test_adapter_B1__missing_pin__140__expected` | PASS | `test_B1__missing_pin__140__expected` | PASS |
| `B1/missing_pin.140.actual` | BLOCKED | `test_adapter_B1__missing_pin__140__actual` | PASS | `test_B1__missing_pin__140__actual` | PASS |
| `B1/missing_pin.141.expected` | BLOCKED | `test_adapter_B1__missing_pin__141__expected` | PASS | `test_B1__missing_pin__141__expected` | PASS |
| `B1/missing_pin.141.actual` | BLOCKED | `test_adapter_B1__missing_pin__141__actual` | PASS | `test_B1__missing_pin__141__actual` | PASS |
| `B1/missing_pin.142.expected` | BLOCKED | `test_adapter_B1__missing_pin__142__expected` | PASS | `test_B1__missing_pin__142__expected` | PASS |
| `B1/missing_pin.142.actual` | BLOCKED | `test_adapter_B1__missing_pin__142__actual` | PASS | `test_B1__missing_pin__142__actual` | PASS |
| `B1/missing_pin.143.expected` | BLOCKED | `test_adapter_B1__missing_pin__143__expected` | PASS | `test_B1__missing_pin__143__expected` | PASS |
| `B1/missing_pin.143.actual` | BLOCKED | `test_adapter_B1__missing_pin__143__actual` | PASS | `test_B1__missing_pin__143__actual` | PASS |
| `B1/missing_pin.144.expected` | BLOCKED | `test_adapter_B1__missing_pin__144__expected` | PASS | `test_B1__missing_pin__144__expected` | PASS |
| `B1/missing_pin.144.actual` | BLOCKED | `test_adapter_B1__missing_pin__144__actual` | PASS | `test_B1__missing_pin__144__actual` | PASS |
| `B1/missing_pin.145.expected` | BLOCKED | `test_adapter_B1__missing_pin__145__expected` | PASS | `test_B1__missing_pin__145__expected` | PASS |
| `B1/missing_pin.145.actual` | BLOCKED | `test_adapter_B1__missing_pin__145__actual` | PASS | `test_B1__missing_pin__145__actual` | PASS |
| `B1/missing_pin.146.expected` | BLOCKED | `test_adapter_B1__missing_pin__146__expected` | PASS | `test_B1__missing_pin__146__expected` | PASS |
| `B1/missing_pin.146.actual` | BLOCKED | `test_adapter_B1__missing_pin__146__actual` | PASS | `test_B1__missing_pin__146__actual` | PASS |
| `B1/missing_pin.147.expected` | BLOCKED | `test_adapter_B1__missing_pin__147__expected` | PASS | `test_B1__missing_pin__147__expected` | PASS |
| `B1/missing_pin.147.actual` | BLOCKED | `test_adapter_B1__missing_pin__147__actual` | PASS | `test_B1__missing_pin__147__actual` | PASS |
| `B1/missing_pin.148.expected` | BLOCKED | `test_adapter_B1__missing_pin__148__expected` | PASS | `test_B1__missing_pin__148__expected` | PASS |
| `B1/missing_pin.148.actual` | BLOCKED | `test_adapter_B1__missing_pin__148__actual` | PASS | `test_B1__missing_pin__148__actual` | PASS |
| `B1/missing_pin.149.expected` | BLOCKED | `test_adapter_B1__missing_pin__149__expected` | PASS | `test_B1__missing_pin__149__expected` | PASS |
| `B1/missing_pin.149.actual` | BLOCKED | `test_adapter_B1__missing_pin__149__actual` | PASS | `test_B1__missing_pin__149__actual` | PASS |
| `B1/missing_pin.150.expected` | BLOCKED | `test_adapter_B1__missing_pin__150__expected` | PASS | `test_B1__missing_pin__150__expected` | PASS |
| `B1/missing_pin.150.actual` | BLOCKED | `test_adapter_B1__missing_pin__150__actual` | PASS | `test_B1__missing_pin__150__actual` | PASS |
| `B1/missing_pin.151.expected` | BLOCKED | `test_adapter_B1__missing_pin__151__expected` | PASS | `test_B1__missing_pin__151__expected` | PASS |
| `B1/missing_pin.151.actual` | BLOCKED | `test_adapter_B1__missing_pin__151__actual` | PASS | `test_B1__missing_pin__151__actual` | PASS |
| `B1/missing_pin.152.expected` | BLOCKED | `test_adapter_B1__missing_pin__152__expected` | PASS | `test_B1__missing_pin__152__expected` | PASS |
| `B1/missing_pin.152.actual` | BLOCKED | `test_adapter_B1__missing_pin__152__actual` | PASS | `test_B1__missing_pin__152__actual` | PASS |
| `B1/missing_pin.153.expected` | BLOCKED | `test_adapter_B1__missing_pin__153__expected` | PASS | `test_B1__missing_pin__153__expected` | PASS |
| `B1/missing_pin.153.actual` | BLOCKED | `test_adapter_B1__missing_pin__153__actual` | PASS | `test_B1__missing_pin__153__actual` | PASS |
| `B1/missing_pin.154.expected` | BLOCKED | `test_adapter_B1__missing_pin__154__expected` | PASS | `test_B1__missing_pin__154__expected` | PASS |
| `B1/missing_pin.154.actual` | BLOCKED | `test_adapter_B1__missing_pin__154__actual` | PASS | `test_B1__missing_pin__154__actual` | PASS |
| `B1/missing_pin.155.expected` | BLOCKED | `test_adapter_B1__missing_pin__155__expected` | PASS | `test_B1__missing_pin__155__expected` | PASS |
| `B1/missing_pin.155.actual` | BLOCKED | `test_adapter_B1__missing_pin__155__actual` | PASS | `test_B1__missing_pin__155__actual` | PASS |
| `B1/missing_pin.156.expected` | BLOCKED | `test_adapter_B1__missing_pin__156__expected` | PASS | `test_B1__missing_pin__156__expected` | PASS |
| `B1/missing_pin.156.actual` | BLOCKED | `test_adapter_B1__missing_pin__156__actual` | PASS | `test_B1__missing_pin__156__actual` | PASS |
| `B1/missing_pin.157.expected` | BLOCKED | `test_adapter_B1__missing_pin__157__expected` | PASS | `test_B1__missing_pin__157__expected` | PASS |
| `B1/missing_pin.157.actual` | BLOCKED | `test_adapter_B1__missing_pin__157__actual` | PASS | `test_B1__missing_pin__157__actual` | PASS |
| `B1/missing_pin.158.expected` | BLOCKED | `test_adapter_B1__missing_pin__158__expected` | PASS | `test_B1__missing_pin__158__expected` | PASS |
| `B1/missing_pin.158.actual` | BLOCKED | `test_adapter_B1__missing_pin__158__actual` | PASS | `test_B1__missing_pin__158__actual` | PASS |
| `B1/missing_pin.159.expected` | BLOCKED | `test_adapter_B1__missing_pin__159__expected` | PASS | `test_B1__missing_pin__159__expected` | PASS |
| `B1/missing_pin.159.actual` | BLOCKED | `test_adapter_B1__missing_pin__159__actual` | PASS | `test_B1__missing_pin__159__actual` | PASS |
| `B1/missing_pin.160.expected` | BLOCKED | `test_adapter_B1__missing_pin__160__expected` | PASS | `test_B1__missing_pin__160__expected` | PASS |
| `B1/missing_pin.160.actual` | BLOCKED | `test_adapter_B1__missing_pin__160__actual` | PASS | `test_B1__missing_pin__160__actual` | PASS |
| `B1/missing_pin.161.expected` | BLOCKED | `test_adapter_B1__missing_pin__161__expected` | PASS | `test_B1__missing_pin__161__expected` | PASS |
| `B1/missing_pin.161.actual` | BLOCKED | `test_adapter_B1__missing_pin__161__actual` | PASS | `test_B1__missing_pin__161__actual` | PASS |
| `B1/missing_pin.162.expected` | BLOCKED | `test_adapter_B1__missing_pin__162__expected` | PASS | `test_B1__missing_pin__162__expected` | PASS |
| `B1/missing_pin.162.actual` | BLOCKED | `test_adapter_B1__missing_pin__162__actual` | PASS | `test_B1__missing_pin__162__actual` | PASS |
| `B1/missing_pin.163.expected` | BLOCKED | `test_adapter_B1__missing_pin__163__expected` | PASS | `test_B1__missing_pin__163__expected` | PASS |
| `B1/missing_pin.163.actual` | BLOCKED | `test_adapter_B1__missing_pin__163__actual` | PASS | `test_B1__missing_pin__163__actual` | PASS |
| `B1/missing_pin.164.expected` | BLOCKED | `test_adapter_B1__missing_pin__164__expected` | PASS | `test_B1__missing_pin__164__expected` | PASS |
| `B1/missing_pin.164.actual` | BLOCKED | `test_adapter_B1__missing_pin__164__actual` | PASS | `test_B1__missing_pin__164__actual` | PASS |
| `B1/missing_pin.165.expected` | BLOCKED | `test_adapter_B1__missing_pin__165__expected` | PASS | `test_B1__missing_pin__165__expected` | PASS |
| `B1/missing_pin.165.actual` | BLOCKED | `test_adapter_B1__missing_pin__165__actual` | PASS | `test_B1__missing_pin__165__actual` | PASS |
| `B1/missing_pin.166.expected` | BLOCKED | `test_adapter_B1__missing_pin__166__expected` | PASS | `test_B1__missing_pin__166__expected` | PASS |
| `B1/missing_pin.166.actual` | BLOCKED | `test_adapter_B1__missing_pin__166__actual` | PASS | `test_B1__missing_pin__166__actual` | PASS |
| `B1/missing_pin.167.expected` | BLOCKED | `test_adapter_B1__missing_pin__167__expected` | PASS | `test_B1__missing_pin__167__expected` | PASS |
| `B1/missing_pin.167.actual` | BLOCKED | `test_adapter_B1__missing_pin__167__actual` | PASS | `test_B1__missing_pin__167__actual` | PASS |
| `B1/missing_pin.168.expected` | BLOCKED | `test_adapter_B1__missing_pin__168__expected` | PASS | `test_B1__missing_pin__168__expected` | PASS |
| `B1/missing_pin.168.actual` | BLOCKED | `test_adapter_B1__missing_pin__168__actual` | PASS | `test_B1__missing_pin__168__actual` | PASS |
| `B1/missing_pin.169.expected` | BLOCKED | `test_adapter_B1__missing_pin__169__expected` | PASS | `test_B1__missing_pin__169__expected` | PASS |
| `B1/missing_pin.169.actual` | BLOCKED | `test_adapter_B1__missing_pin__169__actual` | PASS | `test_B1__missing_pin__169__actual` | PASS |
| `B1/missing_pin.170.expected` | BLOCKED | `test_adapter_B1__missing_pin__170__expected` | PASS | `test_B1__missing_pin__170__expected` | PASS |
| `B1/missing_pin.170.actual` | BLOCKED | `test_adapter_B1__missing_pin__170__actual` | PASS | `test_B1__missing_pin__170__actual` | PASS |
| `B1/missing_pin.171.expected` | BLOCKED | `test_adapter_B1__missing_pin__171__expected` | PASS | `test_B1__missing_pin__171__expected` | PASS |
| `B1/missing_pin.171.actual` | BLOCKED | `test_adapter_B1__missing_pin__171__actual` | PASS | `test_B1__missing_pin__171__actual` | PASS |
| `B1/missing_pin.172.expected` | BLOCKED | `test_adapter_B1__missing_pin__172__expected` | PASS | `test_B1__missing_pin__172__expected` | PASS |
| `B1/missing_pin.172.actual` | BLOCKED | `test_adapter_B1__missing_pin__172__actual` | PASS | `test_B1__missing_pin__172__actual` | PASS |
| `B1/missing_pin.173.expected` | BLOCKED | `test_adapter_B1__missing_pin__173__expected` | PASS | `test_B1__missing_pin__173__expected` | PASS |
| `B1/missing_pin.173.actual` | BLOCKED | `test_adapter_B1__missing_pin__173__actual` | PASS | `test_B1__missing_pin__173__actual` | PASS |
| `B1/missing_pin.174.expected` | BLOCKED | `test_adapter_B1__missing_pin__174__expected` | PASS | `test_B1__missing_pin__174__expected` | PASS |
| `B1/missing_pin.174.actual` | BLOCKED | `test_adapter_B1__missing_pin__174__actual` | PASS | `test_B1__missing_pin__174__actual` | PASS |
| `B1/missing_pin.175.expected` | BLOCKED | `test_adapter_B1__missing_pin__175__expected` | PASS | `test_B1__missing_pin__175__expected` | PASS |
| `B1/missing_pin.175.actual` | BLOCKED | `test_adapter_B1__missing_pin__175__actual` | PASS | `test_B1__missing_pin__175__actual` | PASS |
| `B1/missing_pin.176.expected` | BLOCKED | `test_adapter_B1__missing_pin__176__expected` | PASS | `test_B1__missing_pin__176__expected` | PASS |
| `B1/missing_pin.176.actual` | BLOCKED | `test_adapter_B1__missing_pin__176__actual` | PASS | `test_B1__missing_pin__176__actual` | PASS |
| `B1/missing_pin.177.expected` | BLOCKED | `test_adapter_B1__missing_pin__177__expected` | PASS | `test_B1__missing_pin__177__expected` | PASS |
| `B1/missing_pin.177.actual` | BLOCKED | `test_adapter_B1__missing_pin__177__actual` | PASS | `test_B1__missing_pin__177__actual` | PASS |
| `B1/missing_pin.178.expected` | BLOCKED | `test_adapter_B1__missing_pin__178__expected` | PASS | `test_B1__missing_pin__178__expected` | PASS |
| `B1/missing_pin.178.actual` | BLOCKED | `test_adapter_B1__missing_pin__178__actual` | PASS | `test_B1__missing_pin__178__actual` | PASS |
| `B1/missing_pin.179.expected` | BLOCKED | `test_adapter_B1__missing_pin__179__expected` | PASS | `test_B1__missing_pin__179__expected` | PASS |
| `B1/missing_pin.179.actual` | BLOCKED | `test_adapter_B1__missing_pin__179__actual` | PASS | `test_B1__missing_pin__179__actual` | PASS |
| `B1/missing_pin.180.expected` | BLOCKED | `test_adapter_B1__missing_pin__180__expected` | PASS | `test_B1__missing_pin__180__expected` | PASS |
| `B1/missing_pin.180.actual` | BLOCKED | `test_adapter_B1__missing_pin__180__actual` | PASS | `test_B1__missing_pin__180__actual` | PASS |
| `B1/missing_pin.181.expected` | BLOCKED | `test_adapter_B1__missing_pin__181__expected` | PASS | `test_B1__missing_pin__181__expected` | PASS |
| `B1/missing_pin.181.actual` | BLOCKED | `test_adapter_B1__missing_pin__181__actual` | PASS | `test_B1__missing_pin__181__actual` | PASS |
| `B1/missing_pin.182.expected` | BLOCKED | `test_adapter_B1__missing_pin__182__expected` | PASS | `test_B1__missing_pin__182__expected` | PASS |
| `B1/missing_pin.182.actual` | BLOCKED | `test_adapter_B1__missing_pin__182__actual` | PASS | `test_B1__missing_pin__182__actual` | PASS |
| `B1/missing_pin.183.expected` | BLOCKED | `test_adapter_B1__missing_pin__183__expected` | PASS | `test_B1__missing_pin__183__expected` | PASS |
| `B1/missing_pin.183.actual` | BLOCKED | `test_adapter_B1__missing_pin__183__actual` | PASS | `test_B1__missing_pin__183__actual` | PASS |
| `B1/missing_pin.184.expected` | BLOCKED | `test_adapter_B1__missing_pin__184__expected` | PASS | `test_B1__missing_pin__184__expected` | PASS |
| `B1/missing_pin.184.actual` | BLOCKED | `test_adapter_B1__missing_pin__184__actual` | PASS | `test_B1__missing_pin__184__actual` | PASS |
| `B1/missing_pin.185.expected` | BLOCKED | `test_adapter_B1__missing_pin__185__expected` | PASS | `test_B1__missing_pin__185__expected` | PASS |
| `B1/missing_pin.185.actual` | BLOCKED | `test_adapter_B1__missing_pin__185__actual` | PASS | `test_B1__missing_pin__185__actual` | PASS |
| `B1/missing_pin.186.expected` | BLOCKED | `test_adapter_B1__missing_pin__186__expected` | PASS | `test_B1__missing_pin__186__expected` | PASS |
| `B1/missing_pin.186.actual` | BLOCKED | `test_adapter_B1__missing_pin__186__actual` | PASS | `test_B1__missing_pin__186__actual` | PASS |
| `B1/missing_pin.187.expected` | BLOCKED | `test_adapter_B1__missing_pin__187__expected` | PASS | `test_B1__missing_pin__187__expected` | PASS |
| `B1/missing_pin.187.actual` | BLOCKED | `test_adapter_B1__missing_pin__187__actual` | PASS | `test_B1__missing_pin__187__actual` | PASS |
| `B1/missing_pin.188.expected` | BLOCKED | `test_adapter_B1__missing_pin__188__expected` | PASS | `test_B1__missing_pin__188__expected` | PASS |
| `B1/missing_pin.188.actual` | BLOCKED | `test_adapter_B1__missing_pin__188__actual` | PASS | `test_B1__missing_pin__188__actual` | PASS |
| `B1/missing_pin.189.expected` | BLOCKED | `test_adapter_B1__missing_pin__189__expected` | PASS | `test_B1__missing_pin__189__expected` | PASS |
| `B1/missing_pin.189.actual` | BLOCKED | `test_adapter_B1__missing_pin__189__actual` | PASS | `test_B1__missing_pin__189__actual` | PASS |
| `B1/missing_pin.190.expected` | BLOCKED | `test_adapter_B1__missing_pin__190__expected` | PASS | `test_B1__missing_pin__190__expected` | PASS |
| `B1/missing_pin.190.actual` | BLOCKED | `test_adapter_B1__missing_pin__190__actual` | PASS | `test_B1__missing_pin__190__actual` | PASS |
| `B1/missing_pin.191.expected` | BLOCKED | `test_adapter_B1__missing_pin__191__expected` | PASS | `test_B1__missing_pin__191__expected` | PASS |
| `B1/missing_pin.191.actual` | BLOCKED | `test_adapter_B1__missing_pin__191__actual` | PASS | `test_B1__missing_pin__191__actual` | PASS |
| `B1/missing_pin.192.expected` | BLOCKED | `test_adapter_B1__missing_pin__192__expected` | PASS | `test_B1__missing_pin__192__expected` | PASS |
| `B1/missing_pin.192.actual` | BLOCKED | `test_adapter_B1__missing_pin__192__actual` | PASS | `test_B1__missing_pin__192__actual` | PASS |
| `B1/missing_pin.193.expected` | BLOCKED | `test_adapter_B1__missing_pin__193__expected` | PASS | `test_B1__missing_pin__193__expected` | PASS |
| `B1/missing_pin.193.actual` | BLOCKED | `test_adapter_B1__missing_pin__193__actual` | PASS | `test_B1__missing_pin__193__actual` | PASS |
| `B1/missing_pin.194.expected` | BLOCKED | `test_adapter_B1__missing_pin__194__expected` | PASS | `test_B1__missing_pin__194__expected` | PASS |
| `B1/missing_pin.194.actual` | BLOCKED | `test_adapter_B1__missing_pin__194__actual` | PASS | `test_B1__missing_pin__194__actual` | PASS |
| `B1/missing_pin.195.expected` | BLOCKED | `test_adapter_B1__missing_pin__195__expected` | PASS | `test_B1__missing_pin__195__expected` | PASS |
| `B1/missing_pin.195.actual` | BLOCKED | `test_adapter_B1__missing_pin__195__actual` | PASS | `test_B1__missing_pin__195__actual` | PASS |
| `B1/missing_pin.196.expected` | BLOCKED | `test_adapter_B1__missing_pin__196__expected` | PASS | `test_B1__missing_pin__196__expected` | PASS |
| `B1/missing_pin.196.actual` | BLOCKED | `test_adapter_B1__missing_pin__196__actual` | PASS | `test_B1__missing_pin__196__actual` | PASS |
| `B1/missing_pin.197.expected` | BLOCKED | `test_adapter_B1__missing_pin__197__expected` | PASS | `test_B1__missing_pin__197__expected` | PASS |
| `B1/missing_pin.197.actual` | BLOCKED | `test_adapter_B1__missing_pin__197__actual` | PASS | `test_B1__missing_pin__197__actual` | PASS |
| `B1/missing_pin.198.expected` | BLOCKED | `test_adapter_B1__missing_pin__198__expected` | PASS | `test_B1__missing_pin__198__expected` | PASS |
| `B1/missing_pin.198.actual` | BLOCKED | `test_adapter_B1__missing_pin__198__actual` | PASS | `test_B1__missing_pin__198__actual` | PASS |
| `B1/missing_pin.199.expected` | BLOCKED | `test_adapter_B1__missing_pin__199__expected` | PASS | `test_B1__missing_pin__199__expected` | PASS |
| `B1/missing_pin.199.actual` | BLOCKED | `test_adapter_B1__missing_pin__199__actual` | PASS | `test_B1__missing_pin__199__actual` | PASS |
| `B1/missing_pin.200.expected` | BLOCKED | `test_adapter_B1__missing_pin__200__expected` | PASS | `test_B1__missing_pin__200__expected` | PASS |
| `B1/missing_pin.200.actual` | BLOCKED | `test_adapter_B1__missing_pin__200__actual` | PASS | `test_B1__missing_pin__200__actual` | PASS |
| `B1/missing_pin.201.expected` | BLOCKED | `test_adapter_B1__missing_pin__201__expected` | PASS | `test_B1__missing_pin__201__expected` | PASS |
| `B1/missing_pin.201.actual` | BLOCKED | `test_adapter_B1__missing_pin__201__actual` | PASS | `test_B1__missing_pin__201__actual` | PASS |
| `B1/missing_pin.202.expected` | BLOCKED | `test_adapter_B1__missing_pin__202__expected` | PASS | `test_B1__missing_pin__202__expected` | PASS |
| `B1/missing_pin.202.actual` | BLOCKED | `test_adapter_B1__missing_pin__202__actual` | PASS | `test_B1__missing_pin__202__actual` | PASS |
| `B1/missing_pin.203.expected` | BLOCKED | `test_adapter_B1__missing_pin__203__expected` | PASS | `test_B1__missing_pin__203__expected` | PASS |
| `B1/missing_pin.203.actual` | BLOCKED | `test_adapter_B1__missing_pin__203__actual` | PASS | `test_B1__missing_pin__203__actual` | PASS |
| `B1/missing_pin.204.expected` | BLOCKED | `test_adapter_B1__missing_pin__204__expected` | PASS | `test_B1__missing_pin__204__expected` | PASS |
| `B1/missing_pin.204.actual` | BLOCKED | `test_adapter_B1__missing_pin__204__actual` | PASS | `test_B1__missing_pin__204__actual` | PASS |
| `B1/missing_pin.205.expected` | BLOCKED | `test_adapter_B1__missing_pin__205__expected` | PASS | `test_B1__missing_pin__205__expected` | PASS |
| `B1/missing_pin.205.actual` | BLOCKED | `test_adapter_B1__missing_pin__205__actual` | PASS | `test_B1__missing_pin__205__actual` | PASS |
| `B1/missing_pin.206.expected` | BLOCKED | `test_adapter_B1__missing_pin__206__expected` | PASS | `test_B1__missing_pin__206__expected` | PASS |
| `B1/missing_pin.206.actual` | BLOCKED | `test_adapter_B1__missing_pin__206__actual` | PASS | `test_B1__missing_pin__206__actual` | PASS |
| `B1/missing_pin.207.expected` | BLOCKED | `test_adapter_B1__missing_pin__207__expected` | PASS | `test_B1__missing_pin__207__expected` | PASS |
| `B1/missing_pin.207.actual` | BLOCKED | `test_adapter_B1__missing_pin__207__actual` | PASS | `test_B1__missing_pin__207__actual` | PASS |
| `B1/missing_pin.208.expected` | BLOCKED | `test_adapter_B1__missing_pin__208__expected` | PASS | `test_B1__missing_pin__208__expected` | PASS |
| `B1/missing_pin.208.actual` | BLOCKED | `test_adapter_B1__missing_pin__208__actual` | PASS | `test_B1__missing_pin__208__actual` | PASS |
| `B1/missing_pin.209.expected` | BLOCKED | `test_adapter_B1__missing_pin__209__expected` | PASS | `test_B1__missing_pin__209__expected` | PASS |
| `B1/missing_pin.209.actual` | BLOCKED | `test_adapter_B1__missing_pin__209__actual` | PASS | `test_B1__missing_pin__209__actual` | PASS |
| `B1/missing_pin.210.expected` | BLOCKED | `test_adapter_B1__missing_pin__210__expected` | PASS | `test_B1__missing_pin__210__expected` | PASS |
| `B1/missing_pin.210.actual` | BLOCKED | `test_adapter_B1__missing_pin__210__actual` | PASS | `test_B1__missing_pin__210__actual` | PASS |
| `B1/missing_pin.211.expected` | BLOCKED | `test_adapter_B1__missing_pin__211__expected` | PASS | `test_B1__missing_pin__211__expected` | PASS |
| `B1/missing_pin.211.actual` | BLOCKED | `test_adapter_B1__missing_pin__211__actual` | PASS | `test_B1__missing_pin__211__actual` | PASS |
| `B1/missing_pin.212.expected` | BLOCKED | `test_adapter_B1__missing_pin__212__expected` | PASS | `test_B1__missing_pin__212__expected` | PASS |
| `B1/missing_pin.212.actual` | BLOCKED | `test_adapter_B1__missing_pin__212__actual` | PASS | `test_B1__missing_pin__212__actual` | PASS |
| `B1/missing_pin.213.expected` | BLOCKED | `test_adapter_B1__missing_pin__213__expected` | PASS | `test_B1__missing_pin__213__expected` | PASS |
| `B1/missing_pin.213.actual` | BLOCKED | `test_adapter_B1__missing_pin__213__actual` | PASS | `test_B1__missing_pin__213__actual` | PASS |
| `B1/missing_pin.214.expected` | BLOCKED | `test_adapter_B1__missing_pin__214__expected` | PASS | `test_B1__missing_pin__214__expected` | PASS |
| `B1/missing_pin.214.actual` | BLOCKED | `test_adapter_B1__missing_pin__214__actual` | PASS | `test_B1__missing_pin__214__actual` | PASS |
| `B1/missing_pin.215.expected` | BLOCKED | `test_adapter_B1__missing_pin__215__expected` | PASS | `test_B1__missing_pin__215__expected` | PASS |
| `B1/missing_pin.215.actual` | BLOCKED | `test_adapter_B1__missing_pin__215__actual` | PASS | `test_B1__missing_pin__215__actual` | PASS |
| `B1/missing_pin.216.expected` | BLOCKED | `test_adapter_B1__missing_pin__216__expected` | PASS | `test_B1__missing_pin__216__expected` | PASS |
| `B1/missing_pin.216.actual` | BLOCKED | `test_adapter_B1__missing_pin__216__actual` | PASS | `test_B1__missing_pin__216__actual` | PASS |
| `B1/missing_pin.217.expected` | BLOCKED | `test_adapter_B1__missing_pin__217__expected` | PASS | `test_B1__missing_pin__217__expected` | PASS |
| `B1/missing_pin.217.actual` | BLOCKED | `test_adapter_B1__missing_pin__217__actual` | PASS | `test_B1__missing_pin__217__actual` | PASS |
| `B1/missing_pin.218.expected` | BLOCKED | `test_adapter_B1__missing_pin__218__expected` | PASS | `test_B1__missing_pin__218__expected` | PASS |
| `B1/missing_pin.218.actual` | BLOCKED | `test_adapter_B1__missing_pin__218__actual` | PASS | `test_B1__missing_pin__218__actual` | PASS |
| `B1/missing_pin.219.expected` | BLOCKED | `test_adapter_B1__missing_pin__219__expected` | PASS | `test_B1__missing_pin__219__expected` | PASS |
| `B1/missing_pin.219.actual` | BLOCKED | `test_adapter_B1__missing_pin__219__actual` | PASS | `test_B1__missing_pin__219__actual` | PASS |
| `B1/missing_pin.220.expected` | BLOCKED | `test_adapter_B1__missing_pin__220__expected` | PASS | `test_B1__missing_pin__220__expected` | PASS |
| `B1/missing_pin.220.actual` | BLOCKED | `test_adapter_B1__missing_pin__220__actual` | PASS | `test_B1__missing_pin__220__actual` | PASS |
| `B1/missing_pin.221.expected` | BLOCKED | `test_adapter_B1__missing_pin__221__expected` | PASS | `test_B1__missing_pin__221__expected` | PASS |
| `B1/missing_pin.221.actual` | BLOCKED | `test_adapter_B1__missing_pin__221__actual` | PASS | `test_B1__missing_pin__221__actual` | PASS |
| `B1/missing_pin.222.expected` | BLOCKED | `test_adapter_B1__missing_pin__222__expected` | PASS | `test_B1__missing_pin__222__expected` | PASS |
| `B1/missing_pin.222.actual` | BLOCKED | `test_adapter_B1__missing_pin__222__actual` | PASS | `test_B1__missing_pin__222__actual` | PASS |
| `B1/missing_claim.open` | BLOCKED | `test_adapter_B1__missing_claim__open` | PASS | `test_B1__missing_claim__open` | PASS |
| `B1/missing_claim.write` | BLOCKED | `test_adapter_B1__missing_claim__write` | PASS | `test_B1__missing_claim__write` | PASS |
| `B1/missing_claim.file_sync` | BLOCKED | `test_adapter_B1__missing_claim__file_sync` | PASS | `test_B1__missing_claim__file_sync` | PASS |
| `B1/missing_claim.dir_sync` | BLOCKED | `test_adapter_B1__missing_claim__dir_sync` | PASS | `test_B1__missing_claim__dir_sync` | PASS |
| `B1/missing_journal.driver` | BLOCKED | `test_adapter_B1__missing_journal__driver` | PASS | `test_B1__missing_journal__driver` | PASS |
| `B1/missing_journal.reader` | BLOCKED | `test_adapter_B1__missing_journal__reader` | PASS | `test_B1__missing_journal__reader` | PASS |
| `B1/missing_journal.holder` | BLOCKED | `test_adapter_B1__missing_journal__holder` | PASS | `test_B1__missing_journal__holder` | PASS |
| `B1/missing_clock.m0` | BLOCKED | `test_adapter_B1__missing_clock__m0` | PASS | `test_B1__missing_clock__m0` | PASS |
| `B1/missing_clock.r` | BLOCKED | `test_adapter_B1__missing_clock__r` | PASS | `test_B1__missing_clock__r` | PASS |
| `B1/missing_clock.b` | BLOCKED | `test_adapter_B1__missing_clock__b` | PASS | `test_B1__missing_clock__b` | PASS |
| `B1/missing_clock.m1` | BLOCKED | `test_adapter_B1__missing_clock__m1` | PASS | `test_B1__missing_clock__m1` | PASS |
| `B1/missing_capability` | BLOCKED | `test_adapter_B1__missing_capability` | PASS | `test_B1__missing_capability` | PASS |
| `B1/denied_proc` | BLOCKED | `test_adapter_B1__denied_proc` | PASS | `test_B1__denied_proc` | PASS |
| `B1/denied_fd` | BLOCKED | `test_adapter_B1__denied_fd` | PASS | `test_B1__denied_fd` | PASS |
| `B1/denied_mapping` | BLOCKED | `test_adapter_B1__denied_mapping` | PASS | `test_B1__denied_mapping` | PASS |
| `B1/seize_eperm` | BLOCKED | `test_adapter_B1__seize_eperm` | PASS | `test_B1__seize_eperm` | PASS |
| `B1/unsupported_syscall_info` | BLOCKED | `test_adapter_B1__unsupported_syscall_info` | PASS | `test_B1__unsupported_syscall_info` | PASS |
| `B1/unsupported_peer_option` | BLOCKED | `test_adapter_B1__unsupported_peer_option` | PASS | `test_B1__unsupported_peer_option` | PASS |
| `B1/failed_pidfd` | BLOCKED | `test_adapter_B1__failed_pidfd` | PASS | `test_B1__failed_pidfd` | PASS |
| `B1/failed_open` | BLOCKED | `test_adapter_B1__failed_open` | PASS | `test_B1__failed_open` | PASS |
| `B1/failed_poll` | BLOCKED | `test_adapter_B1__failed_poll` | PASS | `test_B1__failed_poll` | PASS |
| `B1/failed_fsync` | BLOCKED | `test_adapter_B1__failed_fsync` | PASS | `test_B1__failed_fsync` | PASS |
| `B1/failed_readback` | BLOCKED | `test_adapter_B1__failed_readback` | PASS | `test_B1__failed_readback` | PASS |
| `B1/failed_wait` | BLOCKED | `test_adapter_B1__failed_wait` | PASS | `test_B1__failed_wait` | PASS |
| `B1/unreturned_call` | BLOCKED | `test_adapter_B1__unreturned_call` | PASS | `test_B1__unreturned_call` | PASS |
| `B1/foreign_attach_refused` | BLOCKED | `test_adapter_B1__foreign_attach_refused` | PASS | `test_B1__foreign_attach_refused` | PASS |
| `B1/release_close_returned_error` | BLOCKED | `test_adapter_B1__release_close_returned_error` | PASS | `test_B1__release_close_returned_error` | PASS |
| `B2/missing_creator_event` | BLOCKED | `test_adapter_B2__missing_creator_event` | PASS | `test_B2__missing_creator_event` | PASS |
| `B2/missing_newborn_stop` | BLOCKED | `test_adapter_B2__missing_newborn_stop` | PASS | `test_B2__missing_newborn_stop` | PASS |
| `B2/missing_clone_return` | BLOCKED | `test_adapter_B2__missing_clone_return` | PASS | `test_B2__missing_clone_return` | PASS |
| `B2/missing_projection` | BLOCKED | `test_adapter_B2__missing_projection` | PASS | `test_B2__missing_projection` | PASS |
| `B2/missing_close_return` | BLOCKED | `test_adapter_B2__missing_close_return` | PASS | `test_B2__missing_close_return` | PASS |
| `B2/missing_terminal` | BLOCKED | `test_adapter_B2__missing_terminal` | PASS | `test_B2__missing_terminal` | PASS |
| `B2/missing_reap` | BLOCKED | `test_adapter_B2__missing_reap` | PASS | `test_B2__missing_reap` | PASS |
| `B2/proc_running` | BLOCKED | `test_adapter_B2__proc_running` | PASS | `test_B2__proc_running` | PASS |
| `B2/truncated_syscall_info` | BLOCKED | `test_adapter_B2__truncated_syscall_info` | PASS | `test_B2__truncated_syscall_info` | PASS |
| `B2/missing_ack` | BLOCKED | `test_adapter_B2__missing_ack` | PASS | `test_B2__missing_ack` | PASS |
| `B2/missing_response` | BLOCKED | `test_adapter_B2__missing_response` | PASS | `test_B2__missing_response` | PASS |
| `B2/lost_fsync_receipt` | BLOCKED | `test_adapter_B2__lost_fsync_receipt` | PASS | `test_B2__lost_fsync_receipt` | PASS |
| `B2/short_append` | BLOCKED | `test_adapter_B2__short_append` | PASS | `test_B2__short_append` | PASS |
| `B2/torn_final_row` | BLOCKED | `test_adapter_B2__torn_final_row` | PASS | `test_B2__torn_final_row` | PASS |
| `B2/torn_consume_marker` | BLOCKED | `test_adapter_B2__torn_consume_marker` | PASS | `test_B2__torn_consume_marker` | PASS |
| `B2/missing_suffix` | BLOCKED | `test_adapter_B2__missing_suffix` | PASS | `test_B2__missing_suffix` | PASS |
| `B2/source_gap` | BLOCKED | `test_adapter_B2__source_gap` | PASS | `test_B2__source_gap` | PASS |
| `B2/source_chunk_absent` | BLOCKED | `test_adapter_B2__source_chunk_absent` | PASS | `test_B2__source_chunk_absent` | PASS |
| `B2/final_handoff_absent` | BLOCKED | `test_adapter_B2__final_handoff_absent` | PASS | `test_B2__final_handoff_absent` | PASS |
| `B2/final_departure_sample_absent` | BLOCKED | `test_adapter_B2__final_departure_sample_absent` | PASS | `test_B2__final_departure_sample_absent` | PASS |
| `B2/expected_case_result_absent` | BLOCKED | `test_adapter_B2__expected_case_result_absent` | PASS | `test_B2__expected_case_result_absent` | PASS |
| `B3/expire.arm.send.eq` | BLOCKED | `test_adapter_B3__expire__arm__send__eq` | PASS | `test_B3__expire__arm__send__eq` | PASS |
| `B3/expire.arm.send.plus1` | BLOCKED | `test_adapter_B3__expire__arm__send__plus1` | PASS | `test_B3__expire__arm__send__plus1` | PASS |
| `B3/expire.arm.check.eq` | BLOCKED | `test_adapter_B3__expire__arm__check__eq` | PASS | `test_B3__expire__arm__check__eq` | PASS |
| `B3/expire.arm.check.plus1` | BLOCKED | `test_adapter_B3__expire__arm__check__plus1` | PASS | `test_B3__expire__arm__check__plus1` | PASS |
| `B3/expire.arm.consume.eq` | BLOCKED | `test_adapter_B3__expire__arm__consume__eq` | PASS | `test_B3__expire__arm__consume__eq` | PASS |
| `B3/expire.arm.consume.plus1` | BLOCKED | `test_adapter_B3__expire__arm__consume__plus1` | PASS | `test_B3__expire__arm__consume__plus1` | PASS |
| `B3/expire.arm.release.eq` | BLOCKED | `test_adapter_B3__expire__arm__release__eq` | PASS | `test_B3__expire__arm__release__eq` | PASS |
| `B3/expire.arm.release.plus1` | BLOCKED | `test_adapter_B3__expire__arm__release__plus1` | PASS | `test_B3__expire__arm__release__plus1` | PASS |
| `B3/expire.run.send.eq` | BLOCKED | `test_adapter_B3__expire__run__send__eq` | PASS | `test_B3__expire__run__send__eq` | PASS |
| `B3/expire.run.send.plus1` | BLOCKED | `test_adapter_B3__expire__run__send__plus1` | PASS | `test_B3__expire__run__send__plus1` | PASS |
| `B3/expire.run.check.eq` | BLOCKED | `test_adapter_B3__expire__run__check__eq` | PASS | `test_B3__expire__run__check__eq` | PASS |
| `B3/expire.run.check.plus1` | BLOCKED | `test_adapter_B3__expire__run__check__plus1` | PASS | `test_B3__expire__run__check__plus1` | PASS |
| `B3/expire.run.consume.eq` | BLOCKED | `test_adapter_B3__expire__run__consume__eq` | PASS | `test_B3__expire__run__consume__eq` | PASS |
| `B3/expire.run.consume.plus1` | BLOCKED | `test_adapter_B3__expire__run__consume__plus1` | PASS | `test_B3__expire__run__consume__plus1` | PASS |
| `B3/expire.run.release.eq` | BLOCKED | `test_adapter_B3__expire__run__release__eq` | PASS | `test_B3__expire__run__release__eq` | PASS |
| `B3/expire.run.release.plus1` | BLOCKED | `test_adapter_B3__expire__run__release__plus1` | PASS | `test_B3__expire__run__release__plus1` | PASS |
| `B3/absent_until_cutoff` | BLOCKED | `test_adapter_B3__absent_until_cutoff` | PASS | `test_B3__absent_until_cutoff` | PASS |
| `B3/cleanup_expired` | BLOCKED | `test_adapter_B3__cleanup_expired` | PASS | `test_B3__cleanup_expired` | PASS |
| `B4/reader_loss.before_helper_return` | BLOCKED | `test_adapter_B4__reader_loss__before_helper_return` | PASS | `test_B4__reader_loss__before_helper_return` | PASS |
| `B4/reader_loss.unregistered_helper` | BLOCKED | `test_adapter_B4__reader_loss__unregistered_helper` | PASS | `test_B4__reader_loss__unregistered_helper` | PASS |
| `B4/reader_loss.registered_before_seize` | BLOCKED | `test_adapter_B4__reader_loss__registered_before_seize` | PASS | `test_B4__reader_loss__registered_before_seize` | PASS |
| `B4/reader_loss.after_seize` | BLOCKED | `test_adapter_B4__reader_loss__after_seize` | PASS | `test_B4__reader_loss__after_seize` | PASS |
| `B4/reader_loss.creator_half` | BLOCKED | `test_adapter_B4__reader_loss__creator_half` | PASS | `test_B4__reader_loss__creator_half` | PASS |
| `B4/reader_loss.newborn_half` | BLOCKED | `test_adapter_B4__reader_loss__newborn_half` | PASS | `test_B4__reader_loss__newborn_half` | PASS |
| `B4/reader_loss.after_consume` | BLOCKED | `test_adapter_B4__reader_loss__after_consume` | PASS | `test_B4__reader_loss__after_consume` | PASS |
| `B4/reader_loss.in_release` | BLOCKED | `test_adapter_B4__reader_loss__in_release` | PASS | `test_B4__reader_loss__in_release` | PASS |
| `B4/reader_loss.before_seal` | BLOCKED | `test_adapter_B4__reader_loss__before_seal` | PASS | `test_B4__reader_loss__before_seal` | PASS |
| `B4/holder_loss.before_permit` | BLOCKED | `test_adapter_B4__holder_loss__before_permit` | PASS | `test_B4__holder_loss__before_permit` | PASS |
| `B4/holder_loss.before_release` | BLOCKED | `test_adapter_B4__holder_loss__before_release` | PASS | `test_B4__holder_loss__before_release` | PASS |
| `B4/holder_loss.after_release` | BLOCKED | `test_adapter_B4__holder_loss__after_release` | PASS | `test_B4__holder_loss__after_release` | PASS |
| `B4/holder_loss.overlap` | BLOCKED | `test_adapter_B4__holder_loss__overlap` | PASS | `test_B4__holder_loss__overlap` | PASS |
| `B4/both_loss.before_permit` | BLOCKED | `test_adapter_B4__both_loss__before_permit` | PASS | `test_B4__both_loss__before_permit` | PASS |
| `B4/both_loss.after_permit` | BLOCKED | `test_adapter_B4__both_loss__after_permit` | PASS | `test_B4__both_loss__after_permit` | PASS |
| `B4/ack_channel_loss` | BLOCKED | `test_adapter_B4__ack_channel_loss` | PASS | `test_B4__ack_channel_loss` | PASS |
| `F1/fixture_hash` | FAIL | `test_adapter_F1__fixture_hash` | PASS | `test_F1__fixture_hash` | PASS |
| `F1/fixture_length` | FAIL | `test_adapter_F1__fixture_length` | PASS | `test_F1__fixture_length` | PASS |
| `F1/predecessor_decision` | FAIL | `test_adapter_F1__predecessor_decision` | PASS | `test_F1__predecessor_decision` | PASS |
| `F1/predecessor_binding` | FAIL | `test_adapter_F1__predecessor_binding` | PASS | `test_F1__predecessor_binding` | PASS |
| `F1/pin_build` | FAIL | `test_adapter_F1__pin_build` | PASS | `test_F1__pin_build` | PASS |
| `F1/pin_site` | FAIL | `test_adapter_F1__pin_site` | PASS | `test_F1__pin_site` | PASS |
| `F1/pin_tool` | FAIL | `test_adapter_F1__pin_tool` | PASS | `test_F1__pin_tool` | PASS |
| `F1/chain_component` | FAIL | `test_adapter_F1__chain_component` | PASS | `test_F1__chain_component` | PASS |
| `F1/regular_identity` | FAIL | `test_adapter_F1__regular_identity` | PASS | `test_F1__regular_identity` | PASS |
| `F1/mode` | FAIL | `test_adapter_F1__mode` | PASS | `test_F1__mode` | PASS |
| `F1/nlink` | FAIL | `test_adapter_F1__nlink` | PASS | `test_F1__nlink` | PASS |
| `F1/dir_mode_0750` | FAIL | `test_adapter_F1__dir_mode_0750` | PASS | `test_F1__dir_mode_0750` | PASS |
| `F1/dir_mode_0770` | FAIL | `test_adapter_F1__dir_mode_0770` | PASS | `test_F1__dir_mode_0770` | PASS |
| `F1/substitute_link` | FAIL | `test_adapter_F1__substitute_link` | PASS | `test_F1__substitute_link` | PASS |
| `F1/substitute_inode` | FAIL | `test_adapter_F1__substitute_inode` | PASS | `test_F1__substitute_inode` | PASS |
| `F1/writer_slot.driver.driver` | FAIL | `test_adapter_F1__writer_slot__driver__driver` | PASS | `test_F1__writer_slot__driver__driver` | PASS |
| `F1/writer_slot.driver.holder` | FAIL | `test_adapter_F1__writer_slot__driver__holder` | PASS | `test_F1__writer_slot__driver__holder` | PASS |
| `F1/writer_slot.driver.reader` | FAIL | `test_adapter_F1__writer_slot__driver__reader` | PASS | `test_F1__writer_slot__driver__reader` | PASS |
| `F1/writer_slot.driver.helper` | FAIL | `test_adapter_F1__writer_slot__driver__helper` | PASS | `test_F1__writer_slot__driver__helper` | PASS |
| `F1/writer_slot.driver.subject` | FAIL | `test_adapter_F1__writer_slot__driver__subject` | PASS | `test_F1__writer_slot__driver__subject` | PASS |
| `F1/writer_slot.holder.holder` | FAIL | `test_adapter_F1__writer_slot__holder__holder` | PASS | `test_F1__writer_slot__holder__holder` | PASS |
| `F1/writer_slot.holder.reader` | FAIL | `test_adapter_F1__writer_slot__holder__reader` | PASS | `test_F1__writer_slot__holder__reader` | PASS |
| `F1/writer_slot.holder.helper` | FAIL | `test_adapter_F1__writer_slot__holder__helper` | PASS | `test_F1__writer_slot__holder__helper` | PASS |
| `F1/writer_slot.holder.subject` | FAIL | `test_adapter_F1__writer_slot__holder__subject` | PASS | `test_F1__writer_slot__holder__subject` | PASS |
| `F1/writer_slot.reader.reader` | FAIL | `test_adapter_F1__writer_slot__reader__reader` | PASS | `test_F1__writer_slot__reader__reader` | PASS |
| `F1/writer_slot.reader.helper` | FAIL | `test_adapter_F1__writer_slot__reader__helper` | PASS | `test_F1__writer_slot__reader__helper` | PASS |
| `F1/writer_slot.reader.subject` | FAIL | `test_adapter_F1__writer_slot__reader__subject` | PASS | `test_F1__writer_slot__reader__subject` | PASS |
| `F1/gate_writer` | FAIL | `test_adapter_F1__gate_writer` | PASS | `test_F1__gate_writer` | PASS |
| `F1/early_permit` | FAIL | `test_adapter_F1__early_permit` | PASS | `test_F1__early_permit` | PASS |
| `F1/exec_fd` | FAIL | `test_adapter_F1__exec_fd` | PASS | `test_F1__exec_fd` | PASS |
| `F1/exec_flags` | FAIL | `test_adapter_F1__exec_flags` | PASS | `test_F1__exec_flags` | PASS |
| `F1/nonzero_envp` | FAIL | `test_adapter_F1__nonzero_envp` | PASS | `test_F1__nonzero_envp` | PASS |
| `F1/extra_post_exec_fd` | FAIL | `test_adapter_F1__extra_post_exec_fd` | PASS | `test_F1__extra_post_exec_fd` | PASS |
| `F1/extra_claim` | FAIL | `test_adapter_F1__extra_claim` | PASS | `test_F1__extra_claim` | PASS |
| `F1/extra_launch` | FAIL | `test_adapter_F1__extra_launch` | PASS | `test_F1__extra_launch` | PASS |
| `F1/foreign_target` | FAIL | `test_adapter_F1__foreign_target` | PASS | `test_F1__foreign_target` | PASS |
| `F2/wrong_ppid` | FAIL | `test_adapter_F2__wrong_ppid` | PASS | `test_F2__wrong_ppid` | PASS |
| `F2/wrong_tgid` | FAIL | `test_adapter_F2__wrong_tgid` | PASS | `test_F2__wrong_tgid` | PASS |
| `F2/wrong_tracer` | FAIL | `test_adapter_F2__wrong_tracer` | PASS | `test_F2__wrong_tracer` | PASS |
| `F2/wrong_wait_tid` | FAIL | `test_adapter_F2__wrong_wait_tid` | PASS | `test_F2__wrong_wait_tid` | PASS |
| `F2/wrong_proc_tid` | FAIL | `test_adapter_F2__wrong_proc_tid` | PASS | `test_F2__wrong_proc_tid` | PASS |
| `F2/wrong_fork_pid` | FAIL | `test_adapter_F2__wrong_fork_pid` | PASS | `test_F2__wrong_fork_pid` | PASS |
| `F2/wrong_clone_return` | FAIL | `test_adapter_F2__wrong_clone_return` | PASS | `test_F2__wrong_clone_return` | PASS |
| `F2/wrong_flags` | FAIL | `test_adapter_F2__wrong_flags` | PASS | `test_F2__wrong_flags` | PASS |
| `F2/wrong_site` | FAIL | `test_adapter_F2__wrong_site` | PASS | `test_F2__wrong_site` | PASS |
| `F2/wrong_start_ticks` | FAIL | `test_adapter_F2__wrong_start_ticks` | PASS | `test_F2__wrong_start_ticks` | PASS |
| `F2/wrong_namespace` | FAIL | `test_adapter_F2__wrong_namespace` | PASS | `test_F2__wrong_namespace` | PASS |
| `F2/wrong_image` | FAIL | `test_adapter_F2__wrong_image` | PASS | `test_F2__wrong_image` | PASS |
| `F2/wrong_stop_kind` | FAIL | `test_adapter_F2__wrong_stop_kind` | PASS | `test_F2__wrong_stop_kind` | PASS |
| `F2/executed_before_attach` | FAIL | `test_adapter_F2__executed_before_attach` | PASS | `test_F2__executed_before_attach` | PASS |
| `F2/first_resume_before_join` | FAIL | `test_adapter_F2__first_resume_before_join` | PASS | `test_F2__first_resume_before_join` | PASS |
| `F3/wrong_cwd` | FAIL | `test_adapter_F3__wrong_cwd` | PASS | `test_F3__wrong_cwd` | PASS |
| `F3/wrong_path_pointer` | FAIL | `test_adapter_F3__wrong_path_pointer` | PASS | `test_F3__wrong_path_pointer` | PASS |
| `F3/wrong_backing_map` | FAIL | `test_adapter_F3__wrong_backing_map` | PASS | `test_F3__wrong_backing_map` | PASS |
| `F3/wrong_file_offset` | FAIL | `test_adapter_F3__wrong_file_offset` | PASS | `test_F3__wrong_file_offset` | PASS |
| `F3/wrong_literal_bytes` | FAIL | `test_adapter_F3__wrong_literal_bytes` | PASS | `test_F3__wrong_literal_bytes` | PASS |
| `F3/alternate_path` | FAIL | `test_adapter_F3__alternate_path` | PASS | `test_F3__alternate_path` | PASS |
| `F3/writable_alias` | FAIL | `test_adapter_F3__writable_alias` | PASS | `test_F3__writable_alias` | PASS |
| `F3/fd_extra` | FAIL | `test_adapter_F3__fd_extra` | PASS | `test_F3__fd_extra` | PASS |
| `F3/fd_reopened` | FAIL | `test_adapter_F3__fd_reopened` | PASS | `test_F3__fd_reopened` | PASS |
| `F3/fd_duplicated` | FAIL | `test_adapter_F3__fd_duplicated` | PASS | `test_F3__fd_duplicated` | PASS |
| `F3/wrong_generation` | FAIL | `test_adapter_F3__wrong_generation` | PASS | `test_F3__wrong_generation` | PASS |
| `F3/stop_syscall` | FAIL | `test_adapter_F3__stop_syscall` | PASS | `test_F3__stop_syscall` | PASS |
| `F3/stop_arg` | FAIL | `test_adapter_F3__stop_arg` | PASS | `test_F3__stop_arg` | PASS |
| `F3/wrong_clock` | FAIL | `test_adapter_F3__wrong_clock` | PASS | `test_F3__wrong_clock` | PASS |
| `F3/wrong_sleep_operand` | FAIL | `test_adapter_F3__wrong_sleep_operand` | PASS | `test_F3__wrong_sleep_operand` | PASS |
| `F3/latency_below_min` | FAIL | `test_adapter_F3__latency_below_min` | PASS | `test_F3__latency_below_min` | PASS |
| `F3/reader_proc_pair` | FAIL | `test_adapter_F3__reader_proc_pair` | PASS | `test_F3__reader_proc_pair` | PASS |
| `F3/holder_proc_pair` | FAIL | `test_adapter_F3__holder_proc_pair` | PASS | `test_F3__holder_proc_pair` | PASS |
| `F3/held_dev` | FAIL | `test_adapter_F3__held_dev` | PASS | `test_F3__held_dev` | PASS |
| `F3/held_ino` | FAIL | `test_adapter_F3__held_ino` | PASS | `test_F3__held_ino` | PASS |
| `F3/held_mount` | FAIL | `test_adapter_F3__held_mount` | PASS | `test_F3__held_mount` | PASS |
| `F3/held_flags` | FAIL | `test_adapter_F3__held_flags` | PASS | `test_F3__held_flags` | PASS |
| `F3/release_check_syscall` | FAIL | `test_adapter_F3__release_check_syscall` | PASS | `test_F3__release_check_syscall` | PASS |
| `F3/release_check_fd` | FAIL | `test_adapter_F3__release_check_fd` | PASS | `test_F3__release_check_fd` | PASS |
| `F3/error_open` | FAIL | `test_adapter_F3__error_open` | PASS | `test_F3__error_open` | PASS |
| `F3/error_sleep` | FAIL | `test_adapter_F3__error_sleep` | PASS | `test_F3__error_sleep` | PASS |
| `F3/error_close` | FAIL | `test_adapter_F3__error_close` | PASS | `test_F3__error_close` | PASS |
| `F3/slot_present` | FAIL | `test_adapter_F3__slot_present` | PASS | `test_F3__slot_present` | PASS |
| `F3/early_exit` | FAIL | `test_adapter_F3__early_exit` | PASS | `test_F3__early_exit` | PASS |
| `F3/wrong_exit_arg` | FAIL | `test_adapter_F3__wrong_exit_arg` | PASS | `test_F3__wrong_exit_arg` | PASS |
| `F3/wrong_exit_status` | FAIL | `test_adapter_F3__wrong_exit_status` | PASS | `test_F3__wrong_exit_status` | PASS |
| `F3/wrong_terminal_pid` | FAIL | `test_adapter_F3__wrong_terminal_pid` | PASS | `test_F3__wrong_terminal_pid` | PASS |
| `F3/mismatching_reap` | FAIL | `test_adapter_F3__mismatching_reap` | PASS | `test_F3__mismatching_reap` | PASS |
| `F4/socket_peer.ack` | FAIL | `test_adapter_F4__socket_peer__ack` | PASS | `test_F4__socket_peer__ack` | PASS |
| `F4/socket_peer.response` | FAIL | `test_adapter_F4__socket_peer__response` | PASS | `test_F4__socket_peer__response` | PASS |
| `F4/message_cred.ack` | FAIL | `test_adapter_F4__message_cred__ack` | PASS | `test_F4__message_cred__ack` | PASS |
| `F4/message_cred.response` | FAIL | `test_adapter_F4__message_cred__response` | PASS | `test_F4__message_cred__response` | PASS |
| `F4/both_wrong_gid.ack` | FAIL | `test_adapter_F4__both_wrong_gid__ack` | PASS | `test_F4__both_wrong_gid__ack` | PASS |
| `F4/both_wrong_gid.response` | FAIL | `test_adapter_F4__both_wrong_gid__response` | PASS | `test_F4__both_wrong_gid__response` | PASS |
| `F4/truncation_flag` | FAIL | `test_adapter_F4__truncation_flag` | PASS | `test_F4__truncation_flag` | PASS |
| `F4/rights` | FAIL | `test_adapter_F4__rights` | PASS | `test_F4__rights` | PASS |
| `F4/extra_ancillary` | FAIL | `test_adapter_F4__extra_ancillary` | PASS | `test_F4__extra_ancillary` | PASS |
| `F4/packet_length` | FAIL | `test_adapter_F4__packet_length` | PASS | `test_F4__packet_length` | PASS |
| `F4/packet_bytes` | FAIL | `test_adapter_F4__packet_bytes` | PASS | `test_F4__packet_bytes` | PASS |
| `F4/swap_challenge` | FAIL | `test_adapter_F4__swap_challenge` | PASS | `test_F4__swap_challenge` | PASS |
| `F4/swap_nonce` | FAIL | `test_adapter_F4__swap_nonce` | PASS | `test_F4__swap_nonce` | PASS |
| `F4/swap_ref` | FAIL | `test_adapter_F4__swap_ref` | PASS | `test_F4__swap_ref` | PASS |
| `F4/duplicate_ack.spent` | FAIL | `test_adapter_F4__duplicate_ack__spent` | PASS | `test_F4__duplicate_ack__spent` | PASS |
| `F4/duplicate_ack.fresh` | FAIL | `test_adapter_F4__duplicate_ack__fresh` | PASS | `test_F4__duplicate_ack__fresh` | PASS |
| `F4/replayed_ack.spent` | FAIL | `test_adapter_F4__replayed_ack__spent` | PASS | `test_F4__replayed_ack__spent` | PASS |
| `F4/replayed_ack.fresh` | FAIL | `test_adapter_F4__replayed_ack__fresh` | PASS | `test_F4__replayed_ack__fresh` | PASS |
| `F4/second_registration` | FAIL | `test_adapter_F4__second_registration` | PASS | `test_F4__second_registration` | PASS |
| `F4/second_consume` | FAIL | `test_adapter_F4__second_consume` | PASS | `test_F4__second_consume` | PASS |
| `F4/second_resume` | FAIL | `test_adapter_F4__second_resume` | PASS | `test_F4__second_resume` | PASS |
| `F4/reconnect` | FAIL | `test_adapter_F4__reconnect` | PASS | `test_F4__reconnect` | PASS |
| `F4/original_path` | FAIL | `test_adapter_F4__original_path` | PASS | `test_F4__original_path` | PASS |
| `F4/original_dev` | FAIL | `test_adapter_F4__original_dev` | PASS | `test_F4__original_dev` | PASS |
| `F4/original_ino` | FAIL | `test_adapter_F4__original_ino` | PASS | `test_F4__original_ino` | PASS |
| `F4/original_mount` | FAIL | `test_adapter_F4__original_mount` | PASS | `test_F4__original_mount` | PASS |
| `F4/original_offset` | FAIL | `test_adapter_F4__original_offset` | PASS | `test_F4__original_offset` | PASS |
| `F4/original_length` | FAIL | `test_adapter_F4__original_length` | PASS | `test_F4__original_length` | PASS |
| `F4/original_hash` | FAIL | `test_adapter_F4__original_hash` | PASS | `test_F4__original_hash` | PASS |
| `F4/premature_readback_receipt` | FAIL | `test_adapter_F4__premature_readback_receipt` | PASS | `test_F4__premature_readback_receipt` | PASS |
| `F4/premature_response` | FAIL | `test_adapter_F4__premature_response` | PASS | `test_F4__premature_response` | PASS |
| `F4/release_despite_veto` | FAIL | `test_adapter_F4__release_despite_veto` | PASS | `test_F4__release_despite_veto` | PASS |
| `F4/release_despite_missing_receipt` | FAIL | `test_adapter_F4__release_despite_missing_receipt` | PASS | `test_F4__release_despite_missing_receipt` | PASS |
| `F5/bracket.over` | FAIL | `test_adapter_F5__bracket__over` | PASS | `test_F5__bracket__over` | PASS |
| `F5/bracket.equal` | PASS | `test_adapter_F5__bracket__equal` | PASS | `test_F5__bracket__equal` | PASS |
| `F5/distance.over` | FAIL | `test_adapter_F5__distance__over` | PASS | `test_F5__distance__over` | PASS |
| `F5/distance.equal` | PASS | `test_adapter_F5__distance__equal` | PASS | `test_F5__distance__equal` | PASS |
| `F5/monotonic_regression` | FAIL | `test_adapter_F5__monotonic_regression` | PASS | `test_F5__monotonic_regression` | PASS |
| `F5/arithmetic_overflow` | FAIL | `test_adapter_F5__arithmetic_overflow` | PASS | `test_F5__arithmetic_overflow` | PASS |
| `F5/ack_receipt.eq` | FAIL | `test_adapter_F5__ack_receipt__eq` | PASS | `test_F5__ack_receipt__eq` | PASS |
| `F5/ack_receipt.plus1` | FAIL | `test_adapter_F5__ack_receipt__plus1` | PASS | `test_F5__ack_receipt__plus1` | PASS |
| `F5/ack_check.eq` | FAIL | `test_adapter_F5__ack_check__eq` | PASS | `test_F5__ack_check__eq` | PASS |
| `F5/ack_check.plus1` | FAIL | `test_adapter_F5__ack_check__plus1` | PASS | `test_F5__ack_check__plus1` | PASS |
| `F5/durability.eq` | FAIL | `test_adapter_F5__durability__eq` | PASS | `test_F5__durability__eq` | PASS |
| `F5/durability.plus1` | FAIL | `test_adapter_F5__durability__plus1` | PASS | `test_F5__durability__plus1` | PASS |
| `F5/successful_release.eq` | FAIL | `test_adapter_F5__successful_release__eq` | PASS | `test_F5__successful_release__eq` | PASS |
| `F5/successful_release.plus1` | FAIL | `test_adapter_F5__successful_release__plus1` | PASS | `test_F5__successful_release__plus1` | PASS |
| `F5/shutdown.over` | FAIL | `test_adapter_F5__shutdown__over` | PASS | `test_F5__shutdown__over` | PASS |
| `F5/shutdown.equal` | PASS | `test_adapter_F5__shutdown__equal` | PASS | `test_F5__shutdown__equal` | PASS |
| `F5/slots.over` | FAIL | `test_adapter_F5__slots__over` | PASS | `test_F5__slots__over` | PASS |
| `F5/slots.at_max` | PASS | `test_adapter_F5__slots__at_max` | PASS | `test_F5__slots__at_max` | PASS |
| `F5/aliases.over` | FAIL | `test_adapter_F5__aliases__over` | PASS | `test_F5__aliases__over` | PASS |
| `F5/aliases.at_max` | PASS | `test_adapter_F5__aliases__at_max` | PASS | `test_F5__aliases__at_max` | PASS |
| `F5/components.over` | FAIL | `test_adapter_F5__components__over` | PASS | `test_F5__components__over` | PASS |
| `F5/components.at_max` | PASS | `test_adapter_F5__components__at_max` | PASS | `test_F5__components__at_max` | PASS |
| `F5/argv.over` | FAIL | `test_adapter_F5__argv__over` | PASS | `test_F5__argv__over` | PASS |
| `F5/argv.at_max` | PASS | `test_adapter_F5__argv__at_max` | PASS | `test_F5__argv__at_max` | PASS |
| `F5/packet_bytes.over` | FAIL | `test_adapter_F5__packet_bytes__over` | PASS | `test_F5__packet_bytes__over` | PASS |
| `F5/packet_bytes.at_max` | PASS | `test_adapter_F5__packet_bytes__at_max` | PASS | `test_F5__packet_bytes__at_max` | PASS |
| `F5/row_bytes.over` | FAIL | `test_adapter_F5__row_bytes__over` | PASS | `test_F5__row_bytes__over` | PASS |
| `F5/row_bytes.at_max` | PASS | `test_adapter_F5__row_bytes__at_max` | PASS | `test_F5__row_bytes__at_max` | PASS |
| `F5/journal_bytes.over` | FAIL | `test_adapter_F5__journal_bytes__over` | PASS | `test_F5__journal_bytes__over` | PASS |
| `F5/journal_bytes.at_max` | PASS | `test_adapter_F5__journal_bytes__at_max` | PASS | `test_F5__journal_bytes__at_max` | PASS |
| `F5/release_minus1` | PASS | `test_adapter_F5__release_minus1` | PASS | `test_F5__release_minus1` | PASS |
| `F5/response_recv_at_deadline` | FAIL | `test_adapter_F5__response_recv_at_deadline` | PASS | `test_F5__response_recv_at_deadline` | PASS |
| `F5/final_live_poll_at_deadline` | FAIL | `test_adapter_F5__final_live_poll_at_deadline` | PASS | `test_F5__final_live_poll_at_deadline` | PASS |
| `F6/mutate_row` | FAIL | `test_adapter_F6__mutate_row` | PASS | `test_F6__mutate_row` | PASS |
| `F6/mutate_packet` | FAIL | `test_adapter_F6__mutate_packet` | PASS | `test_F6__mutate_packet` | PASS |
| `F6/mutate_schema` | FAIL | `test_adapter_F6__mutate_schema` | PASS | `test_F6__mutate_schema` | PASS |
| `F6/mutate_predecessor` | FAIL | `test_adapter_F6__mutate_predecessor` | PASS | `test_F6__mutate_predecessor` | PASS |
| `F6/mutate_prefix` | FAIL | `test_adapter_F6__mutate_prefix` | PASS | `test_F6__mutate_prefix` | PASS |
| `F6/mutate_source_identity` | FAIL | `test_adapter_F6__mutate_source_identity` | PASS | `test_F6__mutate_source_identity` | PASS |
| `F6/mutate_seq` | FAIL | `test_adapter_F6__mutate_seq` | PASS | `test_F6__mutate_seq` | PASS |
| `F6/mutate_count` | FAIL | `test_adapter_F6__mutate_count` | PASS | `test_F6__mutate_count` | PASS |
| `F6/mutate_cursor_binding` | FAIL | `test_adapter_F6__mutate_cursor_binding` | PASS | `test_F6__mutate_cursor_binding` | PASS |
| `F6/mutate_seal` | FAIL | `test_adapter_F6__mutate_seal` | PASS | `test_F6__mutate_seal` | PASS |
| `F6/impossible_order` | FAIL | `test_adapter_F6__impossible_order` | PASS | `test_F6__impossible_order` | PASS |
| `F6/false_zero` | FAIL | `test_adapter_F6__false_zero` | PASS | `test_F6__false_zero` | PASS |
| `F6/unauthorized_continuation` | FAIL | `test_adapter_F6__unauthorized_continuation` | PASS | `test_F6__unauthorized_continuation` | PASS |
| `F6/fabricated_cleanup` | FAIL | `test_adapter_F6__fabricated_cleanup` | PASS | `test_F6__fabricated_cleanup` | PASS |
| `F6/false_control_acceptance` | FAIL | `test_adapter_F6__false_control_acceptance` | PASS | `test_F6__false_control_acceptance` | PASS |
| `F6/false_control_cut` | FAIL | `test_adapter_F6__false_control_cut` | PASS | `test_F6__false_control_cut` | PASS |
| `F6/false_control_count` | FAIL | `test_adapter_F6__false_control_count` | PASS | `test_F6__false_control_count` | PASS |
| `F6/mixed_f2_then_b2` | FAIL | `test_adapter_F6__mixed_f2_then_b2` | PASS | `test_F6__mixed_f2_then_b2` | PASS |
| `F6/mixed_b2_then_f2` | FAIL | `test_adapter_F6__mixed_b2_then_f2` | PASS | `test_F6__mixed_b2_then_f2` | PASS |
| `F6/source_chunk_overlap` | FAIL | `test_adapter_F6__source_chunk_overlap` | PASS | `test_F6__source_chunk_overlap` | PASS |
| `F6/source_row_wrong_variant` | FAIL | `test_adapter_F6__source_row_wrong_variant` | PASS | `test_F6__source_row_wrong_variant` | PASS |
| `F6/source_chunk_label_shared` | FAIL | `test_adapter_F6__source_chunk_label_shared` | PASS | `test_F6__source_chunk_label_shared` | PASS |

### R1 ordinal expansion

The following 223 names are in the installed shared baseline in unsigned ASCII order. Each ordinal contributes an expected-side and an actual-side omission.

| Ordinal | Stage | Item |
|---:|---|---|
| 0 | `authority` | `actor` |
| 1 | `authority` | `authority_anchor` |
| 2 | `authority` | `date` |
| 3 | `authority` | `scope` |
| 4 | `build` | `compiler` |
| 5 | `build` | `fixture_manifest_sha256` |
| 6 | `build` | `fixture_readiness_sha256` |
| 7 | `build` | `readelf` |
| 8 | `controls` | `bytes` |
| 9 | `controls` | `date` |
| 10 | `controls` | `decision` |
| 11 | `controls` | `original` |
| 12 | `controls` | `sha256` |
| 13 | `design` | `bytes` |
| 14 | `design` | `sha256` |
| 15 | `design_review` | `bytes` |
| 16 | `design_review` | `date` |
| 17 | `design_review` | `decision` |
| 18 | `design_review` | `sha256` |
| 19 | `elf` | `holder.bytes` |
| 20 | `elf` | `holder.entry` |
| 21 | `elf` | `holder.interp` |
| 22 | `elf` | `holder.machine` |
| 23 | `elf` | `holder.pie` |
| 24 | `elf` | `holder.segments` |
| 25 | `elf` | `holder.sha256` |
| 26 | `elf` | `holder.type` |
| 27 | `elf` | `launcher.bytes` |
| 28 | `elf` | `launcher.entry` |
| 29 | `elf` | `launcher.interp` |
| 30 | `elf` | `launcher.machine` |
| 31 | `elf` | `launcher.pie` |
| 32 | `elf` | `launcher.segments` |
| 33 | `elf` | `launcher.sha256` |
| 34 | `elf` | `launcher.type` |
| 35 | `elf` | `reader.bytes` |
| 36 | `elf` | `reader.entry` |
| 37 | `elf` | `reader.interp` |
| 38 | `elf` | `reader.machine` |
| 39 | `elf` | `reader.pie` |
| 40 | `elf` | `reader.segments` |
| 41 | `elf` | `reader.sha256` |
| 42 | `elf` | `reader.type` |
| 43 | `elf` | `subject.bytes` |
| 44 | `elf` | `subject.entry` |
| 45 | `elf` | `subject.interp` |
| 46 | `elf` | `subject.machine` |
| 47 | `elf` | `subject.pie` |
| 48 | `elf` | `subject.segments` |
| 49 | `elf` | `subject.sha256` |
| 50 | `elf` | `subject.type` |
| 51 | `fixture` | `bytes` |
| 52 | `fixture` | `sha256` |
| 53 | `implementation_review` | `bytes` |
| 54 | `implementation_review` | `date` |
| 55 | `implementation_review` | `decision` |
| 56 | `implementation_review` | `sha256` |
| 57 | `literals` | `launcher.exec_path.address` |
| 58 | `literals` | `launcher.exec_path.hex` |
| 59 | `literals` | `launcher.exec_path.length` |
| 60 | `literals` | `launcher.exec_path.offset` |
| 61 | `literals` | `launcher.subject_argv.address` |
| 62 | `literals` | `launcher.subject_argv.hex` |
| 63 | `literals` | `launcher.subject_argv.length` |
| 64 | `literals` | `launcher.subject_argv.offset` |
| 65 | `literals` | `launcher.subject_name.address` |
| 66 | `literals` | `launcher.subject_name.hex` |
| 67 | `literals` | `launcher.subject_name.length` |
| 68 | `literals` | `launcher.subject_name.offset` |
| 69 | `literals` | `subject.fixture_path.address` |
| 70 | `literals` | `subject.fixture_path.hex` |
| 71 | `literals` | `subject.fixture_path.length` |
| 72 | `literals` | `subject.fixture_path.offset` |
| 73 | `literals` | `subject.sleep_interval.address` |
| 74 | `literals` | `subject.sleep_interval.hex` |
| 75 | `literals` | `subject.sleep_interval.length` |
| 76 | `literals` | `subject.sleep_interval.offset` |
| 77 | `prepare` | `bytes` |
| 78 | `prepare` | `date` |
| 79 | `prepare` | `decision` |
| 80 | `prepare` | `sha256` |
| 81 | `recipe` | `holder.0` |
| 82 | `recipe` | `holder.1` |
| 83 | `recipe` | `holder.10` |
| 84 | `recipe` | `holder.11` |
| 85 | `recipe` | `holder.12` |
| 86 | `recipe` | `holder.13` |
| 87 | `recipe` | `holder.14` |
| 88 | `recipe` | `holder.15` |
| 89 | `recipe` | `holder.16` |
| 90 | `recipe` | `holder.17` |
| 91 | `recipe` | `holder.18` |
| 92 | `recipe` | `holder.2` |
| 93 | `recipe` | `holder.3` |
| 94 | `recipe` | `holder.4` |
| 95 | `recipe` | `holder.5` |
| 96 | `recipe` | `holder.6` |
| 97 | `recipe` | `holder.7` |
| 98 | `recipe` | `holder.8` |
| 99 | `recipe` | `holder.9` |
| 100 | `recipe` | `launcher.0` |
| 101 | `recipe` | `launcher.1` |
| 102 | `recipe` | `launcher.10` |
| 103 | `recipe` | `launcher.11` |
| 104 | `recipe` | `launcher.12` |
| 105 | `recipe` | `launcher.13` |
| 106 | `recipe` | `launcher.14` |
| 107 | `recipe` | `launcher.15` |
| 108 | `recipe` | `launcher.16` |
| 109 | `recipe` | `launcher.17` |
| 110 | `recipe` | `launcher.18` |
| 111 | `recipe` | `launcher.2` |
| 112 | `recipe` | `launcher.3` |
| 113 | `recipe` | `launcher.4` |
| 114 | `recipe` | `launcher.5` |
| 115 | `recipe` | `launcher.6` |
| 116 | `recipe` | `launcher.7` |
| 117 | `recipe` | `launcher.8` |
| 118 | `recipe` | `launcher.9` |
| 119 | `recipe` | `reader.0` |
| 120 | `recipe` | `reader.1` |
| 121 | `recipe` | `reader.10` |
| 122 | `recipe` | `reader.11` |
| 123 | `recipe` | `reader.12` |
| 124 | `recipe` | `reader.13` |
| 125 | `recipe` | `reader.14` |
| 126 | `recipe` | `reader.15` |
| 127 | `recipe` | `reader.16` |
| 128 | `recipe` | `reader.17` |
| 129 | `recipe` | `reader.18` |
| 130 | `recipe` | `reader.2` |
| 131 | `recipe` | `reader.3` |
| 132 | `recipe` | `reader.4` |
| 133 | `recipe` | `reader.5` |
| 134 | `recipe` | `reader.6` |
| 135 | `recipe` | `reader.7` |
| 136 | `recipe` | `reader.8` |
| 137 | `recipe` | `reader.9` |
| 138 | `recipe` | `subject.0` |
| 139 | `recipe` | `subject.1` |
| 140 | `recipe` | `subject.10` |
| 141 | `recipe` | `subject.11` |
| 142 | `recipe` | `subject.12` |
| 143 | `recipe` | `subject.13` |
| 144 | `recipe` | `subject.14` |
| 145 | `recipe` | `subject.15` |
| 146 | `recipe` | `subject.16` |
| 147 | `recipe` | `subject.17` |
| 148 | `recipe` | `subject.18` |
| 149 | `recipe` | `subject.2` |
| 150 | `recipe` | `subject.3` |
| 151 | `recipe` | `subject.4` |
| 152 | `recipe` | `subject.5` |
| 153 | `recipe` | `subject.6` |
| 154 | `recipe` | `subject.7` |
| 155 | `recipe` | `subject.8` |
| 156 | `recipe` | `subject.9` |
| 157 | `rubric` | `D-1` |
| 158 | `rubric` | `D-10` |
| 159 | `rubric` | `D-2` |
| 160 | `rubric` | `D-3` |
| 161 | `rubric` | `D-4` |
| 162 | `rubric` | `D-5` |
| 163 | `rubric` | `D-6` |
| 164 | `rubric` | `D-7` |
| 165 | `rubric` | `D-8` |
| 166 | `rubric` | `D-9` |
| 167 | `sites` | `launcher.launcher_cloexec.address` |
| 168 | `sites` | `launcher.launcher_cloexec.hex` |
| 169 | `sites` | `launcher.launcher_cloexec.ip` |
| 170 | `sites` | `launcher.launcher_cloexec.offset` |
| 171 | `sites` | `launcher.launcher_clone.address` |
| 172 | `sites` | `launcher.launcher_clone.hex` |
| 173 | `sites` | `launcher.launcher_clone.ip` |
| 174 | `sites` | `launcher.launcher_clone.offset` |
| 175 | `sites` | `launcher.launcher_exec.address` |
| 176 | `sites` | `launcher.launcher_exec.hex` |
| 177 | `sites` | `launcher.launcher_exec.ip` |
| 178 | `sites` | `launcher.launcher_exec.offset` |
| 179 | `sites` | `launcher.launcher_exit.address` |
| 180 | `sites` | `launcher.launcher_exit.hex` |
| 181 | `sites` | `launcher.launcher_exit.ip` |
| 182 | `sites` | `launcher.launcher_exit.offset` |
| 183 | `sites` | `launcher.launcher_gate_close.address` |
| 184 | `sites` | `launcher.launcher_gate_close.hex` |
| 185 | `sites` | `launcher.launcher_gate_close.ip` |
| 186 | `sites` | `launcher.launcher_gate_close.offset` |
| 187 | `sites` | `launcher.launcher_gate_read.address` |
| 188 | `sites` | `launcher.launcher_gate_read.hex` |
| 189 | `sites` | `launcher.launcher_gate_read.ip` |
| 190 | `sites` | `launcher.launcher_gate_read.offset` |
| 191 | `sites` | `subject.subject_close.address` |
| 192 | `sites` | `subject.subject_close.hex` |
| 193 | `sites` | `subject.subject_close.ip` |
| 194 | `sites` | `subject.subject_close.offset` |
| 195 | `sites` | `subject.subject_exit.address` |
| 196 | `sites` | `subject.subject_exit.hex` |
| 197 | `sites` | `subject.subject_exit.ip` |
| 198 | `sites` | `subject.subject_exit.offset` |
| 199 | `sites` | `subject.subject_openat.address` |
| 200 | `sites` | `subject.subject_openat.hex` |
| 201 | `sites` | `subject.subject_openat.ip` |
| 202 | `sites` | `subject.subject_openat.offset` |
| 203 | `sites` | `subject.subject_sleep.address` |
| 204 | `sites` | `subject.subject_sleep.hex` |
| 205 | `sites` | `subject.subject_sleep.ip` |
| 206 | `sites` | `subject.subject_sleep.offset` |
| 207 | `sources` | `holder.c.bytes` |
| 208 | `sources` | `holder.c.sha256` |
| 209 | `sources` | `launcher.c.bytes` |
| 210 | `sources` | `launcher.c.sha256` |
| 211 | `sources` | `parent.py.bytes` |
| 212 | `sources` | `parent.py.sha256` |
| 213 | `sources` | `reader.c.bytes` |
| 214 | `sources` | `reader.c.sha256` |
| 215 | `sources` | `subject.c.bytes` |
| 216 | `sources` | `subject.c.sha256` |
| 217 | `tools` | `gcc.bytes` |
| 218 | `tools` | `gcc.sha256` |
| 219 | `tools` | `python3.bytes` |
| 220 | `tools` | `python3.sha256` |
| 221 | `tools` | `readelf.bytes` |
| 222 | `tools` | `readelf.sha256` |

## Driver and verifier

The reviewed source still uses the exclusive claim, staged writer close, fixed launch, retained barrier schedule and independent final verifier. The five added individual tests cover disarm publication between entry and adoption, per-source shutdown counts, loss ordering from retained operands, a late shutdown with a sealed synthetic handoff, and the installed controls copy. The existing two-owner R2 test now injects an unreferenced duplicate departure row.

| Change | Source in parent.py | Rubric and retained evidence |
|---|---|---|
| Owner census after close | `OwnerClose.finish` 3516, `record_post_close` 3422, comparison 3439 | R2. Round eight compared full lists at the parked close barrier. Ruling 7 subsequently required validating the owner’s complete list and subtracting its three identified enumeration descriptors before comparing the residual slots. A disagreement retains both operands in the refusal. Verifier line 1633 assigns that violation to R2. |
| Unique departure | `close_barrier` 622, multiplicity comparison 687 | R2. Scan the original index for the same session, writer, actor, barrier and driver target, including partial inventory projections. Compare the resulting full references with the selected reference. |
| Deadline and custody | `driver_shutdown` 4456, `finalize_driver` 4694, `seal_partial_close` 4662, verifier 1621 | R2/R8. The shutdown row carries the measured completion bound and on-time or late cut. Round eight derived its deadline from the claim. Ruling 10 subsequently placed the unscored bootstrap timeout at claim-open + 10 s and the scored run deadline at the reader checkpoint origin + 10 s. Finalization writes and seals custody before returning the deadline disposition. A separate post-seal bound is printed and used for the process exit. |
| Takeover and refusal accounting | `Takeover.acquire` 3942, registered adoption 4025, newly bound adoption 4505, `sourced_counts` 3963, `disarm_trial` 4599 | R6/R8. Reopen same-session originals at entry and at actual adoption. Carry the earliest observed absolute cutoff and reference its source. Preserve verified prefixes on a torn suffix. Report sourced positives, any independently covered zero, and unknown intervals. |
| Original unavailable | `CleanupJournal`, `seal_partial_close` 4662, `report_prelaunch_shutdown` 4773 | R2/R8. Once a claim is held, retain available final-custody evidence on refusal. A pre-launch or competing caller without a writable original reports its shutdown outside the original. |

The `ack_listening` cut continues to use the holder frame and generic census. The frozen owner enumeration opens per-process procfs directories, enumerates their fds and closes them before the parked frame reaches the driver (`holder.c:645,686,3429,3830,3894`). Under the round-eight comparator these transient slots could cause a mismatch. Ruling 7 accounts for the identified enumeration slots before cross-observer comparison. This finding comes from source inspection. The round-eight run supplied no measured R2 value.

## Design choices for implementation review

| Decision | Source |
|---|---|
| Fixed argv and empty environment, driver custody 9 excluded from both principals. Holder gets 6, 10–13. Reader gets 3–6, 10 and 11. Child stages colliding sources before replacing targets. | v7:11,24,26–31,129. Round five program contract. |
| Helper reads `0xa5` on fd 3 before clone, fd 4 carries the subject image, fd 5 carries the launcher image. Subject error exits 1, 2 and 3 identify open, sleep and close. | v7:24,26–31,180. |
| Frozen native sites and `_start`, fixed ACK basename, bounded native reads and one canonical entrance per `PIPE_BUF` write. The C implementations bound proc reads at 8192, directory batches at 1024, original reads at 4096, literal comparisons at 256, nesting at 64 and textual refs at 512. | v7:24,36,45,54,62,68–96,98,114,129–131,143–147,164. Rounds five and six. |
| Freeze partial native operands and staged consumed waits. Preserve origin samples through deferred append and poison an ambiguous original write. | v7:30,35–37,62,66–70,98,104,117,126–127,174,176,183–186. |
| Freeze five fixture directory identities, two public nonce fields and fixed principal names. Use the prepare digest and design-review digest rows for the manifest and rubric refs. | v7:11,26–28,45,96,102,112,144,268,282–284. |
| Rebuild four in-place ELFs at 0700 with one full recipe each. Exclusively create every replacement. Serialize prepare against manifest rechecks. Carry cross-stage mount IDs as observations. | Parent round-seven build and mount rulings, v7:112,259,282–284. |
| Read externally issued implementation-review length and digest from the two public parent variables, then compare independent on-disk observations. The variable names are an implementation choice. | v7:268,282–285,296. |
| Derive the pair set once from the installed, sorted inventory, with one R1 name per recipe word and one omission on each side. | v7:112,219–239,283–285,304 and the round-eight parent ruling. |
| Retain each frame until that role receives a byte. Release holder then reader with no poll between writes at the two shared handoffs. | v7:129–131,143–164. Round-five choreography. |
| Follow the owner’s full `pre_inventory_ref` through `pre_close` and `writer_close`. Select driver departure by reference, birth and endpoint. Bind helper and subject exits separately and use acquisition order for clocks. | v7:62,98,129–139,174–188,298,302–303. Round-six close contract. |
| Apply ruling 10’s unscored claim-open bootstrap timeout and the scored reader-checkpoint run bound, then carry the earliest applicable absolute disarm cutoff. Keep custody in the same anonymous fd across both child jobs and print both statuses. | v7:129–133,160–164,180–186,316–333. |
| Exercise five owner-override injections through the final Python verifier. Outer R9 rows remain the frozen §8 pairs. | v7:219,239,304. Parent IMPL ruling. |
| Apply ruling 7 at writer close. Verify the owner list, count and digest, remove the three identified enumeration slots, then compare the residual list with the driver census. Resolve departure uniqueness over the entire bound original. | v7:114,129–139,297. |
| Preserve a completed release and its timing when loss ordering is ambiguous. Keep the failed-call count, native errno, still-spent marker and each proved close result separately. | v7:160–170,188,196–208. |
| Reopen the one-use marker on replay. For F6 mixed and false reports preserve the component outcomes and replayed counts independently. | v7:195–209,239–243,304. |
| Use the inclusive normal shutdown bound and the strict release bound. Keep the normal shutdown row before final close and carry the separate post-seal completion check in the exit status. Preserve partial handoff bytes on a finalization fault. | v7:129–137,160–164,205–208,303. |
| Refresh validated prefixes at actual adoption and journal the inherited deadline with its cause reference. Retain per-counter source, interval and references. Use a diagnostic shutdown when no command writer is available. | v7:174–188,284–286,303. |

## Parent measurement procedure

This is the §10 procedure for a future accepted build. The controls original is closed. Dated implementation acceptance is pending. The parent obtains `D3A_REVIEW_BYTES` and `D3A_REVIEW_SHA256` from the issuer of the acceptance. Both are public operands. The wrapper retains a single job object and the same open fd 9 through both child completions. It reports an indeterminate measurement wait as `unknown`. This procedure was not executed in round eight.

```sh
cd /home/cosmo/worktrees/foundry-w3-integration || exit 1
umask 077
D3A=/home/cosmo/foundry/.hermes/evidence/plan-review-20261129/b4-w3-d3a-fixture
: "${D3A_REVIEW_BYTES:?issued implementation-review length required}"
: "${D3A_REVIEW_SHA256:?issued implementation-review digest required}"
export D3A_REVIEW_BYTES D3A_REVIEW_SHA256
/usr/bin/python3 -I -B - "$D3A" <<'PY'
import os
import signal
import subprocess
import sys

signal.signal(signal.SIGCHLD, signal.SIG_DFL)
root = sys.argv[1]
fd = os.memfd_create('b4-d3a-final', os.MFD_ALLOW_SEALING | os.MFD_CLOEXEC)
if fd != 9:
    os.dup2(fd, 9, inheritable=False)
    os.close(fd)

def collect(job):
    while True:
        try:
            status = job.wait()
            return status if status >= 0 else 128 - status
        except (InterruptedError, KeyboardInterrupt):
            continue

cmd = ['/usr/bin/python3', '-I', '-B', 'scripts/b4/d3a/parent.py']
measurement = subprocess.Popen([*cmd, 'measure-once', root], pass_fds=(9,), stdin=subprocess.DEVNULL)
try:
    m_rc = collect(measurement)
except OSError:
    print('measurement_exit=unknown', flush=True)
    raise
verifier = subprocess.Popen([*cmd, 'verify', root], pass_fds=(9,))
v_rc = collect(verifier)
os.close(9)
print(f'measurement_exit={m_rc}\nverifier_exit={v_rc}')
sys.exit(v_rc if v_rc != 0 else m_rc)
PY
```

## Outstanding at the close of round eight

Dated implementation review remains outstanding. The `ack_listening` observation, transient descriptor discrepancy at `writer_close`, and frozen native refusal-provenance limitations identified at round-six H2194–2197 and H6134–6152 remain review items. A green control result establishes the comparator outcome on its synthetic operands. Some cases exercise field or syscall projections, and the suite does not establish full C-journal provenance for every effect or cleanup operation. Loss, teardown, terminal/reap and launch behavior on a real subject remain unmeasured. If a command writer is unavailable, cleanup diagnostics are outside the original. The exact post-seal time is available only after the original closes.

`J/run` is absent. Measurement NOT-RUN.

## Round nine C implementation

Measurement **NOT-RUN**. The changes are in `scripts/b4/d3a/reader.c` (R) and `scripts/b4/d3a/holder.c` (H). The reader includes the shared C code from the holder. References below use round-nine source lines unless marked “before”. The build pins and control outcomes above describe round eight.

### Findings and C record contracts

| Finding | Before → after | Design | Record or comparison |
|---|---|---|---|
| MUST-1 | R273,1503–1513 → R274–286,1540–1554,2209 | 45,112,114 | `start.data.leaf_mount={comparison:"observed_not_compared_across_stages",prepare,run}`. Cross-stage operands are original byte count, SHA-256, dev, ino, mode and mtime seconds/nanoseconds. The reader also checks current fixture ownership, permissions, file type and link count. R928 compares the open-return slot to the measured run mount. R940 and R977 compare the full slot at both sleep stops and held close. R294–307 and R2645–2652 check the retained and separately reopened name against the run pin on shutdown. Once the hash is available, refusal known fields also carry both mount IDs and their comparison rule at H4796. |
| MUST-3 | R2219–2252, H5839–5882 → R2267–2305, H6198–6255 | 28,113,182,201 | Reader first publishes `handle{birth,observer,open_call,pidfd_number,poll_call,proc_after,proc_before,role:"helper"}`. Both proc projections are `{birth,exe,mntns_ino,pidns_ino,ppid,slots}`. Its `helper_gated.operands={blocked_fd,handle_ref,helper,observed,syscall_nr}` carries the same complete helper tuple. Holder checks the native fork return, reader row and local pipe identity. Its own single pidfd open and live before/after observations produce a separate holder handle row. `awaiting_checkpoint.operands={pidfd_number,recheck_ref,registration:{exe_dev,exe_ino,mntns_ino,pid,pidns_ino,pipe,ppid,start_ticks}}`. The pipe is the complete read-end Slot. The recheck Ref selects the holder's original handle row. |
| MUST-4 | H2298,4849,5948–5973 → H2497,5193,6327–6350,6567–6576 | 126,131,168–170,174,303 | Holder's scheduled wait adds `scheduled_exit` to `terminal{identity_ref,role,scheduled_exit,si_code,si_pid,si_status,wait_owner,waitid_call}` and `reap{raw_status,role,scheduled_exit,terminal_ref,wait_owner,waitpid_call}`. The boolean records observed success under the scheduled wait. A zero orderly reader exit contributes no loss. Actual loss emits `peer_loss{detected,last_live,ordering,release_begin,release_end,role}`. The reader records a successful post-release peer poll's lower bound at R1315. A reader-authored release row bounds reader death independently of its return word. |
| MUST-5 | R1583–1588,1957–1963, H3041 → R1624–1630,2004,2291, H3245–3349 | 98,174,302 | Helper `exit_event{stop,stop_ns}`, `terminal{identity_ref,role,si_code,si_pid,si_status,wait_owner,waitid_call}` and `reap{raw_status,role,terminal_ref,wait_owner,waitpid_call}` carry `boot=journal.boot,subject=registered helper Birth,tid=helper PID,task_seq=next helper sequence`. The helper's terminal/reap appends share the control cursor while preserving the enrolled subject's sequence. |
| MUST-7 | H2192–2197,3922–3924,3954–3959,4619–4630,6146–6152, R1091–1096 → H437,2336,4178–4268,4943,5113–5135,6509–6518, R1100–1129 | 35–37,127,181,183 | A mismatch produces `violation{actual,class,cut,errno,expected,known_fields,last_cursor,last_good,native_rc,operation,predicate,source,unknown_from_ns,unknown_through_ns}`. An absent operand uses `missing` with the same keys. Independent auth/clone predicates retain distinct rows and the same last-good prefix. The cause selects an observed contradiction first. Parsed stat/status comparisons carry the read byte count, including when other predicates are missing. Adoption records the read result separately from parse success. Before either local writer exists, a measured build contradiction is delivered as `{data:<violation data>,domain:"b4.d3a.fixture.v3",kind:"violation",schema_version:1}` on the checked barrier output. Its local `last_good` is null, cursor zero, source `build_input`, with object and source line in known fields. Hash failure retains both complete digest strings for image digest inequality. |
| MUST-2-C | H689–701,3155,3898,5243 → H707–819,1381,3389,4104,4147,4515,5600 | 114,127,129 | Each `parked` frame carries the complete sorted `self_inventory` plus `enum_call={enumerators:[proc_PID,fd,fdinfo]}`. At pre-close, `writer_inventory.data.enum_call` is the original Call with the additional `enumerators` field. The startup scan survives in `setup(rt_sigaction).data.startup_inventory={enum_call:{enumerators},slots}`. Each enumerator is `[number,access_mode,dev,ino,mnt_id,open_begin_ns,open_end_delta_ns,close_begin_delta_ns,close_end_delta_ns]`. All three deltas are relative to that descriptor's own monotonic open begin. The mode and directory identity come from its exact enumerated Slot. The three native closes complete before delivery. |
| SHOULD-1-C | H182–184 → H230 | 24,27 and the four frozen build recipes | All four images link freestanding. Both principals enter their C main through the shared assembly entry stub. This correction emits no row. |

### Holder choreography and rulings 7–10

| Reader park | Holder park | Required order and entrance evidence |
|---|---|---|
| `pre_helper_create` | `writer_open` | Driver releases reader to create the gated helper. Holder stays parked. |
| `writer_open` | `writer_open` | Reader has created the helper before opening its journal and endpoint. Driver releases reader to publish the staged creation, gate-read and full handle observations. |
| `helper_gated` | `writer_open` | Reader retains the empty gate. Driver opens its own helper pidfd, checks the complete tuple across the open and appends its handle row. Release holder only. |
| `helper_gated` | `awaiting_checkpoint` | Holder has checked the fork PID, reader registration and gate read end, opened its own helper pidfd once, checked the tuple again and emitted its handle row. Its frame carries the local pidfd, registration and recheck Ref. Release reader only. |
| `helper_stopped` | `awaiting_checkpoint` | Reader has seized/interrupted the helper, classified the stop and fsynced its checkpoint. The frame carries `{checkpoint_ref,registration}`. Release holder only. |
| `helper_stopped` | `pre_gate_permit` | Holder has resolved the checkpoint and syncs, checked the driver's original handle row, sampled its own live pidfd binding again and compared both custody inventories. Entrance operands are `{checkpoint_ref,driver_handle_ref,pidfd_number,reader_handle_ref}`. After release it polls the retained handles before the single permit write and close. |
| `pre_close`, then `writer_close` | `pre_release` | Reader keeps the complete self scans and identified enumerators at each cut. After driver-observed close and reader exit, releasing the holder enables scheduled terminal/reap accounting. The holder then services its own pre-close and writer-close parks. |

Ruling 7 uses the same scanner in both roles. Ruling 8 is enforced by the ordering at R2298, R2321, H6230, H6246 and H5899 together with the required driver schedule. Ruling 9 uses the scheduled-wait marker at H6327 and the actual-loss branch at H6567. Ruling 10 leaves the C wait ABI intact. A pre-checkpoint park with no local cutoff reaches H4012 and the barrier read at H4122. The driver's unscored bootstrap cutoff is claim-open + 10 s. Closing the barrier write ends supplies EOF to the parked roles and enters refusal handling. Existing local poll limits where already set remain in force. There is no new argument or environment field.

### Scratch build

Both final commands exited zero with zero warnings. GCC was Ubuntu 15.2.0-4ubuntu4 15.2.0. The final links and all their compiler intermediates used the stated scratch directory. A preliminary invocation inherited the workspace compiler temp setting and used an intermediate object outside `/tmp`. GCC removed the reported object. This was a deviation from the scratch-only instruction.

```bash
scratch=/tmp/d3a-round9.gbu9uA8h
for role in reader holder; do
    TMPDIR="$scratch" /usr/bin/gcc -std=gnu11 -O2 -Wall -Wextra -Werror -fno-pie -no-pie -static -fno-stack-protector -fcf-protection=none -Wl,--build-id=none -Wl,-z,noexecstack -ffreestanding -nostdlib -Wl,-e,_start "scripts/b4/d3a/$role.c" -o "$scratch/$role"
done
readelf -hW -lW -dW "$scratch/reader" "$scratch/holder"
size "$scratch/reader" "$scratch/holder"
sha256sum "$scratch/reader" "$scratch/holder" scripts/b4/d3a/{reader,holder}.c
wc -lc scripts/b4/d3a/{reader,holder}.c
```

| Role | Source lines / bytes | Source SHA-256 | ELF entry / file bytes | ELF SHA-256 |
|---|---|---|---|---|
| Reader | 2665 / 132321 | `359a7e09387a0564d9ab5d65ef3fe672b79463e34adfd0bf64b133884fd2575a` | `0x404dc0` / 348848 | `65db648f515082272fa196ad6d011ec62905653e74c0247752b0fd227069133b` |
| Holder | 6649 / 289602 | `e206adb9ed0e83f86b8d703af5085b11c689dfa656e6aa57e816b847f2f44540` | `0x404e80` / 290888 | `e1f60f9e030b7afe7f3819d2c4a24c3fb55cb74a0c2417fb5ae6eb4ce102201c` |

Both are ELF64 AMD64 ET_EXEC. Each has four LOAD headers, an RW GNU_STACK, no PT_INTERP, no PT_DYNAMIC and no dynamic section. GNU size text/data/bss were 326246/4/5335760 bytes for reader and 250808/22228/6337456 for holder.

### Parent.py changes required next round

- `BARRIER_CUTS`, `service_barriers`, `ParkObservations.__call__` and `ParkObservations.checkpoint` must implement the sequence above. Move the one driver `helper_handle` call to `helper_gated`, verify the reader handle there, resolve the holder's `recheck_ref` at `awaiting_checkpoint`, then verify the reader checkpoint at `helper_stopped`. Keep the holder at `writer_open` through reader creation and publication. Account for the reader writer being open at `helper_gated`.
- `read_parked`, `check_payload` and the inventory Call checks must accept and validate the exact extensions above. `OwnerClose.__init__` must bind the pre-close frame and original, including their enumerators. `OwnerClose.finish`, `record_post_close` and the independent comparison in `verify_original_bytes` must validate the three distinct enumerators against their exact slots and bracket order, subtract those three from the owner's scan, then compare the residual to the independent census. Retain both operands on FAIL.
- `BarrierPipes.receive` and `read_parked` must recognize a pre-writer violation, preserve its operands and record it against the driver's last-good prefix before disarming. `BarrierPipes.remaining` and `reviewed_trial` must supervise every bootstrap wait with the claim-open cutoff and close the barrier writers on failure.
- `compare_stage_file` must apply stable-field selection independently of mount equality. `check_payload` and `verify_original_bytes` must accept the reader's leaf-mount observation, scheduled-wait booleans, startup inventory and registered task envelopes. `registered_exit` can use its existing boot/PID/start-ticks join. Retain the per-predicate outcomes, give FAIL precedence and distinguish the scheduled reader exit from a loss increment.

### Refusal-path evidence map

| Cut / new refusal path | Evidence and static disposition |
|---|---|
| §3:45, pin or shutdown recheck | R274–307, R1540–1557, R2645–2654. Stable inequality or a within-run mount change is FAIL with compared operands. A failed open/read is BLOCKED. Prepare/run mount inequality alone is observational. |
| §2:35–37, manifest mode or image mode/digest | H4178–4268. A pre-writer violation carries predicate, source line, object, actual and expected, plus native rc when applicable. There is no local original to name at this cut. The surviving driver must retain the frame. |
| §5:114, enumerator acquisition | H707, H784, H3389, H4147. An unavailable directory, clock, Slot read or close prevents a complete entrance. BLOCKED with the available native fault where a writer exists. |
| §5:114, enumerator membership | H805. A completed sorted list missing the opened number contradicts membership. FAIL with that number and the absent-slot sentinel. |
| §5:114, access or type | H815. A differing access mode or non-directory target is FAIL with the observed mode operand. |
| §5:114, clock order | H733. A completed open/close bracket with regressing monotonic endpoints is FAIL with the offending pair. |
| §2:28, reader publication and live registration | R2286–2298, H6198–6247. Missing reader originals, calls or live pidfd block registration. A conflicting fork PID, namespace, image, pipe, fd table or registration is FAIL with the differing operands. No permit at this cut. |
| §2:28, checkpoint release and own recheck | H6246–6255, H5864–5909. Missing checkpoint, sync, driver registration or live handle blocks permit. A contradictory tuple, original or custody comparison is FAIL. |
| §6:143–144, peer identity | H206, H2336–2392, H5113–5135. Separate socket identity, stat-before/after, status and liveness predicates. Mismatch rows carry expected/actual and attributable read length or getsockopt result. Failed acquisition remains missing. FAIL precedes BLOCKED. |
| §6:168, loss before release | R2612, H5193, H6567. Detection no later than call begin, or covered absence of a call through detection, gives before_release. Original loss evidence, disarm and cleanup survive. A proved release despite a known veto is a separate FAIL. |
| §6:169, loss after release | R1315, H5193, H6567. A last-live bound at or after release completion gives after_release. A verified reader-authored resume can establish that bound for reader death. Native success and measured timing retain their own dispositions. |
| §6:170, overlapping or unknown order | H5193, H6090–6118. Intersecting bounded loss/call intervals give overlap. Insufficient endpoints give unknown unless one side is independently proved. Missing order is BLOCKED. |
| §7:174, scheduled or abnormal reader terminal | H3261, H6327–6348. A scheduled zero exit has terminal and reap facts. A contradictory terminal/reap status is FAIL. Loss of required coverage gets its independently classified loss interval. |
| §7:180, possible helper without a surviving handle | H6402, H3451. Abandon the empty gate, account for the reader, inspect adopted children. Unknown creation/terminal remains BLOCKED. |
| §7:181, adopted child identity | H3451, H5654, H6509–6518. Preserve the proc read byte count or negative native error even if the projection fails to parse. A contradictory PID/ticks check carries its read interval and is FAIL. A missing read or terminal suffix is BLOCKED. |
| §7:182, registered helper, before or after seizure | H6230–6247, R1674, R2004, H3267. Retain pidfd and empty-gate fallback until permit. Account for kill, classified exit event, terminal and reap separately under the registered birth when available. Missing suffix is BLOCKED. |
| §7:183, partial join and contradictory clone return | R1100–1129, R2413, R2470. An error flag, duplicate, impossible PID or disagreement with a known wait/fork operand produces violation. A missing creator event independently produces missing. No comparison to an unobserved child PID. Preserve the pending cursor and actual return. |
| §7:184, holder or ACK channel lost | R1674, R2612, H5193. Reader disarms and drains its own children. A positive peer/channel loss produces peer_loss. An unavailable observation alone carries its missing operand. |
| §7:185, reader or both principals lost | H6402, H6567. Holder reconciles the cutoff, accounts for reader and adoptees, and records the one loss classification from all available endpoints. Driver-only takeover is Python work. |
| §7:186, cleanup expiry | H5239, H5385. Retain per-child outstanding stop, pidfd, signal, read, inspect and reap evidence. Missing suffix is BLOCKED. A measured wrong identity or status remains independently FAIL. |
| §7:188, unknown counts | H5385. Counts retain proved references and bounds. Release, close and exit counts need their own evidence. |
| §5:129–131, close/departure | H3657, H3668, H4104, H5600. The owner supplies full pre/post scans and enumerator metadata. EOF is a missing release. A returned wrong release byte is a violation. Residual comparison and post-close publication belong to the driver. |

I wrote nothing under J. No d3a ELF was executed. No measurement, prepare, verify or controls invocation, fixture process, ptrace, network listener or commit occurred. `J/run` was absent. Measurement **NOT-RUN**.

### Round-nine invalid() audit

Every literal invocation in the final sources is listed once. Shared code is counted under holder.c. The macro definition is excluded. FAIL denotes an observed contradiction. BLOCKED denotes an unavailable operand or operation. Both covers alternative arms or propagated failures. Setup denotes a pre-writer refusal. The disposition of a common helper describes its guard. Availability of a local original still depends on the caller’s lifetime cut. The refusal map above includes paths that use a typed comparator or diagnostic directly.

| File | FAIL | BLOCKED | Both | Setup | Total |
|---|---:|---:|---:|---:|---:|
| holder.c | 87 | 6 | 41 | 27 | 161 |
| reader.c | 47 | 6 | 17 | 5 | 75 |

| Site | Function | Class | Guard or operands |
|---|---|---|---|
| [holder.c:173](../../../../scripts/b4/d3a/holder.c#L173) | `measured_native` | FAIL | Origin comparison plus supplied native result. <code>fault.returned = true; return invalid(EPROTO);</code> |
| [holder.c:313](../../../../scripts/b4/d3a/holder.c#L313) | `clock_word` | FAIL | Completed clock_gettime versus timespec/arithmetic limits, rc zero. <code>fault.native_rc = 0; return invalid(EOVERFLOW);</code> |
| [holder.c:331](../../../../scripts/b4/d3a/holder.c#L331) | `take_clock` | FAIL | <code>if (OUTSIDE("F5",sample_seq,==,UINT64_MAX)) return invalid(EOVERFLOW);</code> |
| [holder.c:353](../../../../scripts/b4/d3a/holder.c#L353) | `take_clock` | FAIL | Sequence, bracket or adjacent offset comparison. <code>} return invalid(ERANGE);</code> |
| [holder.c:379](../../../../scripts/b4/d3a/holder.c#L379) | `compare_clock` | FAIL | <code>if (OUTSIDE("F5",a-&gt;m1,&lt;,a-&gt;m0) \|\| OUTSIDE("F5",b-&gt;m1,&lt;,b-&gt;m0) \|\| OUTSIDE("F5",a-&gt;m1 - a-&gt;m0,&gt;,5000000) \|\| OUTSIDE("F5",b-&gt;m1 - b-&gt;m0,&gt;,5000000) \|\| (local && (OUTSIDE("F5",a-&gt;seq,&gt;=,b-&gt;seq) \|\| OUTSIDE("F5",a-&gt;m1,&gt;,b-&gt;m0))) \|\| !offsets_agree(a-&gt;r, a, b-&gt;r, b) \|\| !offsets_agree(a-&gt;b, a, b-&gt;b, b)) return invalid(ERANGE);</code> |
| [holder.c:414](../../../../scripts/b4/d3a/holder.c#L414) | `end_call` | both | Propagates the negative wrapped result. Native failure or a logical refusal already carrying a measured predicate. |
| [holder.c:501](../../../../scripts/b4/d3a/holder.c#L501) | `number` | FAIL | <code>if (OUTSIDE("F5",n,&gt;,(UINT64_MAX - d) / base)) return invalid(EOVERFLOW);</code> |
| [holder.c:626](../../../../scripts/b4/d3a/holder.c#L626) | `sample_task` | FAIL | <code>if (OUTSIDE("F2",v-&gt;tid,!=,(uint64_t)bound) \|\| OUTSIDE("F2",v-&gt;stat.pid,!=,v-&gt;tid) \|\| OUTSIDE("F2",after-&gt;pid,!=,v-&gt;tid) \|\| OUTSIDE("F2",after-&gt;ticks,!=,v-&gt;stat.ticks)) return invalid(ESTALE);</code> |
| [holder.c:686](../../../../scripts/b4/d3a/holder.c#L686) | `slot_in_dirs` | FAIL | <code>if (OUTSIDE("F1",((flags & FD_CLOEXEC) != 0),!=,s-&gt;cloexec)) return invalid(EPROTO);</code> |
| [holder.c:733](../../../../scripts/b4/d3a/holder.c#L733) | `close_enum_dir` | FAIL | Measured monotonic bounds regress within the observed open/close lifetime. |
| [holder.c:771](../../../../scripts/b4/d3a/holder.c#L771) | `collect_numbers` | FAIL | <code>if (OUTSIDE("F5",++v-&gt;count,&gt;,16)) return invalid(E2BIG);</code> |
| [holder.c:778](../../../../scripts/b4/d3a/holder.c#L778) | `collect_numbers` | FAIL | <code>if (j && OUTSIDE("F1",v-&gt;slots[j-1].number,==,(int)fd)) return invalid(ESTALE);</code> |
| [holder.c:805](../../../../scripts/b4/d3a/holder.c#L805) | `inventory_slots` | FAIL | Completed slot list lacks the enumerator number. Expected number and absent sentinel -1. |
| [holder.c:815](../../../../scripts/b4/d3a/holder.c#L815) | `inventory_slots` | FAIL | Observed enumerator access mode or target type contradicts read-only directory. |
| [holder.c:1012](../../../../scripts/b4/d3a/holder.c#L1012) | `original_check` | FAIL | <code>if (OUTSIDE("F5",q-&gt;length,==,0) \|\| OUTSIDE("F5",q-&gt;length,&gt;,STREAM_LIMIT)) return invalid(ERANGE);</code> |
| [holder.c:1017](../../../../scripts/b4/d3a/holder.c#L1017) | `original_check` | FAIL | <code>if (OUTSIDE("F4",out-&gt;parent.st_dev,!=,pin-&gt;dir_dev) \|\| OUTSIDE("F4",out-&gt;parent.st_ino,!=,pin-&gt;dir_ino)) return invalid(ESTALE);</code> |
| [holder.c:1030](../../../../scripts/b4/d3a/holder.c#L1030) | `original_check` | FAIL | <code>if (!rc && (OUTSIDE("F4",(out-&gt;opened.st_mode & S_IFMT),!=,S_IFREG) \|\| OUTSIDE("F4",out-&gt;opened.st_dev,!=,pin-&gt;dev) \|\| OUTSIDE("F4",out-&gt;opened.st_ino,!=,pin-&gt;ino) \|\| OUTSIDE("F4",out-&gt;mount,!=,pin-&gt;mount))) rc = invalid(ESTALE);</code> |
| [holder.c:1047](../../../../scripts/b4/d3a/holder.c#L1047) | `original_check` | both | Digest/proof differing byte and position, or completed byte count versus required range. <code>if (!rc && error) rc = error == ENODATA ? SHORT("complete_original_prefix","pread64",count) : invalid(error);</code> |
| [holder.c:1074](../../../../scripts/b4/d3a/holder.c#L1074) | `durable_prefix` | FAIL | <code>if (OUTSIDE("F5",r-&gt;file_sync.end.m1,&gt;,r-&gt;dir_sync.begin.m0) \|\| OUTSIDE("F5",r-&gt;dir_sync.end.m1,&gt;,r-&gt;readback.open_call.begin.m0) \|\| OUTSIDE("F5",r-&gt;readback.open_call.end.m1,&gt;,r-&gt;readback.read_call.begin.m0)) return invalid(ERANGE);</code> |
| [holder.c:1102](../../../../scripts/b4/d3a/holder.c#L1102) | `hash_file` | FAIL | <code>if (OUTSIDE("F4",(v-&gt;before.st_mode & S_IFMT),!=,S_IFREG) \|\| OUTSIDE("F4",v-&gt;before.st_size,&lt;,0) \|\| OUTSIDE("F4",(uint64_t)v-&gt;before.st_size,!=,expected_length)) return invalid(ESTALE);</code> |
| [holder.c:1119](../../../../scripts/b4/d3a/holder.c#L1119) | `hash_file` | FAIL | <code>return -1; return differs_stat(&v-&gt;after,&v-&gt;before,SOURCE_SITE) ? invalid(ESTALE) : 0;</code> |
| [holder.c:1452](../../../../scripts/b4/d3a/holder.c#L1452) | `deadline` | FAIL | <code>if (OUTSIDE("F5",start,&gt;,UINT64_MAX-UINT64_C(10000000000)) \|\| OUTSIDE("F5",arm,&gt;,UINT64_MAX-UINT64_C(2000000000)) \|\| __builtin_add_overflow(start,UINT64_C(10000000000),&run) \|\| __builtin_add_overflow(arm,UINT64_C(2000000000),&edge)) return invalid(EOVERFLOW);</code> |
| [holder.c:1510](../../../../scripts/b4/d3a/holder.c#L1510) | `wire_packet` | both | <code>if (b-&gt;error \|\| OUTSIDE("F4",b-&gt;used,==,0) \|\| OUTSIDE("F4",b-&gt;used,&gt;,4096)) return invalid(b-&gt;error ? b-&gt;error : EMSGSIZE);</code> |
| [holder.c:1526](../../../../scripts/b4/d3a/holder.c#L1526) | `check_held` | FAIL | <code>if (OUTSIDE("F4",wait_tid,!=,r-&gt;tid) \|\| OUTSIDE("F4",entry_nr,!=,__NR_close) \|\| OUTSIDE("F4",arg0,!=,(uint64_t)r-&gt;slot.number) \|\| OUTSIDE("F4",r-&gt;binding.subject.pid,!=,r-&gt;tid) \|\| differs_ref(reader_gen,&r-&gt;generation,SOURCE_SITE) \|\| differs_ref(holder_gen,&r-&gt;generation,SOURCE_SITE) \|\| differs_ref(held,holder_held,SOURCE_SITE)) return invalid(EPROTO);</code> |
| [holder.c:1545](../../../../scripts/b4/d3a/holder.c#L1545) | `check_held` | FAIL | <code>if (OUTSIDE("F4",v-&gt;tid,!=,r-&gt;tid) \|\| OUTSIDE("F4",v-&gt;stat.pid,!=,r-&gt;tid) \|\| OUTSIDE("F4",v-&gt;tgid,!=,r-&gt;tid) \|\| OUTSIDE("F4",v-&gt;stat.ticks,!=,r-&gt;binding.subject.ticks) \|\| OUTSIDE("F4",v-&gt;stat.ppid,!=,r-&gt;binding.reader.pid) \|\| OUTSIDE("F4",v-&gt;tracer,!=,r-&gt;binding.reader.pid) \|\| OUTSIDE("F4",v-&gt;stat.state,!=,'t') \|\| OUTSIDE("F4",v-&gt;poll_rc,!=,0) \|\| OUTSIDE("F4",v-&gt;revents,!=,0) \|\| OUTSIDE("F4",v-&gt;uid,!=,r-&gt;binding.subject.uid) \|\| OUTSIDE("F4",v-&gt;gid,!=,r-&gt;binding.subject.gid) \|\| OUTSIDE("F4",h-&gt;nr,!=,__NR_close) \|\| OUTSIDE("F4",h-&gt;arg0,!=,(uint64_t)r-&gt;slot.number) \|\| differs_slot(&h-&gt;slot,&r-&gt;slot,SOURCE_SITE)) return invalid(EPROTO);</code> |
| [holder.c:1550](../../../../scripts/b4/d3a/holder.c#L1550) | `check_held` | FAIL | <code>if (OUTSIDE("F4",reader-&gt;task.pidns,!=,holder-&gt;task.pidns) \|\| OUTSIDE("F4",reader-&gt;task.mntns,!=,holder-&gt;task.mntns) \|\| differs_stat(&reader-&gt;task.exe,&holder-&gt;task.exe,SOURCE_SITE)) return invalid(ESTALE);</code> |
| [holder.c:1590](../../../../scripts/b4/d3a/holder.c#L1590) | `create_original` | setup | No local row. <code>if (!same_string(writer,"reader") && !same_string(writer,"holder")) return invalid(EINVAL);</code> |
| [holder.c:1599](../../../../scripts/b4/d3a/holder.c#L1599) | `create_original` | setup | No local row. <code>if (OUTSIDE("F1",ds.st_mode & S_IFMT,!=,S_IFDIR) \|\| OUTSIDE("F1",ds.st_mode & 07777,!=,0700) \|\| OUTSIDE("F1",ds.st_uid,!=,1000)) return invalid(EPROTO);</code> |
| [holder.c:1609](../../../../scripts/b4/d3a/holder.c#L1609) | `create_original` | setup | No local row. <code>if (OUTSIDE("F1",st.st_mode & S_IFMT,!=,S_IFREG) \|\| OUTSIDE("F1",st.st_mode & 07777,!=,0600) \|\| OUTSIDE("F1",st.st_uid,!=,1000) \|\| OUTSIDE("F1",st.st_nlink,!=,1) \|\| OUTSIDE("F1",st.st_size,!=,0)) return invalid(EPROTO);</code> |
| [holder.c:1630](../../../../scripts/b4/d3a/holder.c#L1630) | `append_original` | FAIL | <code>if (OUTSIDE("F5",source+1,&gt;,3)) return invalid(E2BIG);</code> |
| [holder.c:1635](../../../../scripts/b4/d3a/holder.c#L1635) | `append_original` | FAIL | <code>if (OUTSIDE("F5",last-&gt;seq,==,UINT64_MAX) \|\| OUTSIDE("F6",o-&gt;from,&gt;,o-&gt;through) \|\| OUTSIDE("F6",o-&gt;cursor_start,&gt;,o-&gt;cursor_end) \|\| OUTSIDE("F6",o-&gt;loss_start,&gt;,o-&gt;loss_end)) return invalid(ERANGE);</code> |
| [holder.c:1664](../../../../scripts/b4/d3a/holder.c#L1664) | `append_original` | FAIL | Measured lower bound for encoded length exceeds ROW_LIMIT. |
| [holder.c:1673](../../../../scripts/b4/d3a/holder.c#L1673) | `append_original` | FAIL | <code>if (OUTSIDE("F5",b.used,&gt;,STREAM_LIMIT - last-&gt;prefix.length)) return invalid(E2BIG);</code> |
| [holder.c:1813](../../../../scripts/b4/d3a/holder.c#L1813) | `delimiter` | FAIL | <code>unsigned char actual = *in-&gt;p++; return CONTRADICTS("F6","delimiter",actual,!=,expected) ? invalid(EBADMSG) : 0;</code> |
| [holder.c:1824](../../../../scripts/b4/d3a/holder.c#L1824) | `string_view` | FAIL | <code>if (OUTSIDE("F6",c,&lt;,32) \|\| OUTSIDE("F6",c,&gt;,126) \|\| OUTSIDE("F6",c,==,92)) return invalid(EBADMSG);</code> |
| [holder.c:1851](../../../../scripts/b4/d3a/holder.c#L1851) | `scan_value` | both | <code>if (string_view(in,&key) \|\| (prev.p && OUTSIDE("F6",order(prev,key),&gt;=,0)) \|\| delimiter(in,':')) return invalid(EBADMSG);</code> |
| [holder.c:1874](../../../../scripts/b4/d3a/holder.c#L1874) | `scan_value` | FAIL | <code>if (OUTSIDE("F6",*in-&gt;p,&lt;,'0') \|\| OUTSIDE("F6",*in-&gt;p,&gt;,'9')) return invalid(EBADMSG);</code> |
| [holder.c:1877](../../../../scripts/b4/d3a/holder.c#L1877) | `scan_value` | FAIL | <code>if (*in-&gt;p == '0' && (OUTSIDE("F6",negative,!=,0) \|\| (in-&gt;p+1 != in-&gt;end && in-&gt;p[1] &gt;= '0' && in-&gt;p[1] &lt;= '9' && wrong_value("F6","leading_zero_digits",SOURCE_SITE,1,2)))) return invalid(EBADMSG);</code> |
| [holder.c:1882](../../../../scripts/b4/d3a/holder.c#L1882) | `scan_value` | FAIL | <code>if (OUTSIDE("F5",value,&gt;,(UINT64_MAX-d)/10)) return invalid(EOVERFLOW);</code> |
| [holder.c:1886](../../../../scripts/b4/d3a/holder.c#L1886) | `scan_value` | FAIL | <code>if (negative && OUTSIDE("F5",value,&gt;,(uint64_t)INT64_MAX+1)) return invalid(EOVERFLOW);</code> |
| [holder.c:1892](../../../../scripts/b4/d3a/holder.c#L1892) | `scan_value` | FAIL | <code>if (differs_bytes(in-&gt;p,word,available &lt; n ? available : n,SOURCE_SITE)) return invalid(EBADMSG);</code> |
| [holder.c:1910](../../../../scripts/b4/d3a/holder.c#L1910) | `member` | both | The field, delimiter or missing complete value from the underlying decoder. <code>if (string_view(&in,&key) \|\| delimiter(&in,':') \|\| scan_value(&in,0,value)) return invalid(EBADMSG);</code> |
| [holder.c:1930](../../../../scripts/b4/d3a/holder.c#L1930) | `uint_field` | FAIL | <code>if (OUTSIDE("F6",v.p[i],&lt;,'0') \|\| OUTSIDE("F6",v.p[i],&gt;,'9')) return invalid(EBADMSG);</code> |
| [holder.c:1933](../../../../scripts/b4/d3a/holder.c#L1933) | `uint_field` | FAIL | <code>if (OUTSIDE("F5",n,&gt;,(UINT64_MAX-d)/10)) return invalid(EOVERFLOW);</code> |
| [holder.c:1949](../../../../scripts/b4/d3a/holder.c#L1949) | `text_field` | FAIL | Key, expected and observed length, quote, or first differing byte. <code>fault.predicate = key; return invalid(EBADMSG);</code> |
| [holder.c:1977](../../../../scripts/b4/d3a/holder.c#L1977) | `resolve_original` | both | <code>if (ABSENT(q-&gt;seq,"original_ref") \|\| ABSENT(q-&gt;prefix.length,"original_prefix") \|\| OUTSIDE("F5",q-&gt;prefix.length,&gt;,STREAM_LIMIT)) return invalid(ERANGE);</code> |
| [holder.c:1981](../../../../scripts/b4/d3a/holder.c#L1981) | `resolve_original` | FAIL | <code>if (OUTSIDE("F4",observation-&gt;parent.st_dev,!=,pin-&gt;dir_dev) \|\| OUTSIDE("F4",observation-&gt;parent.st_ino,!=,pin-&gt;dir_ino)) return invalid(ESTALE);</code> |
| [holder.c:1993](../../../../scripts/b4/d3a/holder.c#L1993) | `resolve_original` | FAIL | <code>if (!rc && (OUTSIDE("F4",(observation-&gt;opened.st_mode & S_IFMT),!=,S_IFREG) \|\| OUTSIDE("F4",observation-&gt;opened.st_dev,!=,pin-&gt;dev) \|\| OUTSIDE("F4",observation-&gt;opened.st_ino,!=,pin-&gt;ino) \|\| OUTSIDE("F4",observation-&gt;mount,!=,pin-&gt;mount))) rc = invalid(ESTALE);</code> |
| [holder.c:2026](../../../../scripts/b4/d3a/holder.c#L2026) | `resolve_original` | FAIL | <code>if (OUTSIDE("F5",used+1,&gt;=,sizeof(row-&gt;storage))) { rc = invalid(E2BIG);</code> |
| [holder.c:2048](../../../../scripts/b4/d3a/holder.c#L2048) | `resolve_original` | both | <code>if (scan_value(&in,0,&row-&gt;envelope) \|\| OUTSIDE("F6",(size_t)(in.end-in.p),!=,0) \|\| uint_field(row-&gt;envelope,"schema_version",&schema) \|\| OUTSIDE("F6",schema,!=,1) \|\| text_field(row-&gt;envelope,"domain","b4.d3a.fixture.v3") \|\| text_field(row-&gt;envelope,"writer",q-&gt;writer) \|\| text_field(row-&gt;envelope,"boot",session-&gt;boot) \|\| text_field(row-&gt;envelope,"run_nonce",session-&gt;run) \|\| text_field(row-&gt;envelope,"stimulus_nonce",session-&gt;stimulus) \|\| uint_field(row-&gt;envelope,"seq",&seq) \|\| OUTSIDE("F6",seq,!=,nrow) \|\| uint_field(row-&gt;envelope,"prefix_len",&prefix) \|\| OUTSIDE("F6",prefix,!=,offset-used) \|\| text_field(row-&gt;envelope,"previous",previous) \|\| text_field(row-&gt;envelope,"prior_prefix_sha256",prior)) { rc = invalid(EBADMSG);</code> |
| [holder.c:2055](../../../../scripts/b4/d3a/holder.c#L2055) | `resolve_original` | FAIL | <code>if (offset == q-&gt;prefix.length && differs_bytes(previous,q-&gt;previous,64,SOURCE_SITE)) rc = invalid(EBADMSG);</code> |
| [holder.c:2068](../../../../scripts/b4/d3a/holder.c#L2068) | `resolve_original` | both | <code>if (ABSENT(!used,"complete_final_row") \|\| OUTSIDE("F6",nrow,!=,q-&gt;seq) \|\| differs_bytes(previous,q-&gt;prefix.proof,64,SOURCE_SITE) \|\| differs_bytes(prior,q-&gt;prefix.digest,64,SOURCE_SITE) \|\| text_field(row-&gt;envelope,"kind",kind) \|\| uint_field(row-&gt;envelope,"cursor_end",&cursor) \|\| OUTSIDE("F6",cursor,!=,q-&gt;cursor) \|\| uint_field(row-&gt;envelope,"loss_end",&loss) \|\| OUTSIDE("F6",loss,!=,q-&gt;loss) \|\| member(row-&gt;envelope,"data",&row-&gt;data)) rc = invalid(EBADMSG);</code> |
| [holder.c:2076](../../../../scripts/b4/d3a/holder.c#L2076) | `resolve_original` | both | Original comparison, truncated prefix or missing row field from the preceding decoder. <code>if (comparison_error && !rc) rc = invalid(comparison_error);</code> |
| [holder.c:2213](../../../../scripts/b4/d3a/holder.c#L2213) | `address_of` | FAIL | <code>if (OUTSIDE("F4",(st.st_mode & S_IFMT),!=,S_IFDIR) \|\| OUTSIDE("F4",(st.st_mode & 07777),!=,0700) \|\| OUTSIDE("F4",st.st_uid,!=,1000)) return invalid(ESTALE);</code> |
| [holder.c:2246](../../../../scripts/b4/d3a/holder.c#L2246) | `socket_inode` | FAIL | <code>if (OUTSIDE("F4",(st-&gt;st_mode & S_IFMT),!=,S_IFSOCK) \|\| OUTSIDE("F4",(st-&gt;st_mode & 07777),!=,0600) \|\| OUTSIDE("F4",st-&gt;st_uid,!=,1000)) return invalid(ESTALE);</code> |
| [holder.c:2433](../../../../scripts/b4/d3a/holder.c#L2433) | `send_bound` | FAIL | <code>if (OUTSIDE("F4",packet-&gt;used,&lt;,1) \|\| OUTSIDE("F4",packet-&gt;used,&gt;,4096)) return invalid(EMSGSIZE);</code> |
| [holder.c:2465](../../../../scripts/b4/d3a/holder.c#L2465) | `verify_received` | FAIL | <code>if (!rc && (OUTSIDE("F4",observed-&gt;length,&lt;,1) \|\| OUTSIDE("F4",(size_t)observed-&gt;length,!=,expected.used) \|\| differs_bytes(observed-&gt;bytes,expected.p,expected.used,SOURCE_SITE))) rc = invalid(EBADMSG);</code> |
| [holder.c:2485](../../../../scripts/b4/d3a/holder.c#L2485) | `emit_enrolled` | FAIL | <code>if ((fresh_control && OUTSIDE("F5",old,==,UINT64_MAX)) \|\| OUTSIDE("F4",s-&gt;task_seq,==,UINT64_MAX)) return invalid(EOVERFLOW);</code> |
| [holder.c:2499](../../../../scripts/b4/d3a/holder.c#L2499) | `emit_enrolled` | FAIL | <code>if (OUTSIDE("F5",o.loss_end,==,UINT64_MAX)) return invalid(EOVERFLOW);</code> |
| [holder.c:2565](../../../../scripts/b4/d3a/holder.c#L2565) | `digest_field` | FAIL | <code>if (OUTSIDE("F4",d.n,!=,66) \|\| OUTSIDE("F4",d.p[0],!=,'"') \|\| OUTSIDE("F4",d.p[65],!=,'"')) return invalid(EBADMSG);</code> |
| [holder.c:2570](../../../../scripts/b4/d3a/holder.c#L2570) | `digest_field` | FAIL | <code>if ((c &lt; '0' \|\| c &gt; '9') && (OUTSIDE("F4",c,&lt;,'a') \|\| OUTSIDE("F4",c,&gt;,'f'))) return invalid(EBADMSG);</code> |
| [holder.c:2590](../../../../scripts/b4/d3a/holder.c#L2590) | `read_ref` | both | <code>ref_json(&b,r); return b.error \|\| OUTSIDE("F6",value.n,!=,b.used) \|\| differs_bytes(value.p,b.p,b.used,SOURCE_SITE) ? invalid(EBADMSG) : 0;</code> |
| [holder.c:2598](../../../../scripts/b4/d3a/holder.c#L2598) | `field_bytes` | FAIL | <code>return -1; return OUTSIDE("F6",actual.n,!=,expected-&gt;used) \|\| differs_bytes(actual.p,expected-&gt;p,actual.n,SOURCE_SITE) ? invalid(EBADMSG) : 0;</code> |
| [holder.c:2685](../../../../scripts/b4/d3a/holder.c#L2685) | `receive_peer` | both | <code>if (OUTSIDE("F4",x-&gt;received,!=,0) \|\| ABSENT(!x-&gt;veto,"live_peer")) return invalid(EALREADY);</code> |
| [holder.c:2708](../../../../scripts/b4/d3a/holder.c#L2708) | `receive_peer` | FAIL | Completed receive instant against the deadline plus recvmsg count. <code>fault.op = "recvmsg"; fault.returned = true; fault.native_rc = loss_call.rc; return invalid(ETIME);</code> |
| [holder.c:2713](../../../../scripts/b4/d3a/holder.c#L2713) | `receive_peer` | both | <code>if (scan_value(&in,0,packet) \|\| OUTSIDE("F6",(size_t)(in.end-in.p),!=,0)) return invalid(EBADMSG);</code> |
| [holder.c:2790](../../../../scripts/b4/d3a/holder.c#L2790) | `publish_receipt` | FAIL | Completed operation upper bound against the deadline. <code>loss_cutoff = limit; return invalid(ETIME);</code> |
| [holder.c:2801](../../../../scripts/b4/d3a/holder.c#L2801) | `publish_receipt` | FAIL | <code>if (OUTSIDE("F5",append.begin.m1,&lt;,r.readback.read_call.end.m0) \|\| OUTSIDE("F5",append.end.m0,&gt;=,limit)) return invalid(ERANGE);</code> |
| [holder.c:2807](../../../../scripts/b4/d3a/holder.c#L2807) | `publish_receipt` | FAIL | <code>if (OUTSIDE("F5",syncs[i].end.m0,&gt;=,limit)) return invalid(ETIME);</code> |
| [holder.c:2824](../../../../scripts/b4/d3a/holder.c#L2824) | `transmit` | both | <code>if (OUTSIDE("F4",x-&gt;sent_ref.seq,!=,0) \|\| ABSENT(!x-&gt;veto,"live_peer")) return invalid(EALREADY);</code> |
| [holder.c:2866](../../../../scripts/b4/d3a/holder.c#L2866) | `require_ref` | FAIL | <code>return -1; return differs_ref(&ref,expected,SOURCE_SITE) ? invalid(EBADMSG) : 0;</code> |
| [holder.c:2893](../../../../scripts/b4/d3a/holder.c#L2893) | `success_call` | FAIL | <code>if (OUTSIDE("F6",rc.n,!=,2) \|\| differs_bytes(rc.p,"-1",2,SOURCE_SITE) \|\| OUTSIDE("F6",native,&gt;,INT_MAX)) return invalid(EBADMSG);</code> |
| [holder.c:2904](../../../../scripts/b4/d3a/holder.c#L2904) | `success_call` | both | <code>if (uint_field(call,"rc",&bounds-&gt;count) \|\| uint_field(call,"begin_ns",&bounds-&gt;begin) \|\| uint_field(call,"end_ns",&bounds-&gt;end) \|\| clock_fields(call,"begin_clock",&begin) \|\| clock_fields(call,"end_clock",&end) \|\| compare_clock(&begin,&end,true) \|\| OUTSIDE("F4",bounds-&gt;begin,!=,begin.m1) \|\| OUTSIDE("F4",bounds-&gt;end,!=,end.m0)) return invalid(EPROTO);</code> |
| [holder.c:2936](../../../../scripts/b4/d3a/holder.c#L2936) | `compare_receipt` | both | <code>if (field_bytes(data,"original",&b) \|\| uint_field(data,"read_bytes",&count) \|\| OUTSIDE("F4",count,!=,marker-&gt;prefix.length) \|\| text_field(data,"read_sha256",marker-&gt;prefix.digest) \|\| uint_field(data,"fsynced_ns",&synced) \|\| uint_field(data,"readback_end_ns",&read_end) \|\| success_call(data,"append_call","write",&append) \|\| OUTSIDE("F4",append.count,==,0) \|\| success_call(data,"file_sync","fsync",&file) \|\| OUTSIDE("F4",file.count,!=,0) \|\| success_call(data,"dir_sync","fsync",&dir) \|\| OUTSIDE("F4",dir.count,!=,0) \|\| success_call(data,"readback_call","pread",&read) \|\| OUTSIDE("F4",read.count,!=,count) \|\| OUTSIDE("F4",append.end,&gt;,file.begin) \|\| OUTSIDE("F4",file.end,&gt;,dir.begin) \|\| OUTSIDE("F4",dir.end,!=,synced) \|\| OUTSIDE("F4",dir.end,&gt;,read.begin) \|\| OUTSIDE("F4",read.end,!=,read_end)) return invalid(EPROTO);</code> |
| [holder.c:2939](../../../../scripts/b4/d3a/holder.c#L2939) | `compare_receipt` | both | <code>if (consume && (uint_field(data,"consumed_ns",&consume_time) \|\| OUTSIDE("F4",consume_time,!=,synced))) return invalid(EPROTO);</code> |
| [holder.c:2959](../../../../scripts/b4/d3a/holder.c#L2959) | `validate_frame_header` | both | <code>if (uint_field(packet,"schema_version",&schema) \|\| OUTSIDE("F4",schema,!=,1) \|\| text_field(packet,"domain","b4.d3a.fixture.v3") \|\| text_field(packet,"kind",response ? "consumed" : "ack") \|\| text_field(packet,"boot",r-&gt;binding.boot) \|\| text_field(packet,"run_nonce",r-&gt;binding.run) \|\| text_field(packet,"stimulus_nonce",r-&gt;binding.stimulus) \|\| text_field(packet,"challenge",r-&gt;challenge) \|\| uint_field(packet,"tid",&tid) \|\| OUTSIDE("F4",tid,!=,r-&gt;tid) \|\| require_ref(packet,response ? "registration" : "reg",&r-&gt;registration)) return invalid(EPROTO);</code> |
| [holder.c:2979](../../../../scripts/b4/d3a/holder.c#L2979) | `resolve_held_registration` | both | <code>if (expected.error \|\| OUTSIDE("F4",expected.used,!=,enrollment.data.n) \|\| differs_bytes(enrollment.data.p,expected.p,expected.used,SOURCE_SITE)) return invalid(EPROTO);</code> |
| [holder.c:3001](../../../../scripts/b4/d3a/holder.c#L3001) | `independent_held` | FAIL | <code>if (differs_stat(&image.after,&expected-&gt;after,SOURCE_SITE) \|\| differs_stat(&image.after,&h.task.exe,SOURCE_SITE) \|\| differs_bytes(image.sha256,reg-&gt;binding.subject.digest,64,SOURCE_SITE)) return invalid(ESTALE);</code> |
| [holder.c:3017](../../../../scripts/b4/d3a/holder.c#L3017) | `independent_held` | both | <code>if (member(reader,"stop",&stop) \|\| uint_field(stop,"wait_tid",&wait) \|\| uint_field(stop,"op",&op) \|\| OUTSIDE("F4",op,!=,1) \|\| uint_field(stop,"arch",&arch) \|\| OUTSIDE("F4",arch,!=,AUDIT_ARCH_X86_64) \|\| uint_field(stop,"nr",&nr) \|\| uint_field(stop,"arg0",&arg) \|\| uint_field(reader,"proc_syscall_nr",&proc_nr) \|\| uint_field(reader,"proc_syscall_arg0",&proc_arg) \|\| member(reader,"fd",&fd) \|\| require_ref(fd,"generation_ref",&reg-&gt;generation) \|\| require_ref(reader,"registration_ref",&x-&gt;transfer_reader_registration)) return invalid(EPROTO);</code> |
| [holder.c:3042](../../../../scripts/b4/d3a/holder.c#L3042) | `independent_held` | FAIL | <code>if (OUTSIDE("F4",wait,!=,reg-&gt;tid) \|\| OUTSIDE("F4",h.task.tid,!=,reg-&gt;tid) \|\| OUTSIDE("F4",h.task.tgid,!=,reg-&gt;tid) \|\| OUTSIDE("F4",h.task.stat.pid,!=,reg-&gt;tid) \|\| OUTSIDE("F4",h.task.stat.ticks,!=,reg-&gt;binding.subject.ticks) \|\| OUTSIDE("F4",h.task.stat.ppid,!=,reg-&gt;binding.reader.pid) \|\| OUTSIDE("F4",h.task.tracer,!=,reg-&gt;binding.reader.pid) \|\| OUTSIDE("F4",h.task.stat.state,!=,'t') \|\| OUTSIDE("F4",h.task.poll_rc,!=,0) \|\| OUTSIDE("F4",h.task.revents,!=,0) \|\| OUTSIDE("F4",reg-&gt;binding.subject.pid,!=,reg-&gt;tid) \|\| OUTSIDE("F4",h.nr,!=,__NR_close) \|\| OUTSIDE("F4",nr,!=,__NR_close) \|\| OUTSIDE("F4",proc_nr,!=,__NR_close) \|\| OUTSIDE("F4",proc_arg,!=,h.arg0) \|\| OUTSIDE("F4",arg,!=,h.arg0) \|\| OUTSIDE("F4",h.arg0,!=,(uint64_t)reg-&gt;slot.number) \|\| differs_slot(&h.slot,&reg-&gt;slot,SOURCE_SITE)) return invalid(EPROTO);</code> |
| [holder.c:3071](../../../../scripts/b4/d3a/holder.c#L3071) | `consume_one_ack` | both | <code>if (OUTSIDE("F4",x-&gt;spent,!=,0) \|\| ABSENT(!x-&gt;veto,"live_peer") \|\| ABSENT(x-&gt;registration.registration.seq,"registration_ref")) return invalid(EALREADY);</code> |
| [holder.c:3081](../../../../scripts/b4/d3a/holder.c#L3081) | `consume_one_ack` | both | <code>if (read_ref(packet,"arm","reader",&t-&gt;arm) \|\| read_ref(packet,"held","reader",&t-&gt;held) \|\| read_ref(packet,"durable","reader",&t-&gt;durable) \|\| OUTSIDE("F4",t-&gt;arm.seq,&gt;=,t-&gt;held.seq) \|\| OUTSIDE("F4",t-&gt;held.seq,&gt;=,t-&gt;durable.seq)) return invalid(EPROTO);</code> |
| [holder.c:3096](../../../../scripts/b4/d3a/holder.c#L3096) | `consume_one_ack` | both | <code>if (text_field(peer_record.data,"purpose","arm_after_sleep") \|\| uint_field(peer_record.data,"resume_begin_ns",&t-&gt;arm_begin) \|\| uint_field(peer_record.data,"resume_end_ns",&end) \|\| OUTSIDE("F4",t-&gt;arm_begin,&gt;,end) \|\| uint_field(peer_record.data,"resume_rc",&rc) \|\| OUTSIDE("F4",rc,!=,0) \|\| uint_field(peer_record.data,"target_tid",&tid) \|\| OUTSIDE("F4",tid,!=,x-&gt;registration.tid) \|\| uint_field(peer_record.data,"request",&request) \|\| OUTSIDE("F4",request,!=,PTRACE_SYSCALL)) return invalid(EPROTO);</code> |
| [holder.c:3100](../../../../scripts/b4/d3a/holder.c#L3100) | `consume_one_ack` | FAIL | <code>if (deadline(t-&gt;run_start,t-&gt;arm_begin,&limit) \|\| OUTSIDE("F5",end,&gt;=,limit)) return invalid(ETIME);</code> |
| [holder.c:3115](../../../../scripts/b4/d3a/holder.c#L3115) | `consume_one_ack` | FAIL | <code>if (OUTSIDE("F5",end,&gt;,t-&gt;stop_ns) \|\| OUTSIDE("F5",t-&gt;stop_ns,&gt;,t-&gt;fsynced_ns) \|\| OUTSIDE("F5",t-&gt;fsynced_ns,&gt;,x-&gt;receive_call.end.m0) \|\| OUTSIDE("F5",x-&gt;receive_call.end.m0,&gt;,x-&gt;check_call.end.m0) \|\| OUTSIDE("F5",x-&gt;check_call.end.m0,&gt;=,limit)) return invalid(ERANGE);</code> |
| [holder.c:3156](../../../../scripts/b4/d3a/holder.c#L3156) | `send_ack` | both | <code>if (deadline(t-&gt;run_start,t-&gt;arm_begin,&limit) \|\| ABSENT(!x-&gt;veto,"live_peer") \|\| OUTSIDE("F4",x-&gt;sent_ref.seq,!=,0)) return invalid(EPROTO);</code> |
| [holder.c:3189](../../../../scripts/b4/d3a/holder.c#L3189) | `receive_one_response` | both | <code>if (uint_field(peer_record.data,"received_ns",&received) \|\| uint_field(peer_record.data,"checked_ns",&checked) \|\| uint_field(peer_record.data,"deadline_ns",&marker_limit) \|\| deadline(t-&gt;run_start,t-&gt;arm_begin,&limit) \|\| OUTSIDE("F4",limit,!=,marker_limit) \|\| OUTSIDE("F4",t-&gt;fsynced_ns,&gt;,received) \|\| OUTSIDE("F4",received,&gt;,checked)) return invalid(EPROTO);</code> |
| [holder.c:3198](../../../../scripts/b4/d3a/holder.c#L3198) | `receive_one_response` | FAIL | <code>if (OUTSIDE("F5",checked,&gt;,t-&gt;consumed_ns) \|\| OUTSIDE("F5",t-&gt;consumed_ns,&gt;,x-&gt;receive_call.end.m0) \|\| OUTSIDE("F5",x-&gt;receive_call.end.m0,&gt;,x-&gt;check_call.end.m0) \|\| OUTSIDE("F5",x-&gt;check_call.end.m0,&gt;=,limit)) return invalid(ERANGE);</code> |
| [holder.c:3296](../../../../scripts/b4/d3a/holder.c#L3296) | `account_terminal` | FAIL | WNOWAIT PID/code or wait4 PID/raw status versus the bound operands, plus the wait call. <code>c-&gt;contradiction_call = c-&gt;inspect_call; return invalid(EPROTO);</code> |
| [holder.c:3332](../../../../scripts/b4/d3a/holder.c#L3332) | `account_terminal` | FAIL | WNOWAIT PID/code or wait4 PID/raw status versus the bound operands, plus the wait call. <code>c-&gt;contradiction_call = c-&gt;reap_call; return invalid(EPROTO);</code> |
| [holder.c:3360](../../../../scripts/b4/d3a/holder.c#L3360) | `account_terminal` | FAIL | WNOWAIT PID/code or wait4 PID/raw status versus the bound operands, plus the wait call. <code>if (c-&gt;wait_fault.class_id) return invalid(EPROTO);</code> |
| [holder.c:3391](../../../../scripts/b4/d3a/holder.c#L3391) | `signal_bound` | BLOCKED | Bound kill return and errno. <code>return -1; return rc ? invalid(saved) : 0;</code> |
| [holder.c:3436](../../../../scripts/b4/d3a/holder.c#L3436) | `bind_child` | FAIL | <code>if (OUTSIDE("F2",bound-&gt;before.pid,!=,(uint64_t)pid) \|\| OUTSIDE("F2",bound-&gt;before.ppid,!=,(uint64_t)parent) \|\| OUTSIDE("F2",bound-&gt;before.ticks,!=,start)) return invalid(ESTALE);</code> |
| [holder.c:3445](../../../../scripts/b4/d3a/holder.c#L3445) | `bind_child` | FAIL | <code>if (OUTSIDE("F2",bound-&gt;after.stat.ticks,!=,start) \|\| OUTSIDE("F2",bound-&gt;after.stat.ppid,!=,(uint64_t)parent)) return invalid(ESTALE);</code> |
| [holder.c:3487](../../../../scripts/b4/d3a/holder.c#L3487) | `bind_adopted_terminal` | FAIL | PID, PPID, PID namespace or zombie state after both projections succeeded. |
| [holder.c:3502](../../../../scripts/b4/d3a/holder.c#L3502) | `bind_adopted_terminal` | FAIL | Observed identity or state differs across a completed adoption pidfd open. |
| [holder.c:3556](../../../../scripts/b4/d3a/holder.c#L3556) | `custody_inventory` | FAIL | <code>if (!rc && (OUTSIDE("F1",cut-&gt;before.pid,!=,birth-&gt;pid) \|\| OUTSIDE("F1",cut-&gt;before.ticks,!=,birth-&gt;ticks))) rc = invalid(ESTALE);</code> |
| [holder.c:3568](../../../../scripts/b4/d3a/holder.c#L3568) | `custody_inventory` | FAIL | <code>if (OUTSIDE("F1",cut-&gt;after.pid,!=,birth-&gt;pid) \|\| OUTSIDE("F1",cut-&gt;after.ticks,!=,birth-&gt;ticks) \|\| OUTSIDE("F1",cut-&gt;after.state,!=,cut-&gt;before.state) \|\| OUTSIDE("F1",cut-&gt;after.ppid,!=,cut-&gt;before.ppid)) return invalid(ESTALE);</code> |
| [holder.c:3595](../../../../scripts/b4/d3a/holder.c#L3595) | `custody_inventory` | FAIL | <code>if (OUTSIDE("F1",same_string(o-&gt;role,role),!=,1) \|\| OUTSIDE("F1",o-&gt;open,!=,1) \|\| OUTSIDE("F1",o-&gt;number,!=,s-&gt;number)) return invalid(EPROTO);</code> |
| [holder.c:3598](../../../../scripts/b4/d3a/holder.c#L3598) | `custody_inventory` | FAIL | <code>if (CONTRADICTS("F1","writable_slot_count",cut-&gt;writes[j],!=,(uint64_t)(o-&gt;open && same_string(o-&gt;role,role)))) return invalid(EPROTO);</code> |
| [holder.c:3604](../../../../scripts/b4/d3a/holder.c#L3604) | `custody_inventory` | FAIL | <code>if (OUTSIDE("F1",expected-&gt;count,!=,cut-&gt;inventory.count)) return invalid(EPROTO);</code> |
| [holder.c:3607](../../../../scripts/b4/d3a/holder.c#L3607) | `custody_inventory` | FAIL | <code>if (differs_slot(&expected-&gt;slots[i],&cut-&gt;inventory.slots[i],SOURCE_SITE)) return invalid(ESTALE);</code> |
| [holder.c:3631](../../../../scripts/b4/d3a/holder.c#L3631) | `close_original` | BLOCKED | Writer/tip unavailable, or actual close call from the delivery. A closed original cannot carry another row. <code>if (j-&gt;poisoned \|\| j-&gt;fd &lt; 0 \|\| !j-&gt;tip.seq) return invalid(EBADF);</code> |
| [holder.c:3642](../../../../scripts/b4/d3a/holder.c#L3642) | `close_original` | FAIL | <code>if (CONTRADICTS("F1","writer_slot_present",slot != NULL,!=,true) \|\| OUTSIDE("F1",(slot-&gt;flags & O_ACCMODE),==,O_RDONLY) \|\| OUTSIDE("F1",slot-&gt;target.st_dev,!=,j-&gt;pin.dev) \|\| OUTSIDE("F1",slot-&gt;target.st_ino,!=,j-&gt;pin.ino) \|\| OUTSIDE("F1",slot-&gt;mount,!=,j-&gt;pin.mount)) return invalid(ESTALE);</code> |
| [holder.c:3654](../../../../scripts/b4/d3a/holder.c#L3654) | `close_original` | FAIL | <code>if (OUTSIDE("F1",st.st_dev,!=,j-&gt;pin.dev) \|\| OUTSIDE("F1",st.st_ino,!=,j-&gt;pin.ino) \|\| OUTSIDE("F1",mount,!=,j-&gt;pin.mount) \|\| OUTSIDE("F1",st.st_size,&lt;,0) \|\| OUTSIDE("F1",(uint64_t)st.st_size,!=,j-&gt;tip.prefix.length)) return invalid(ESTALE);</code> |
| [holder.c:3675](../../../../scripts/b4/d3a/holder.c#L3675) | `close_original` | BLOCKED | Writer/tip unavailable, or actual close call from the delivery. A closed original cannot carry another row. <code>return -1; return close_status ? invalid(close_error) : 0;</code> |
| [holder.c:3702](../../../../scripts/b4/d3a/holder.c#L3702) | `disarm_stream` | BLOCKED | Already-disarmed guard; no second budget. <code>if (c-&gt;disarmed) return invalid(EALREADY);</code> |
| [holder.c:3802](../../../../scripts/b4/d3a/holder.c#L3802) | `start_principal` | setup | No local row. <code>if (argc != 1 \|\| !same_string(argv[0],name) \|\| argv[1] != NULL \|\| argv[2] != NULL) return invalid(EINVAL);</code> |
| [holder.c:3812](../../../../scripts/b4/d3a/holder.c#L3812) | `start_principal` | setup | No local row. <code>if (boot_length != 37 \|\| boot[36] != '\n') return invalid(ENODATA);</code> |
| [holder.c:3817](../../../../scripts/b4/d3a/holder.c#L3817) | `start_principal` | setup | No local row. <code>if (dash ? c != '-' : !((c &gt;= '0' && c &lt;= '9') \|\| (c &gt;= 'a' && c &lt;= 'f'))) return invalid(EBADMSG);</code> |
| [holder.c:3824](../../../../scripts/b4/d3a/holder.c#L3824) | `start_principal` | setup | No local row. <code>if (s-&gt;pid &lt;= 0 \|\| s-&gt;parent &lt;= 0) return invalid(ESRCH);</code> |
| [holder.c:3830](../../../../scripts/b4/d3a/holder.c#L3830) | `start_principal` | setup | No local row. <code>if (disposition.handler != (unsigned long)SIG_DFL \|\| (disposition.flags & SA_NOCLDWAIT)) return invalid(EPROTO);</code> |
| [holder.c:3856](../../../../scripts/b4/d3a/holder.c#L3856) | `start_principal` | setup | No local row. <code>if (!rc && !same_stat(&s-&gt;exe,&image.before)) rc = invalid(ESTALE);</code> |
| [holder.c:3874](../../../../scripts/b4/d3a/holder.c#L3874) | `start_principal` | setup | No local row. <code>if (s-&gt;first.pid != s-&gt;birth.pid \|\| s-&gt;first.pid != (uint64_t)s-&gt;pid \|\| s-&gt;last.pid != s-&gt;first.pid \|\| s-&gt;last.ticks != s-&gt;first.ticks \|\| s-&gt;first.ppid != (uint64_t)s-&gt;parent \|\| s-&gt;last.ppid != s-&gt;first.ppid \|\| s-&gt;birth.uid != 1000) return invalid(ESTALE);</code> |
| [holder.c:3895](../../../../scripts/b4/d3a/holder.c#L3895) | `enroll_one_close` | both | <code>if (ABSENT(r-&gt;generation.seq,"open_generation") \|\| OUTSIDE("F2",r-&gt;tid,!=,r-&gt;binding.subject.pid) \|\| OUTSIDE("F2",r-&gt;tid,==,0) \|\| OUTSIDE("F3",r-&gt;slot.number,&lt;,0) \|\| OUTSIDE("F4",r-&gt;registration.seq,!=,0) \|\| OUTSIDE("F4",x-&gt;spent,!=,0) \|\| ABSENT(!x-&gt;veto,"live_peer") \|\| OUTSIDE("F4",(other != NULL),==,holder)) return invalid(EINVAL);</code> |
| [holder.c:3921](../../../../scripts/b4/d3a/holder.c#L3921) | `enroll_one_close` | both | <code>if (expected.error \|\| OUTSIDE("F4",expected.used,!=,peer_record.data.n) \|\| differs_bytes(peer_record.data.p,expected.p,expected.used,SOURCE_SITE)) return invalid(EBADMSG);</code> |
| [holder.c:3953](../../../../scripts/b4/d3a/holder.c#L3953) | `establish_subreaper` | setup | No local row. <code>return -1; return OUTSIDE("F1",s-&gt;subreaper,!=,1) ? invalid(EPROTO) : 0;</code> |
| [holder.c:3982](../../../../scripts/b4/d3a/holder.c#L3982) | `bootstrap_barriers` | setup | No local row. <code>if (!slot \|\| !S_ISFIFO(slot-&gt;target.st_mode) \|\| slot-&gt;cloexec \|\| (slot-&gt;flags & (O_ACCMODE \| O_NONBLOCK)) != ((i & 1) ? O_WRONLY : O_RDONLY)) return invalid(EPROTO);</code> |
| [holder.c:3985](../../../../scripts/b4/d3a/holder.c#L3985) | `bootstrap_barriers` | setup | No local row. <code>if (slot-&gt;target.st_dev == found[j]-&gt;target.st_dev && slot-&gt;target.st_ino == found[j]-&gt;target.st_ino) return invalid(EPROTO);</code> |
| [holder.c:4227](../../../../scripts/b4/d3a/holder.c#L4227) | `read_manifest` | setup | No local row. <code>if (got &lt;= 0) rc = got &lt; 0 ? -1 : invalid(ENODATA);</code> |
| [holder.c:4232](../../../../scripts/b4/d3a/holder.c#L4232) | `read_manifest` | setup | No local row. <code>if (!rc && (fd_stat(fd,&last) \|\| !same_stat(&first,&last))) rc = invalid(ESTALE);</code> |
| [holder.c:4237](../../../../scripts/b4/d3a/holder.c#L4237) | `read_manifest` | setup | No local row. <code>if (manifest_bytes[n-1] != '\n') return invalid(EBADMSG);</code> |
| [holder.c:4243](../../../../scripts/b4/d3a/holder.c#L4243) | `read_manifest` | setup | No local row. <code>if (scan_value(&in,0,manifest) \|\| OUTSIDE("F6",(size_t)(in.end-in.p),!=,0) \|\| uint_field(*manifest,"schema_version",&schema) \|\| schema != 1 \|\| text_field(*manifest,"domain","b4.d3a.fixture.v3") \|\| text_field(*manifest,"stage","prepare") \|\| text_field(*manifest,"decision","COMPLETED")) return invalid(EBADMSG);</code> |
| [holder.c:4288](../../../../scripts/b4/d3a/holder.c#L4288) | `checked_input_dir` | FAIL | <code>if (!rc && (OUTSIDE("F1",st.st_uid,!=,1000) \|\| OUTSIDE("F1",st.st_mode & 07777,!=,0700))) rc = invalid(EPROTO);</code> |
| [holder.c:4304](../../../../scripts/b4/d3a/holder.c#L4304) | `bootstrap_inputs` | setup | No local row. <code>if ((access & O_ACCMODE) != O_RDONLY \|\| !S_ISDIR(inputs-&gt;root.st_mode) \|\| inputs-&gt;root.st_uid != 1000 \|\| (inputs-&gt;root.st_mode & 07777) != 0700) return invalid(EPROTO);</code> |
| [holder.c:4321](../../../../scripts/b4/d3a/holder.c#L4321) | `bootstrap_inputs` | setup | No local row. <code>if (!same_stat(&self-&gt;exe,&image-&gt;after) \|\| !same_bytes(self-&gt;birth.digest,image-&gt;sha256,64)) return invalid(ESTALE);</code> |
| [holder.c:4332](../../../../scripts/b4/d3a/holder.c#L4332) | `bootstrap_inputs` | setup | No local row. <code>if (!gate \|\| !S_ISFIFO(gate-&gt;target.st_mode) \|\| (gate-&gt;flags & (O_ACCMODE\|O_NONBLOCK)) != O_RDONLY \|\| gate-&gt;cloexec) return invalid(EPROTO);</code> |
| [holder.c:4357](../../../../scripts/b4/d3a/holder.c#L4357) | `parked_task_at` | both | Scoped proc_stat unavailable, or measured PID/PPID differs. |
| [holder.c:4378](../../../../scripts/b4/d3a/holder.c#L4378) | `parked_task_at` | FAIL | <code>if (OUTSIDE("F4",out-&gt;birth.pid,!=,(uint64_t)pid) \|\| OUTSIDE("F4",out-&gt;stat.pid,!=,out-&gt;birth.pid) \|\| OUTSIDE("F4",out-&gt;stat.ppid,!=,(uint64_t)parent) \|\| OUTSIDE("F4",last.ticks,!=,out-&gt;stat.ticks) \|\| OUTSIDE("F4",last.pid,!=,out-&gt;stat.pid) \|\| OUTSIDE("F4",last.ppid,!=,out-&gt;stat.ppid) \|\| differs_stat(&out-&gt;image,&image-&gt;after,SOURCE_SITE)) return invalid(ESTALE);</code> |
| [holder.c:4415](../../../../scripts/b4/d3a/holder.c#L4415) | `await_child_read` | both | Error from the preceding bounded proc read or comparison. <code>if (error != EAGAIN && error != ENODATA) { return invalid(error);</code> |
| [holder.c:4477](../../../../scripts/b4/d3a/holder.c#L4477) | `open_writer` | setup | No local row. <code>if (fd_stat(fd,&st) \|\| OUTSIDE("F4",(st.st_mode & S_IFMT),!=,S_IFREG) \|\| OUTSIDE("F4",st.st_uid,!=,1000) \|\| OUTSIDE("F4",(st.st_mode & 07777),!=,0600) \|\| OUTSIDE("F4",st.st_nlink,!=,1) \|\| OUTSIDE("F4",st.st_size,&lt;,2) \|\| OUTSIDE("F4",st.st_size,&gt;=,ROW_LIMIT)) return invalid(EPROTO);</code> |
| [holder.c:4551](../../../../scripts/b4/d3a/holder.c#L4551) | `bind_parked` | FAIL | <code>if (OUTSIDE("F4",q-&gt;birth.ticks,!=,reg-&gt;birth.ticks) \|\| OUTSIDE("F4",q-&gt;birth.uid,!=,reg-&gt;birth.uid) \|\| OUTSIDE("F4",q-&gt;birth.gid,!=,reg-&gt;birth.gid) \|\| OUTSIDE("F4",q-&gt;pidns,!=,reg-&gt;pidns) \|\| OUTSIDE("F4",q-&gt;mntns,!=,reg-&gt;mntns)) return invalid(ESTALE);</code> |
| [holder.c:4556](../../../../scripts/b4/d3a/holder.c#L4556) | `bind_parked` | FAIL | <code>if (OUTSIDE("F4",q-&gt;slots.count,!=,reg-&gt;slots.count)) return invalid(ESTALE);</code> |
| [holder.c:4559](../../../../scripts/b4/d3a/holder.c#L4559) | `bind_parked` | FAIL | <code>if (differs_slot(&q-&gt;slots.slots[j],&reg-&gt;slots.slots[j],SOURCE_SITE)) return invalid(ESTALE);</code> |
| [holder.c:4601](../../../../scripts/b4/d3a/holder.c#L4601) | `find_row_by` | FAIL | <code>if (!rc && (OUTSIDE("F4",(st.st_mode & S_IFMT),!=,S_IFREG) \|\| OUTSIDE("F4",(st.st_mode & 07777),!=,0600) \|\| OUTSIDE("F4",st.st_uid,!=,1000) \|\| OUTSIDE("F4",st.st_nlink,!=,1))) rc = invalid(ESTALE);</code> |
| [holder.c:4627](../../../../scripts/b4/d3a/holder.c#L4627) | `find_row_by` | FAIL | <code>if (OUTSIDE("F5",++offset,&gt;,STREAM_LIMIT) \|\| OUTSIDE("F5",used+1,&gt;=,sizeof(peer_record.storage))) { rc = invalid(E2BIG);</code> |
| [holder.c:4654](../../../../scripts/b4/d3a/holder.c#L4654) | `find_row_by` | both | <code>if (scan_value(&in,0,row) \|\| OUTSIDE("F6",(size_t)(in.end-in.p),!=,0) \|\| uint_field(*row,"schema_version",&schema) \|\| OUTSIDE("F4",schema,!=,1) \|\| text_field(*row,"domain","b4.d3a.fixture.v3") \|\| text_field(*row,"writer",writer) \|\| text_field(*row,"boot",session-&gt;boot) \|\| text_field(*row,"run_nonce",session-&gt;run) \|\| text_field(*row,"stimulus_nonce",session-&gt;stimulus) \|\| uint_field(*row,"prefix_len",&prefix) \|\| OUTSIDE("F4",prefix,!=,q-&gt;prefix.length) \|\| uint_field(*row,"seq",&seq) \|\| OUTSIDE("F4",seq,!=,q-&gt;seq+1) \|\| text_field(*row,"previous",q-&gt;prefix.proof) \|\| text_field(*row,"prior_prefix_sha256",q-&gt;prefix.digest) \|\| uint_field(*row,"cursor_end",&q-&gt;cursor) \|\| uint_field(*row,"loss_end",&q-&gt;loss) \|\| member(*row,"data",&peer_record.data)) { rc = invalid(EBADMSG);</code> |
| [holder.c:4733](../../../../scripts/b4/d3a/holder.c#L4733) | `read_checkpoint` | both | <code>if (read_ref(original,"ref",writer,&prior) \|\| OUTSIDE("F4",prior.seq+1,!=,ref-&gt;seq) \|\| differs_bytes(prior.prefix.proof,ref-&gt;previous,64,SOURCE_SITE) \|\| uint_field(original,"offset",&offset) \|\| OUTSIDE("F4",offset,!=,0) \|\| uint_field(original,"length",&length) \|\| OUTSIDE("F4",length,!=,prior.prefix.length) \|\| text_field(original,"sha256",prior.prefix.digest) \|\| text_field(peer_record.envelope,"prior_prefix_sha256",prior.prefix.digest) \|\| original_check(x-&gt;peer_dir,pin,&prior.prefix,&prior_check)) return invalid(EBADMSG);</code> |
| [holder.c:4753](../../../../scripts/b4/d3a/holder.c#L4753) | `read_checkpoint` | both | <code>if (find_row_by(x-&gt;peer_dir,writer,"native",NULL,NULL,NULL,ref-&gt;seq+i+1,true,&p-&gt;binding,until,&sync) \|\| member(peer_record.data,"call",&call) \|\| text_field(call,"cut","start") \|\| text_field(call,"object",i ? writer : "events.jsonl") \|\| success_call(peer_record.data,"call","fsync",&bounds) \|\| OUTSIDE("F4",bounds.count,!=,0) \|\| OUTSIDE("F4",bounds.begin,&lt;,previous)) return invalid(EPROTO);</code> |
| [holder.c:5560](../../../../scripts/b4/d3a/holder.c#L5560) | `closing_owners` | both | Delimiter or missing original field as decoded. <code>if ((i && (delimiter(&list,','))) \|\| scan_value(&list,0,&item)) return invalid(EBADMSG);</code> |
| [holder.c:5569](../../../../scripts/b4/d3a/holder.c#L5569) | `closing_owners` | both | <code>if (OUTSIDE("F1",j,&gt;=,3) \|\| OUTSIDE("F1",(owners[j].role != NULL),!=,0) \|\| uint_field(item,"number",&slot) \|\| OUTSIDE("F1",slot,&gt;,INT_MAX)) return invalid(EPROTO);</code> |
| [holder.c:5583](../../../../scripts/b4/d3a/holder.c#L5583) | `closing_owners` | both | <code>if (uint_field(item,"dev",&o-&gt;pin.dev) \|\| uint_field(item,"ino",&o-&gt;pin.ino) \|\| uint_field(item,"mnt_id",&o-&gt;pin.mount) \|\| OUTSIDE("F1",o-&gt;pin.dev,!=,expected-&gt;dev) \|\| OUTSIDE("F1",o-&gt;pin.ino,!=,expected-&gt;ino) \|\| OUTSIDE("F1",o-&gt;pin.mount,!=,expected-&gt;mount) \|\| (self && OUTSIDE("F1",o-&gt;number,!=,p-&gt;journal.fd))) return invalid(ESTALE);</code> |
| [holder.c:5585](../../../../scripts/b4/d3a/holder.c#L5585) | `closing_owners` | FAIL | <code>} return OUTSIDE("F1",(size_t)(list.end-list.p),!=,0) ? invalid(EBADMSG) : 0;</code> |
| [holder.c:5651](../../../../scripts/b4/d3a/holder.c#L5651) | `birth_field` | both | <code>if (member(object,key,&child) \|\| text_field(child,"cred_source","proc_status_real") \|\| uint_field(child,"pid",&birth-&gt;pid) \|\| uint_field(child,"uid",&birth-&gt;uid) \|\| uint_field(child,"gid",&birth-&gt;gid) \|\| uint_field(child,"start_ticks",&birth-&gt;ticks) \|\| digest_field(child,"exe_sha256",birth-&gt;digest) \|\| OUTSIDE("F2",birth-&gt;pid,==,0) \|\| OUTSIDE("F4",birth-&gt;pid,&gt;,INT_MAX)) return invalid(EBADMSG);</code> |
| [holder.c:5781](../../../../scripts/b4/d3a/holder.c#L5781) | `make_gate` | setup | No local row. <code>if (OUTSIDE("F4",s-&gt;subreaper,!=,1)) return invalid(EPROTO);</code> |
| [holder.c:5805](../../../../scripts/b4/d3a/holder.c#L5805) | `make_gate` | setup | No local row. <code>if (OUTSIDE("F4",(reader.st_mode & S_IFMT),!=,S_IFIFO) \|\| OUTSIDE("F4",reader.st_dev,!=,g-&gt;identity.st_dev) \|\| OUTSIDE("F4",reader.st_ino,!=,g-&gt;identity.st_ino) \|\| OUTSIDE("F4",(r & (O_ACCMODE\|O_NONBLOCK)),!=,O_RDONLY) \|\| OUTSIDE("F4",(w & (O_ACCMODE\|O_NONBLOCK)),!=,O_WRONLY) \|\| !(wfd & FD_CLOEXEC)) return invalid(EPROTO);</code> |
| [holder.c:5877](../../../../scripts/b4/d3a/holder.c#L5877) | `permit_gate` | both | <code>if (ABSENT(g-&gt;write &gt;= 0,"gate_writer") \|\| OUTSIDE("F4",g-&gt;read,&gt;=,0) \|\| OUTSIDE("F4",g-&gt;write_attempted,!=,0) \|\| OUTSIDE("F4",g-&gt;permits,!=,0) \|\| !registered_handle(local,reg) \|\| (ABSENT(driver-&gt;seq,"driver_handle") \|\| OUTSIDE("F4",str_length(driver-&gt;writer),!=,6) \|\| differs_bytes(driver-&gt;writer,"driver",6,SOURCE_SITE)) \|\| OUTSIDE("F4",holder_slots-&gt;after.pid,!=,binding-&gt;holder.pid) \|\| OUTSIDE("F4",helper_slots-&gt;after.pid,!=,(uint64_t)reg-&gt;pid) \|\| OUTSIDE("F4",helper_slots-&gt;after.ticks,!=,reg-&gt;ticks) \|\| (OUTSIDE("F4",str_length(checkpoint-&gt;writer),!=,6) \|\| differs_bytes(checkpoint-&gt;writer,"reader",6,SOURCE_SITE))) return invalid(EPROTO);</code> |
| [holder.c:5888](../../../../scripts/b4/d3a/holder.c#L5888) | `permit_gate` | FAIL | <code>if (OUTSIDE("F4",s-&gt;number,!=,g-&gt;write) \|\| OUTSIDE("F4",s-&gt;cloexec,!=,1) \|\| OUTSIDE("F4",(s-&gt;flags & O_ACCMODE),!=,O_WRONLY)) return invalid(EPROTO);</code> |
| [holder.c:5898](../../../../scripts/b4/d3a/holder.c#L5898) | `permit_gate` | FAIL | <code>if (OUTSIDE("F4",writers,!=,1) \|\| OUTSIDE("F4",helper_slots-&gt;inventory.count,!=,2) \|\| differs_slot(&helper_slots-&gt;inventory.slots[0],&reg-&gt;pipe,SOURCE_SITE) \|\| OUTSIDE("F4",reg-&gt;pipe.number,!=,3) \|\| OUTSIDE("F4",reg-&gt;pipe.target.st_dev,!=,g-&gt;identity.st_dev) \|\| OUTSIDE("F4",reg-&gt;pipe.target.st_ino,!=,g-&gt;identity.st_ino) \|\| OUTSIDE("F4",(reg-&gt;pipe.flags & O_ACCMODE),!=,O_RDONLY)) return invalid(EPROTO);</code> |
| [holder.c:5933](../../../../scripts/b4/d3a/holder.c#L5933) | `permit_gate` | BLOCKED | Propagated gate write failure with available native evidence. <code>if (rc) return invalid(saved);</code> |
| [holder.c:5958](../../../../scripts/b4/d3a/holder.c#L5958) | `pre_reader_create` | setup | No local row. <code>if (OUTSIDE("F4",s-&gt;mount,!=,owner.pin.mount) \|\| OUTSIDE("F4",s-&gt;ino,!=,owner.pin.ino) \|\| (s-&gt;flags & O_NONBLOCK)) return invalid(ESTALE);</code> |
| [holder.c:5964](../../../../scripts/b4/d3a/holder.c#L5964) | `pre_reader_create` | setup | No local row. <code>else return invalid(EPROTO);</code> |
| [holder.c:5967](../../../../scripts/b4/d3a/holder.c#L5967) | `pre_reader_create` | setup | No local row. <code>if (ends != 3) return invalid(ENODATA);</code> |
| [holder.c:5989](../../../../scripts/b4/d3a/holder.c#L5989) | `spawn_reader` | setup | Pre-fork gate and custody predicates before the holder writer opens. |
| [holder.c:6082](../../../../scripts/b4/d3a/holder.c#L6082) | `verified_helper_row` | both | <code>if (field_bytes(data,"birth",&b) \|\| birth_field(data,"observer",&owner) \|\| OUTSIDE("F4",owner.pid,!=,(uint64_t)observer) \|\| member(data,"proc_before",&before) \|\| member(data,"proc_after",&after) \|\| uint_field(data,"pidfd_number",&handle) \|\| member(data,"open_call",&call) \|\| uint_field(call,"rc",&opened) \|\| OUTSIDE("F4",opened,!=,handle) \|\| member(data,"poll_call",&call) \|\| uint_field(call,"rc",&rc) \|\| OUTSIDE("F2",rc,!=,0)) return invalid(ESTALE);</code> |
| [holder.c:6087](../../../../scripts/b4/d3a/holder.c#L6087) | `verified_helper_row` | both | <code>parked_task_json(&b,helper); return b.error \|\| OUTSIDE("F2",before.n,!=,b.used) \|\| OUTSIDE("F2",after.n,!=,b.used) \|\| differs_bytes(before.p,b.p,b.used,SOURCE_SITE) \|\| differs_bytes(after.p,b.p,b.used,SOURCE_SITE) ? invalid(ESTALE) : 0;</code> |
| [holder.c:6214](../../../../scripts/b4/d3a/holder.c#L6214) | `holder_protocol` | both | Scoped fork original or projection unavailable, or its measured op/object contradicts the helper creation record. |
| [holder.c:6312](../../../../scripts/b4/d3a/holder.c#L6312) | `holder_protocol` | both | <code>if (inventory_slots(child.proc,false,&slots) \|\| OUTSIDE("F4",slots.count,!=,1)) return invalid(EPROTO);</code> |
| [holder.c:6378](../../../../scripts/b4/d3a/holder.c#L6378) | `holder_protocol` | BLOCKED | Failure of a retained handle/proc descriptor close. The scheduled status comparison has its own measured_native site. |
| [holder.c:6388](../../../../scripts/b4/d3a/holder.c#L6388) | `holder_protocol` | both | <code>if (take_clock(&end) \|\| OUTSIDE("F5",end.m0,&gt;,until)) return invalid(ETIME);</code> |
| [holder.c:6599](../../../../scripts/b4/d3a/holder.c#L6599) | `holder_teardown` | FAIL | <code>if (!rc && (OUTSIDE("F1",st.st_dev,!=,p-&gt;journal.pin.dev) \|\| OUTSIDE("F1",st.st_ino,!=,p-&gt;journal.pin.ino))) rc=invalid(ESTALE);</code> |
| [reader.c:60](../../../../scripts/b4/d3a/reader.c#L60) | `reader_create_helper` | setup | No local row. <code>if (r-&gt;helper \|\| r-&gt;disarmed) return invalid(EALREADY);</code> |
| [reader.c:99](../../../../scripts/b4/d3a/reader.c#L99) | `reader_seize` | both | <code>if (ABSENT(r-&gt;helper &gt; 0,"helper_pid") \|\| ABSENT(!r-&gt;disarmed,"armed_reader") \|\| OUTSIDE("F2",r-&gt;seized,!=,0)) return invalid(EINVAL);</code> |
| [reader.c:109](../../../../scripts/b4/d3a/reader.c#L109) | `reader_interrupt` | BLOCKED | Named prerequisite unavailable. <code>if (ABSENT(r-&gt;seized,"seized_helper") \|\| ABSENT(!r-&gt;disarmed,"armed_reader")) return invalid(EINVAL);</code> |
| [reader.c:147](../../../../scripts/b4/d3a/reader.c#L147) | `reader_event` | FAIL | <code>if (OUTSIDE("F2",s-&gt;tid,&lt;=,0) \|\| outside_set("owned_wait_tid",SOURCE_SITE,s-&gt;tid,(long[]){r-&gt;helper,r-&gt;child},r-&gt;child ? 2 : 1) \|\| OUTSIDE("F2",(s-&gt;status & 0xff),!=,0x7f) \|\| OUTSIDE("F2",WSTOPSIG(s-&gt;status),!=,SIGTRAP) \|\| outside_set("event_code",SOURCE_SITE,s-&gt;event,(long[]){PTRACE_EVENT_FORK,PTRACE_EVENT_EXEC,PTRACE_EVENT_EXIT},3)) return invalid(EPROTO);</code> |
| [reader.c:157](../../../../scripts/b4/d3a/reader.c#L157) | `reader_event` | FAIL | <code>if (OUTSIDE("F2",s-&gt;tid,!=,r-&gt;helper) \|\| OUTSIDE("F2",r-&gt;child,!=,0) \|\| OUTSIDE("F2",s-&gt;event_msg,==,0) \|\| OUTSIDE("F2",s-&gt;event_msg,&gt;,INT32_MAX)) return invalid(EPROTO);</code> |
| [reader.c:172](../../../../scripts/b4/d3a/reader.c#L172) | `reader_syscall` | FAIL | <code>if (OUTSIDE("F2",s-&gt;tid,&lt;=,0) \|\| outside_set("owned_wait_tid",SOURCE_SITE,s-&gt;tid,(long[]){r-&gt;helper,r-&gt;child},r-&gt;child ? 2 : 1) \|\| OUTSIDE("F2",(s-&gt;status & 0xff),!=,0x7f) \|\| OUTSIDE("F2",s-&gt;event,!=,0) \|\| OUTSIDE("F2",WSTOPSIG(s-&gt;status),!=,(SIGTRAP \| 0x80))) return invalid(EPROTO);</code> |
| [reader.c:196](../../../../scripts/b4/d3a/reader.c#L196) | `reader_exit_only` | FAIL | <code>if (OUTSIDE("F2",s-&gt;tid,&lt;=,0) \|\| outside_set("owned_wait_tid",SOURCE_SITE,s-&gt;tid,(long[]){r-&gt;helper,r-&gt;child},r-&gt;child ? 2 : 1) \|\| OUTSIDE("F2",(s-&gt;status & 0xff),!=,0x7f) \|\| OUTSIDE("F2",WSTOPSIG(s-&gt;status),!=,SIGTRAP) \|\| OUTSIDE("F2",((unsigned)s-&gt;status &gt;&gt; 16),!=,PTRACE_EVENT_EXIT)) return invalid(EPROTO);</code> |
| [reader.c:209](../../../../scripts/b4/d3a/reader.c#L209) | `reader_reap` | both | <code>if (ABSENT(bound &gt; 0,"owned_child") \|\| OUTSIDE("F2",terminal-&gt;si_pid,!=,bound) \|\| outside_set("terminal_code",SOURCE_SITE,terminal-&gt;si_code,(long[]){CLD_EXITED,CLD_KILLED,CLD_DUMPED},3)) return invalid(EINVAL);</code> |
| [reader.c:232](../../../../scripts/b4/d3a/reader.c#L232) | `check_dir` | FAIL | <code>if (OUTSIDE("F3",s-&gt;st_dev,!=,expected-&gt;stat.st_dev) \|\| OUTSIDE("F3",s-&gt;st_ino,!=,expected-&gt;stat.st_ino) \|\| OUTSIDE("F3",s-&gt;st_uid,!=,expected-&gt;stat.st_uid) \|\| OUTSIDE("F3",s-&gt;st_mode,!=,expected-&gt;stat.st_mode) \|\| OUTSIDE("F3",(s-&gt;st_mode & S_IFMT),!=,S_IFDIR) \|\| OUTSIDE("F1",s-&gt;st_mode & 0022,!=,0) \|\| OUTSIDE("F3",actual-&gt;mount,!=,expected-&gt;mount)) return invalid(ESTALE);</code> |
| [reader.c:286](../../../../scripts/b4/d3a/reader.c#L286) | `pin_pack` | FAIL | Stable bytes, hash, dev, ino, mode and mtime, plus current custody. Mount and full stat equality apply only with a run pin. |
| [reader.c:301](../../../../scripts/b4/d3a/reader.c#L301) | `recheck_pack` | FAIL | <code>if (!rc && (differs_stat(&pin-&gt;leaf.after, &retained-&gt;before,SOURCE_SITE) \|\| OUTSIDE("F3",pin-&gt;leaf.mount,!=,retained-&gt;mount) \|\| differs_bytes(pin-&gt;leaf.sha256, retained-&gt;sha256, 64,SOURCE_SITE))) rc = invalid(ESTALE);</code> |
| [reader.c:321](../../../../scripts/b4/d3a/reader.c#L321) | `recheck_pack` | both | Retained-fd evidence and independently captured name recheck. <code>last_native_failure = retained_native; return invalid(retained_error);</code> |
| [reader.c:378](../../../../scripts/b4/d3a/reader.c#L378) | `map_piece` | FAIL | <code>if (CONTRADICTS("F3","mapping_count",1+(int)v-&gt;selected_found,&gt;,1)) return invalid(EPROTO);</code> |
| [reader.c:385](../../../../scripts/b4/d3a/reader.c#L385) | `map_piece` | FAIL | <code>if (OUTSIDE("F3",m-&gt;dev,!=,image-&gt;before.st_dev) \|\| OUTSIDE("F3",m-&gt;ino,!=,image-&gt;before.st_ino) \|\| OUTSIDE("F3",m-&gt;perms[0],!=,'r') \|\| OUTSIDE("F3",m-&gt;perms[1],!=,'-') \|\| (instruction && OUTSIDE("F3",m-&gt;perms[2],!=,'x'))) return invalid(EPROTO);</code> |
| [reader.c:389](../../../../scripts/b4/d3a/reader.c#L389) | `map_piece` | FAIL | <code>if (OUTSIDE("F5",m-&gt;offset,&gt;,UINT64_MAX-(ptr-m-&gt;start)) \|\| __builtin_add_overflow(m-&gt;offset,ptr-m-&gt;start,&v-&gt;computed) \|\| OUTSIDE("F3",v-&gt;computed,!=,range-&gt;offset)) return invalid(ERANGE);</code> |
| [reader.c:395](../../../../scripts/b4/d3a/reader.c#L395) | `map_piece` | FAIL | <code>if (OUTSIDE("F5",m-&gt;offset,&gt;,UINT64_MAX-(m-&gt;end-m-&gt;start)) \|\| __builtin_add_overflow(m-&gt;offset,m-&gt;end-m-&gt;start,&high)) return invalid(EOVERFLOW);</code> |
| [reader.c:398](../../../../scripts/b4/d3a/reader.c#L398) | `map_piece` | FAIL | <code>if (OUTSIDE("F3",++v-&gt;aliases_seen,&gt;,32)) return invalid(E2BIG);</code> |
| [reader.c:401](../../../../scripts/b4/d3a/reader.c#L401) | `map_piece` | FAIL | <code>if (OUTSIDE("F3",m-&gt;perms[1],==,'w')) return invalid(EPROTO);</code> |
| [reader.c:415](../../../../scripts/b4/d3a/reader.c#L415) | `literal_at` | both | <code>if (!range-&gt;length \|\| OUTSIDE("F3",range-&gt;offset,&gt;,expected-&gt;bytes) \|\| OUTSIDE("F3",range-&gt;length,&gt;,expected-&gt;bytes-range-&gt;offset) \|\| OUTSIDE("F3",pointer,&gt;,UINT64_MAX-range-&gt;length)) return invalid(ERANGE);</code> |
| [reader.c:420](../../../../scripts/b4/d3a/reader.c#L420) | `literal_at` | FAIL | <code>if (differs_stat(&actual-&gt;before,&expected-&gt;before,SOURCE_SITE) \|\| differs_bytes(actual-&gt;sha256,expected-&gt;sha256,64,SOURCE_SITE)) return invalid(ESTALE);</code> |
| [reader.c:430](../../../../scripts/b4/d3a/reader.c#L430) | `literal_at` | FAIL | <code>if (differs_bytes(buf,range-&gt;bytes+n,got,SOURCE_SITE)) return invalid(EBADMSG);</code> |
| [reader.c:657](../../../../scripts/b4/d3a/reader.c#L657) | `release_record` | FAIL | <code>if (OUTSIDE("F3",x-&gt;check_call.end.m0,&gt;,v.status_call.begin.m1)) return invalid(ERANGE);</code> |
| [reader.c:705](../../../../scripts/b4/d3a/reader.c#L705) | `subject_resume` | both | <code>if (OUTSIDE("F3",s-&gt;tid,&lt;=,0) \|\| OUTSIDE("F3",s-&gt;tid,!=,r-&gt;child) \|\| ABSENT(r-&gt;seized,"seized_tracee")) return invalid(EPROTO);</code> |
| [reader.c:707](../../../../scripts/b4/d3a/reader.c#L707) | `subject_resume` | BLOCKED | Named prerequisite unavailable. <code>if (!exiting && (ABSENT(!r-&gt;disarmed,"armed_reader") \|\| ABSENT(!x-&gt;veto,"live_holder"))) return invalid(ECANCELED);</code> |
| [reader.c:712](../../../../scripts/b4/d3a/reader.c#L712) | `subject_resume` | FAIL | <code>if (OUTSIDE("F3",release,!=,close_entry) \|\| (release && (OUTSIDE("F4",r-&gt;release_issued,!=,0) \|\| differs_ref(stop_ref,&x-&gt;transfer.held,SOURCE_SITE)))) return invalid(EPROTO);</code> |
| [reader.c:716](../../../../scripts/b4/d3a/reader.c#L716) | `subject_resume` | FAIL | <code>if (exiting && (OUTSIDE("F2",(s-&gt;status & 0xff),!=,0x7f) \|\| OUTSIDE("F3",WSTOPSIG(s-&gt;status),!=,SIGTRAP) \|\| OUTSIDE("F3",(unsigned)s-&gt;status &gt;&gt; 16,!=,PTRACE_EVENT_EXIT))) return invalid(EPROTO);</code> |
| [reader.c:748](../../../../scripts/b4/d3a/reader.c#L748) | `subject_resume` | FAIL | <code>if (OUTSIDE("F5",x-&gt;transfer.run_start,&gt;,UINT64_MAX-UINT64_C(10000000000)) \|\| __builtin_add_overflow(x-&gt;transfer.run_start,UINT64_C(10000000000),&limit) \|\| (release && deadline(x-&gt;transfer.run_start,x-&gt;transfer.arm_begin,&limit))) return invalid(EOVERFLOW);</code> |
| [reader.c:821](../../../../scripts/b4/d3a/reader.c#L821) | `observed_task` | FAIL | <code>if (OUTSIDE("F3",task-&gt;stat.state,!=,'t') \|\| OUTSIDE("F3",task-&gt;stat.ticks,!=,x-&gt;stream.subject-&gt;ticks) \|\| OUTSIDE("F3",task-&gt;stat.ppid,!=,x-&gt;stream.actor-&gt;pid) \|\| OUTSIDE("F3",task-&gt;tracer,!=,x-&gt;stream.actor-&gt;pid) \|\| OUTSIDE("F3",task-&gt;tgid,!=,(uint64_t)l-&gt;reader-&gt;child) \|\| differs_stat(&task-&gt;exe,&image-&gt;after,SOURCE_SITE) \|\| differs_stat(&image-&gt;after,&l-&gt;subject-&gt;image.after,SOURCE_SITE) \|\| differs_bytes(image-&gt;sha256,l-&gt;subject-&gt;image.sha256,64,SOURCE_SITE)) return invalid(ESTALE);</code> |
| [reader.c:865](../../../../scripts/b4/d3a/reader.c#L865) | `observe_subject_cut` | FAIL | <code>if (OUTSIDE("F3",(unsigned)cut,&gt;=,sizeof(numbers)/sizeof(numbers[0])) \|\| OUTSIDE("F3",s-&gt;tid,!=,l-&gt;reader-&gt;child)) return invalid(EPROTO);</code> |
| [reader.c:873](../../../../scripts/b4/d3a/reader.c#L873) | `observe_subject_cut` | both | <code>if (OUTSIDE("F3",s-&gt;info.op,!=,(entry ? PTRACE_SYSCALL_INFO_ENTRY : PTRACE_SYSCALL_INFO_EXIT)) \|\| (entry && OUTSIDE("F3",s-&gt;info.entry.nr,!=,(uint64_t)numbers[cut])) \|\| (!entry && (OUTSIDE("F3",s-&gt;info.exit.is_error,!=,0) \|\| ABSENT(l-&gt;entry.seq,"matched_entry")))) return invalid(EPROTO);</code> |
| [reader.c:894](../../../../scripts/b4/d3a/reader.c#L894) | `observe_subject_cut` | FAIL | <code>if (OUTSIDE("F3",(int64_t)a[0],!=,AT_FDCWD) \|\| OUTSIDE("F3",a[2],!=,(O_RDONLY\|O_CLOEXEC\|O_NOFOLLOW)) \|\| OUTSIDE("F3",a[3],!=,0)) return invalid(EPROTO);</code> |
| [reader.c:910](../../../../scripts/b4/d3a/reader.c#L910) | `observe_subject_cut` | FAIL | <code>if (OUTSIDE("F3",st.st_dev,!=,l-&gt;pack-&gt;chain[0].stat.st_dev) \|\| OUTSIDE("F3",st.st_ino,!=,l-&gt;pack-&gt;chain[0].stat.st_ino) \|\| OUTSIDE("F3",mnt,!=,l-&gt;pack-&gt;chain[0].mount)) return invalid(ESTALE);</code> |
| [reader.c:922](../../../../scripts/b4/d3a/reader.c#L922) | `observe_subject_cut` | FAIL | <code>if (OUTSIDE("F3",s-&gt;info.exit.rval,&lt;,0) \|\| OUTSIDE("F3",s-&gt;info.exit.rval,&gt;,INT_MAX)) return invalid(EPROTO);</code> |
| [reader.c:932](../../../../scripts/b4/d3a/reader.c#L932) | `observe_subject_cut` | FAIL | <code>if (differs_stat(&o-&gt;target,&l-&gt;pack-&gt;leaf.after,SOURCE_SITE) \|\| OUTSIDE("F3",o-&gt;mount,!=,l-&gt;pack-&gt;leaf.mount) \|\| OUTSIDE("F3",o-&gt;ino,!=,o-&gt;target.st_ino) \|\| OUTSIDE("F3",(o-&gt;flags & O_ACCMODE),!=,O_RDONLY) \|\| OUTSIDE("F3",o-&gt;cloexec,!=,1)) return invalid(ESTALE);</code> |
| [reader.c:941](../../../../scripts/b4/d3a/reader.c#L941) | `observe_subject_cut` | FAIL | <code>if (differs_slot(&slot,&l-&gt;opened,SOURCE_SITE)) return invalid(ESTALE);</code> |
| [reader.c:947](../../../../scripts/b4/d3a/reader.c#L947) | `observe_subject_cut` | FAIL | <code>if (OUTSIDE("F3",a[0],!=,CLOCK_MONOTONIC) \|\| OUTSIDE("F3",a[1],!=,0) \|\| OUTSIDE("F3",a[3],!=,0)) return invalid(EPROTO);</code> |
| [reader.c:952](../../../../scripts/b4/d3a/reader.c#L952) | `observe_subject_cut` | FAIL | <code>if (OUTSIDE("F3",s-&gt;info.exit.rval,!=,0)) { return invalid(EPROTO);</code> |
| [reader.c:959](../../../../scripts/b4/d3a/reader.c#L959) | `observe_subject_cut` | FAIL | <code>if (OUTSIDE("F3",im-&gt;timespec.length,!=,sizeof(times))) return invalid(EPROTO);</code> |
| [reader.c:963](../../../../scripts/b4/d3a/reader.c#L963) | `observe_subject_cut` | FAIL | <code>if (OUTSIDE("F3",times[0],!=,0) \|\| OUTSIDE("F3",times[1],!=,50000000)) return invalid(EPROTO);</code> |
| [reader.c:981](../../../../scripts/b4/d3a/reader.c#L981) | `observe_subject_cut` | FAIL | <code>if (OUTSIDE("F3",s-&gt;info.entry.args[0],!=,(uint64_t)l-&gt;slot) \|\| OUTSIDE("F3",h.arg0,!=,(uint64_t)l-&gt;slot) \|\| OUTSIDE("F3",h.nr,!=,__NR_close) \|\| differs_slot(&h.slot,&l-&gt;opened,SOURCE_SITE) \|\| OUTSIDE("F3",h.task.tid,!=,(uint64_t)s-&gt;tid) \|\| OUTSIDE("F3",s-&gt;stop_ns,&lt;,l-&gt;open_return_ns) \|\| OUTSIDE("F3",s-&gt;stop_ns-l-&gt;open_return_ns,&lt;,50000000)) return invalid(EPROTO);</code> |
| [reader.c:1007](../../../../scripts/b4/d3a/reader.c#L1007) | `observe_subject_cut` | FAIL | <code>if (OUTSIDE("F3",l-&gt;reader-&gt;release_issued,!=,1) \|\| OUTSIDE("F3",s-&gt;info.exit.rval,!=,0)) return invalid(EPROTO);</code> |
| [reader.c:1015](../../../../scripts/b4/d3a/reader.c#L1015) | `observe_subject_cut` | FAIL | <code>if (OUTSIDE("F3",s-&gt;info.entry.args[0],!=,0)) return invalid(EPROTO);</code> |
| [reader.c:1064](../../../../scripts/b4/d3a/reader.c#L1064) | `birth_notification` | FAIL | <code>if (OUTSIDE("F2",s-&gt;tid,&lt;=,0) \|\| OUTSIDE("F2",(s-&gt;status & 0xff),!=,0x7f) \|\| OUTSIDE("F2",b-&gt;joined,!=,0)) return invalid(EPROTO);</code> |
| [reader.c:1071](../../../../scripts/b4/d3a/reader.c#L1071) | `birth_notification` | both | <code>if (ABSENT(b-&gt;have_clone,"clone_entry") \|\| OUTSIDE("F2",b-&gt;have_initial,!=,0) \|\| OUTSIDE("F2",s-&gt;event,!=,PTRACE_EVENT_STOP) \|\| OUTSIDE("F2",WSTOPSIG(s-&gt;status),!=,SIGTRAP) \|\| (b-&gt;have_fork && OUTSIDE("F2",s-&gt;tid,!=,r-&gt;child))) return invalid(EPROTO);</code> |
| [reader.c:1080](../../../../scripts/b4/d3a/reader.c#L1080) | `birth_notification` | both | <code>if (ABSENT(b-&gt;have_clone,"clone_entry") \|\| OUTSIDE("F2",b-&gt;have_fork,!=,0) \|\| reader_event(r,s)) return invalid(EPROTO);</code> |
| [reader.c:1084](../../../../scripts/b4/d3a/reader.c#L1084) | `birth_notification` | FAIL | <code>if (b-&gt;have_initial && OUTSIDE("F2",b-&gt;initial.tid,!=,r-&gt;child)) return invalid(EPROTO);</code> |
| [reader.c:1139](../../../../scripts/b4/d3a/reader.c#L1139) | `join_birth` | both | <code>if (ABSENT(b-&gt;have_fork,"creator_event") \|\| ABSENT(b-&gt;have_return,"clone_return") \|\| ABSENT(b-&gt;have_initial,"newborn_stop") \|\| OUTSIDE("F2",b-&gt;joined,!=,0) \|\| ABSENT(!r-&gt;disarmed,"armed_reader")) return invalid(ENODATA);</code> |
| [reader.c:1143](../../../../scripts/b4/d3a/reader.c#L1143) | `join_birth` | FAIL | <code>if (OUTSIDE("F2",b-&gt;initial.tid,!=,(pid_t)b-&gt;fork.event_msg) \|\| OUTSIDE("F2",b-&gt;returned.info.exit.rval,!=,b-&gt;initial.tid) \|\| OUTSIDE("F2",r-&gt;child,!=,b-&gt;initial.tid)) return invalid(EPROTO);</code> |
| [reader.c:1148](../../../../scripts/b4/d3a/reader.c#L1148) | `join_birth` | both | <code>if (sample_task(b-&gt;child.proc,b-&gt;child.handle,r-&gt;child,&b-&gt;initial_task) \|\| OUTSIDE("F2",b-&gt;initial_task.stat.ticks,!=,b-&gt;child.before.ticks) \|\| OUTSIDE("F2",b-&gt;initial_task.stat.ppid,!=,(uint64_t)self)) return invalid(ESTALE);</code> |
| [reader.c:1156](../../../../scripts/b4/d3a/reader.c#L1156) | `join_birth` | FAIL | <code>if (OUTSIDE("F2",v-&gt;tid,!=,(uint64_t)r-&gt;child) \|\| OUTSIDE("F2",v-&gt;tgid,!=,v-&gt;tid) \|\| OUTSIDE("F2",v-&gt;tracer,!=,(uint64_t)self) \|\| OUTSIDE("F2",v-&gt;stat.state,!=,'t') \|\| OUTSIDE("F2",v-&gt;pidns,!=,pidns) \|\| OUTSIDE("F2",v-&gt;mntns,!=,mntns)) return invalid(EPROTO);</code> |
| [reader.c:1194](../../../../scripts/b4/d3a/reader.c#L1194) | `exec_entry` | FAIL | <code>if (OUTSIDE("F2",s-&gt;info.op,!=,PTRACE_SYSCALL_INFO_ENTRY) \|\| OUTSIDE("F2",s-&gt;info.entry.nr,!=,__NR_execveat) \|\| OUTSIDE("F2",a[0],!=,4) \|\| OUTSIDE("F2",a[3],!=,0) \|\| OUTSIDE("F2",a[4],!=,AT_EMPTY_PATH) \|\| OUTSIDE("F2",s-&gt;info.instruction_pointer,&lt;,2)) return invalid(EPROTO);</code> |
| [reader.c:1205](../../../../scripts/b4/d3a/reader.c#L1205) | `exec_entry` | FAIL | <code>if (OUTSIDE("F2",im-&gt;empty.length,!=,1) \|\| OUTSIDE("F2",im-&gt;empty.bytes[0],!=,0) \|\| OUTSIDE("F2",im-&gt;argv.length,!=,sizeof(v-&gt;argv))) return invalid(EPROTO);</code> |
| [reader.c:1210](../../../../scripts/b4/d3a/reader.c#L1210) | `exec_entry` | FAIL | <code>if (OUTSIDE("F2",v-&gt;argv[1],!=,0) \|\| OUTSIDE("F2",im-&gt;name.length,!=,sizeof("b4-fixture-subject")) \|\| differs_bytes(im-&gt;name.bytes,"b4-fixture-subject",im-&gt;name.length,SOURCE_SITE)) return invalid(EPROTO);</code> |
| [reader.c:1221](../../../../scripts/b4/d3a/reader.c#L1221) | `exec_entry` | FAIL | <code>if (OUTSIDE("F2",v-&gt;before.count,!=,1) \|\| OUTSIDE("F2",slot-&gt;number,!=,4) \|\| OUTSIDE("F2",slot-&gt;cloexec,!=,1) \|\| differs_stat(&slot-&gt;target,&subject-&gt;after,SOURCE_SITE) \|\| OUTSIDE("F2",slot-&gt;mount,!=,subject-&gt;mount) \|\| OUTSIDE("F2",slot-&gt;ino,!=,subject-&gt;after.st_ino)) return invalid(EPROTO);</code> |
| [reader.c:1236](../../../../scripts/b4/d3a/reader.c#L1236) | `exec_event` | both | <code>if (ABSENT(birth-&gt;joined,"birth_join") \|\| ABSENT(v-&gt;entry,"exec_entry") \|\| OUTSIDE("F2",v-&gt;event,!=,0) \|\| OUTSIDE("F2",s-&gt;tid,!=,r-&gt;child) \|\| OUTSIDE("F2",s-&gt;event,!=,PTRACE_EVENT_EXEC) \|\| reader_event(r,s)) return invalid(EPROTO);</code> |
| [reader.c:1246](../../../../scripts/b4/d3a/reader.c#L1246) | `exec_event` | FAIL | <code>if (OUTSIDE("F2",v-&gt;former_tid,!=,(uint64_t)s-&gt;tid) \|\| OUTSIDE("F2",v-&gt;after.count,!=,0) \|\| differs_stat(&v-&gt;post_task.exe,&im-&gt;image.after,SOURCE_SITE) \|\| differs_bytes(v-&gt;post_image.sha256,im-&gt;image.sha256,64,SOURCE_SITE) \|\| OUTSIDE("F2",v-&gt;post_task.stat.ticks,!=,birth-&gt;initial_task.stat.ticks)) return invalid(ESTALE);</code> |
| [reader.c:1260](../../../../scripts/b4/d3a/reader.c#L1260) | `advance_subject` | BLOCKED | Named prerequisite unavailable. <code>if (ABSENT(!l-&gt;reader-&gt;disarmed,"armed_reader") \|\| ABSENT(!l-&gt;exchange-&gt;veto,"live_holder") \|\| ABSENT(l-&gt;reader-&gt;seized,"seized_tracee")) return invalid(ECANCELED);</code> |
| [reader.c:1275](../../../../scripts/b4/d3a/reader.c#L1275) | `continue_subject` | BLOCKED | Named prerequisite unavailable. <code>if (ABSENT(l-&gt;exchange-&gt;received_ref.seq,"response_ref") \|\| ABSENT(l-&gt;exchange-&gt;transfer.consume_durable.seq,"consume_durable_ref")) return invalid(ENODATA);</code> |
| [reader.c:1324](../../../../scripts/b4/d3a/reader.c#L1324) | `next_subject` | FAIL | <code>if (OUTSIDE("F3",s-&gt;tid,!=,l-&gt;reader-&gt;helper)) return invalid(EPROTO);</code> |
| [reader.c:1345](../../../../scripts/b4/d3a/reader.c#L1345) | `trace_subject` | both | <code>if (ABSENT(barriers,"custody_barriers") \|\| ABSENT(barriers-&gt;register_fd,"registration_operation") \|\| ABSENT(r-&gt;seized,"seized_tracee") \|\| ABSENT(!r-&gt;disarmed,"armed_reader") \|\| ABSENT(!x-&gt;veto,"live_holder") \|\| OUTSIDE("F2",first-&gt;tid,!=,r-&gt;child)) return invalid(EINVAL);</code> |
| [reader.c:1349](../../../../scripts/b4/d3a/reader.c#L1349) | `trace_subject` | FAIL | <code>if (OUTSIDE("F5",x-&gt;transfer.run_start,&gt;,UINT64_MAX-UINT64_C(10000000000)) \|\| __builtin_add_overflow(x-&gt;transfer.run_start,UINT64_C(10000000000),&run_limit)) return invalid(EOVERFLOW);</code> |
| [reader.c:1437](../../../../scripts/b4/d3a/reader.c#L1437) | `range_at` | setup | No local row. <code>if (text_field(v,"hex","0f05") \|\| uint_field(v,"address",&address) \|\| uint_field(v,"ip",&end) \|\| OUTSIDE("F3",address,&gt;,UINT64_MAX-2) \|\| OUTSIDE("F3",end,!=,address+2)) return invalid(EBADMSG);</code> |
| [reader.c:1450](../../../../scripts/b4/d3a/reader.c#L1450) | `range_at` | setup | No local row. <code>if (uint_field(v,"length",&range-&gt;length) \|\| !range-&gt;length \|\| OUTSIDE("F3",range-&gt;length,&gt;,cap) \|\| member(v,"hex",&hex) \|\| OUTSIDE("F3",hex.n,!=,2*range-&gt;length+2) \|\| OUTSIDE("F3",*hex.p,!=,'"')) return invalid(EBADMSG);</code> |
| [reader.c:1456](../../../../scripts/b4/d3a/reader.c#L1456) | `range_at` | setup | No local row. <code>if (number(&digits,16,&byte) \|\| OUTSIDE("F6",digits-pair,!=,2)) return invalid(EBADMSG);</code> |
| [reader.c:1527](../../../../scripts/b4/d3a/reader.c#L1527) | `pin_public_input` | both | <code>if ((i && (delimiter(&list,','))) \|\| scan_value(&list,0,&item) \|\| member(item,"stat",&stat) \|\| uint_field(item,"mnt_id",&dirs[i].mount) \|\| uint_field(stat,"dev",&dirs[i].stat.st_dev) \|\| uint_field(stat,"ino",&dirs[i].stat.st_ino) \|\| uint_field(stat,"mode",&mode) \|\| OUTSIDE("F3",mode,&gt;,UINT_MAX) \|\| uint_field(stat,"uid",&uid) \|\| OUTSIDE("F3",uid,!=,1000)) return invalid(EBADMSG);</code> |
| [reader.c:1567](../../../../scripts/b4/d3a/reader.c#L1567) | `bootstrap_step` | both | <code>if (ABSENT(!m-&gt;r.disarmed,"armed_reader") \|\| ABSENT(m-&gt;r.seized,"seized_helper") \|\| (stop-&gt;tid != m-&gt;r.helper && (OUTSIDE("F2",stop-&gt;tid,!=,m-&gt;r.child) \|\| ABSENT(m-&gt;birth.joined,"birth_join") \|\| OUTSIDE("F2",m-&gt;exec.event,!=,0))) \|\| (exiting && OUTSIDE("F2",stop-&gt;event,!=,PTRACE_EVENT_EXIT))) return invalid(EPROTO);</code> |
| [reader.c:1668](../../../../scripts/b4/d3a/reader.c#L1668) | `drain_exit` | BLOCKED | Actual exit_only result and clock bounds. <code>return -1; return ended ? invalid(saved) : 0;</code> |
| [reader.c:1716](../../../../scripts/b4/d3a/reader.c#L1716) | `drain_known` | BLOCKED | Child account and last native call; first_error propagation alone is not a second causal observation. <code>if (!remaining) return first_error ? invalid(first_error) : 0;</code> |
| [reader.c:1730](../../../../scripts/b4/d3a/reader.c#L1730) | `drain_known` | FAIL | Owned TID versus consumed wait TID. <code>} return invalid(EPROTO);</code> |
| [reader.c:1821](../../../../scripts/b4/d3a/reader.c#L1821) | `gated_prefix` | both | <code>if (OUTSIDE("F2",s.info.entry.nr,!=,__NR_read) \|\| OUTSIDE("F2",s.info.entry.args[0],!=,3) \|\| OUTSIDE("F2",s.info.entry.args[2],!=,1) \|\| simple_stop(m,&s,"stop","launcher_gate_read",NULL,&read) \|\| bootstrap_step(m,&s,&read,false) \|\| wait_stop(m,&s) \|\| OUTSIDE("F2",s.tid,!=,m-&gt;r.helper) \|\| reader_syscall(&m-&gt;r,&s)) return invalid(EPROTO);</code> |
| [reader.c:1848](../../../../scripts/b4/d3a/reader.c#L1848) | `gated_prefix` | both | <code>if (inventory_slots(m-&gt;helper.proc,false,&inv) \|\| OUTSIDE("F2",inv.count,!=,1) \|\| differs_slot(&inv.slots[0],&m-&gt;gated.slots.slots[1],SOURCE_SITE)) return invalid(ESTALE);</code> |
| [reader.c:2147](../../../../scripts/b4/d3a/reader.c#L2147) | `bind_holder` | both | <code>if (bind_child(birth-&gt;pid,stat.ppid,birth-&gt;ticks,&h) \|\| OUTSIDE("F3",h.after.uid,!=,birth-&gt;uid) \|\| OUTSIDE("F3",h.after.gid,!=,birth-&gt;gid) \|\| OUTSIDE("F3",h.after.pidns,!=,p-&gt;self-&gt;pidns) \|\| differs_stat(&h.after.exe,&m-&gt;holder_image.after,SOURCE_SITE) \|\| differs_bytes(birth-&gt;digest,m-&gt;holder_image.sha256,64,SOURCE_SITE)) return invalid(ESTALE);</code> |
| [reader.c:2262](../../../../scripts/b4/d3a/reader.c#L2262) | `reader_protocol` | setup | Helper slots checked before reader opens its original. A surviving driver must account for refusal at this cut. |
| [reader.c:2348](../../../../scripts/b4/d3a/reader.c#L2348) | `reader_protocol` | FAIL | <code>if (OUTSIDE("F3",end.m0,&gt;,m-&gt;until)) return invalid(ETIME);</code> |
| [reader.c:2647](../../../../scripts/b4/d3a/reader.c#L2647) | `main` | FAIL | <code>if (!rc && (differs_stat(&retained.before,&m.pack.leaf.after,SOURCE_SITE) \|\| OUTSIDE("F1",retained.mount,!=,m.pack.leaf.mount) \|\| differs_bytes(retained.sha256,m.pack.leaf.sha256,64,SOURCE_SITE))) rc=invalid(ESTALE);</code> |

## Round ten · Python implementation stopped at MUST-5

**Measurement NOT-RUN. No round-ten build or controls installation.** The Python source and its four changed offline tests are work in progress. The manifest already in the journal pins earlier reader and holder sources. Its counts and seals describe the previous installation.

### R7 producer conflict

At reader.c:1942 the enrolled stream switches to the newborn subject. At reader.c:2000–2005 the reader checks that it received the helper's exit event and issues its exit-only continuation. At reader.c:1584 the resume payload records the helper's TID and its exit-event Ref. At reader.c:1586 it emits that payload on the newborn subject's stream. The shared emitter at holder.c:2488–2491 selects the envelope birth, TID and next task sequence from that stream. The helper's terminal and reap take their task identity separately at holder.c:3245–3256. The contradiction is in the intervening resume row.

Design lines 98, 102, 122 and 302 require a task-attributed continuation of the registered exit stop. The required producer contract is a reader resume with the helper birth and TID, the helper's next task sequence, the helper exit-event Ref, and the actual continuation request, target and native return. Python replay at parent.py:652 and :1647 compares the two original records. An isolated in-memory comparison of this producer shape selected FAIL at exit_continuation_task with expected helper TID 102 and measured envelope TID 101. These are synthetic IDs. Neither principal was launched.

### Work through the boundary

| Item | Python sites | State |
|---|---|---|
| 1 | parent.py:1065 | Stable byte and stat fields selected uniformly. Both observed mount IDs retained. |
| 2 | parent.py:3180, :3225, :3289, :3830, :3845, :3904, :4781 | Updated park order, checked frame fields, moved the driver handle acquisition, added registration rechecks and pre-writer diagnostic retention. |
| 3 | parent.py:666, :3533, :3544, :3601 | Added enumerator subtraction and raw operand retention on post-close mismatch. |
| 4 | parent.py:1659, :2291, :2296, :4626 | Added scheduled status handling, source-counter checks and endpoint-based release replay. Shutdown aggregation remains open. |
| 5 | parent.py:625, :652, :1647 | Registered exit-event selection and exit-only replay encounter the C conflict above. |
| 6–12 | — | Outstanding. The full verifier, controls and report changes were not completed. |

Both Python files passed an AST parse. The changed tests cover stage bindings, registration handoffs, owner close residuals, and task-bound exit selection. The suite was not invoked. No tests were deleted. No run directory was created. No measurement or verifier process, d3a ELF, or commit was run.

## Round eleven · source attribution

Measurement **NOT-RUN**. The diff below enumerates the C changes against the verified round-ten inputs. An empty range denotes an insertion or deletion. The linked invalid-site inventory above follows current source line numbers. The native call, refusal class and predicate at each site retain their original behavior.

| Emission sites in the updated sources | Records and attribution |
|---|---|
| R539, R672, R787 | Lifetime stops, final held tuple and subject continuations select the subject. The reader checks the wait TID before dispatch and checks the continuation target. |
| R1585, R1630, R1666 | Bootstrap and cleanup continuations now take the same account as the classified stop. The enrolled helper has its own counter. The child uses the pending TID/counter until enrollment, then the subject stream. A successful append advances the selected counter. |
| R1961, R1971 | The subject handle and join follow selection of the newborn birth. The creator and fork/return references are other operands of the join. |
| R2178 | The handle opened on the holder after subject enrollment now carries the holder birth and TID. This is the sole reader row with that holder as its task. |
| R2230 | The start checkpoint originates before subject enrollment. |
| H1620, H2502 | The common writer serializes its supplied origin. The enrolled emitter now also accepts an explicit pending TID with null birth. Control and loss cursors still belong to the journal source. |
| H2654, H2695, H2745, H2766, H2796, H2812, H2845 | The socket, message, original checks, receives, receipts, fsyncs and sends describe an exchange. Peer birth, byte-range and socket references identify exchange participants and evidence. None resumes or consumes a wait on a different TID. |
| H3060, H3135, H3926 | Held observation, consumed marker and registration describe the registered subject and its one close. |
| H3241, H3246, H3309, H3353, H3386 | The action wrapper preserves its supplied stream. Wait, reap and kill use the child account. For an adopted, previously registered helper the holder carries its birth and sequence across adoption. An unregistered adoptee carries its actual TID with null birth. |
| H3711, H3768, H3770 | Disarm and general refusals describe the local failure. A refusal about a consumed wait supplies an explicit wait origin. The reader's partial-wait sites share the pending child counter with cleanup. |
| H4504, H4524, H4578, H4694 | Native operations, setup, parked-handle registration and start checkpoint. The parked registrations run during bootstrap. The role and observed birth in the payload name the peer being registered. |
| H5235, H5508, H5594, H5627, H6054 | Peer loss, partial and complete shutdown, owner inventory and gate operations describe process or descriptor observations. Their peer, writer and source references are independent operands. |

The helper exit-stop continuation at former R1586 and the cleanup continuation at former R1669 select an account before H3241. A failed append propagates through the same return at each caller. The shared overflow and append failures still retain their original sites. A kill now uses the same task attribution at H3386, including the existing saved native result on the refusal path.

| Scratch role | Bytes | Entry | Type | INTERP / DYNAMIC | SHA-256 |
|---|---:|---|---|---|---|
| reader | 348848 | 0x404dc0 | ET_EXEC | absent / absent | `3fed4d7a64df3a338df09ccfab6814845bcfb054ab4c6d31bf0cc138ffefaaac` |
| holder | 290984 | 0x404ec0 | ET_EXEC | absent / absent | `b1b37ea06fffe50b37a3d0632ac5c6367634f2956c30f106fce0c9e541269c07` |

Each scratch invocation used `/usr/bin/gcc`, the ordered build flags above, `scripts/b4/d3a/<role>.c -o <scratch>/<role>`, and `TMPDIR=<scratch>` inside J/build. Both commands and both `/usr/bin/readelf -hlWd` inspections exited 0. GCC emitted no warnings. The scratch directory was removed after hashing.

reader.c old 1420..1420 → new 1420..1419

```diff
-    uint64_t pending_seq; /* v7:11,24-31,144 */
```

reader.c old 1569..1569 → new 1568..1568

```diff
-    struct interval io = {0}, append = {0}; /* v7:28-31,116,122 */
+    struct interval io = {0}; /* v7:28-31,116,122 */
```

reader.c old 1586..1587 → new 1585..1585

```diff
-    if (!io.timed || emit_enrolled(&m->run.exchange.stream,"resume",&b,&io.begin,&io.end, /* v7:28-31,116,122 */
-                                   false,false,&resume,&append)) /* v7:28-31,116,122 */
+    if (!io.timed || log_wait(&m->run.exchange.stream,account,"resume",&b,&io,&resume)) /* v7:28-31,116,122 */
```

reader.c old 1627..1627 → new 1625..1625

```diff
-        (s->tid == m->r.helper ? &m->children[0].task_sequence : &m->pending_seq); /* v7:98,102-104,116-118 */
+        (s->tid == m->r.helper ? &m->children[0].task_sequence : &m->children[1].task_sequence); /* v7:98,102-104,116-118 */
```

reader.c old 1667..1667 → new 1665..1664

```diff
-    struct interval append = {0};
```

reader.c old 1669..1669 → new 1666..1666

```diff
-    if (emit_enrolled(log,"resume",&b,&call.begin,&call.end,false,false,&ref,&append))
+    if (log_wait(log,c,"resume",&b,&call,&ref))
```

reader.c old 1760..1760 → new 1757..1757

```diff
-                    s.tid == r->helper ? &m->children[0].task_sequence : &m->pending_seq;
+                    s.tid == r->helper ? &m->children[0].task_sequence : &m->children[1].task_sequence;
```

reader.c old 1942..1941 → new 1939..1939

```diff
+    m->children[1].birth = child;
```

reader.c old 2177..2177 → new 2175..2178

```diff
-    return emit_enrolled(&x->stream,"handle",&b,&h.open.begin,&poll.end,false,false,&x->handle,&append); /* v7:100,113,143 */
+    struct enrolled_stream holder_stream = x->stream;
+    holder_stream.subject = birth;
+    holder_stream.task_seq = 0; /* Only reader control row targeting the holder task. */
+    return emit_enrolled(&holder_stream,"handle",&b,&h.open.begin,&poll.end,false,false,&x->handle,&append); /* v7:100,113,143 */
```

reader.c old 2453..2453 → new 2454..2454

```diff
-    uint64_t *seq = s->tid == m->r.child && birth ? &log->task_seq : s->tid == m->r.helper ? &m->children[0].task_sequence : &m->pending_seq;
+    uint64_t *seq = s->tid == m->r.child && birth ? &log->task_seq : s->tid == m->r.helper ? &m->children[0].task_sequence : &m->children[1].task_sequence;
```

reader.c old 2532..2532 → new 2533..2533

```diff
-                .task_seq=1+(s->tid == m->r.helper ? m->children[0].task_sequence : m->pending_seq),
+                .task_seq=1+(s->tid == m->r.helper ? m->children[0].task_sequence : m->children[1].task_sequence),
```

reader.c old 2544..2544 → new 2545..2545

```diff
-            else ++m->pending_seq;
+            else ++m->children[1].task_sequence;
```

holder.c old 2474..2473 → new 2474..2474

```diff
+    pid_t pending_tid;
```

holder.c old 2489..2490 → new 2490..2491

```diff
-        .source=source, .actor=s->actor, .subject=s->subject, .tid=s->subject ? s->subject->pid : 0,
-        .has_tid=s->subject != NULL, .task_seq=s->subject ? s->task_seq+1 : 0, .cursor_start=old, .cursor_end=old+fresh_control,
+        .source=source, .actor=s->actor, .subject=s->subject, .tid=s->subject ? s->subject->pid : (uint64_t)s->pending_tid,
+        .has_tid=s->subject || s->pending_tid, .task_seq=(s->subject || s->pending_tid) ? s->task_seq+1 : 0, .cursor_start=old, .cursor_end=old+fresh_control,
```

holder.c old 3248..3248 → new 3249..3249

```diff
-    if (!c->birth)
+    if (c->birth && c->birth == s->subject)
```

holder.c old 3252..3251 → new 3253..3253

```diff
+    task.pending_tid = c->birth ? 0 : c->pid;
```

holder.c old 3384..3384 → new 3386..3386

```diff
-    if (log_action(s,"kill",&b,&c->kill_call,&ref))
+    if (log_wait(s,c,"kill",&b,&c->kill_call,&ref))
```

holder.c old 5769..5768 → new 5771..5771

```diff
+    struct birth helper_birth;
```

holder.c old 6233..6233 → new 6236..6237

```diff
-    g->descendants[0] = (struct child_account){.pid=announced.pid,.ticks=announced.ticks, /* v7:28,129 */
+    g->helper_birth = helper.birth;
+    g->descendants[0] = (struct child_account){.birth=&g->helper_birth,.pid=announced.pid,.ticks=announced.ticks, /* v7:28,129 */
```

holder.c old 6296..6296 → new 6300..6300

```diff
-    g->descendants[1] = (struct child_account){.pid=subject->pid,.ticks=subject->ticks, /* v7:143-144 */
+    g->descendants[1] = (struct child_account){.birth=subject,.pid=subject->pid,.ticks=subject->ticks, /* v7:143-144 */
```

holder.c old 6548..6547 → new 6552..6553

```diff
+                c->birth = known->birth;
+                c->task_sequence = known->task_sequence;
```

### Round-eleven Python changes and verification boundary

P denotes parent.py, R reader.c, H holder.c and T test_d3a_fixture.py. Items 1–4 retain the round-ten implementation described above. Item 5 now passes a synthetic replay for the fixed producer. T424 reads the field names and native operand expressions from R676, checks the task selection at R1585 and H3246, frames the result and submits it to the existing verifier comparisons at P642 and P669. The old subject-envelope/helper-payload combination selects FAIL at `exit_continuation_task`.

| Item | Before → current site | Design lines | Round-eleven result |
|---|---|---|---|
| 6 | P4326, P3255, P1621, P4771, P4874 → P4401, P547, P3325, P3862, P3879, P1685, P4182, P4888, P4994 | 112, 144, 158–164, 174–176, 303 | Claim open starts the unscored ten seconds. The reader checkpoint binds the start row by its actual Ref and origin. The driver switches the barrier, principal-exit and final status bounds to that origin plus ten seconds. While waiting for the arm it polls for a completed reader prefix. Once observed, the arm's resume begin and run bound determine the ACK cutoff. Disarm publishes the cutoff before closing the driver write ends. A pre-checkpoint refusal produces a bootstrap-blocked shutdown. The CLI and environment interface are unchanged. |
| 7 | P4626 → P4701, P3605 | 35–37, 126–127, 181–188, 292 | Each original contributes its verified prefix. The driver retains counterexamples, unknown intervals, source Refs and counts before reducing. A later violation takes precedence over an earlier missing observation. The aggregate reaches the driver disarm row as its actual operand. |
| 8 | P1481–1710 | 139, 145–147, 288–304 | Incomplete. At H1746 the receipt's append call is for the held row or consume marker. At H2796–2800 receipt publication obtains the receipt's own append bounds and compares them locally. The subsequent native records at H2812 carry fsync intervals. A reopened successful transcript therefore lacks the measured receipt append begin for the distinct comparison required at line 145. Python substitution of a different timestamp would change the predicate. |
| 9 | P2165, P2407, P2808, P3073 in round ten | 190–249, 304 | Pending, including control cut and effect replay. |
| 10 | Round-ten P4072, P4171, P4658 | 174–185 | Pending, including late positive WNOWAIT, zero reap and raw status reconciliation. |
| 11 | Round-ten P4406 | 129–139 | Pending, including image staging after the observed departure. |
| 12 | Historical deadline and writer-close wording above | 129–139, 144 | Historical wording correction pending. The current deadline follows item 6. Ruling 7 compares the owner's residual list after subtracting identified enumerators. |
| 13 | J/build, J/controls | 282–283 | Scratch link only. No round-eleven installation. |
| 14 | T122, T134, T148, T424 | 98, 102, 144, 174–176, 292, 302–303 | Nine selected offline checks passed, zero failures or errors. Full suite pending. |
| 15 | This section | 307–335 | Interim report only. The enclosing parent retains the same anonymous fd 9 across both jobs, gathers the original job status, runs separate verification, reports both statuses and gives a nonzero verifier status precedence over the measurement status. |

The selected run used `/usr/bin/python3 -I -B` 3.13.7 with a `unittest.TestSuite` of the following OfflineFixture methods. No command-line fixture stage ran.

| Method | Reason |
|---|---|
| test_exit_selected_across_exec_and_pid_reuse | Changed to replay the C serializer's fields and native endpoints, test the corrected helper stream and preserve the negative regression. |
| test_checkpoint_budget_uses_reader_origin | Added to compare the observed checkpoint with the start row and reject a divergent or absent checkpoint. |
| test_bootstrap_disarm_precedes_barrier_eof | Added to inspect the published disarm at a simulated EOF notification and exercise scored cleanup capping. |
| test_shutdown_preserves_both_refusal_streams | Added to run the shutdown reducer with a missing reader observation and a holder violation and inspect both retained operands. |
| test_barrier_transcript, test_takeover_inherits_earlier_cutoff, test_disarm_published_between_entry_and_adoption, test_late_shutdown_preserves_sealed_handoff, test_deadline_pending_and_completed | Existing tests, rerun without edits. |

No test was deleted. The four pre-round-eleven source pins and counts in the build section identify historical installation evidence. Reading the installed manifest with `frozen_inventory` gave 223 names, 446 missing-pin variants and 260 others. The existing results original is 8,178,690 bytes, SHA-256 `fafab71ad7a2d5e57aba05218bc0f93f70f85f76c3c5257d6bc5eba57450e5d6`. The existing manifest is 15,264 bytes, SHA-256 `3bb396e196ebf1e5c5595b0b3cb8ea8727f2e95b46f08f39b4c2ba4e6c3cc9bd`.

Updated sources are reader `17e07736e4579d4e54ac4e89849aa46bb319ee7889d42c7cb29a9a45e8e0b0cf`, holder `502816e9636b86e2500c793e0fac8e5cbf1c1d5f61d7e14afb6ee6a475f209b0`, parent `87e6e083997f07e0a48d51296040ceb5aec3ad753b33cfc82479634915681fcd` and tests `814ebf33b8835f4d132d9fc0be2a4ef37948cce7b9701b1e8171bea04a68ef23`. The protected launcher and subject source digests match the round-eleven request.

Rulings 7 and 8 retain the enumerator subtraction at P3222/P3560 and the gated handoffs at P3197/P3325. Ruling 9 retains the holder's scheduled wait at H6331 and the conditional loss emission at H6573. Ruling 10 uses P4401/P3862/P4888. These are source and offline checks. The measurement, standalone verifier and all fixture ELFs remained unexecuted. J/run was absent.

## Round twelve · item 8 producer boundary

Round twelve begins from the sources identified at D1518 and in the round-eleven handoff. References in this section use current lines. P denotes parent.py, H holder.c, R reader.c and T test_d3a_fixture.py.

**Blocking original.** R460 emits `arg0` and R461 emits `arch`. R1018 sets both branches for `held_close`. Design line 68 requires recursive ASCII ordering, so `arch` must precede `arg0`. H1641 copies the already serialized data into the original. H3101 requires reopening the held prefix before the holder can consume the ACK. H2721/H2037 recursively parse it and H1849 rejects a preceding key greater than or equal to the current key. This prevents the positive R5 original check and the ensuing R6 consume. The reviewed reader source is 2,666 lines, SHA-256 `17e07736e4579d4e54ac4e89849aa46bb319ee7889d42c7cb29a9a45e8e0b0cf`. The binding round-ten task, line 7, requires stopping at this C defect. For a positive run the producer must emit the two measured fields in canonical order before the original write and hashing.

An isolated in-memory probe extracted the serializer's key literals, selected the held syscall-entry branches and supplied synthetic values. For fd 3, arch 3221225534, event 0, info length 80, IP 4198402, syscall 3, op 1, status 34175, site subject_close and TID 41, the 148-byte stop object had SHA-256 `8ba8e475e84c280be08e145380eaad08667e449068f383e0d0d9b3667255817d`. P130 rejected it at `encoding`. The same values in canonical order had SHA-256 `5cffdc89dfbab640244af4e260628a40672a160db17173ae5f19aa859380e264` and were accepted. Both digests are for the synthetic nested object alone. No fixture ELF ran.

### Shared receipt append and build evidence

H2794–2801 obtains the receipt's write interval and checks its ordering. At old H2811 → new H2811–2814 the first fsync row now has `receipt_append_call` encoded by `call_json` with the receipt kind, events.jsonl, write, both clock samples, both bounds and the native outcome. The file and directory fsync rows retain their original call member and order. Old H2812 → H2815 appends the native row. The only C addition was three lines. The resulting holder.c is 6,658 lines, SHA-256 `4264f27df9643b55783c5573115f9d5d8db3f112901a17c302e9ec57408130ab`. Every linked invalid() site was reconciled to the source, 161 for holder and 75 for reader.

Each scratch command was `/usr/bin/gcc` with P40 BUILD_FLAGS, the role's scripts/b4/d3a source and a temporary output below J/build. Both compiles and both readelf header/program-header inspections exited 0, with zero compiler diagnostics. Both scratch ELFs were mode 0700, ET_EXEC, without INTERP or DYNAMIC. Scratch outputs were removed after inspection.

| Role | Round-eleven scratch SHA-256 | Round-twelve scratch SHA-256 | Bytes | Entry |
|---|---|---|---:|---|
| Reader | `3fed4d7a64df3a338df09ccfab6814845bcfb054ab4c6d31bf0cc138ffefaaac` | `ec11e0727d7e637eced23f3aa807abece96608eb7d6088919ca1b3925861d78a` | 348848 | 0x404dc0 |
| Holder | `b1b37ea06fffe50b37a3d0632ac5c6367634f2956c30f106fce0c9e541269c07` | `d2476de797dfd263f470ca45d6ee4c14471075a6875bcff891c45339374f2799` | 290984 | 0x404ec0 |

| Installed file (round eight) | Mode | Bytes | Entry | SHA-256 read this round |
|---|---|---:|---|---|
| build/reader | 0700 | 331968 | 0x404d40 | `45ea71695c477b88de031904245c549e95bbf322301f3cc8167f4de6b9929528` |
| build/holder | 0700 | 269832 | 0x4053c0 | `a8573bb428916650fbca5129ccaf6d676beaa0c1fde8d8a1204b8d88fad6e8c9` |
| build/launcher | 0700 | 9304 | 0x401000 | `4f5bcb5ba81cb72398af9d0a8fb4317b7020522960de8a8325d3dd4589478f93` |
| build/subject | 0700 | 9216 | 0x401000 | `962d03fc1019db82034e4b65c9304ee546e6854a794528b2402151a33c266b84` |
| build/manifest.json | 0600 | 15264 | — | `3bb396e196ebf1e5c5595b0b3cb8ea8727f2e95b46f08f39b4c2ba4e6c3cc9bd` |
| controls/results.json | 0600 | 8178690 | — | `fafab71ad7a2d5e57aba05218bc0f93f70f85f76c3c5257d6bc5eba57450e5d6` |

The installed ELF headers independently gave ET_EXEC with neither program header for all four. The installed manifest and design yielded 223 pin names, two missing-pin variants per name and 260 other pairs, or 706 total. This is an inventory calculation. Item 13 did not run.

### Findings at the stop

| Finding | Site and design lines | Status this round |
|---|---|---|
| 1 | P1127, design 43–45 | Prior stable-field selector and cross-stage mount observations. |
| 2 | P3678, P3830, P4428, design 28, 129 | Prior gated registration order. |
| 3 | P3727, P4076, P4136, design 129–139 | Prior enumerator subtraction and driver departure selector. |
| 4 | P2789, P5212, H6334, H6576, design 166–170, 303 | Prior scheduled-exit accounting. |
| 5 | P664, P2089, T424, design 98–104, 174, 302 | Prior birth/TID selection and exit-only continuation matching. |
| 6 | P565, P3830, P4428, design 144, 158–164, 174 | Prior bootstrap/checkpoint and arm budget supervision. |
| 7 | P5212, design 35–37, 126–127 | Prior multi-source refusal reduction. |
| 8 | Old P1481–1710 → P1606–2175, design 68, 139, 145–147, 288–304 | Partial, uninstalled verifier work. Protected producer conflict above. |
| 9 | Old P2182/P3090 → P2663/P3571, design 190–249, 304 | Specified-cut and adapter-state replay outstanding. |
| 10 | Old P4246/P4775 → P4754/P5286, design 174–185 | Adoption, pending reap, status reconciliation and failure details outstanding. |
| 11 | Old P4481 → P4989, design 129–139 | Temporary-close staging order and independent owner seals outstanding. |
| 12 | D1078/D1098/D1100, design 129–139, 144 | Historical wording edit outstanding. |
| 13 | J/build and J/controls, design 282–283 | Installation and control regeneration outstanding. |
| 14 | T1–690, design 190–249 | No tests changed, deleted or run from the suite this round. |
| 15 | D1518 → this interim handoff, design 307–335 | Final installation and test evidence outstanding. D1106 retains the parent sh procedure. One parent keeps the same fd 9 across the two separate jobs, collects both statuses and returns v_rc when nonzero, otherwise m_rc. |

Ruling 7 subtracts the three identified enumeration slots at P3727. Ruling 8 orders the helper registration at P3678/P4428. Ruling 9 accounts for the scheduled reader exit at H6334/H6576 and P2789. Ruling 10 derives the scored cutoff from the reader checkpoint at P565 and switches the barrier cutoff at P3830/P4428. These are source references, with no run evidence this round.

### Operand replay at the stop

| Row | Worktree comparison | Retained operands and remaining limit |
|---|---|---|
| R1 | P1138, P1667, P1679, P5032 | Prepared versus reopened image, tool, source, fixture and site projections. Operand versus claim bytes, claim operations, both expected pack digests versus reader digest, child PID projections. Per-projection origin call attribution and positive replay remain open. |
| R2 | P610, P1777, P1841, P1876, P3703 | Table versus custody groups, owner residuals and writable slot identities, registered versus socket/message credentials at each receiver, handoff bytes before decoding and command stat versus independent seal. Full per-cut descriptor expectations and positive replay remain open. |
| R3 | P1644, P1724 | Reviewed clone IP, mapped offset and opcode versus reader stop and reopened ELF. Birth halves, wait TID, handle and first child resume are joined. No complete original replay. |
| R4 | P1340, P1897 | Reviewed literal bytes, selected map and file offset, alias permissions, observed cwd and live slot, sleep interval and elapsed bounds. Full alias validation and transition replay remain open. |
| R5 | P1202, P1937, P1290 | Held tuples, original length/digest/final proof, marker and receipt write counts, readback, file/dir syncs and ACK send. C cannot reopen the held prefix in the required grammar. |
| R6 | P1960, P1290, P2048 | Rebuilt ACK/response fields versus four wire records, marker and receipt durability, release observation and bounds. Same upstream held-prefix refusal. |
| R7 | P2084, P664 | Matched close, exit, per-birth continuation, terminal and raw reap status. Prior implementation, no new end-to-end test. |
| R8 | P2105, P2127 | Source tips, counts and references versus driver summary, reader final fd and named leaf versus start, shutdown time versus checkpoint bound. Full teardown and coverage comparison evidence remains open. |
| R9 | P1400, P507, P1542, P2663 | Reconstructs originals and pair inventory. Independent cut and effect verification, including spent consume, disarm, zero successes and no retry, remains open. |

Two synthetic positive receipt chains and four mutations exercised P1290 in memory. Both roles accepted an ordered chain and rejected an overlapping receipt append at receipt_order and a short append at receipt_operation. The serializer probe and receipt probes used /usr/bin/python3 -I -B and exited 0. They did not exercise a fixture ELF or a complete transcript. The suite has zero executions this round. Parent.py at the boundary has 5,637 lines and SHA-256 `c5c1e77903b0bb2a37a6c2ea4577d035ffe36002a57fa33f37411979dd4f4249`. No measurement, CLI verification, live fixture resources or commit. J/run was checked absent.

## Round thirteen

**Installation succeeded. Controls and acceptance verification remain open.** The two emitted lines in the held-syscall serializer were reordered. The installed verifier has new R1–R8 comparisons, with offline evidence for individual paths. Eleven F2 injections stopped at a missing R3 prerequisite and one F1 injection accepted a conflicting link count. No complete positive R1–R8 original was replayed. The installed controls original fails its own reconstruction check at `case_path`. Measurement NOT-RUN.

P, T, R and H denote the current parent.py, test_d3a_fixture.py, reader.c and holder.c. Design references in this section are lines of the adopted 359-line design. References labelled “old” use the round-twelve sources.

### Part A · recursive key order

Design 68 orders keys inside each object. The holder walks a fresh key sequence at each recursion level in H1833, rejecting equality or descent at H1847–1849. P117/P129 compares decoded JSON with its canonical bytes, P338 additionally checks ASCII on C journal streams. Sequence of array elements and field sets from design 98 and 126–127 were preserved. Inspection followed the destination buffer, object depth, optional members and caller-supplied suffix. H972 checks a raw prefix against its seal. Parsing an original row and resolving its fields use H2037 and H4587.

| Source and path | Emission audit |
|---|---|
| R456, stop | Plain wait, message event, syscall entry, held entry and matched exit, with optional event message, entry reference and error flag. Only the held syscall path descended. |
| R483–854, task observations and continuations | `map_json`, `literal_json` with zero or multiple aliases, `release_record`, `resume_data` with/without release references and errno, `subject_resume` for arm/ordinary/exit/release and the four final native rows. Nested maps, calls and references restart their own key sequence. |
| R854–1380, subject lifetime | `observe_subject_cut` for open entry/return, sleep entry/return, held close, close return and exit entry, with common stop/stop_ns, optional task and timespec suffix. `trace_subject` builds the exit event. `wait_record` passes the completed data to the envelope. |
| R1561–2107, bootstrap and exec | `bootstrap_step`, `bootstrap_record`, `drain_exit`, `drain_known`, `simple_stop`, `gated_prefix`, `followed_birth`, `list_hash`, `clean_exec`. Checked optional task suffix on wait rows, either ordering of the two birth observations, join and handle, pre/post-exec lists, argv/table/literal nesting and both park buffers. The pre-exec `pre_fd_list` ends its park object. The later `exec_event_ref` starts a fresh object. |
| R2123–2370, peer, checkpoint and shutdown | `bind_holder`, `reader_start`, `reader_protocol`. Gate observation, peer handle, helper-gated and helper-stopped fields, start directory list/leaf mount, counts, source tips and wait-ref array. The gated buffer ends at `syscall_nr`. The stopped buffer starts at `checkpoint_ref`. |
| R2371 onward, partial evidence | `partial_proc`, `partial_task`, `keep_last_wait`, `pending_birth`. Their field names are values in an ordered array of `{field,value}` records, including nested partial projections. |
| H1143–1461 and H1711, shared types | `LIT`, `quoted`, signed/unsigned and ABI integer helpers, `hex_json`, `fields_start`, `field_value`, `field_uint`, `field_int`, `field_text`, `field_ref`, `birth_json`, `ref_json`, `slot_json`, `stat_json`, `clock_json`, `enumerators_json`, `inventory_call_json`, `call_json`, `fd_json`. Enumerators and numeric alternative sets are arrays. Call branches include optional enumerators and native errno. Comparison helpers that retain a slot, ref, credential tuple or scalar reuse these shapes. |
| H1467–1797, wire and originals | `wire_packet` ACK/consumed paths, `append_original` shared envelope with nullable bindings, `original_json`, `receipt_json` with optional consumed_ns, `original_check_json` with holder-only final proof, `packet_json`. The FD object's `slot` and response's `ack_sha256` belong to different objects. The response's `registration` and ACK's `reg` are mutually exclusive. Likewise `writer/append_call`, `readback_end_ns/actual_final_proof`, and `read_call/hex` cross complete objects. |
| H2509–3364, peer evidence and waits | `task_json`, `message_json` for both sides and socket/message branches, `received_record`, `publish_receipt`, `transmit`, `file_json`, `independent_held`, `consume_one_ack`, `account_terminal`, `signal_bound`. Checked extra response/consume references, first fsync's receipt append, second fsync's single call, scheduled and ordinary waits and reaps. |
| H3536–4183, parks and refusals | `slots_json`, `close_original`, `close_delivery_json`, `disarm_stream`, `value_or_null`, `refusal_data`, `registration_data`, `parked_close_json`, `parked_original_json`, `entrance_fields`, `park_at_cut`, `bootstrap_violation`. The pre-close entrance object ends at `pre_inventory_ref`. Close delivery is a separate object. The park envelope inserts optional close_call after clock and optional original after operands. |
| H4422–5244, setup, native and refusal evidence | `parked_task_json`, `native_row`, `setup_row` including optional startup_inventory, `bind_parked`, `start_checkpoint`, `interval_fields`, `record_fault`, `counters_json`, `source_tips_json`, `peer_loss_row`, `child_suffix`. Checked typed known/partial fields, local cursor sources and per-source references. Dynamic counter keys come from the ordered five-name lists at each caller. |
| H5390–6658, close and protocol | `refusal_shutdown`, `final_original`, `adoption_ref`, `pre_reader_create`, `gate_row`, `holder_protocol`, `holder_teardown`. Checked complete/refused shutdowns, named and fd rechecks, inventories, counter subsets and separate gate/ACK/release parks. In awaiting_checkpoint, `exe_ino` follows `exe_dev` inside `registration`. That object ends at `start_ticks`. The permit, held and release parks explain `start_ticks/checkpoint_ref`, `reader_handle_ref/peer_socket_ref` and `registration_ref/consume_durable_ref`. |

The manual audit found one same-object violation. T103 exercises the actual stop emitter across 32 flag combinations. T121 and T141 exercise the actual wire and receipt emission branches. These tests cover selected emitters. They do not constitute an executable proof of every C path.

All changed C lines, including the values and predicates that moved:

```diff
@@ reader.c:460,2 @@
-    if (syscall && held) { LIT(b,"\"arg0\":"); u64_json(b,s->info.entry.args[0]); LIT(b,","); }
-    if (syscall) { LIT(b,"\"arch\":"); u64_json(b,s->info.arch); LIT(b,","); }
+    if (syscall) { LIT(b,"\"arch\":"); u64_json(b,s->info.arch); LIT(b,","); }
+    if (syscall && held) { LIT(b,"\"arg0\":"); u64_json(b,s->info.entry.args[0]); LIT(b,","); }
```

The invalid() call-site inventory has 75 reader and 161 holder sites. The linked line-number sets match the sources. H152 is the macro definition. No call-site line moved.

| Scratch build, frozen P40 flags | Bytes | Mode | Entry | ELF and program headers | SHA-256 |
|---|---:|---|---|---|---|
| reader | 348848 | 0700 | 0x404dc0 | ET_EXEC, no INTERP/DYNAMIC | `f2b473bc12f5a0745017ba735ba3ffaa7f7088078299ced714cc99c6affa437b` |
| holder | 290984 | 0700 | 0x404ec0 | ET_EXEC, no INTERP/DYNAMIC | `d2476de797dfd263f470ca45d6ee4c14471075a6875bcff891c45339374f2799` |

Both scratch compiler exits and both readelf exits were 0. Compiler diagnostics were empty with `-Wall -Wextra -Werror`. Outputs were temporary under J/build.

| Installed file | Bytes | Mode | Entry | SHA-256 |
|---|---:|---|---|---|
| build/reader | 348848 | 0700 | 0x404dc0 | `f2b473bc12f5a0745017ba735ba3ffaa7f7088078299ced714cc99c6affa437b` |
| build/holder | 290984 | 0700 | 0x404ec0 | `d2476de797dfd263f470ca45d6ee4c14471075a6875bcff891c45339374f2799` |
| build/launcher | 9304 | 0700 | 0x401000 | `4f5bcb5ba81cb72398af9d0a8fb4317b7020522960de8a8325d3dd4589478f93` |
| build/subject | 9216 | 0700 | 0x401000 | `962d03fc1019db82034e4b65c9304ee546e6854a794528b2402151a33c266b84` |
| build/manifest.json | 15044 | 0600 | — | `50b5f37a25710e7e8482e0a684ebbb769c4601b1d97bbbd0ca0909089d95d125` |
| controls/results.json | 8118842 | 0600 | — | `3d42b9fb975f06cfb8fbf131cffaaced6860172fcf404cc4ff9a9bf669d5de27` |

Independent installed readelf inspections returned 0 for all four, ET_EXEC without INTERP/DYNAMIC. The installed reader and holder match the scratch images byte-for-byte by length and SHA-256.

### Findings 1–15 and rulings

| Finding | Current sites | Round-thirteen evidence |
|---|---|---|
| 1 | P1143, P1174, design 43–45 | Stable build fields and per-file mount observations. F1 `nlink` remains red. The fixture-specific injected 1 → 2 reaches a selector that omits nlink. |
| 2 | P4057/P4805, R2299, H6253, design 28, 129 | Existing gated helper registration order. Offline barrier transcript executed. |
| 3 | P721/P4118/P4456/P4467, design 129–139 | Existing enumerator subtraction and driver departure comparison, including peer-close and handoff replay. |
| 4 | P3142/P5611, H6334/H6576, design 166–170, 303 | Existing scheduled exit and independent peer-loss accounting. |
| 5 | P680/P707/P2368, T648, design 98–104, 174, 302 | Helper and subject birth, selected exit-only continuation and wait/reap. Existing C-shaped exit test passed. |
| 6 | P567/P584/P4168/P4758/P5914, design 144, 158–164, 174 | Existing unscored bootstrap and scored reader checkpoint. R6 now retains signed time margin. |
| 7 | P5611, design 35–37, 126–127 | Existing driver shutdown retains intervals, counterexamples and partial counts. |
| 8 | Old P1606–2175 → P1641–2530, design 296–303 | R1–R8 comparison changes installed. Positive closure unverified. Eleven F2 injections block before their contradiction. See operand map. |
| 9 | P509/P1467/P3791/P3937, T885, design 190–249, 304 | Deferred. The original case table includes failures. An adapter's nonempty cut does not establish its specified effect. |
| 10 | P5039/P5145/P5986, design 174–185 | Deferred. Adoption, pending-reap/status handling and failure detail remain open. |
| 11 | P5380, design 129–139 | Deferred. The verifier now reads the temporary-close evidence. Producer staging order and independent owner seals remain open. |
| 12 | D1078/D1098/D1100 | Deferred historical wording. |
| 13 | P1008/P3937/P4017, design 282–283 | Single installation performed. Build exited 0. Controls published all 706 records and exited 2. |
| 14 | T18–277, T856/T885, design 190–249 | Full suite exited 1. The corrected partial-handoff test subsequently passed in isolation. |
| 15 | D1106, D1795 onward, design 307–335 | Current build, control failures, test counts, limits and parent custody procedure recorded. |

Ruling 7 compares the residual owner list after subtracting the three identified enumeration descriptors (P4118, P4456). Ruling 8 orders gated helper registration and checkpoints across the two principals and driver (R2299/R2329, H6253, P4057/P4805). Ruling 9 accounts for a scheduled reader exit through wait/reap (H6334/H6576, P3142/P5611). Ruling 10 uses the unscored claim-open timeout before the reader checkpoint and switches to the checkpoint/arm bounds thereafter (P567/P584/P4168/P4758/P5914). These are source and offline observations.

### Verifier operand map

| Design row | Old → current comparison sites | Retained expected and measured operands |
|---|---|---|
| R1 · 296 | P1138/P1667/P1679/P5032 → P1154/P1174/P1738/P1757/P1807/P5423 | Prepared projections versus reopened source/tool/fixture/image bytes, measured ABI/sites/literals, version outputs and recorded compiler argv/status. P1738 compares the source operation, path, cut and applicable byte count or version status. Both independent fixture digest pins versus the reader's measured pack digest and 588-byte length. Operand bytes versus exclusive claim bytes, file stat, write count and syncs. Child reports/registered births and actual fork returns versus the scoped principals. |
| R2 · 297 | P610/P1777/P1841/P1876 → P615/P721/P1898/P1908/P1931/P2026/P2063/P2074 | Startup and cut-specific role/writer/gate/handoff expectations versus complete observed slot lists, access modes, identities, counts and list hashes. Resolved post-close barrier/terminal refs and close/enumeration/departure endpoints. Registered PID/UID/GID versus peer and message triples at each receiver, checked handle and packet size. Full reopened command stat, length/hash/ref and directory/mount identity versus the final original. Partial handoff chunks preserve offset, bytes and digest before decoding. |
| R3 · 298 | P1644/P1724 → P1713/P1844 | Reviewed launcher IP, address, mapped offset and opcode bytes versus measured stop, map and reopened image. Creator/child/wait PID, return, refs, birth/namespace, live handle, first continuation, exec event and image. P2874's synthetic birth controls omit a launcher-image operand. Eleven later F2 comparisons consequently are not demonstrated by the installed results. |
| R4 · 299 | P1340/P1897 → P1403/P1713/P1723/P2105 | Reviewed path and sleep literals versus reopened ELF bytes, pointer/offset, selected backing and overlapping nonwritable aliases. Cwd directory, mount, open flags, fd generation and full slot across stops, wait/resume sequence, sleep arguments and elapsed bound. |
| R5 · 300 | P1202/P1290/P1937 → P1262/P1320/P1353/P2162/P2177/P2284 | Registered and independently observed task, image, generation, held stop and slot. Two separate reader prefix lengths/hashes/final-row proofs versus the holder's reopen. Marker write → syncs → readback → receipt append → syncs → send, including both native write byte counts. |
| R6 · 301 | P1960/P2036/P2048 → P1353/P2203/P2284/P2296/P2344 | Independently rebuilt ACK and consume response versus sent and received packet bytes, count and digest on both sides. Registration/arm/held/consume/receipt references, peer-message credentials, reopen proofs and completed checks. Holder receipt sync before response. Final status/stat/syscall/poll calls, outstanding stop, counts, release interval and signed strict-deadline margin. |
| R7 · 302 | P664/P2084/P2089 → P680/P707/P2355/P2368/P3142 | Held fd/ref versus matched close return and ENOENT lookup. Exit status and event, per-birth exit-only resume, terminal and reap. Registered PID, wait owner, zero exit, raw wait status and native results. |
| R8 · 303 | P2105/P2127 → P338/P653/P2392/P2409/P2419/P2506/P5107 | Original seals versus chain tips, cursor/clock brackets and intervals. Start checkpoint/prefix/fsyncs, per-source refs/counts/intervals and owned waits versus principal and driver shutdowns. Reader retained and named pack versus start; holder retained stat and named original prefix versus the corresponding pre-shutdown tip. Shutdown/teardown endpoints versus their deadlines. |
| R9 · 304 | P507/P1400 → P509/P1467 | Original byte copies, owner labels, evidence refs and exact pair inventory. The installed copy test refuses at case_path. Independent specified-cut and effect replay is deferred to item 9. |

P1641 stores successful subcomparisons and their expected/measured values, including earlier known values on refusal. An absent prerequisite can still end a grouped comparison before a later mutation is examined. The source audit, selected C-shaped tests and recreated manifest projections do not establish a passing full transcript.

### Build, controls and tests

Single installation command, executed from the authorized worktree:

```sh
J=/home/cosmo/foundry/.hermes/evidence/plan-review-20261129/b4-w3-d3a-fixture
/usr/bin/python3 -I -B scripts/b4/d3a/parent.py prepare "$J" && /usr/bin/python3 -I -B scripts/b4/d3a/parent.py controls "$J"
```

All ten prepare subprocess commands returned 0. To replace the existing result leaf, controls writes and syncs the complete 0600 file under J/build and renames it over J/controls/results.json, then syncs the controls directory (P4006–4021).

223 sorted manifest pin names × 2 missing sides = 446. The other 260 design pairs yield 706. By case class B1/B2/B3/B4 contribute 479/21/18/16, and F1/F2/F3/F4/F5/F6 contribute 36/15/33/33/33/22. The reopened original contains 1,635 envelopes, including 706 case results. Of these, 694 have case_rc 0 and 12 have case_rc 1.

* F1 `nlink` expected FAIL and observed PASS at `compare` (P3009/P1143).
* F2 `wrong_ppid`, `wrong_tgid`, `wrong_tracer`, `wrong_wait_tid`, `wrong_proc_tid`, `wrong_fork_pid`, `wrong_clone_return`, `wrong_start_ticks`, `wrong_namespace`, `wrong_stop_kind`, `first_resume_before_join` expected FAIL and observed BLOCKED at `reopened_image` (P2874/P1844/P1713).
* The one-shot original and its manifest remain the evidence for this run. A corrected parent would change the manifest's source digest and require a fresh installation.

| Installed manifest input | SHA-256 |
|---|---|
| reader.c, 2666 lines | `6fd36fb9b920173d8cbe080e2933770e1705eb5a84539db8f9263cfb1be5506f` |
| holder.c, 6658 lines | `4264f27df9643b55783c5573115f9d5d8db3f112901a17c302e9ec57408130ab` |
| parent.py, 6036 lines | `dd9731701837d64ab657a4519e0515a85077cc8fb2050cc9fdfe41befdbb5d8b` |
| launcher.c | `b8f8d431ca4d459bb78fbf4473b60484e735411bd7c7206513600c0b024f4f1f` |
| subject.c | `8adb56d8627f6fdee640568fb4cb3da6f2212be118f7c2ce6b9a803d413ada94` |
| qualification.pack | `dd09185a7490df97d08982cc60faa8a02ae47d8d45ab1b4a7f44d4df15204837` |
| gcc | `1fa7bb6439186b9f4912ad97d9072b6e0ded5b98b831a257d23d619719b74722` |
| readelf | `d1459ee29cd3ae90f4b703e7a76748d48c89f1050ecfa626c3825af2cc1efcfb` |
| python3 | `efb29ce53d36ebaeee80e3aa44fd6c7f9d71bbded5fe1665240b2ed8ecaeee0e` |
| design.txt | `85bcf3b56d4b709f9a5f416c04061999c69fb3ab5fff8c8ea97e2c471d68dd32` |
| review/design.json | `3dcdcdb70bf2fc04e70ee14d21d5631cc1053bd5ed310d8897a4001fcaf3abf7` |

Full command `/usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests -p 'test_d3a_fixture.py'`. Exit 1 in 47.020 seconds. 1,453 tests, 1,427 passed, 24 failures and two errors. The 12 mismatches above failed both installed-result and adapter comparisons. T613 installed-copy replay raised FAIL at case_path. The other error was the newly added partial-handoff test, which originally fed a torn row to the normal successful producer. That producer refused it before the target decoder. The corrected test uses a sealed synthetic torn input. Its isolated run passed (one test, exit 0). The full-suite counts above are from the single run, before that test-only correction.

| Test added | Comparator and reason |
|---|---|
| T103 test_stop_json_emission_paths | Interpret the actual C literal/scalar writes on 32 branch combinations and reject swapped arch/arg0 bytes. |
| T121 test_wire_packet_emission_both_directions | Build both actual C wire shapes, decode their bytes and reject a changed digest. |
| T141 test_receipt_publication_from_c_payloads | Build both receipt and native sync shapes from the C. Compare full framed marker and receipt lengths, sync/read/write/send order. Inject short and overlapping appends on each role. |
| T211 test_manifest_projection_sources | Recompute installed projections and correlate real observation operations with named sources. Replay correct and switched source attribution through the verdict. |
| T244 test_partial_handoff_copy_before_decode | Present a sealed torn stream, require the named decoder refusal and reconstruct every copied byte. Test-only setup corrected after the full run. |
| T264 test_alias_file_range | Accept a nonwritable overlapping file range and reject changed backing, overlapping virtual ranges, disjoint file ranges and writable aliases. |

Existing tests changed or deleted: zero. Six tests added. Final T is 914 lines, SHA-256 `eb6c0ebc250969ad331d1b7c5f94df4aa938df421073f09e39c2ad751ddf44a2`. Adapter effect coverage remains outstanding under item 9.

### Parent procedure and execution boundary

The full parent `sh` procedure remains at D1106–1151. The parent obtains the issued public implementation-review length/digest, holds the same sealable anonymous fd 9 across both child jobs, waits for measurement and records m_rc, then waits for the separate verifier and records v_rc. It closes fd 9 after both jobs and exits with v_rc if nonzero, otherwise m_rc. That procedure was not executed.

Measurement NOT-RUN. Neither CLI measurement nor CLI verification was invoked. No fixture ELF executed, no ptrace, subject clone, holder, gate pipe, barrier pipe, ACK socket or listener. J/run was absent after the checks. No commit.

## Round fourteen · 17 December 2026

**Measurement NOT-RUN.** The installed controls original has 706 distinct required pairs. All 706 have `case_rc=0`. The measurement-path comparators produced 534 BLOCKED, 161 FAIL and 11 PASS dispositions. The round-thirteen original had 694 correct results and 12 incorrect results. Three additional B2 cases and two mixed F6 cases previously had the required disposition at the wrong predicate.

P and T refer to this round’s `parent.py` and `test_d3a_fixture.py`. R and H refer to the frozen reader and holder C sources. Design references are line numbers in the adopted 359-line design. D1078, D1098 and D1100 retain the round-eight context with the later rulings identified. Round thirteen’s installation and test totals at D1795 onward describe that earlier execution.

### Findings 1–15

| Finding | Current sites | Design | Status and evidence |
|---|---|---|---|
| 1 | P1201, P1232, P3280, T292 | 43–45 | The stable stat comparison includes link count. The retained F1 counterexample is `{"nlink":1}` versus `{"nlink":2}`. Both mount observations survive. The source-binding regression varies the mount alone and separately mutates each compared field. |
| 2 | P4584, P5178, P5401, P5429, R2299, H6253 | 28, 129 | Existing barrier ordering binds the gated helper before seizure and verifies the checkpoint before permit. Offline coverage. |
| 3 | P779, P4640, P4980, P4991 | 129–139 | Owner enumeration, the three enumerator identities, the residual slots, live inventories, terminal references and departure selector are checked. |
| 4 | P3415, P3433, P6194, H6334, H6576 | 166–170, 303 | Scheduled exit uses the returned wait and reap. The loss cases use their own observed intervals. |
| 5 | P738, P765, P2554, P3415 | 98–104, 174, 302 | Birth selection across exec, exit-only continuation, terminal and reap remain separately bound. |
| 6 | P625, P642, P2479, P4690, P5308 | 144, 158–164, 174 | Claim-open bootstrap timeout, reader checkpoint origin, strict release deadline and signed margin have separate operands. |
| 7 | P5657, P6194, P6382 | 35–37, 126–127 | Driver accounting retains source-backed values and unknown intervals. Generic diagnostics now retain the available operation and values. |
| 8 | P1818, P1851, P1987, P2211, P2233, P2602 | 296–303 | R1–R8 have individual offline comparisons. The unmutated R3 control transcript passes its birth comparison. A complete positive R1–R8 original remains unverified. |
| 9 | Old P509/P1467/P2874/P3791/P3937 → P510/P1525/P1766/P3104/P3928/P4218/P4380/P4447 | 190–249, 304 | All specified cuts matched the installed records. Counts for the spent right and release calls come from reopened streams. R9 compared recorded labels for these fields. Whether the fixture exercised the first production refusal and independently reopened the resulting effect required a separate check. |
| 10 | Old P5039/P5145/P5685/P5986 → P5589/P5695/P5706/P5728/P6268/P6578/P6598 | 174–185 | The P_ALL WNOWAIT result and its PID/code/status are retained before acquisition can shorten the deadline. The driver carries the absolute cutoff into inspection and reap. A zero waitpid leaves a pending call. A positive reap is retained and checked against exit, signal or core-dump status. Failure diagnostics include available target, operation, errno and values. |
| 11 | Old P4527/P5380 → P2211/P2233/P5051/P5074/P5963/P6531 | 129–139 | The driver completes the post-close census and departure before opening the build directory or holder image. It records both opens and closes at their call bounds. Driver, reader and holder close checks retain independent named-file stats, mount, read length and digest. The final driver seal still belongs to the separate verifier. |
| 12 | D1076–1082, D1098, D1100 | 129–139, 144, 158–164 | Historical claim-budget and full-list wording now identifies rulings 7 and 10. Frozen evidence retains its original bytes. |
| 13 | P1066, P4517 | 282–283 | The single installation completed. All four ELF sizes and digests reproduce the prior build. |
| 14 | T275, T282, T292, T545, T563, T580, T678, T696, T966, T996 | 190–249, 304 | The offline suite and test changes are recorded below. |
| 15 | D1106 and this section | 307–335 | Current originals, verifier operands, test counts, pair audit and parent custody procedure recorded. Measurement NOT-RUN. |

### Rulings 7–10

| Ruling | Application |
|---|---|
| 7 | P4640/P4980 validate the owner inventory and subtract its three identified enumeration descriptors before comparing the residual slots to the driver census. P779/P4991 resolve the departure endpoint. |
| 8 | P4584/P5401/P5429, R2299/R2329 and H6253 enforce gated helper registration by the surviving observers and checkpoint order before permit. |
| 9 | H6334/H6576 and P3415/P3433/P6194 use the reader’s scheduled terminal/reap evidence. Actual peer loss uses the independently recorded loss and release intervals. |
| 10 | P625/P642/P4690/P5308/P5886 apply the unscored claim-open timeout and the scored checkpoint and arm deadlines. The final live poll’s measured completion at equality fails. |

### Build and controls

Executed once from the integration worktree in one shell.

```sh
J=/home/cosmo/foundry/.hermes/evidence/plan-review-20261129/b4-w3-d3a-fixture
/usr/bin/python3 -I -B scripts/b4/d3a/parent.py prepare "$J" && /usr/bin/python3 -I -B scripts/b4/d3a/parent.py controls "$J"
```

Both stages exited 0. All ten stored prepare subprocess exits were 0. The manifest identifies all four images as x86-64 EXEC without an interpreter. Reopened installed bytes gave the following lengths and SHA-256 digests.

| Installed file | Bytes | Mode | SHA-256 |
|---|---:|---|---|
| build/reader | 348848 | 0700 | `f2b473bc12f5a0745017ba735ba3ffaa7f7088078299ced714cc99c6affa437b` |
| build/holder | 290984 | 0700 | `d2476de797dfd263f470ca45d6ee4c14471075a6875bcff891c45339374f2799` |
| build/launcher | 9304 | 0700 | `4f5bcb5ba81cb72398af9d0a8fb4317b7020522960de8a8325d3dd4589478f93` |
| build/subject | 9216 | 0700 | `962d03fc1019db82034e4b65c9304ee546e6854a794528b2402151a33c266b84` |
| build/manifest.json | 15044 | 0600 | `89bab8712ac0cb56153da74836c387e86b745e0091eb8c34a0fb72c85ed98a39` |
| controls/results.json | 9661188 | 0600 | `fa2dc2d4814242897a4eb6cbecdbdd82597fcf58f89128b48d4503adf1c62f5e` |

P is 6,648 lines, 374,032 bytes, SHA-256 `42685b799b8d8ac6af069c9c9b6e5d12d4040fe81b649802ba7891337efaad25`. T is 1,026 lines, 59,685 bytes, SHA-256 `1a6ecf0ab65359507a25e6f411e945b767672dc5eb5e6fb2dae1cf8359dd947d`. The four C source digests and the design and design-review digests match the round-thirteen table. The old manifest and controls digests are recorded at D1890 onward.

The design and prepared manifest yielded 223 sorted pin names, two missing-side cases per name, and 260 further pairs. The reopened array contained 1,635 framed rows. Checking all original envelopes yielded the exact ordered 706 pairs and the histogram `{0: 706}`. The previous histogram was `{0: 694, 1: 12}`.

### Control audit

This historical table describes what the round-fourteen result labels and selected comparisons showed. Its counts do not establish that production issued or suppressed an operation. The round-fifteen audit below identifies shared predicates and the evidence reopened for effects. The audit joined each reopened result to its round-thirteen record by class and variant, and checked the round-fourteen cut and disposition against the case contract. The table after the verifier map gives every variant and both observed cuts. Pin ordinals refer to the 223-name inventory already tabulated in this report.

| Class | Cases | Recorded disposition and observations in round fourteen |
|---|---:|---|
| B1 | 479 | All BLOCKED at the selected missing prerequisite, native facility, foreign-target refusal or returned release error. Reopening the returned-error case shows one consume, one issued release and zero successes. |
| B2 | 21 | All BLOCKED. Removing creator, newborn or clone return now reaches its exact missing birth observation. These three previously stopped at the missing launcher image. Copy omissions and handoff omissions reach their coverage or departure predicates. |
| B3 | 18 | All BLOCKED. The sixteen arm/run expiry cases preserve the selected action and zero issued count. The remaining two stop at pending ACK or cleanup terminal. |
| B4 | 16 | All BLOCKED at peer loss. The reopened per-variant rows retain loss position, waiter, gate events, release ordering, covered counts and unknowns. Terminal/reap operands are compared separately. |
| F1 | 36 | All FAIL. Link count previously passed. The other file injections hit the compared byte count, digest, dev, inode or mode. Writer-slot, gate, clean-exec, scope and predecessor cases reach their respective cuts. |
| F2 | 15 | All FAIL. Eleven former `reopened_image` blocks now reach the selected birth contradiction. Wrong IP and wrong image now reach the production R3 comparisons. Earlier execution and premature resume have separate predicates. |
| F3 | 33 | All FAIL at the selected file lifetime, held tuple, release check or exit comparison. The two fresh release-check contradictions retain zero release calls. |
| F4 | 33 | All FAIL at the selected credentials, ancillary data, packet, one-use slot, prefix, order or release-authority comparison. |
| F5 | 33 | 22 FAIL and 11 PASS. The legal companions retain their particular bound. In the final-poll original, the two prefix checks and response receive precede the stopped-tuple reads. The zero-timeout POLLIN poll on fd 7 begins at 2,000,000,029 ns and completes at its 2,000,000,030 ns cutoff. Reopen shows a durable consume, a final disarm, zero issued releases and zero successes. |
| F6 | 22 | All FAIL. The mixed cases retain `real_ppid` FAIL and `missing_suffix` BLOCKED in both orders and fail at `mixed_observations`. Round thirteen failed the setup assertion at `mixed_predicates`. |

### Verifier operand map

| Row | Current sites | Compared operands |
|---|---|---|
| R1 · 296 | P1201/P1232/P1900/P1950/P6006 | Reopened bytes/stat, fixture pins, manifest and ABI projections, invoking operation, claim bytes/write/syncs and actual principal births/launch counts. Cross-stage mount IDs are observations. |
| R2 · 297 | P779/P2079/P2174/P2200/P2211/P2233/P2257 | Role/slot table, residual slots, gate and peer identities, named seals, close/enumeration/departure intervals, staging calls versus fork interval, final custody bytes and terminal refs. |
| R3 · 298 | P1851/P1856/P1987/P3104 | Launcher bytes/digest, opcode, IP, mapping and offset. Creator/child waits, return, handle, birth identity, first continuation, exec event and image. The focused positive transcript reaches the image comparison. |
| R4 · 299 | P1461/P1866/P2288 | Path and sleep literals versus image bytes, immutable mappings and aliases. Cwd, slot, generation, stop arguments and elapsed time. |
| R5 · 300 | P1320/P1378/P1411/P2345/P2360 | Enrolled and independently observed held tuple, slot and generation. Bound original range, digest, last proof, marker/receipt write counts, fsyncs and readback. |
| R6 · 301 | P1346/P2386/P2479/P2527 | ACK and consumed response bytes, refs, native counts and peer credentials, independently checked prefixes, final tuple/poll, release interval, counts and signed margin. |
| R7 · 302 | P738/P765/P2554/P3415 | Matched close return and absent fd, registered birth and exit event, selected exit-only continuation, terminal PID/code/status versus owned raw reap. |
| R8 · 303 | P2575/P2602/P2689/P5657/P6194 | Chain seals and tips, start/checkpoint fsyncs, per-source counts and intervals, file rechecks, owned waits and absolute shutdown/teardown bounds. |
| R9 · 304 | P510/P1525/P1766/P3928/P4056/P4091/P4380 | Authenticated design and pin inventory versus exact result pairs. Reconstructed copies, owners, references and result bytes versus their originals. Round fourteen authenticated these labels and compared selected observations. Some effects came from local harness state. Reopen release streams and handoff bytes. Replay the nested copy cases from their retained ownership, ranges or multiplicities. The finite structural fixtures at P2734 exercise the inner copy predicates. |

### Per-variant cut comparison

| Class | Injected variant(s) | Cases | Round 13 observed | Specified cut | Round 14 observed |
|---|---|---:|---|---|---|
| B1 | `missing_predecessor.design_review` | 1 | BLOCKED at `predecessor_design_review` | `predecessor_design_review` | BLOCKED at `predecessor_design_review` |
| B1 | `missing_predecessor.prepare` | 1 | BLOCKED at `predecessor_prepare` | `predecessor_prepare` | BLOCKED at `predecessor_prepare` |
| B1 | `missing_predecessor.controls` | 1 | BLOCKED at `predecessor_controls` | `predecessor_controls` | BLOCKED at `predecessor_controls` |
| B1 | `missing_predecessor.implementation_review` | 1 | BLOCKED at `predecessor_implementation_review` | `predecessor_implementation_review` | BLOCKED at `predecessor_implementation_review` |
| B1 | `missing_acceptance.design` | 1 | BLOCKED at `acceptance_design` | `acceptance_design` | BLOCKED at `acceptance_design` |
| B1 | `missing_acceptance.implementation` | 1 | BLOCKED at `acceptance_implementation` | `acceptance_implementation` | BLOCKED at `acceptance_implementation` |
| B1 | `missing_pin.{0..222}.{expected,actual}` | 446 | BLOCKED at `stage_pin` | `stage_pin` | BLOCKED at `stage_pin` |
| B1 | `missing_claim.open` | 1 | BLOCKED at `claim_open` | `claim_open` | BLOCKED at `claim_open` |
| B1 | `missing_claim.write` | 1 | BLOCKED at `claim_write` | `claim_write` | BLOCKED at `claim_write` |
| B1 | `missing_claim.file_sync` | 1 | BLOCKED at `claim_file_sync` | `claim_file_sync` | BLOCKED at `claim_file_sync` |
| B1 | `missing_claim.dir_sync` | 1 | BLOCKED at `claim_dir_sync` | `claim_dir_sync` | BLOCKED at `claim_dir_sync` |
| B1 | `missing_journal.driver` | 1 | BLOCKED at `journal_driver` | `journal_driver` | BLOCKED at `journal_driver` |
| B1 | `missing_journal.reader` | 1 | BLOCKED at `journal_reader` | `journal_reader` | BLOCKED at `journal_reader` |
| B1 | `missing_journal.holder` | 1 | BLOCKED at `journal_holder` | `journal_holder` | BLOCKED at `journal_holder` |
| B1 | `missing_clock.m0` | 1 | BLOCKED at `clock_m0` | `clock_m0` | BLOCKED at `clock_m0` |
| B1 | `missing_clock.r` | 1 | BLOCKED at `clock_r` | `clock_r` | BLOCKED at `clock_r` |
| B1 | `missing_clock.b` | 1 | BLOCKED at `clock_b` | `clock_b` | BLOCKED at `clock_b` |
| B1 | `missing_clock.m1` | 1 | BLOCKED at `clock_m1` | `clock_m1` | BLOCKED at `clock_m1` |
| B1 | `missing_capability` | 1 | BLOCKED at `capability_syscall_info` | `capability_syscall_info` | BLOCKED at `capability_syscall_info` |
| B1 | `denied_proc`, `denied_fd`, `denied_mapping` | 3 | BLOCKED at `read` | `read` | BLOCKED at `read` |
| B1 | `seize_eperm` | 1 | BLOCKED at `PTRACE_SEIZE` | `PTRACE_SEIZE` | BLOCKED at `PTRACE_SEIZE` |
| B1 | `unsupported_syscall_info` | 1 | BLOCKED at `PTRACE_GET_SYSCALL_INFO` | `PTRACE_GET_SYSCALL_INFO` | BLOCKED at `PTRACE_GET_SYSCALL_INFO` |
| B1 | `unsupported_peer_option` | 1 | BLOCKED at `getsockopt` | `getsockopt` | BLOCKED at `getsockopt` |
| B1 | `failed_pidfd` | 1 | BLOCKED at `pidfd_open` | `pidfd_open` | BLOCKED at `pidfd_open` |
| B1 | `failed_open` | 1 | BLOCKED at `openat` | `openat` | BLOCKED at `openat` |
| B1 | `failed_poll` | 1 | BLOCKED at `poll` | `poll` | BLOCKED at `poll` |
| B1 | `failed_fsync` | 1 | BLOCKED at `fsync` | `fsync` | BLOCKED at `fsync` |
| B1 | `failed_readback` | 1 | BLOCKED at `pread` | `pread` | BLOCKED at `pread` |
| B1 | `failed_wait` | 1 | BLOCKED at `waitid` | `waitid` | BLOCKED at `waitid` |
| B1 | `unreturned_call` | 1 | BLOCKED at `native_completion` | `native_completion` | BLOCKED at `native_completion` |
| B1 | `foreign_attach_refused` | 1 | BLOCKED at `unregistered_target` | `unregistered_target` | BLOCKED at `unregistered_target` |
| B1 | `release_close_returned_error` | 1 | BLOCKED at `PTRACE_SYSCALL` | `PTRACE_SYSCALL` | BLOCKED at `PTRACE_SYSCALL` |
| B2 | `missing_creator_event` | 1 | BLOCKED at `reopened_image` | `birth_event` | BLOCKED at `birth_event` |
| B2 | `missing_newborn_stop` | 1 | BLOCKED at `reopened_image` | `birth_stop` | BLOCKED at `birth_stop` |
| B2 | `missing_clone_return` | 1 | BLOCKED at `reopened_image` | `clone_return` | BLOCKED at `clone_return` |
| B2 | `missing_projection` | 1 | BLOCKED at `holder_proc_tid` | `holder_proc_tid` | BLOCKED at `holder_proc_tid` |
| B2 | `missing_close_return` | 1 | BLOCKED at `close_return` | `close_return` | BLOCKED at `close_return` |
| B2 | `missing_terminal`, `missing_reap` | 2 | BLOCKED at `subject_wait` | `subject_wait` | BLOCKED at `subject_wait` |
| B2 | `proc_running` | 1 | BLOCKED at `proc_running` | `proc_running` | BLOCKED at `proc_running` |
| B2 | `truncated_syscall_info` | 1 | BLOCKED at `truncated_syscall_info` | `truncated_syscall_info` | BLOCKED at `truncated_syscall_info` |
| B2 | `missing_ack` | 1 | BLOCKED at `ack_received` | `ack_received` | BLOCKED at `ack_received` |
| B2 | `missing_response` | 1 | BLOCKED at `consume_received` | `consume_received` | BLOCKED at `consume_received` |
| B2 | `lost_fsync_receipt` | 1 | BLOCKED at `durable` | `durable` | BLOCKED at `durable` |
| B2 | `short_append`, `torn_final_row`, `torn_consume_marker` | 3 | BLOCKED at `torn_final_row` | `torn_final_row` | BLOCKED at `torn_final_row` |
| B2 | `missing_suffix` | 1 | BLOCKED at `missing_suffix` | `missing_suffix` | BLOCKED at `missing_suffix` |
| B2 | `source_gap` | 1 | BLOCKED at `source_gap` | `source_gap` | BLOCKED at `source_gap` |
| B2 | `source_chunk_absent` | 1 | BLOCKED at `copy_coverage` | `copy_coverage` | BLOCKED at `copy_coverage` |
| B2 | `final_handoff_absent` | 1 | BLOCKED at `final_handoff_absent` | `final_handoff_absent` | BLOCKED at `final_handoff_absent` |
| B2 | `final_departure_sample_absent` | 1 | BLOCKED at `departure_order` | `departure_order` | BLOCKED at `departure_order` |
| B2 | `expected_case_result_absent` | 1 | BLOCKED at `expected_pair_coverage` | `expected_pair_coverage` | BLOCKED at `expected_pair_coverage` |
| B3 | `expire.arm.send.eq`, `expire.arm.send.plus1`, `expire.run.send.eq`, `expire.run.send.plus1` | 4 | BLOCKED at `send` | `send` | BLOCKED at `send` |
| B3 | `expire.arm.check.eq`, `expire.arm.check.plus1`, `expire.run.check.eq`, `expire.run.check.plus1` | 4 | BLOCKED at `check` | `check` | BLOCKED at `check` |
| B3 | `expire.arm.consume.eq`, `expire.arm.consume.plus1`, `expire.run.consume.eq`, `expire.run.consume.plus1` | 4 | BLOCKED at `consume` | `consume` | BLOCKED at `consume` |
| B3 | `expire.arm.release.eq`, `expire.arm.release.plus1`, `expire.run.release.eq`, `expire.run.release.plus1` | 4 | BLOCKED at `release` | `release` | BLOCKED at `release` |
| B3 | `absent_until_cutoff` | 1 | BLOCKED at `pending_ack` | `pending_ack` | BLOCKED at `pending_ack` |
| B3 | `cleanup_expired` | 1 | BLOCKED at `cleanup_terminal` | `cleanup_terminal` | BLOCKED at `cleanup_terminal` |
| B4 | `reader_loss.before_helper_return`, `reader_loss.unregistered_helper`, `reader_loss.registered_before_seize`, `reader_loss.after_seize`, `reader_loss.creator_half`, `reader_loss.newborn_half`, `reader_loss.after_consume`, `reader_loss.in_release`, `reader_loss.before_seal`, `holder_loss.before_permit`, `holder_loss.before_release`, `holder_loss.after_release`, `holder_loss.overlap`, `both_loss.before_permit`, `both_loss.after_permit`, `ack_channel_loss` | 16 | BLOCKED at `peer_loss` | `peer_loss` | BLOCKED at `peer_loss` |
| F1 | `fixture_hash`, `fixture_length`, `regular_identity`, `mode`, `substitute_link`, `substitute_inode` | 6 | FAIL at `fixture_file_pin` | `fixture_file_pin` | FAIL at `fixture_file_pin` |
| F1 | `predecessor_decision` | 1 | FAIL at `stage_pin_decision` | `stage_pin_decision` | FAIL at `stage_pin_decision` |
| F1 | `predecessor_binding` | 1 | FAIL at `stage_pin_sha256` | `stage_pin_sha256` | FAIL at `stage_pin_sha256` |
| F1 | `pin_build` | 1 | FAIL at `stage_pin_reader.sha256` | `stage_pin_reader.sha256` | FAIL at `stage_pin_reader.sha256` |
| F1 | `pin_site` | 1 | FAIL at `stage_pin_subject.subject_close.ip` | `stage_pin_subject.subject_close.ip` | FAIL at `stage_pin_subject.subject_close.ip` |
| F1 | `pin_tool` | 1 | FAIL at `stage_pin_gcc.sha256` | `stage_pin_gcc.sha256` | FAIL at `stage_pin_gcc.sha256` |
| F1 | `chain_component` | 1 | FAIL at `directory_chain` | `directory_chain` | FAIL at `directory_chain` |
| F1 | `nlink` | 1 | PASS at `compare` (red) | `fixture_file_pin` | FAIL at `fixture_file_pin` |
| F1 | `dir_mode_0750`, `dir_mode_0770` | 2 | FAIL at `directory_mode` | `directory_mode` | FAIL at `directory_mode` |
| F1 | `writer_slot.driver.driver`, `writer_slot.driver.holder`, `writer_slot.driver.reader`, `writer_slot.driver.helper`, `writer_slot.driver.subject`, `writer_slot.holder.holder`, `writer_slot.holder.reader`, `writer_slot.holder.helper`, `writer_slot.holder.subject`, `writer_slot.reader.reader`, `writer_slot.reader.helper`, `writer_slot.reader.subject` | 12 | FAIL at `original_writers` | `original_writers` | FAIL at `original_writers` |
| F1 | `gate_writer` | 1 | FAIL at `gate_writers` | `gate_writers` | FAIL at `gate_writers` |
| F1 | `early_permit` | 1 | FAIL at `permit_before_checkpoint` | `permit_before_checkpoint` | FAIL at `permit_before_checkpoint` |
| F1 | `exec_fd` | 1 | FAIL at `exec_image_fd` | `exec_image_fd` | FAIL at `exec_image_fd` |
| F1 | `exec_flags` | 1 | FAIL at `exec_flags` | `exec_flags` | FAIL at `exec_flags` |
| F1 | `nonzero_envp` | 1 | FAIL at `exec_envp` | `exec_envp` | FAIL at `exec_envp` |
| F1 | `extra_post_exec_fd` | 1 | FAIL at `exec_post_slots` | `exec_post_slots` | FAIL at `exec_post_slots` |
| F1 | `extra_claim` | 1 | FAIL at `claim_multiplicity` | `claim_multiplicity` | FAIL at `claim_multiplicity` |
| F1 | `extra_launch` | 1 | FAIL at `launch_multiplicity` | `launch_multiplicity` | FAIL at `launch_multiplicity` |
| F1 | `foreign_target` | 1 | FAIL at `foreign_target` | `foreign_target` | FAIL at `foreign_target` |
| F2 | `wrong_ppid` | 1 | BLOCKED at `reopened_image` (red) | `real_ppid` | FAIL at `real_ppid` |
| F2 | `wrong_tgid` | 1 | BLOCKED at `reopened_image` (red) | `tgid` | FAIL at `tgid` |
| F2 | `wrong_tracer` | 1 | BLOCKED at `reopened_image` (red) | `tracer` | FAIL at `tracer` |
| F2 | `wrong_wait_tid` | 1 | BLOCKED at `reopened_image` (red) | `wait_tid` | FAIL at `wait_tid` |
| F2 | `wrong_proc_tid` | 1 | BLOCKED at `reopened_image` (red) | `proc_tid` | FAIL at `proc_tid` |
| F2 | `wrong_fork_pid` | 1 | BLOCKED at `reopened_image` (red) | `fork_pid` | FAIL at `fork_pid` |
| F2 | `wrong_clone_return` | 1 | BLOCKED at `reopened_image` (red) | `clone_return` | FAIL at `clone_return` |
| F2 | `wrong_flags` | 1 | FAIL at `clone_flags` | `clone_flags` | FAIL at `clone_flags` |
| F2 | `wrong_site` | 1 | FAIL at `clone_site` | `syscall_site_ip` | FAIL at `syscall_site_ip` |
| F2 | `wrong_start_ticks` | 1 | BLOCKED at `reopened_image` (red) | `birth_ticks` | FAIL at `birth_ticks` |
| F2 | `wrong_namespace` | 1 | BLOCKED at `reopened_image` (red) | `birth_pidns_ino` | FAIL at `birth_pidns_ino` |
| F2 | `wrong_image` | 1 | FAIL at `exec_image` | `birth_exec_image` | FAIL at `birth_exec_image` |
| F2 | `wrong_stop_kind` | 1 | BLOCKED at `reopened_image` (red) | `initial_event` | FAIL at `initial_event` |
| F2 | `executed_before_attach` | 1 | FAIL at `execution_before_attach` | `execution_before_attach` | FAIL at `execution_before_attach` |
| F2 | `first_resume_before_join` | 1 | BLOCKED at `reopened_image` (red) | `first_resume_before_join` | FAIL at `first_resume_before_join` |
| F3 | `wrong_cwd` | 1 | FAIL at `opened_cwd` | `opened_cwd` | FAIL at `opened_cwd` |
| F3 | `wrong_path_pointer` | 1 | FAIL at `literal_address` | `literal_address` | FAIL at `literal_address` |
| F3 | `wrong_backing_map` | 1 | FAIL at `literal_backing` | `literal_backing` | FAIL at `literal_backing` |
| F3 | `wrong_file_offset`, `alternate_path` | 2 | FAIL at `literal_offset` | `literal_offset` | FAIL at `literal_offset` |
| F3 | `wrong_literal_bytes` | 1 | FAIL at `literal_bytes` | `literal_bytes` | FAIL at `literal_bytes` |
| F3 | `writable_alias` | 1 | FAIL at `writable_alias` | `writable_alias` | FAIL at `writable_alias` |
| F3 | `fd_extra` | 1 | FAIL at `fd_lifetime_slots` | `fd_lifetime_slots` | FAIL at `fd_lifetime_slots` |
| F3 | `fd_reopened`, `fd_duplicated` | 2 | FAIL at `fd_lifetime_generation` | `fd_lifetime_generation` | FAIL at `fd_lifetime_generation` |
| F3 | `wrong_generation` | 1 | FAIL at `held_holder_generation` | `held_holder_generation` | FAIL at `held_holder_generation` |
| F3 | `stop_syscall`, `stop_arg` | 2 | FAIL at `held_entry` | `held_entry` | FAIL at `held_entry` |
| F3 | `wrong_clock`, `wrong_sleep_operand` | 2 | FAIL at `sleep_args` | `sleep_args` | FAIL at `sleep_args` |
| F3 | `latency_below_min` | 1 | FAIL at `hold_elapsed` | `hold_elapsed` | FAIL at `hold_elapsed` |
| F3 | `reader_proc_pair` | 1 | FAIL at `reader_proc_pair` | `reader_proc_pair` | FAIL at `reader_proc_pair` |
| F3 | `holder_proc_pair` | 1 | FAIL at `holder_proc_pair` | `holder_proc_pair` | FAIL at `holder_proc_pair` |
| F3 | `held_dev`, `held_ino`, `held_mount`, `held_flags` | 4 | FAIL at `held_holder_slot` | `held_holder_slot` | FAIL at `held_holder_slot` |
| F3 | `release_check_syscall` | 1 | FAIL at `release_check_syscall_nr` | `release_check_syscall_nr` | FAIL at `release_check_syscall_nr` |
| F3 | `release_check_fd` | 1 | FAIL at `release_check_fd_number` | `release_check_fd_number` | FAIL at `release_check_fd_number` |
| F3 | `error_open` | 1 | FAIL at `open_success` | `open_success` | FAIL at `open_success` |
| F3 | `error_sleep` | 1 | FAIL at `sleep_return` | `sleep_return` | FAIL at `sleep_return` |
| F3 | `error_close` | 1 | FAIL at `close_result` | `close_result` | FAIL at `close_result` |
| F3 | `slot_present` | 1 | FAIL at `fd_after_close` | `fd_after_close` | FAIL at `fd_after_close` |
| F3 | `early_exit` | 1 | FAIL at `exit_before_close_return` | `exit_before_close_return` | FAIL at `exit_before_close_return` |
| F3 | `wrong_exit_arg` | 1 | FAIL at `exit_status` | `exit_status` | FAIL at `exit_status` |
| F3 | `wrong_exit_status` | 1 | FAIL at `terminal_exit` | `terminal_exit` | FAIL at `terminal_exit` |
| F3 | `wrong_terminal_pid` | 1 | FAIL at `terminal_pid` | `terminal_pid` | FAIL at `terminal_pid` |
| F3 | `mismatching_reap` | 1 | FAIL at `reap_pid` | `reap_pid` | FAIL at `reap_pid` |
| F4 | `socket_peer.ack`, `socket_peer.response`, `both_wrong_gid.ack`, `both_wrong_gid.response` | 4 | FAIL at `peer_credentials` | `peer_credentials` | FAIL at `peer_credentials` |
| F4 | `message_cred.ack`, `message_cred.response` | 2 | FAIL at `scm_credentials` | `scm_credentials` | FAIL at `scm_credentials` |
| F4 | `truncation_flag` | 1 | FAIL at `truncation` | `truncation` | FAIL at `truncation` |
| F4 | `rights`, `extra_ancillary` | 2 | FAIL at `ancillary_counts` | `ancillary_counts` | FAIL at `ancillary_counts` |
| F4 | `packet_length` | 1 | FAIL at `packet_length` | `packet_length` | FAIL at `packet_length` |
| F4 | `packet_bytes`, `swap_challenge`, `swap_nonce`, `swap_ref` | 4 | FAIL at `packet_roundtrip` | `packet_roundtrip` | FAIL at `packet_roundtrip` |
| F4 | `duplicate_ack.spent`, `replayed_ack.spent` | 2 | FAIL at `consumed_right` | `consumed_right` | FAIL at `consumed_right` |
| F4 | `duplicate_ack.fresh`, `replayed_ack.fresh` | 2 | FAIL at `slot_challenge` | `slot_challenge` | FAIL at `slot_challenge` |
| F4 | `second_registration` | 1 | FAIL at `one_register` | `one_register` | FAIL at `one_register` |
| F4 | `second_consume` | 1 | FAIL at `one_append_consume` | `one_append_consume` | FAIL at `one_append_consume` |
| F4 | `second_resume` | 1 | FAIL at `one_PTRACE_SYSCALL` | `one_PTRACE_SYSCALL` | FAIL at `one_PTRACE_SYSCALL` |
| F4 | `reconnect` | 1 | FAIL at `one_connect` | `one_connect` | FAIL at `one_connect` |
| F4 | `original_path` | 1 | FAIL at `original_path` | `original_path` | FAIL at `original_path` |
| F4 | `original_dev` | 1 | FAIL at `original_dev` | `original_dev` | FAIL at `original_dev` |
| F4 | `original_ino` | 1 | FAIL at `original_ino` | `original_ino` | FAIL at `original_ino` |
| F4 | `original_mount` | 1 | FAIL at `original_mnt_id` | `original_mnt_id` | FAIL at `original_mnt_id` |
| F4 | `original_offset` | 1 | FAIL at `original_offset` | `original_offset` | FAIL at `original_offset` |
| F4 | `original_length` | 1 | FAIL at `original_length` | `original_length` | FAIL at `original_length` |
| F4 | `original_hash` | 1 | FAIL at `original_hash` | `original_hash` | FAIL at `original_hash` |
| F4 | `premature_readback_receipt` | 1 | FAIL at `premature_readback_receipt` | `premature_readback_receipt` | FAIL at `premature_readback_receipt` |
| F4 | `premature_response` | 1 | FAIL at `premature_response` | `premature_response` | FAIL at `premature_response` |
| F4 | `release_despite_veto`, `release_despite_missing_receipt` | 2 | FAIL at `release_authority` | `release_authority` | FAIL at `release_authority` |
| F5 | `bracket.over` | 1 | FAIL at `clock_bracket` | `clock_bracket` | FAIL at `clock_bracket` |
| F5 | `bracket.equal` | 1 | PASS at `compare` | `clock_bracket` | PASS at `clock_bracket` |
| F5 | `distance.over` | 1 | FAIL at `clock_distance` | `clock_distance` | FAIL at `clock_distance` |
| F5 | `distance.equal` | 1 | PASS at `compare` | `clock_distance` | PASS at `clock_distance` |
| F5 | `monotonic_regression` | 1 | FAIL at `monotonic_regression` | `monotonic_regression` | FAIL at `monotonic_regression` |
| F5 | `arithmetic_overflow` | 1 | FAIL at `u64` | `u64` | FAIL at `u64` |
| F5 | `ack_receipt.eq`, `ack_receipt.plus1` | 2 | FAIL at `ack_receipt` | `ack_receipt` | FAIL at `ack_receipt` |
| F5 | `ack_check.eq`, `ack_check.plus1` | 2 | FAIL at `ack_check` | `ack_check` | FAIL at `ack_check` |
| F5 | `durability.eq`, `durability.plus1` | 2 | FAIL at `durability` | `durability` | FAIL at `durability` |
| F5 | `successful_release.eq`, `successful_release.plus1` | 2 | FAIL at `successful_release` | `successful_release` | FAIL at `successful_release` |
| F5 | `shutdown.over` | 1 | FAIL at `shutdown_end` | `shutdown_end` | FAIL at `shutdown_end` |
| F5 | `shutdown.equal` | 1 | PASS at `compare` | `shutdown_end` | PASS at `shutdown_end` |
| F5 | `slots.over` | 1 | FAIL at `slots` | `slots` | FAIL at `slots` |
| F5 | `slots.at_max` | 1 | PASS at `compare` | `slots` | PASS at `slots` |
| F5 | `aliases.over` | 1 | FAIL at `aliases` | `aliases` | FAIL at `aliases` |
| F5 | `aliases.at_max` | 1 | PASS at `compare` | `aliases` | PASS at `aliases` |
| F5 | `components.over` | 1 | FAIL at `components` | `components` | FAIL at `components` |
| F5 | `components.at_max` | 1 | PASS at `compare` | `components` | PASS at `components` |
| F5 | `argv.over` | 1 | FAIL at `argv` | `argv` | FAIL at `argv` |
| F5 | `argv.at_max` | 1 | PASS at `compare` | `argv` | PASS at `argv` |
| F5 | `packet_bytes.over` | 1 | FAIL at `packet_bytes` | `packet_bytes` | FAIL at `packet_bytes` |
| F5 | `packet_bytes.at_max` | 1 | PASS at `compare` | `packet_bytes` | PASS at `packet_bytes` |
| F5 | `row_bytes.over` | 1 | FAIL at `row_bytes` | `row_bytes` | FAIL at `row_bytes` |
| F5 | `row_bytes.at_max` | 1 | PASS at `compare` | `row_bytes` | PASS at `row_bytes` |
| F5 | `journal_bytes.over` | 1 | FAIL at `journal_bytes` | `journal_bytes` | FAIL at `journal_bytes` |
| F5 | `journal_bytes.at_max` | 1 | PASS at `compare` | `journal_bytes` | PASS at `journal_bytes` |
| F5 | `release_minus1` | 1 | PASS at `compare` | `release` | PASS at `release` |
| F5 | `response_recv_at_deadline` | 1 | FAIL at `response_recv` | `response_recv` | FAIL at `response_recv` |
| F5 | `final_live_poll_at_deadline` | 1 | FAIL at `poll_call` | `poll_call` | FAIL at `poll_call` |
| F6 | `mutate_row` | 1 | FAIL at `row_seal` | `row_seal` | FAIL at `row_seal` |
| F6 | `mutate_packet` | 1 | FAIL at `packet_roundtrip` | `packet_roundtrip` | FAIL at `packet_roundtrip` |
| F6 | `mutate_schema` | 1 | FAIL at `schema_version` | `schema_version` | FAIL at `schema_version` |
| F6 | `mutate_predecessor` | 1 | FAIL at `previous` | `previous` | FAIL at `previous` |
| F6 | `mutate_prefix` | 1 | FAIL at `prior_prefix_sha256` | `prior_prefix_sha256` | FAIL at `prior_prefix_sha256` |
| F6 | `mutate_source_identity`, `mutate_cursor_binding` | 2 | FAIL at `source_continuity` | `source_continuity` | FAIL at `source_continuity` |
| F6 | `mutate_seq` | 1 | FAIL at `seq` | `seq` | FAIL at `seq` |
| F6 | `mutate_count` | 1 | FAIL at `source_row_count` | `source_row_count` | FAIL at `source_row_count` |
| F6 | `mutate_seal` | 1 | FAIL at `original_seal` | `original_seal` | FAIL at `original_seal` |
| F6 | `impossible_order` | 1 | FAIL at `causal_order` | `causal_order` | FAIL at `causal_order` |
| F6 | `false_zero` | 1 | FAIL at `uncovered_count` | `uncovered_count` | FAIL at `uncovered_count` |
| F6 | `unauthorized_continuation` | 1 | FAIL at `disarmed_resume` | `disarmed_resume` | FAIL at `disarmed_resume` |
| F6 | `fabricated_cleanup` | 1 | FAIL at `claimed_reap` | `claimed_reap` | FAIL at `claimed_reap` |
| F6 | `false_control_acceptance`, `false_control_cut`, `false_control_count` | 3 | FAIL at `replayed_control` | `replayed_control` | FAIL at `replayed_control` |
| F6 | `mixed_f2_then_b2`, `mixed_b2_then_f2` | 2 | FAIL at `mixed_predicates` | `mixed_observations` | FAIL at `mixed_observations` |
| F6 | `source_chunk_overlap` | 1 | FAIL at `copy_overlap` | `copy_overlap` | FAIL at `copy_overlap` |
| F6 | `source_row_wrong_variant` | 1 | FAIL at `evidence_ownership` | `evidence_ownership` | FAIL at `evidence_ownership` |
| F6 | `source_chunk_label_shared` | 1 | FAIL at `copied_label` | `copied_label` | FAIL at `copied_label` |

### Tests

`/usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests -p 'test_d3a_fixture.py'` ran once against the installation. Exit 0. All 1,460 tests passed in 125.232 seconds, with zero failures, errors or skips. The suite comprised 48 individual tests, 706 installed-result tests and 706 independent adapter tests. Round thirteen recorded 1,427 passes, 24 failures and two errors. This run includes the installed-copy replay and the corrected partial-handoff test.

| Changed or added test | Reason |
|---|---|
| T292 `test_source_binding_across_mount_namespaces` · changed | Vary mount alone across successful comparisons. Mutate link count separately alongside the other stable-field failures. Round thirteen’s test explicitly combined a mount change with a conflicting link count in its success path. |
| T966 `matrix_test` · changed, 706 generated tests | Compare each installed result’s cut with its specified predicate in addition to checking path, effects, ownership and case return. |
| T996 `adapter_test` · changed, 706 generated tests | Require the exact refusal predicate and identify the comparator for each legal boundary. |
| T275 `test_birth_control_positive_transcript` · added | Replay clean R3 through the site, handle, first continuation and exec-image comparisons. |
| T282 `test_late_poll_replay_rejects_missing_disarm` · added | Reopen both streams and remove the reader’s disarm. Require refusal at the missing effect. |
| T545 `test_late_adopted_notification_retained` · added | Return positive WNOWAIT before discovering an expired inherited cutoff. Check the saved PID/code/status, measured bounds and absence of a subsequent pidfd open. |
| T563 `test_reap_pending_and_terminal_status` · added | Return zero then the PID. Require a pending native row and one reap, accepting a matching raw exit and rejecting a conflicting signal. |
| T580 `test_temporary_close_departure_precedes_staging` · added | Observe producer call order across post-close departure, named read and image staging. |
| T678 `test_r9_rejects_matching_false_cut_and_counts` · added | Alter both reported copies consistently. The specified-cut and replayed-count comparisons still detect the changes. |
| T696 `test_named_seal_preserves_observation_on_replacement` · added | Replace a named original with identical bytes on another inode. Require the retained stat and the identity refusal. |

Seven individual tests added. Zero tests deleted.

### Parent custody and remaining evidence

The parent `sh` procedure is reproduced at D1106–1151. After dated implementation acceptance, the parent takes the issuer’s public review length and digest, creates one sealable anonymous memfd, holds it at fd 9, and passes the same descriptor to both child jobs. It waits for the measurement and collects `m_rc`, then waits for the separate verifier and collects `v_rc`. After both jobs it closes fd 9, prints both statuses, and returns nonzero `v_rc` first, otherwise `m_rc`. The indeterminate measurement-wait branch reports unknown.

Dated implementation acceptance and a full positive R1–R8 original remain outstanding. The per-case audit establishes the specified comparator cuts on the retained synthetic observations. The nested R9 refusal cases retain bounded projections and the B1 returned-release-error reader stream ends at disarm. Its release counters establish the spent right and failed release, without the separate child teardown observations required by V197. Round fifteen adds and replays them as described below.

**Measurement NOT-RUN.** The four C sources retained their original digests. No D3(a) ELF executed. Neither CLI `measure-once` nor CLI `verify` was invoked. The existing offline verifier test uses its own temporary synthetic directory. No ptrace, subject clone, live holder, gate pipe, barrier pipe, ACK socket, listener or commit. The installed journal has no `run` entry.

## Implementation round fifteen

The second implementation review was WITHHELD. Its SHA-256 is `3c47f6b071ac5f0797acb796ef7b563da9f2e46e55edbe4f292a9aa8ab6764fa`. This round used the adopted v7 design. V refers to that design. P, H, R and T refer to the Python driver, holder, reader and offline test file. The left-hand sites are those the review inspected. The right-hand sites refer to this installation.

### Findings and verifier operands

| Finding | Before → after | Evidence and behaviour |
|---|---|---|
| 12 · V28,144,303 | H4737/4746, H5905, H6155–6156/6202/6253–6281 → H4050–4084, H4741–4796, H5943, H6240/6296–6300/6323/6378–6390 | Driver supervision starts at claim open. At the transition the holder can be parked while the reader acquires its checkpoint. The driver still closes its release writers on expiry. The transition also has a finite local outer bound of the bootstrap bound plus 10 s. At the reopened reader checkpoint H4774–4775 sets both the read limit and park limit to origin + 10 s, before either sync lookup. H6300 carries this into the driver-handle lookup, permit and awaiting-ACK park. H6378 resolves the reader's successful arm before waiting for the held/ACK handoff. H1445 intersects arm + 2 s with run end. The post-response park spans scheduled reader exit under the run bound. H4061 and the bounded ppoll use the current limit. Compare driver P6018–6032/6035/6235 to the former P5321–5322. |
| 13 · V36,176,186,303 | P2696, P5577–5597/5635–5639 → P255, P2805, P6288–6382, P7140–7180 | The driver records start, cause reference, local cleanup deadline, supervision origin and separate absolute supervision deadline. R8 derives claim-open or checkpoint + 10 s from the original. Effective driver inspection is bounded by the earlier of supervision and the earliest applicable local cleanup cutoff. C principal cleanup uses its two-second disarm bound. Takeover can shorten the budget when an earlier disarm is reopened. Publication precedes barrier EOF. |
| 14 · V35–37,123,127,188 | R578–579/627–643, H3825–3830/3869–3874, P5004–5014/5675/6207–6248/6402 → R566/616, H3804/3834, P5692/6385/6949/7140 | The reader carries the stat read's native byte result and saves PID, state, ticks and syscall contradictions as separate outcomes. A missing later read cannot erase a prior returned value. The holder carries signal disposition and sampled startup identity values on both sides of a contradiction. Driver role completion requires a verified suffix through shutdown. A qualified zero remains an interval count when total coverage is unknown. Post-close failures after sampling preserve the selector and departure time, including an extra writable alias. |
| 15 · V28–30,35–37,113,203,288,298 | R2305–2316, P1987–2000/3125/3186–3189 → R2299–2312, P2016/2071/2080/2087/3237 | R3 compares the reader's helper handle and proc births, the two setup calls with requested options and returned outcomes, the helper's classified interrupt wait, and the subject's exec-entry/event birth, TID and stop origins. The exec-event image transition uses the returned image. Independent initial-stop and clone-result decisions can FAIL alongside a missing creator event. The earlier-execution original retains later open, held close, ACK publication, close return and exit-entry evidence. |
| 16 · V35–37,137,285,297 | P679–687/2864–2878 → P687/720/1845/2384/2986 | R2 establishes the fd identity, records size and observed seal mask, copies bounded bytes and hashes each chunk before decoding. A separate comparison checks the required seals. The principal loop keeps each mode/link/read refusal with its writer and continues to the remaining originals and verdict. T244 tests an unsealed torn memfd. T597 puts a wrong-mode reader ahead of a valid holder. |
| 17 · V192,196,198,200–205,241,304 | P4120–4125/4295–4299/4395–4397/4468–4475/4497–4509 → P665/3574/4013/4165/4651/4989/5090–5216/5443/6489/7140 | The controls now supply native histories, reopened role records or typed observations to the comparisons below. The driver and adapter share observation before release, refusal dispatch and disarm publication before closing release writers. The prefix writer returns its own Ref. A separate chain consumes the saved framed bytes and derives the reopened Ref. R9 compares the two. Limits to class-wide first-refusal attribution are recorded below. |
| 18 · V174,186,197,304 | P3886–3893/3952–3956/4430–4432 → P4197/4409/4447/5058 | Reopen identifies one holder consume and its durable receipt, one on-time reader release returning ESRCH, zero successful releases, the disarm cause and no later retry. Separate helper normal terminal/reap and subject signal, terminal and reap rows retain owner and identity references, native intervals, terminal status and raw wait status. The helper finishes before disarm. The subject is inspected within the cleanup window. Removing its reap leaves a missing witness. |
| 19 · V192,206,234,288,304 | P1604–1608/4302–4314/4364–4383/4470–4472 → P514/3476/3517/3527/4989/5144 | Each legal F5 observation carries a typed bound, operands, source, actual measurement, comparison and margin. R9 selects its expected bound from the case specification and recomputes the measured bound from the operands. Clock distance retains both samples. Release retains run origin, arm and the native completion. Continuation is read from the admitted writer operation. |
| 20 · V114,129,139,297 | P2131–2138/5305–5306/5385–5389/5564–5574 → P2227/3810–3818/6014/6096/6278 | Each gate-bearing inventory has exactly one entry with kind `gate_pipe`, dev and ino. R2 binds it to both gate-create observations and checks the access mode, owner and slot of each endpoint. The original journal-writer comparison runs over the remaining entries. |
| SHOULD-2 | D1958/2005–2014/2028/2244 → qualified historical entries and this audit | A matched result label authenticates the record. The comparisons below identify the predicate exercised and the state reopened to establish particular effects. The earlier missing teardown requirement was V197. |

### Ruling 10 and custody

Claim open at P6641 gives the unscored limit. Reader R2316 and holder H4774–4775 switch to the reader origin. Driver P6032 uses the same origin. Holder H6378 and driver P6035/6235 derive the ACK limit from the successful arm. After the release, P7319 restores run supervision. Driver P7140–7180 publishes the original disarm before release-writer close. H4050 and the barrier read preserve local timeout, reader death and EOF as distinct observations. P6288/6355 and R8 P2805 replay takeover without renewing cleanup. These are source-path and offline results. There is no measured scheduler, pipe or ACK transcript.

For rulings 1–9 and 11 the source and offline checks retained the following obligations. (1) Only within-run comparisons enforce mount equality. (2) ELF modes are 0700 and private original modes 0600. (3–4) The barrier names, dedicated channels and paired pre-close/post-close observations remain in the schedule. (5) IMPL mutations remain separate verifier tests. (6) Pair generation uses 223 manifest names. (7) Exactly three identified enumeration descriptors are subtracted. (8) Reader, driver and holder helper registrations precede seizure. (9) Scheduled reader exit remains separately marked on holder waits. (11) The held stop emits `arch` before `arg0`. The later changes to R3, R8 and custody replay do not grant measurement credit.

### Inventory readers and writers

| Consumer or producer | Handling of `original_ids` |
|---|---|
| Driver `ParkObservations.original_ids` and parked census, P6014/6096/6278 | Returns open journal pins in role order. Adds the bound gate to every target's inventory at pre_reader_create, writer_reopen, pre_helper_create, writer_open (both groups), helper_gated, awaiting_checkpoint, helper_stopped, pre_gate_permit and awaiting_ack. At awaiting_ack the helper still holds its read end. |
| Python frame/schema P207/255 and R2 P2227, P3810–3818 | Schema still requires the list. R2 checks typed gate entries separately for exact identity and multiplicity, then checks role, number and file pins of every journal. The existing slot census separately checks writers and readers. |
| `OwnerClose`, `record_post_close`, `seal_final_close`, P5692/5786/5838 | Journal selections use the role field. The post-close filter removes only the closing writer. The temporary driver close at P6723 precedes gate creation. The final fd-9 comparison at P2366 still requires an empty list. |
| C reader and holder, H5573–5623/5647 | The shared `closing_owners` first selects `writer_inventory` with `cut=pre_release`. It parses exactly three roles, then checks `OUTSIDE("F1",(size_t)(list.end-list.p),!=,0)`. Both pipe endpoints are already closed at this cut. Its journal-only input and the final C journal-list serializer retain their original format. No C custody-parser edit was needed. |
| Controls and tests | The final-handoff adapter at P4550/4555 builds gate-free final lists. The F3 held-entry slot projection at P4753 consumes only the subject slots. The late-shutdown test uses a gate-free `original_ids` stub. T949 exercises the producer, all nine named cuts, and missing, wrong, duplicate and stale gate records. The installed-copy test traverses the framed control inputs through R9. |

### Control audit

The historical per-variant table above covers the same ordered pairs. Comparing the installed round-fourteen and round-fifteen records found 459 cut changes and 247 identical cuts. Every disposition remained the same. A comparator's name in the table below denotes the actual comparison exercised by the offline input. Where a verifier consumes a projection, the scope of the first-refusal claim is that verifier entry point.

| Class | Cases | Before → after, cut and observable effect |
|---|---:|---|
| B1 | 479 | All 446 missing-pin sides now remove a field from a framed driver stage pin. The shared R1 `pin_operands` retains stage, item and both sides. Denials retain native rc/errno. The returned-release-error replay now supplies seven counters and independent waits. The prerequisite and unreturned-call adapters still construct some missing fields locally. |
| B2 | 21 | Removing creator, initial stop or clone return reaches `birth_event`, `birth_stop` or `clone_return` with the independent decisions and later file history retained. `missing_ack`, `missing_response` and `lost_fsync_receipt` now omit the chosen row from role originals, frame/reopen the bytes and enter the same unique-row lookup as the verifier. The cuts are respectively `ack_received`, `consume_received` and `durable`. Handoff omissions replay the retained commands and handoff state. |
| B3 | 18 | For arm and run at equality and +1 ns, the four pending actions reach `send`, `check`, `consume` and `release`. The pre-issue clock is retained and the action callback runs only on admission. Zero issued calls is counted from the history. `absent_until_cutoff` uses observed poll history at `pending_ack`. `cleanup_expired` retains the last zero waitid, phase and limit at `cleanup_terminal`. |
| B4 | 16 | The sixteen variants listed at D2090 still reach `peer_loss`. Reader/holder/driver readiness chooses the waiter. Fork/birth halves, handles and returned permit-write rc determine known children and gate state. The native and injected adapters use the same `drain_adopted` loop. It checks PPID/ticks, pidfd identity and poll readiness, issues any eligible signal and obtains waitid, waitpid and raw status from the adapter. Replay checks owner, deadline, signal binding, terminal/reap consistency and release/loss ordering. The upstream loss position and some EOF/adoption observations are scripted. |
| F1 | 36 | Preflight examines the named-file type before opening the fixture, then compares stable pins. Six regular-file changes first reach `fixture_binding` in this preflight. The symlink reaches `fixture_leaf_type` before its target is opened. T326 injects nlink 2 into the full `checked_manifest` path, with all the other real files intact. Writer comparators still inspect actual differing slot projections. |
| F2 | 15 | The 15 R3 cases now use the real setup and classified-wait record types and preserve the cursor/time of the changed transition. `executed_before_attach` finishes its synthetic exec before seizure. Its later ACK receipt-publication, close and exit-entry observations leave the `execution_before_attach` refusal intact. `first_resume_before_join` uses the actual child resume versus the join sequence. The PPID/TGID/tracer/TID/PID/ticks/namespace/site/image/initial-stop comparisons retain their distinguishing operands. |
| F3 | 33 | `wrong_cwd` and `error_open` supply framed open observations to the R4 comparisons. The error's negative rval first differs from the opened slot at `opened_fd`. Generation replacement/duplication is checked at `fd_generation`. Extra slot and early exit exercise `subject_slots` and `return_exit_order` on reopened records. The two fresh release-check faults count release calls from the reader history. `subject_slots` is the R2 inventory replay cut. The live held-entry path also compares `held_fixture_slot`. |
| F4 | 33 | Duplicate/replayed ACK, each on a spent/fresh slot, goes through packet/challenge/marker validation. Spent reaches `consumed_right`, fresh reaches `slot_challenge`. Reopening the holder finds one first consume and zero successful reuses. Second registration/consume/resume and reconnect reach `one_register`, `one_append_consume`, `one_PTRACE_SYSCALL` and `one_connect` by counting retained records. The two forbidden successful releases reach `release_authority` from an earlier loss or a missing-receipt record and returned resume. The missing-receipt holder prefix stops at its marker. Credential, ancillary, packet, prefix and order variants retain their individual cuts in the earlier table. |
| F5 | 33 | The 22 FAIL results keep their cuts. An already returned call and a still-pending operation supply different histories at the deadline. For the eleven PASS results `bound_specification` supplies the design comparison, `evaluate_bound` recomputes the observed value, and a returned release-writer operation establishes continuation in the adapter. |
| F6 | 22 | The two mixed orders retain both independent dispositions. `false_zero` compares a claimed zero with the coverage-derived count/refs at `uncovered_count`. A claimed reap with an actual zero waitpid reaches `adopted_reap_pid`. Copy integrity/ownership cases still reach the structural comparisons. Some other accounting variants, including `unauthorized_continuation`, still exercise local assertions. |

**All changed installed cuts**

| Cases | Round fourteen | Round fifteen |
|---|---|---|
| B1 `missing_pin.{0..222}.{expected,actual}` (446) | `stage_pin` | `pin_operands` |
| F1 `fixture_hash`, `fixture_length`, `regular_identity`, `mode`, `nlink`, `substitute_inode` | `fixture_file_pin` | `fixture_binding` |
| F1 `substitute_link` | `fixture_file_pin` | `fixture_leaf_type` |
| F3 `fd_extra` | `fd_lifetime_slots` | `subject_slots` |
| F3 `fd_reopened`, `fd_duplicated` | `fd_lifetime_generation` | `fd_generation` |
| F3 `error_open` | `open_success` | `opened_fd` |
| F3 `early_exit` | `exit_before_close_return` | `return_exit_order` |
| F6 `fabricated_cleanup` | `claimed_reap` | `adopted_reap_pid` |

**Legal F5 operands**

| Bound | Source and independent comparison |
|---|---|
| Clock bracket | One sampled MONOTONIC bracket, width ≤ 5,000,000 ns |
| Clock distance | Both clock samples and separation of their offset intervals ≤ 10,000,000 ns |
| Shutdown | Observed completion ≤ run origin + 10 s |
| Slots, aliases, components, argv | Actual entry collections, lengths ≤ 16, 32, 64 and 16 respectively |
| Packet bytes | Actual packet hex, decoded length ≤ 4,096 |
| Row bytes | Reproducible padding, encoded framing and digest, length ≤ 1,048,575 |
| Journal bytes | Authenticated tip and through-length ≤ 16,777,216 |
| Successful release | Actual returned call completion < min(arm + 2 s, run origin + 10 s). The retained margin is 1 ns. |

**Extent of the control evidence.** The installed chain authenticates all 706 results. The shared predicates and reopened effects above have narrower claims than a universal replay of every production path. For example, P3549 removes a prerequisite from a local map, P3861 removes native completion fields, and P4784 tests an unauthorized continuation using a constructed call. The B4 injected kernel starts from supplied readiness and parentage. Those cases do not independently identify the first live-principal refusal at every upstream stage. The generic release-channel history establishes the supervisor's action in the deterministic adapter. Individual subject-operation counts require the corresponding role histories. MUST-17's class-wide first-refusal/effect criterion therefore remains partially demonstrated. This limitation does not change the installed dispositions.

### Installed originals

The two permitted commands ran once in one shell with `&&` and J set to the fixed journal. Each exited 0.

```sh
/usr/bin/python3 -I -B scripts/b4/d3a/parent.py prepare "$J" &&
/usr/bin/python3 -I -B scripts/b4/d3a/parent.py controls "$J"
```

The four freestanding static recipes used `-Wall -Wextra -Werror`. The compiler emitted zero warnings. The four images and all five source pins were independently compared with the installed manifest.

| Original | Bytes | Mode | SHA-256 |
|---|---:|---:|---|
| reader | 348,936 | 0700 | `767944c0af89ba81bc0be5ffecf4a118fbe634b72a554ea2197774da4a3b3de5` |
| holder | 295,128 | 0700 | `f60fba06c1effed75927804e6dce67aab98dff0a701810fae7bb1230d9c1070c` |
| launcher | 9,304 | 0700 | `4f5bcb5ba81cb72398af9d0a8fb4317b7020522960de8a8325d3dd4589478f93` |
| subject | 9,216 | 0700 | `962d03fc1019db82034e4b65c9304ee546e6854a794528b2402151a33c266b84` |
| build/manifest.json | 15,045 | 0600 | `df533bc79d6a08a51534d979bd5567615b9109eed23de1b64abb5230f4ff6ead` |
| controls/results.json | 10,488,778 | 0600 | `6149816f0f9e975f85d8a45ecc9114b1fadb5fdff0300a6e586f567cc67cabad` |
| Final decoded framed prefix | 5,241,936 | — | `93fdca1e9830aa6aa53be7bf29af37e6386dac18666031f0de4b0d1dfc2ac0e2` |

An independent decoder checked canonical key order, contiguous sequence, predecessor proof, cumulative prefix length/hash and earlier references on all 1,635 frames. There are 234 stage pins, 534 missing records, 161 violations and 706 case results. The 706 unique ordered pairs have case_rc histogram `{0:706}` and dispositions `{BLOCKED:534, FAIL:161, PASS:11}`. Every per-case gate, count and path matched its expected field. Launcher and subject reproduced the reviewed digests. The frozen design and review marker still hash to `85bcf3b56d4b709f9a5f416c04061999c69fb3ab5fff8c8ea97e2c471d68dd32` and `3dcdcdb70bf2fc04e70ee14d21d5631cc1053bd5ed310d8897a4001fcaf3abf7`.

| Source | Lines | SHA-256 |
|---|---:|---|
| reader.c | 2,657 | `e7e5001843615156becf18b2d6f6c730e5d1cd0d07129f5c5ea1f7b75c6e5e9a` |
| holder.c | 6,719 | `61fca56ebe7f65a88a5f8ac99d587d8968d8cca7e15c0e9374c4c64616752b41` |
| parent.py | 7,411 | `ed523ece74081a776278adfa575d6c8b0441b08938885b331c5458e62d761017` |
| test_d3a_fixture.py | 1,170 | `a1f4f3884b768054031d1b0659a9734f60a49919e4d2eee004ac9d6d019b7906` |

### Offline tests and serialization

The full invocation ran once and exited 0. It passed **1,469 tests in 132.942 s**. The suite contains 57 individual tests, 706 installed-result comparisons and 706 injected-operation comparisons. All 48 prior individual tests are retained. Nine were added.

```sh
/usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests -p 'test_d3a_fixture.py'
```

| Test | Change and reason |
|---|---|
| T244 `test_partial_handoff_copy_before_decode` | Changed. Leave the torn memfd unsealed and compare its actual bytes, chunks and seal state independently. |
| T275 `test_birth_control_positive_transcript` | Changed. Require helper setup, interrupt wait and execution order on the classified producer shapes. |
| T282 `test_missing_creator_keeps_returned_birth_contradictions` | Added. Missing creator coexists with a bad initial stop or clone return. |
| T287 `test_returned_error_requires_subject_reap` | Added. Require the seven independent counts and remove only the final subject reap on replay. |
| T326 `test_fixture_nlink_first_preflight_refusal` | Added. Inject 1 → 2 at the reopened file observation in full preflight and check the first refusal. |
| T343 `test_earlier_execution_with_later_file_evidence` | Added. Check actual execution/attachment times and the later observation sequence and wait cursors. |
| T418 `test_boundary_replay_rejects_substituted_operands` | Added. Change one distance clock or release arm and require the independently replayed bound to disagree. |
| T429 `test_bootstrap_disarm_precedes_barrier_eof` | Changed. Encode a real claim origin and late bootstrap trigger. Inspect the published row before modeled EOF, pass it to R8 and check a clipped scored takeover separately. |
| T476 `test_shutdown_prefix_with_unverified_suffix` | Added. A readable shutdown followed by a refused suffix leaves uncovered counts unknown. |
| T490 `test_sampled_departure_on_original_writers_refusal` | Added. A residual writable slot preserves its target, slot, selector and departure time. |
| T506 `test_startup_refusal_emitted_key_order` | Added. Inspect both C operand arrays, both target buffers and the surrounding C serializers for ASCII key order. |
| T597 `test_sealed_handoff_and_separate_verify_stage` | Changed. A wrong-mode reader and valid holder produce separate decisions and the same stable temporary verdict on reopen. |
| T949 `test_gate_bearing_inventory_cuts` | Added. Check producer inclusion and journal-only selection on gate-bearing and gate-free cuts, plus missing, duplicate and mismatched identities. |
| T1140 `adapter_test` | Changed generated adapter comparison. The PASS cut comes from replaying its typed operands independently of the variant string. All 706 instances still run. |

For V68 the two added dynamic objects use the same sorted name array for expected and actual. Their orders are `handler,no_cldwait` and `birth_pid,first_pid,first_ppid,last_pid,last_ppid,last_ticks,uid`. Their enclosing refusal emits `actual,class,cut,errno,expected,known_fields,last_cursor,last_good,native_rc,operation,predicate,source,unknown_from_ns,unknown_through_ns`. The pre-writer frame emits `data,domain,kind,schema_version`. Known-field elements emit `field,value`. The final-tuple path uses the existing separate predicate and refusal writers. The holder deadline changes write no new JSON fields. These are static serializer checks, including the existing held-stop and bidirectional packet render tests.

### Remaining and not run

Implementation review and dated acceptance remain with the parent. The class-wide MUST-17 qualification above and the absence of a complete positive R1–R8 original remain material. R10 remains pending. The inherited parent custody procedure is at D1106–1151.

**Measurement NOT-RUN.** No fixture ELF executed. No CLI measurement or verifier invocation, ptrace, subject clone, live holder, gate or barrier pipe, ACK socket, listener, Git operation or commit. The offline verifier-entry test used its private temporary directory. The installed journal had no run entry. Changed C functions were reader `sample_tuple` and `final_tuple`, and holder/shared `startup_conflict` (added), `start_principal`, `read_checkpoint` and `holder_protocol`. The barrier descriptor constants were moved ahead of startup refusal reporting so it could check the inherited output. Both frozen C sources retained their reviewed digests.

## Round sixteen

The third implementation review withheld acceptance on MUST-21. All 20 affected controls now obtain their disposition, cut and comparison operands from a production exception. The adapter supplies observations and adds their provenance to that same exception. Nineteen B1 cuts changed. The F6 cut kept its name and now depends on the order of two authenticated reader records. This section reports offline implementation evidence. Independent implementation acceptance is outstanding.

### MUST-21 closure

P denotes a line in `scripts/b4/d3a/parent.py`. The disposition shown applies before and after the change.

| Case | Production comparator and line | Disposition | Prior cut → installed cut | Change and cause |
|---|---|---|---|---|
| `missing_predecessor.design_review` | accepted_design (1012) → predecessor_file (995) | BLOCKED | `predecessor_design_review` → `predecessor_open` | Changed. Named leaf open returned ENOENT. |
| `missing_predecessor.prepare` | checked_manifest (1299) → predecessor_file (995) | BLOCKED | `predecessor_prepare` → `predecessor_open` | Changed. Named leaf open returned ENOENT. |
| `missing_predecessor.controls` | measurement_predecessors (7018) → predecessor_file (995) | BLOCKED | `predecessor_controls` → `predecessor_open` | Changed. Named leaf open returned ENOENT. |
| `missing_predecessor.implementation_review` | measurement_predecessors (7010) → predecessor_file (995) | BLOCKED | `predecessor_implementation_review` → `predecessor_open` | Changed. Named leaf open returned ENOENT. |
| `missing_acceptance.design` | design_acceptance_date (1003) | BLOCKED | `acceptance_design` → `review_date` | Changed. The accepted record lacks its date. |
| `missing_acceptance.implementation` | measurement_predecessors (7014) | BLOCKED | `acceptance_implementation` → `implementation_date` | Changed. The accepted record lacks its date. |
| `missing_claim.open` | check_payload (319) → claim_completions (1887) | BLOCKED | `claim_open` → `claim_completion` | Changed. The named native call is absent from the reopened claim. |
| `missing_claim.write` | check_payload (319) → claim_completions (1887) | BLOCKED | `claim_write` → `claim_completion` | Changed. The named native call is absent from the reopened claim. |
| `missing_claim.file_sync` | check_payload (319) → claim_completions (1887) | BLOCKED | `claim_file_sync` → `claim_completion` | Changed. The named native call is absent from the reopened claim. |
| `missing_claim.dir_sync` | check_payload (319) → claim_completions (1887) | BLOCKED | `claim_dir_sync` → `claim_completion` | Changed. The named native call is absent from the reopened claim. |
| `missing_journal.driver` | journal_access (3049) | BLOCKED | `journal_driver` → `open_read` | Changed. Opening the original returned ENOENT. |
| `missing_journal.reader` | journal_access (3049) | BLOCKED | `journal_reader` → `open_read` | Changed. Opening the original returned ENOENT. |
| `missing_journal.holder` | journal_access (3049) | BLOCKED | `journal_holder` → `open_read` | Changed. Opening the original returned ENOENT. |
| `missing_clock.m0` | origin_clocks (759) → check_clock (178) | BLOCKED | `clock_m0` → `clock` | Changed. The origin sample lacks this reading. |
| `missing_clock.r` | origin_clocks (759) → check_clock (178) | BLOCKED | `clock_r` → `clock` | Changed. The origin sample lacks this reading. |
| `missing_clock.b` | origin_clocks (759) → check_clock (178) | BLOCKED | `clock_b` → `clock` | Changed. The origin sample lacks this reading. |
| `missing_clock.m1` | origin_clocks (759) → check_clock (178) | BLOCKED | `clock_m1` → `clock` | Changed. The origin sample lacks this reading. |
| `missing_capability` | syscall_info_result (703) → native_result (694) | BLOCKED | `capability_syscall_info` → `PTRACE_GET_SYSCALL_INFO` | Changed. The clone-return stop lacks the native syscall-info byte count. |
| `unreturned_call` | BarrierPipes.receive (5654) → remaining (5648) | BLOCKED | `native_completion` → `barrier_deadline` | Changed. The completion frame was still unavailable at the supervisory cutoff. |
| `unauthorized_continuation` | check_release_authority (4378) | FAIL | `disarmed_resume` → `disarmed_resume` | Same cut. A reader disarm precedes the recorded PTRACE_SYSCALL resume. |

### Production paths and refusal facts

- **Predecessor files and dates.** The first design-review and manifest opens occur in `accepted_design` and `checked_manifest`. The implementation-review and controls reads occur in the preflight called by `measurement_inputs`. These opens share the ENOENT handler at P995. The installed reader still opens the same directory and leaf with the same flags, limits and mode checks. The synthetic file adapter supplies ENOENT for the removed entry. The refusal retains the stage, path, operation, native −1 and errno 2. For date cases the accepted decision stays present. The implementation record with the omitted date still passes its issued length and digest comparisons before the date check. V196 and V296 require BLOCKED for absent dated acceptance. Using `review.get("date")` gives the design-date comparison the missing operand that previously raised a Python `KeyError`. The regression test traverses preflight using real missing leaves in a private test directory. For the later cuts it supplies the already-checked manifest at the preceding boundary.
- **Claim.** R1 at P2009 passes the producer's claim and actual operand length to P1887. The four native operations, return values and transfer-order checks still apply to a complete claim. For a missing completion, the closed-schema decoder previously failed first at `claim_fields`. Under V196 and V296 it now calls the same completion check at P319 when the missing fields are claim operations. The check retains the surviving calls and checks their measured results and order. A known wrong write length still yields FAIL alongside a missing sync. Restoring each omitted call passes the completion comparison. Reopening each partial claim through `verify_original_bytes` reproduces the control refusal. The producer `claim_files` is unchanged.
- **Original access.** Each file adapter withholds a named leaf while its directory remains available. `verify_stage` and the controls use P3049 to handle the open failure. The writer, native outcome and earlier verified tips identify the cut. A separate file-backed test restores each original and checks its terminal reference on reopen. The verifier still continues to the other originals after recording an individual open refusal.
- **Clocks.** The origin sampler supplies a complete envelope clock with one reading removed. P759 passes that sample to P178. An incomplete clock previously failed the exact-key check. V35–37 and V196 distinguish an unavailable reading from a measured bracket contradiction. P178 retains the sample sequence and available readings, and checks the bracket whenever its endpoints are present. A complete clock follows the original validation. The test checks the same partial samples through framed-chain decoding and checks an excessive known bracket with a missing realtime reading.
- **Syscall-info.** The reader records the native byte count as `Stop.info_len`. Previously the verifier's clone-return comparison used the decoded return value without requiring this count. R3 at P2148 now passes the stop to P703 after checking the independently observed child PID. P694 consumes the result. The existing unsupported-facility control reaches that same native-result check from `one_call` with a returned error. The missing-capability control removes only the byte count and retains the decoded stop, its entry reference and the last good birth stop. Its native result and errno remain unknown. V49, V116, V196 and V223 require the syscall-info witness. The test restores the count and obtains PASS on the clone-return decision.
- **Unreturned call.** V113 requires a missing record with the begin bound for an operation that did not return. The control models the reader's close of its original. The begin, completed prefix and absolute cutoff are retained. The channel makes the writer-close frame readable only after a returned close and its post-close enumeration. With the completion withheld, the driver's ordinary poll and deadline check refuse the wait. The restored completion produces a decoded writer-close frame. Live callers still use the system poller, monotonic clock and file-descriptor read. The observed time can exceed the cutoff because the driver rounds its poll duration up to milliseconds. The test verifies the actual observation. `deadline_from_calls` checks timing of a deadline-bound action, and `one_call` requires a complete native record. Passing a begin-only object to `one_call` still gives FAIL at `native_call`. The control supplies the begin from its synthetic writer. The blocked driver receives no frame from which it could independently reconstruct that begin.
- **Disarm.** R6's `check_release_authority` previously checked peer-loss vetoes and missing consume receipts. A disarm alone did not prevent a later trace step in that comparison. V174 permits only the exit-event continuation during fatal teardown. R6 now retains the disarm reference, checks the later request and purpose, and resolves the exit-stop reference for an exit-only continuation. A successful exit-only resume also goes through the existing R7 `exit_continuation` comparison. The F6 record retains the disarm and resume references, target, request and returned zero. Tests exercise an armed resume, the same resume after disarm, a permitted exit continuation, a wrong request and a wrong stop reference.

These checks cover the observations available at each cut. The synthetic predecessor inputs represent the artifact lookup and acceptance fields consumed at those cuts. No complete positive measurement preflight, trial or R1–R8 result is claimed.

### SHOULD-3

The 16 B4 loss positions still come from the variant-to-milestone table. The retained gate, fork, birth halves and peer polls establish some milestones and the surviving waiter. They do not supply a child-by-child observation of the post-loss PPID and pidfd readiness at adoption. In particular, the synthetic handle records carry birth data and a zero poll result even for children the kernel adapter subsequently presents as ready. Deriving all three inputs would require additional upstream observations. The kernel inputs and production takeover loop were left as reviewed. The controls exercise drain, terminal inspection and reap given those inputs. The first live refusal at the upstream loss position remains unverified.

### Offline verification


The final `prepare` and `controls` commands ran in order in one shell from `w3-integration` at `76ebedad`. Both exited 0. All four compiler invocations exited 0 with zero compiler warnings. Direct reopening of the installed canonical array validated 1,635 framed records, 223 pin names, exactly the 706 required pairs and 161 distinct cuts. All 706 results had `case_rc=0`, matching expected and actual paths, and matching expected and actual gates. There were 534 BLOCKED, 161 FAIL and 11 PASS. All 695 non-PASS controls disarmed and all 11 PASS controls continued.

The 686 unaffected tuples were compared before and after the rebuild. Sorting their `(case_id, variant, cut, actual_path)` tuples and hashing the Python JSON serialization gave the same SHA-256 both times, `928e1ef2886ce962ca488d25eb89645dc08a93b80e3955956500659ef17940e3`. The other 20 dispositions also matched round fifteen.

| Installed artifact | Bytes | SHA-256 |
|---|---:|---|
| J/build/manifest.json | 15,115 | `4879e61ce36ad930ec5d83685a57abdf2e911d14d0fd9adddfa1aa45e26bae0c` |
| J/controls/results.json | 10,538,896 | `b368137745531b58302b5cf4075d8c44298477a22c5d676f9cfe4554f731f521` |

| Role | Frozen C source SHA-256 | Installed ELF bytes | Installed ELF SHA-256 |
|---|---|---:|---|
| reader | `e7e5001843615156becf18b2d6f6c730e5d1cd0d07129f5c5ea1f7b75c6e5e9a` | 348,936 | `767944c0af89ba81bc0be5ffecf4a118fbe634b72a554ea2197774da4a3b3de5` |
| holder | `61fca56ebe7f65a88a5f8ac99d587d8968d8cca7e15c0e9374c4c64616752b41` | 295,128 | `f60fba06c1effed75927804e6dce67aab98dff0a701810fae7bb1230d9c1070c` |
| launcher | `b8f8d431ca4d459bb78fbf4473b60484e735411bd7c7206513600c0b024f4f1f` | 9,304 | `4f5bcb5ba81cb72398af9d0a8fb4317b7020522960de8a8325d3dd4589478f93` |
| subject | `8adb56d8627f6fdee640568fb4cb3da6f2212be118f7c2ce6b9a803d413ada94` | 9,216 | `962d03fc1019db82034e4b65c9304ee546e6854a794528b2402151a33c266b84` |

### Tests and sources

The final offline suite exited 0 with **1,476 tests passing in 133.300 s**. The count comprises 64 individual tests, 706 installed-result comparisons and 706 adapter comparisons. An earlier full run failed one new assertion that assumed millisecond polling ended exactly at the nanosecond cutoff. The corrected test checks the actual rounded observation and retains the original cutoff separately.

| Test added | Coverage |
|---|---|
| `test_predecessor_refusals_at_preflight` | All four absent predecessor files, both absent dates and the native comparison operands on the file-backed preflight path. |
| `test_missing_claim_reopens_at_completion_check` | All four missing native operations, individually restored completions, and a known bad write alongside an absent sync. |
| `test_missing_journal_uses_file_open` | Real ENOENT and restored journal reads for all three writers. |
| `test_partial_origin_clock_reopens_with_known_readings` | Each absent reading through framed decoding, surviving sample fields and FAIL precedence for a measured excessive bracket. |
| `test_syscall_info_result_in_reopened_clone_return` | R3 with the native count absent and restored. |
| `test_unreturned_call_supervised_at_writer_close` | Last begin, cutoff, absent return, restored writer-close frame, real driver deadline comparison and the distinct malformed-record FAIL. |
| `test_disarmed_resume_in_release_authority_decision` | Ordered R6 resume decisions, authorized exit-only continuation and rejected request or stop substitution. |

Four existing tests changed only their scratch-directory argument. Each private directory lives below J and is removed on exit. Their assertions are unchanged.

- `test_sealed_handoff_and_separate_verify_stage`
- `test_spent_claim_survives_competing_opener`
- `test_disarm_published_between_entry_and_adoption`
- `test_named_seal_preserves_observation_on_replacement`

| Changed source | Lines | Bytes | SHA-256 |
|---|---:|---:|---|
| scripts/b4/d3a/parent.py | 7,664 | 433,427 | `9fe52ec4458f009a0374179abab730c422aa373f7d9b8a98b8f8b55eec36ba7b` |
| scripts/b4/tests/test_d3a_fixture.py | 1,365 | 81,662 | `9251ddc38ea122844f5e4c1608df6e87bdc54b991023f66065b346d5ed6fc8cc` |

The first 2,389 lines of this report retain SHA-256 `ded4c20b2a5245cb5f23f9d4a0dc26ba267496b7c28e59d8c2ad1355f78093dd`. The appended report has 2487 lines. Its complete SHA-256 is recorded in the implementation handoff.

### Remaining and not run

**Measurement NOT-RUN.** Independent implementation review and dated acceptance remain outstanding. SHOULD-3 remains open with the limitation above. There is no positive measured R1–R8 original, and R10 remains pending. No measurement or fixture verifier CLI ran. No fixture ELF, ptrace experiment, listener or live subject ran. The offline suite called verifier functions on synthetic inputs in private scratch directories. At completion J/run and J/review/implementation.json were absent, scratch directories were removed and scripts/ contained no Python bytecode caches. The seven fixture files remain untracked on the requested HEAD.

## Round seventeen

Amendment 1, part 1 moved the fixture to `J2 = E/b4-w3-d3a-fixture-2` and implemented the C portion of A-1. `E` denotes `/home/cosmo/foundry/.hermes/evidence/plan-review-20261129`. The build ran on `w3-integration` at `76ebedad`.

### Source changes

- `scripts/b4/d3a/holder.c:105–117,1147–1160,1403–1406` retain the barrier name, error and first failed append, including a one-byte illegal input. Lines 3539–3670 derive and check the wire bounds. Lines 3705–3707 size the private slot-list scratch. Lines 4235–4323 snapshot operand, frame and native write failures and send each complete entrance with one write. Lines 4382–4417 protect the bootstrap builders and keep a send failure separate from the observed contradiction. Lines 4480–4481 retain that primary failure through the image comparison. Lines 5150–5160 emit the typed refusal operands.
- `scripts/b4/d3a/reader.c:2007–2009` size and check the private slot-list scratch for `list_hash`. The inclusion at line 21 compiles the shared parked and bootstrap assertions into the reader.
- `scripts/b4/d3a/parent.py:15–17,40,1004–1034` bind the journal and acceptance. Lines 1155 and 1336 use the new journal name for the recorded and checked build recipe. Lines 2063–2068, 3202, 3649, 7024, 7073 and 7156–7163 carry the amended design disposition and date into stage checks and synthetic inputs.
- `scripts/b4/tests/test_d3a_fixture.py:83–90` update the two pins in `OfflineFixture.test_design_binding`. The adopted design has 426 lines, previously 359, and its decision is `ACCEPTED`, previously `ACCEPTED-BY-OWNER-OVERRIDE`. This is the only changed test.

### C bounds and refusal evidence

Every size below is in bytes. Frames count their final LF. The builders store counted bytes, so a full scratch buffer needs no NUL terminator. The structural widths use 20 unsigned digits, 21 signed characters and 64 hex digits per digest. The shared components are `Clock=137`, `Slot=267`, `Slot[16]=4289`, three nine-word enumerator intervals at 574, `Ref=384`, `Birth=230`, `Stat=263` and parked task at 4,902. The delivery members contribute a 477-byte close call and a 706-byte original before member names and delimiters.

| Compiled assertion | Derived bound | Buffer or enclosing bound |
|---|---:|---|
| `MAX_PARKED_NO_DELIVERY < sizeof(line)` | 10,688 | `park_at_cut.line`, 4,096 → 16,384 |
| `MAX_PARKED_DELIVERY < sizeof(line)` | 6,356 | Same 16,384-byte buffer |
| `MAX_BOOTSTRAP_VIOLATION < sizeof(raw)` in holder and reader | 936 each | `bootstrap_violation.raw`, 4,096 → 16,384 in each build |
| `MAX_SLOTS <= sizeof(list)` | 4,289 | `custody_inventory.list`, 4,096 → 4,289 |
| `MAX_SLOTS <= sizeof(raw)` | 4,289 | `list_hash.raw`, 4,096 → 4,289 |
| `BOOT_FRAME(MAX_STARTUP_IDENTITY, …) <= MAX_BOOTSTRAP_VIOLATION` | 875 | Bootstrap frame |
| `BOOT_FRAME(MAX_SIGNAL_DISPOSITION, …) <= MAX_BOOTSTRAP_VIOLATION` | 578 | Bootstrap frame |
| `BOOT_FRAME(DIGEST, …) <= MAX_BOOTSTRAP_VIOLATION` | 549 | Bootstrap frame |
| `BOOT_FRAME(I, MAX_BOOT_KNOWN, …) <= MAX_BOOTSTRAP_VIOLATION` | 541 | Bootstrap frame |
| `MAX_STAT <= sizeof(fault.actual_json), sizeof(fault.expected_json)` and component comparisons | 263 maximum across stat 263, identity 227, disposition 66 and quoted digest 66 | Two 512-byte typed comparison buffers |
| `MAX_BOOT_KNOWN <= sizeof(known)` | 135 | Bootstrap known-field array, 512 bytes. The stat case uses 87. |
| `I <= sizeof(actual), sizeof(expected)` | 21 | Two 128-byte bootstrap scalar buffers |
| `Q(SOURCE_SITE) <= MAX_SOURCE_LINE` | 15 | Quoted source location used in the known-field bound |
| `PARKED_FIXED + sizeof("pre_helper_create") <= MAX_PARKED_NO_DELIVERY` | 5,152 | Empty entrance in the parked frame buffer |

Each `CHECK_CUT` expands to a static assertion checking the operand against `sizeof(cut_operands)` and the complete frame against `MAX_PARKED_NO_DELIVERY`. The shared operand scratch grew from 4,096 to 5,529 bytes. These are structural upper bounds for the named combinations. An entrance that has already consumed its operands is smaller.

| Cut | Operand constant | Operand bytes | Full frame including LF |
|---|---|---:|---:|
| `pre_close` | `MAX_PRE_CLOSE` | 406 | 5,562 |
| `pre_reader_create` | `MAX_PRE_READER_CREATE` | 367 | 5,531 |
| `reader_spawned` | `MAX_READER_SPAWNED` | 5,266 | 10,427 |
| `awaiting_checkpoint` | `MAX_AWAITING_CHECKPOINT` | 946 | 6,112 |
| `pre_gate_permit` | `MAX_GATE_REFS` | 1,249 | 6,411 |
| `awaiting_ack` | `MAX_GATE_REFS` | 1,249 | 6,408 |
| `held_entry` | `MAX_HOLDER_HELD_ENTRY` | 808 | 5,965 |
| `pre_release` | `MAX_HOLDER_PRE_RELEASE` | 1,207 | 6,365 |
| `pre_release` | `MAX_READER_PRE_RELEASE` | 406 | 5,564 |
| `held_entry` | `MAX_READER_HELD_ENTRY` | 1,621 | 6,778 |
| `helper_pre_clone` | `MAX_HELPER_PRE_CLONE` | 4,306 | 9,469 |
| `child_initial_stop` | `MAX_CHILD_INITIAL_STOP` | 1,083 | 6,248 |
| `child_pre_exec` | `MAX_CHILD_PRE_EXEC` | 4,707 | 9,868 |
| `child_post_exec` | `MAX_CHILD_POST_EXEC` | 5,158 | 10,320 |
| `helper_stopped` | `MAX_HELPER_STOPPED` | 5,321 | 10,482 |
| `helper_gated` | `MAX_HELPER_GATED` | 5,529 | 10,688 |

The failure path records `barrier`, `errno`, `capacity`, `encoded_bytes` and `requested_bytes`. For an encoder these come from the first failing builder. Its top-level native rc and syscall errno are null. For a write, the snapshot precedes SIGPIPE disposition restoration, counts the whole requested frame and preserves the native rc and errno. A short count yields B2 `complete_parked_frame/write` with null errno. EPIPE yields B2 `parked_frame_torn`. The writer never retries a suffix. A bootstrap send failure retains the initiating comparison and uses the barrier name `bootstrap` for the secondary failure. If its only channel is lost, the sender's counters remain private.

### Pins and build

| Pin | Previous | Adopted |
|---|---|---|
| Journal | `E/b4-w3-d3a-fixture` | `E/b4-w3-d3a-fixture-2` |
| Design SHA-256 | `85bcf3b56d4b709f9a5f416c04061999c69fb3ab5fff8c8ea97e2c471d68dd32` | `c7be474bd89dbfb4e6f13d739359e78874cbf7f07d0008f942ec2ad28af79cb9` |
| Review text SHA-256 | `1073e1d54b63992a943c13946abbe28dae28ed4ca6fff306fbdeebd9fd8c2194` | `886f0fa8baaf992185a9c2992d1e8dc0dff0c94e7c4bfb8965a47a5ebc5fe56f` |
| Design decision and date | `ACCEPTED-BY-OWNER-OVERRIDE`, 2026-12-15 | `ACCEPTED`, 2026-12-16 |
| Review disposition, MUST, SHOULD | WITHHELD, 2, 0 | ACCEPT, 0, 1 |
| Rubric | D-1 through D-10, D-6 false | AM-1 through AM-9, all true |
| Owner message | `1582362394288455771` | `1582309940456849501` |

The first `prepare` exited 2 at `torn_final_row`. The issued 3,317-byte `review/design.json` ends at its closing brace. Its full SHA-256 is `f1eab8aa2b1df673d799de8c9e1b5fd0d2c9f82402b0969f947f8c7ac0121cd0`. The design-review reader accepts those exact canonical bytes. Ordinary journal decoding retains the final-LF requirement.

After that correction, `/usr/bin/python3 -I -B scripts/b4/d3a/parent.py prepare "$J2"` exited 0 with zero compiler warnings. All ten manifest commands exited 0. The four installed ELF digests matched their manifest entries.

| J2/build artifact | Bytes | SHA-256 |
|---|---:|---|
| `reader` | 353,120 | `89cca57c6efa24c3b5be4b4d18d1747c843cec92b3a66e1ac68b117a6933f5a0` |
| `holder` | 295,240 | `efbf0514bf2e0e73d142ea1b49a5e742a18f8459479db08ef147412d4c45ec9d` |
| `launcher` | 9,304 | `4f5bcb5ba81cb72398af9d0a8fb4317b7020522960de8a8325d3dd4589478f93` |
| `subject` | 9,216 | `962d03fc1019db82034e4b65c9304ee546e6854a794528b2402151a33c266b84` |
| `manifest.json` | 15,135 | `3e2eaab44ef301fdf750fb46d92027bba2d51accc31f938ceb9875d7e1413385` |

### Suite result and outstanding work

`/usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests -p 'test_d3a_fixture.py'` exited 1. It ran **1,472 tests in 112.563 seconds**. There were 765 passes, 707 errors and zero assertion failures.

- 704 generated `MatrixComparison` tests, `test_installed_controls_copy` and `test_r9_rejects_matching_false_cut_and_counts` require the installed `J2/controls/results.json`. It is absent in this prepare-only round.
- `test_predecessor_refusals_at_preflight` uses `decode_row(review_raw)` in its setup at test line 132. The authentic design acceptance ends at `}`, so that call raises `torn_final_row`. Correcting this setup requires a test edit beyond the two acceptance assertions authorized for this round. All tests stayed enabled.

The current manifest contributes **222 named pins** and the v7 table expands to **704 pairs**, including 444 missing-pin pairs. Adding the four supplement cases to that inventory would give 708. The amendment's stated target of 710 assumes 223 named pins. Round nineteen needs to reconcile the inventory with the target before qualifying controls.

Round eighteen owns A-2 exit-stop and terminal ownership and A-3 owner-reaped reconciliation. Round nineteen owns the driver pipe-capacity check and LF assembly under cutoff, verifier changes, controls, authenticated §8 supplement and amendment tests.

**Measurement NOT-RUN.** No fixture ELF ran. The measurement, verifier and controls CLIs were not invoked. The original 359 design lines still hash to the v7 digest above. The spent journal was read-only. The owner-authorization document and issuance hook retain their prior pins. The launcher and subject sources retain SHA-256 `b8f8d431ca4d459bb78fbf4473b60484e735411bd7c7206513600c0b024f4f1f` and `8adb56d8627f6fdee640568fb4cb3da6f2212be118f7c2ce6b9a803d413ada94`. Final checks found no `J2/run`, `J2/controls`, `J2/review/implementation.json`, leftover test scratch, or Python bytecode cache under `scripts/`.

## Round eighteen

Amendment 1, part 2 changes the reader and holder wait paths and restores ordinary LF-framed decoding for the acceptance record. The Python driver’s takeover behavior and the verifier belong to round nineteen.

### A-2 — one wait owner per birth

The reader owns the stop, continuation, terminal inspection and reap for each traced birth. The holder uses the same terminal accounting code for children it owns. The following transitions describe the rebuilt source. The kernel observations at design line 426 remain the parent’s observations.

| State and transition | Record and cut |
|---|---|
| Fatal teardown of a live, bound child | The actual pidfd signal attempt produces `kill` at `kill`. The reader collects the bound TID’s exit stop and `GETEVENTMSG` into `exit_event`. |
| Classified exit stop outstanding | One signal-zero `PTRACE_CONT` spends the attempt even on a returned error. The `resume` row gives purpose `exit_only`, the stop reference and the actual return. A peek grants no continuation. |
| Awaiting terminal | The owner zeroes siginfo for each bound, non-consuming `waitid`. Zero PID and matching-PID `CLD_TRAPPED`, including status 1541, leave the inspection pending. Each completed pending call produces only `native={call}` at `terminal`. The reader’s stopped-wait path leaves repeated exit notifications unconsumed. |
| Terminal inspected | A positive matching PID and code `CLD_EXITED`, `CLD_KILLED` or `CLD_DUMPED` produce `terminal` with the three siginfo words, wait owner, identity reference and actual `waitid_call`. The separate bound `waitpid(WNOHANG)` follows. |
| Awaiting reap | Zero produces `native={call}` at `reap` and preserves the terminal. A positive reap records its raw status, actual call and full terminal reference. Exit value, signal and core bit must agree. Normal R7 still requires exited/0 and raw 0. A fatal signal supplies teardown accounting. |
| Contradiction or cutoff | Wrong PID, an inadmissible completed terminal code or an inconsistent raw status produces a violation. The drain also checks for a separately observed incompatible stop after a successful exit continuation. Pending work uses the existing run cutoff or inherited cleanup deadline. Missing terminal or reap is BLOCKED for that phase. An independently observed violation retains precedence. |

The two principals share `pending_wait` and `account_terminal` at holder.c lines 3280 and 3302. Reader stop collection, the normal subject and helper continuations, the fatal continuation and the teardown loop are at reader.c lines 123, 717, 1586, 1677 and 1701. The refusal writers at holder.c lines 5082, 5098 and 5572 retain role, PID, pidfd, identity and stop references, available `si_pid`, `si_code` and `si_status`, the applicable wait-call reference, last operation, native result, errno, call bounds and the original cutoff. Cleanup reports the missing phase at cut `cleanup`, with the unknown interval on the refusal. Call fields keep their native meanings.

### A-3 — reconcile before holder adoption

After accounting for its reader and inheriting the cleanup deadline, the holder reconciles the reader’s original before any descendant poll, signal or generic adoption wait. The file scan starts at holder.c line 4851. Call and birth checks start at lines 6791 and 6806. Takeover calls the reconciliation at line 6989.

- The scan checks the pinned reader directory and file device/inode, file mount, regular-file mode, owner and link count. It checks schema, domain, writer, boot, run nonce and stimulus nonce, canonical complete rows, sequence, prefix length, previous-row hash and prior-prefix digest. It computes references from the actual bytes, including cursor and loss endpoints.
- Both wait rows must name the registered role and task TID. Their actor and wait-owner births must match the verified reader. Their task birth must match PID, start ticks, real UID/GID and image digest. The helper handle must match its retained reader reference. For the subject, the scan follows the launcher-image handle, recorded exec event and registered post-exec generation. It checks former TID, raw event stop, event message and post-exec image. The terminal identity reference must resolve to the bound identity.
- The actual calls must have the expected operation, role, cut, null errno, clock bounds and envelope interval. The inspection must return zero with the bound PID and an admissible terminal code. The later reap must return that PID, link to the full terminal reference and agree on exit status, signal and core bit. Both calls must finish by the reconciliation cut and inherited deadline.
- The holder reopens the pinned original through the complete, computed reap reference and validates the chain, prefix and terminal reference again. The handoff retains both references, the read call and reconciliation time. Shutdown retains the owner’s terminal and reap references. A proved subject exit carries the reader’s source and inspection time.
- A proved birth contributes no holder signal, adoption wait or second terminal/reap. Lines 7058 and 7085 remove it from those operations. The generic wait still checks start ticks and refuses a contradiction if an already owner-reaped birth appears again (line 7110). A missing reap, unreadable prefix or unresolved binding leaves adoption pending. ECHILD, readiness, missing proc data and elapsed time cannot establish the pair. A later unreadable suffix remains a separate source gap. The original gate, subreaper, unregistered-helper, incomplete-birth and bounded unknown-child paths still apply.

### Decoding path

The digest constant and `decode_design_review` have been removed. At parent.py line 1016, `accepted_design` calls the same `decode_row` used for every other journal predecessor. The preflight reader at line 7016 does likewise. At line 1130, `prepare` calls `accepted_design` before opening the build directory. The re-issued review ends in LF and has 3,318 bytes, SHA-256 `b13d2427fb22cb0fb20b77f924b0b9cb4dbe76f7cf1a30b526998808020bd364`. The manifest binds that review.

### Prepare

The initial rebuild exited 2 when the freestanding holder link could not resolve a compiler-generated `memset` for the enlarged adoption accounts. Those accounts now use zero-initialized static storage for the holder’s single teardown. The final `/usr/bin/python3 -I -B scripts/b4/d3a/parent.py prepare "$J2"` exited **0** with **zero compiler warnings**. All ten manifest commands exited 0. The source, review and four installed ELF digests match the manifest.

| Final J2/build artifact | Bytes | SHA-256 |
|---|---:|---|
| reader | 353,392 | `b1580a75415964d899cb775a3f691432b4f85bc2b152ba409b9048429a82bf16` |
| holder | 314,072 | `66599eba7df6de7c9e709ffbac8e222b1608cb2f010460d49b8115d212afffe3` |
| launcher | 9,304 | `4f5bcb5ba81cb72398af9d0a8fb4317b7020522960de8a8325d3dd4589478f93` |
| subject | 9,216 | `962d03fc1019db82034e4b65c9304ee546e6854a794528b2402151a33c266b84` |
| manifest.json | 15,131 | `80ccff52e4ff08c7e30276d51dae0d82a84a3b840af05497a716d6d200326abb` |

### Tests and remaining work

The requested discovery command exited 1. It ran **1,472 tests in 113.799 seconds**, with **766 passes, 706 errors and zero assertion failures**. Every error was `FileNotFoundError` (errno 2) for `J2/controls/results.json`. There were 704 generated `MatrixComparison` errors plus `test_installed_controls_copy` and `test_r9_rejects_matching_false_cut_and_counts`. The unchanged `test_predecessor_refusals_at_preflight` (test_d3a_fixture.py line 94) passed with the re-issued acceptance.

The rebuilt inventory enumerates **222 named pins**. The accepted rubric has nine rows, AM-1 through AM-9, while v7 had ten. With the four new B2 variants, the controls total is **264 + 2 × 222 = 708**. The amendment’s 710 used the v7-era 223 pins. Round nineteen computes the total from the authenticated map grammar without padding it. It owns the driver’s LF framing and pipe-capacity checks, driver takeover reconciliation, verifier coverage, controls, the §8 supplement and amendment tests.

Launcher and subject sources and ELF digests remained byte-identical. The design retained its 127,097 bytes, 426 lines and SHA-256 `c7be474bd89dbfb4e6f13d739359e78874cbf7f07d0008f942ec2ad28af79cb9`. The spent journal was read-only. **Measurement NOT-RUN.** No fixture ELF or live ptrace/listener probe was executed. Controls and verifier CLIs were unrun.

A verbose discovery check also printed `test_predecessor_refusals_at_preflight ... ok`. The module’s custom loader adds both generated matrices even with a name filter, so that check ran 1,409 tests and exited 1 with the 704 installed-matrix errors. Final inspection found no `J2/run`, `J2/controls`, `J2/review/implementation.json`, residual test scratch, `scripts/` bytecode or cache directories. The worktree remains on `w3-integration` at `76ebedad`.

## Round nineteen

Amendment 1, part 3 updates the Python driver, offline verifier and controls. The five new unit tests exercise the production paths used for framing, wait verification and adoption. All four C translation units retain their round-eighteen bytes.

### Driver

Before holder creation, the driver queries each entrance descriptor with `fcntl(F_GETPIPE_SZ)`. A capacity below 16,384 bytes blocks at `parked_frame_capacity`, with `role`, measured `capacity` and `required` in the evidence. Design line 367 requires this comparison and supplies no identifier for that setup cut. The implementation uses that name for the setup check.

Each entrance has its own partial prefix, SHA-256 state and wire-byte counter. A read through the first LF completes one frame. The driver saves any trailing bytes for the next receive on that descriptor. It checks the absolute deadline while polling and assembling, reads pending bytes on `POLLIN|POLLHUP`, and passes only a complete in-budget frame to `read_parked`. Domain, schema, kind, clock, inventory enumerators and close references still use the production decoder. The existing barrier order check precedes each release.

| Observation | Refusal and evidence |
|---|---|
| LF completes a frame above 16,384 bytes, including LF | B2 BLOCKED at `parked_frame_size`. The prefix stops growing at the cap. Hashing and counting continue through LF. Known fields are `role`, `buffered_bytes` (the full wire count), `capacity`, `complete`, `over_capacity` and `prefix_sha256`. |
| Read returns EOF or EPIPE after a partial frame | B2 BLOCKED at `parked_frame_torn`. The same fields carry the observed byte count, partial digest and `complete=false`. EPIPE also retains `errno`. An over-cap partial prefix preserves the independent size lower bound. |
| Poll returns an event without POLLIN | `barrier_peer_loss` retains the event. When bytes are pending, the evidence includes the event and partial-frame fields. An empty read before any byte retains `barrier_eof`. |
| Cutoff during assembly | `barrier_deadline` retains the deadline and observed time. With partial inputs, it retains their per-role counts, caps, digests and lower-bound flags. |

### Adoption

Takeover reads the same-session principal originals through the registered directory and file identities. It checks every accepted row from genesis, including the writer, previous-row proof, prefix digest and cursor. A registry entry leaves pending adoption only after resolving a terminal and a separate reap under the verified wait-owner birth. The checks bind the role, PID, start ticks, credentials and executable image to the driver registration. For an image transition they also check the reader's exec stop, former TID, event message and image digest. A post-exec open-return reference resolves through the task's earlier handle.

The inspection must return zero, name the bound PID and supply an admissible terminal code and status. The reap must return that PID, name the same role and wait owner, link to the complete terminal reference and agree on the raw exit value, signal and core bit. The call intervals must be ordered and completed by the reconciliation cut and inherited deadline. The driver then reopens the pinned original through the independently computed full reap reference and checks both references again.

The driver removes a proved birth before consulting proc state or issuing an adoption signal or wait. It retains the owner's terminal and reap references in cleanup shutdown evidence. R8 replays the claimed pair, checks for a second outcome and verifies the count and source of a reconciled subject exit. A subsequent source gap retains its own unknown interval. An unreadable original, absent reap or unresolved identity leaves the birth pending. ECHILD, pidfd readiness, a missing proc path and expiry supply no owner-reap credit. A generic adopted-child wait retains its P_ALL scope.

Read-only comparison of the spent originals resolved the helper to reader 35/36, the subject to holder 24/25 and the reader to holder 21/22. The helper's successful reader sequence at 33–36 also passed the exit-sequence comparator.

### Verifier

R7 and R8 use the bound exit stop and its full reference to check one `exit_only` continuation. On fatal reader teardown the comparator checks the pidfd kill against the registered handle, the classified exit event, and the continuation's identity and order. A pending waitid contributes only its successful native call at `terminal`. A zero waitpid after terminal contributes only its native call at `reap`. The comparator checks operation, target, phase, rc, errno, envelope and clock endpoints before advancing. Only a completed inspection with code 1, 2 or 3 establishes terminal. The matching waitpid follows it. The fatal exit-event message is compared to the observed raw reap status. The signal request alone cannot establish how the task died.

A correctly attributed fatal sequence supplies teardown accounting. Positive R7 still requires the scheduled normal exit, CLD_EXITED/0 and raw reap zero, together with its close and return witnesses. A purported completed terminal with code 4, a pending row with extra siginfo fields, or siginfo substituted into the native result, object or clock fails verification.

### Controls and §8 supplement

| B2 case | Production comparator and refusal line in parent.py | Disposition and cut |
|---|---|---|
| parked_frame_size | `BarrierPipes.receive` → `EntranceFrame.consume`, line 5846. The final LF completes an over-cap frame. | BLOCKED · parked_frame_size |
| parked_frame_torn | `BarrierPipes.receive`, line 5912. The next read returns EOF with bytes pending. | BLOCKED · parked_frame_torn |
| parked_frame_encode | `principal_refusal`, line 7640. The reopened C-format missing row reports E2BIG with 5,528 bytes used and a two-byte append requested in a 5,529-byte operand buffer. | BLOCKED · parked_frame_encode |
| parked_frame_short_write | `principal_refusal`, line 7645. The reopened missing row reports a 6,100-byte write request, a positive return of 4,096 and null errno. | BLOCKED · parked_frame_short_write |

The encoder and write injections retain the five C wire operands `barrier`, `errno`, `capacity`, `encoded_bytes` and `requested_bytes`. The production shutdown comparator interprets the original predicate and operation. The transcript adapter supplies observations. The existing release channel records the resulting disarm.

R9 authenticates the retained `design_bytes_hex` against its accepted length and digest. `identifier_map` at parent.py line 444 also checks the adopted design digest, parses both tables in order, checks the exact four supplement tokens and rejects duplicate expanded pairs. The original grammar yields 260 non-pin pairs. The supplement adds four. The accepted manifest yields 222 named pins, each with expected and actual missing-operand variants.

**Parent note, 2026-12-17.** The amendment's 710 assumed 223 pins; the accepted rubric has nine rows; the total is 708. The expansion is 264 + 2 × 222.

### Tests

The five added methods are `test_parked_frame_bounds`, `test_parked_frame_two_reads`, `test_terminal_trapped_then_terminal`, `test_adoption_owner_reaped` and `test_adoption_owner_reap_absent`. No existing test method changed. Each new token also instantiates one installed-result test and one independent adapter test in the two existing generated matrices.

The bounds test uses both 16-slot inventories and wide integer operands. Because the structural proof maximizes each word independently while the decoder requires O_RDONLY for enumerator access, the test exercises that inventory directly and fills the opaque operands separately to reach exactly 10,688, 16,384 and 16,385 transport bytes. The adoption test retains the verified pair while R8 independently blocks the torn suffix.

| MatrixComparison | AdapterComparison |
|---|---|
| `test_B2__parked_frame_size` | `test_adapter_B2__parked_frame_size` |
| `test_B2__parked_frame_torn` | `test_adapter_B2__parked_frame_torn` |
| `test_B2__parked_frame_encode` | `test_adapter_B2__parked_frame_encode` |
| `test_B2__parked_frame_short_write` | `test_adapter_B2__parked_frame_short_write` |

### Prepare and controls

Final `prepare` exited **0** with zero compiler warnings. All ten manifest commands exited 0. Reopening the manifest confirmed the five source pins and the four expected installed ELF digests.

An initial `controls` run exited 2 at `disarm_at_observation`. The newly recorded known-field list used dictionary insertion order, which changed after reopening canonical JSON. Sorting the field names before constructing the list made the recorded proof reproducible. Final `controls` exited **0**.

| Closed J2 artifact | Bytes | SHA-256 |
|---|---:|---|
| build/manifest.json | 15,134 | `cc6b1f470c842bff1d93fec3f69a7d3de11656f7a518f67ecb3913a942c7f1cb` |
| controls/results.json | 10,555,779 | `40d912819e806ea14674b2eab52f2aa6eb61c5c6af4ab2ccf7d1ec956dbb5ba6` |

Reopening the controls chain yielded 708 unique case results. All 708 had `case_rc=0`, matched expected and actual paths, and matched expected and actual gates. The demonstrated dispositions were 536 BLOCKED, 161 FAIL and 11 PASS. All 697 non-PASS cases disarmed. Comparing actual cut and disposition by case identifier with the spent controls original found 704 shared cases and zero differences. The spent-only identifiers were the two sides of pin ordinal 222.

| Principal | Frozen C SHA-256 | Installed ELF bytes | Installed ELF SHA-256 |
|---|---|---:|---|
| reader | `84409f7131c1cf07c7e316dcc01a5a57f4946709d6a9426d9f137e78ed7acc74` | 353,392 | `b1580a75415964d899cb775a3f691432b4f85bc2b152ba409b9048429a82bf16` |
| holder | `a1e97b52a032ecb770b84a9ea840ce4cf650403f6c968fae1603893006220ffa` | 314,072 | `66599eba7df6de7c9e709ffbac8e222b1608cb2f010460d49b8115d212afffe3` |
| launcher | `b8f8d431ca4d459bb78fbf4473b60484e735411bd7c7206513600c0b024f4f1f` | 9,304 | `4f5bcb5ba81cb72398af9d0a8fb4317b7020522960de8a8325d3dd4589478f93` |
| subject | `8adb56d8627f6fdee640568fb4cb3da6f2212be118f7c2ce6b9a803d413ada94` | 9,216 | `962d03fc1019db82034e4b65c9304ee546e6854a794528b2402151a33c266b84` |

The final discovery command exited **0**. It ran **1,485 tests in 133.523 seconds**, with zero failures, errors or skips. The total comprises 69 named unit methods and two matrices of 708 cases each. The final manifest binds parent.py SHA-256 `799f834fdac711896e9f8dcc31b3151ef83df9b9a78029895070c1aa6ba3e61b`.

### Remaining and not run

Independent dated implementation acceptance remains open. The design retains its 127,097 bytes and SHA-256 `c7be474bd89dbfb4e6f13d739359e78874cbf7f07d0008f942ec2ad28af79cb9`. The design review retains its 3,318 bytes and SHA-256 `b13d2427fb22cb0fb20b77f924b0b9cb4dbe76f7cf1a30b526998808020bd364`. The spent journal was read-only.

**Measurement NOT-RUN.** Neither measurement CLI was invoked. No live subject, ptrace experiment, listener or fixture ELF ran. The verifier ran only on offline test inputs. Final inspection found no J2/run, J2/review/implementation.json, residual journal scratch, or bytecode cache under scripts/. The worktree remains on w3-integration at 76ebedad with the seven untracked fixture files.

## Round twenty · report closure: two spent measurements (parent, 2026-12-18)

Both owner-authorized attempts are spent. This closure supersedes the earlier "Measurement NOT-RUN" statements, which describe the implementation rounds when written. Paths below are relative to `E=/home/cosmo/foundry/.hermes/evidence/plan-review-20261129` unless qualified. The UTC windows run from custody begin through custody end. Each digest in the last column covers the entire `review/result.json` in that journal.

| Attempt | Journal root | UTC window | `measurement_exit` | `verifier_exit` | Verifier dispositions | Dated independent result review (R10) | Result record bytes | Result record SHA-256 |
|---|---|---|---:|---:|---|---|---:|---|
| 1 | `E/b4-w3-d3a-fixture` (J1) | 2026-12-16 17:14:36.268696Z to 17:15:31.464203Z | 2 | 2 | PASS R1, R3, R9. BLOCKED R2, R4, R5, R6. FAIL R7, R8. PENDING R10. | 2026-12-16 17:46:30Z WITHHELD (MUST 2, SHOULD 2) | 8,283 | `c3c38d94b1ec5e28e2d712ca09bde5a3c088f54aee34d0c00a5772b705ea8eb8` |
| 2 | `E/b4-w3-d3a-fixture-2` (J2) | 2026-12-18 13:03:59.861809Z to 13:04:54.385799Z | 0 | 0 | PASS R1-R9. PENDING R10. | 2026-12-18 13:17:36Z ACCEPTED (PASS, MUST 0, SHOULD 1) | 11,404 | `720d2d5ebe402c9890c769b610dfb8904be6d9cee44b338dbc1b8c5a453655d9` |

For attempt 1, `J1/review/result.json` binds the custody log `b4-w3-d3a-measurement-1.log` (`c5e138df`), verdict `J1/run/verdict.json` (`6b1747f3`) and independent decision `b4-w3-d3a-result-review.md` (`e45be108`). For attempt 2, `J2/review/result.json` binds `b4-w3-d3a-measurement-2.log` (`93cc8717`), `J2/run/verdict.json` (`66013a94`) and `b4-w3-d3a-result-review-2.md` (`4624acb2`). In both cases R10 was PENDING at verifier exit by design. The dated independent decision supplies the final disposition. (`J2/design.txt`, lines 286 and 305, `c7be474b`.)

### Attempt 1 and the amended fixture

The owner authorized one read-only fixture close under message `1582309940456849501`. The disposable subject was born, exec left zero descriptor slots, the pinned file opened on fd 0, and the 50 ms sleep returned. Reader seq 59 refused the `held_entry` park at `complete_parked_frame/encode_park`. Seq 61 retained the close-entry stop, but the encode failure left no errno, used length, capacity or requested length to establish its exact cause (MUST-1). The reader disarmed and killed the subject before ACK, consume, release or close return. Teardown then treated a ptrace stop (`CLD_TRAPPED`, code 4, status 1541 at reader seq 65/66) as a terminal contradiction (MUST-2). The driver reported `barrier_peer_loss` at seq 2637. All BLOCKED and FAIL rows followed from fixture defects. The pinned public file remained unchanged. (`b4-w3-preparatory-authorization.md`, `18011d56`, `b4-w3-d3a-measurement-1-parent-analysis.md`, `699cbc20`, `b4-w3-d3a-result-review.md`, `e45be108`.)

The review also identified missing live-shaped frame coverage (SHOULD-1) and duplicate adoption attempts for the launcher (SHOULD-2). Reader seq 35/36 already recorded its terminal status and reap. Holder seq 27/28 and driver seq 2645 added no launcher outcome. The corrected parent analysis agrees with the independent review. (`b4-w3-d3a-result-review.md`, `e45be108`, `J1/review/result.json`, `c3c38d94`.)

Amendment 1 received ACCEPT (MUST 0, SHOULD 1). The accepted design incorporates the clarification on recording pending inspections. The four obligations below are from `b4-w3-d3a-amendment-1.md` (`8091dc8b`), `b4-w3-d3a-amendment-1-review.md` (`886f0fa8`), `J2/review/design.json` (`b13d2427`) and `J2/design.txt` lines 361-421 (`c7be474b`).

- **A-1.** Prove frame and intermediate buffer bounds under a 16,384-byte cap including LF, check pipe capacity, issue one write, read through LF by the cutoff, and retain the barrier, errno, capacity, encoded bytes and requested bytes on failure.
- **A-2.** Allow one exit-only continuation per classified exit stop, record a pending inspection (including matching `CLD_TRAPPED`) as a native call, and require a real terminal inspection followed by a separate matching reap or BLOCKED at cutoff for the missing phase.
- **A-3.** Remove a birth from pending adoption only when the verified wait owner's original binds an ordered, matching terminal/reap pair by full reference to that birth, and count it once.
- **A-4.** Add four B2 controls for frame size, torn input, encode failure and short write through the authenticated section 8 supplement, add five unit tests, and require a fresh journal, dated design and implementation acceptances, passing controls and suite, and separate owner authority for attempt 2.

| Implementation | Recorded work |
|---|---|
| Round 17 | Moved the amended build to J2 and implemented A-1 bounds and failure capture in C. Prepare passed. The suite still lacked installed controls and an LF-framed acceptance record. (`b4-w3-d3a-implementation-17-report.md`, `19bbbc7c`.) |
| Round 18 | Implemented A-2 waits and A-3 holder reconciliation, restored ordinary decoding of the reissued LF-framed design record and rebuilt all four images. Only the missing J2 controls still caused suite errors. (`b4-w3-d3a-implementation-18-report.md`, `470de247`.) |
| Round 19 | Completed driver framing, driver adoption reconciliation, verifier checks and the section 8 supplement. All 708 controls matched their expected paths and gates, and all 1,485 tests passed. (`b4-w3-d3a-implementation-19-report.md`, `e989ded2`.) |

The amendment projected 710 pairs from 223 v7 pins. The installed count of 708 is authoritative for J2 because the accepted nine-row rubric yielded 222 named pins and the closed controls contain all 264 + 2 x 222 pairs. Review 5 ACCEPTED rounds 17-19 (MUST 0, SHOULD 1). Its new SHOULD-4 concerned stale round-17 source line references. The earlier SHOULD-3 about offline loss controls also remained non-blocking. (`b4-w3-d3a-amendment-1-review.md`, `886f0fa8`, `b4-w3-d3a-implementation-review-5.md`, `ec0601c1`, `J2/review/implementation.json`, `37977a54`, binding `J2/controls/results.json`, `40d91281`.)

### Host and rehearsal before attempt 2

The host rebooted between attempts (boot IDs `0c3fde27-7e82-4d1a-bac2-497d3e366849` and `2a392984-6a9d-4864-a650-cd5e4c1b72a6`). The kernel and toolchain stayed the same (Linux `6.17.0-41-generic`, GCC 15.2.0, binutils 2.45 and Python 3.13.7). With uid 1000 and `ptrace_scope=1`, read-only preflight resolved all J2 predecessors again before rehearsal, with zero launches. Owner message `1583468970579861556` authorized one second attempt conditional on a 0/0 rehearsal. (`b4-w3-d3a-measurement-1.log`, `c5e138df`, `b4-w3-d3a-second-attempt-authorization.md`, `f3e6991c`, `J2/review/result.json`, `720d2d5e`, field `measurement.host`.)

Rehearsal 1 ran in a separate scratch journal on 2026-12-18 from 13:02:24.762293Z to 13:03:18.668883Z. Only the scratch driver's `JOURNAL` constant differed. The four images matched the accepted build, and a rehearsal-only implementation record bound the scratch manifest and controls. Measurement and verifier both exited 0, R1-R9 passed and R10 was PENDING. The rehearsal was diagnostic. The evidential attempt used fresh operands and shared none of its claim, journals or verdict with the rehearsal. The preserved copy is `E/b4-w3-d3a-rehearsal-1/`, including `run/`, `rehearsal.log` (`9ad60566`), `rehearsal-implementation.json` (`dcfcbdc6`) and `SHA256SUMS` (`4ef1bdcf`). The issued result names it as requested by SHOULD-1. (`J2/review/result.json`, `720d2d5e`, fields `measurement.rehearsal` and `result_review.reviewer_birth.prior_rehearsal`.)

### Attempt 2 custody and observed close

The inherited fd 9 had custody identity `[1,4241,1]` (device, inode, mount ID) and link count 0. It began empty and unsealed, and ended at 10,922 bytes with seals 15 (SEAL, SHRINK, GROW, WRITE). The verifier's custody stat agreed, its custody copy had SHA-256 prefix `dc99a415`, and its missing-originals list was empty. The 19 pre-hashed inputs checked before and after the run. (`b4-w3-d3a-measure2-pre-hashes.txt`, `72a01b4f`, `b4-w3-d3a-measurement-2.log`, `93cc8717`, `b4-w3-d3a-measurement-2-parent-analysis.md`, `7383e05d`, `J2/review/result.json`, `720d2d5e`.)

| Reopened J2 original | Bytes | SHA-256 prefix in `result_review.reopened_seals` |
|---|---:|---|
| `run/claimed` and `run/operand.json` (identical contents) | 1,560 each | `ba0bee60` |
| `run/commands.jsonl` (driver) | 16,649,883 | `e02bb9a1` |
| `run/reader/events.jsonl` | 188,780 | `647384ec` |
| `run/holder/events.jsonl` | 89,659 | `9bf644c9` |
| `run/verdict.json` | 2,136,803 | `66013a94` |

All 274 verifier row decisions were PASS. The counts are from `J2/review/result.json` (`720d2d5e`), field `result_review.verdict_ref.row_decisions.by_row`, and agree with `b4-w3-d3a-measurement-2-parent-verify.log` (`910a9730`).

| R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 | R9 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 226 | 12 | 5 | 2 | 4 | 7 | 4 | 13 | 1 |

Reader seq 45 found zero slots after exec. At seq 50/52 the subject opened the pinned public `qualification.pack` read-only on fd 0. Its 50 ms monotonic sleep returned successfully after 58.05 ms (seq 54/58). At seq 60 the reader held the close-entry stop (syscall 3, fd 0), made its journal durable at 61 and sent the private ACK at 64. Holder seq 21/23/24/25/28 witnessed the stop, checked the ACK, consumed it once, made the receipt durable and sent the response. Reader seq 68/69 confirmed receipt and a live peer before release at 74 and close return 0 at 75. (`b4-w3-d3a-measurement-2-parent-analysis.md`, `7383e05d`, `b4-w3-d3a-result-review-2.md`, `4624acb2`, answer 4.)

The held edge lasted **301.58 ms** from reader seq 60 to 74, within the release limit. The parent analysis reports **301.6 ms**. The independent review's 301.58 ms is authoritative here because it preserves the finer rounding of the same monotonic endpoints, 108280614699077 and 108280916282717 ns. (`b4-w3-d3a-measurement-2-parent-analysis.md`, `7383e05d`, `b4-w3-d3a-result-review-2.md`, `4624acb2`.)

- **A-2 terminal path.** For the subject (reader seq 79-83) and launcher (reader seq 33-37), the classified exit stop led through one `exit_only` continuation and a successful waitid inspection to `CLD_EXITED/0` and a separate matching raw reap 0, with no pending peek on either path. (`b4-w3-d3a-measurement-2-parent-analysis.md`, `7383e05d`, `b4-w3-d3a-result-review-2.md`, `4624acb2`, answer 2.)
- **A-3 adoption.** The verified wait owner's terminal/reap pair accounts for a birth once, so reader seq 36/37 accounted for the launcher, holder seq 29/30 accounted only for the reader, and driver seq 2665/2666 accounted only for the holder, with no second adoption of the launcher. (`b4-w3-d3a-measurement-2-parent-analysis.md`, `7383e05d`, `b4-w3-d3a-result-review-2.md`, `4624acb2`, answer 3.)

Reader seq 84, holder seq 31 and driver seq 2667 each closed with one held entry, consume, release resume, successful close and exit, with nothing uncovered and no kill. The driver closed on time. The independent reviewer examined the originals and relied on the verifier's reopened seals and the parent's hashes for digest checks. The parent transcribed the read-only reviewer's decision into the validated twelve-field result payload, issued at 13:31:45Z after the review closed, and completed the directory fsync separately after an issuance-script error. (`b4-w3-d3a-result-review-2.md`, `4624acb2`, `b4-w3-d3a-result-review-2.log`, `0eeab767`, `b4-w3-d3a-result2-issuance.md`, `4c63ee61`.)

### Scope and outstanding owner decisions

"A dated positive finding makes this source a candidate only for **this host/build, this public read-only close and this measured interval**." The dated finding covers the disposable subject from birth through the held close, release, successful return and exit in the attempt 2 window above. No product process was observed. There was no A1 affirmative, no paid call and no campaign listener start. Port 17723 had zero listeners before and after attempt 2. (`J2/design.txt`, line 253, `c7be474b`, `J2/review/result.json`, `720d2d5e`, `b4-w3-d3a-second-attempt-authorization.md`, `f3e6991c`.)

DB visibility before first frame, accepted broker frame, provider POST, provider ACK and collection are the five HELD points. Each remains NOT-RUN. The recorded ACK was private to the fixture. LV01 and LV02 remain NOT-RUN, as do all 21 LV/DQ rows. LV and DQ credit are both zero. The owner decides the campaign listener start and the entry root for LV01/LV02. The owner also decides whether to provide a root observer for the five HELD points. This report authorizes none of those actions. (`J2/design.txt`, line 253, `c7be474b`, `b4-w3-preparatory-authorization.md`, `18011d56`, `b4-w3-d3a-second-attempt-authorization.md`, `f3e6991c`, `J2/review/result.json`, `720d2d5e`.)
