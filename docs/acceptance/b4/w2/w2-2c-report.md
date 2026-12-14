# W2-2c · Synthetic broker preparation

The parent dry run rendered the blank template and detected a one-field policy change. Two specified gates refused on the reviewed source and host clocks. DQ06 remains NOT-RUN. The import refusal precedes broker loading, vector execution and creation of the vector file.

## Template and ownership

The two JSON files use an envelope. Only `config` reaches the broker. Each template leaf declares a type, a null value and a source comment. The two other envelope fields hold renderer inputs. The policy is an embedded object. The external policy pathname is a comparison CLI operand. There is no broker configuration key for that pathname or for a digest. The outer configuration schema also appears in custody.py:882–884 at chain 26 (now 892–894).

| Field | w1-contract.md | deploy/broker.py |
|---|---|---|
| policy | 82–103, 155 | 370–371, 479 |
| policy.provider | 86 | 371 |
| policy.model | 87 | 377 |
| policy.origin | 88, 155 | 479–482 |
| path | 89, 123, 155 | 421, 480–482 |
| disable_thinking | 89, 123 | 362–365, 382, 478 |
| policy.input_microusd_per_token, policy.output_microusd_per_token | 90, 91 | 449, 450 |
| policy.max_input_tokens, policy.max_output_tokens | 92, 93 | 387, 378, 269–272 |
| policy.max_calls, policy.max_cost_microusd | 94, 95, 121 | whole-policy comparison at 371 |
| policy.expires_at, policy.grant_id | 98, 99 | 373, 406 |
| policy.disclosure | 102, 155 | whole-policy comparison at 371 |
| audit_db | 101, 155, 188 | 391, 394, 413, 451, 483 |
| token_counter | 101, 155 | 487–493 |
| operator_ceiling_microusd, synthetic | 96, 121, 385 | renderer only |

## Commands and checks

The executable for all four commands is `/usr/bin/python3 -I scripts/b4/custody.py`. Each named option occurs once.

```text
render-config --template T --values V --out O
compare-policy --config C --policy P
preflight --audit-location PATH --socket PATH --counter PATH
verify-broker-contract --config C --vectors-out V
```

- Render opens regular inputs through no-follow directories, decodes strict JSON, requires literal true for synthetic, checks exact template and value trees, types, URI/path/UTC grammar and synthetic identifiers, destination and paths. It calls the existing bounds function, exclusively creates a regular 0600 output and reports each substitution, headroom and the SHA-256 of sorted JSON plus one LF. There is no owner rendering path.
- Contract line 121 defines H = input cap × input rate + output cap × output rate and C = min(G,U). Existing bounds accepts N from 1 to 2, positive U32 caps/rates, and requires N×H < C and representable nano-USD. The fixture gives H=17, N×H=34, G=40, U=39, C=39 and margin=5. All numeric values in the synthetic file are fixture rates, token/call caps or ceilings. It carries no real monetary value.
- Compare validates C and compares decoded policy members with Python structural equality as at broker.py:371. P may be a bare policy, config or exchange frame. Only a frame supplies an independent request.provider. The receipt identifies keys and equality results. Exit 0 means equal, 3 means different, and 2 means refusal.
- Preflight walks directory descriptors with O_NOFOLLOW and O_DIRECTORY. It requires a current-uid 0700 audit ancestor, absent audit/socket leaves, and an absolute regular executable counter owned by the current uid or root without group/other write. It hashes the open counter and checks for metadata change. It then samples boot ID, the three clocks and Linux btime, and reports the five-second comparison.
- Verification requires the exact synthetic fixture and valid bounds. It declares expectations, reads the source once, inspects the AST and requires the reviewed digest before executing those same bytes. The entry guard at broker.py:515–516 protects main. Lines 58–61 call re.compile and 182–183 construct JSONDecoder at module scope. The explicit import rule therefore yields broker_import_side_effect. Measured source SHA-256 is `c89b1ae4825ab64e6ae8b4668fecf23334d5ae1c6719b4d7aff1353924630402`.

## Vector boundaries

The harness defines 13 vectors. The public command reached the import gate for all 13. The three outer path/counter refusals also passed independent tests before any parser call. The remaining boundaries below are expectations from source. There are no observed broker settlements or parser refusals in this run.

| Vector | Expected boundary and observation on this fixture |
|---|---|
| Legacy, minimal OpenAI, detailed OpenAI with a tool result | handle → strict_loads → exchange → provider decoder → success_usage → framed reply. Each normalizes to 2 input, 1 output and cost 7. Broker lines 259–272 call input_tokens/output_tokens legacy. Prompt/completion totals identify OpenAI, including the detailed cache/reasoning case. |
| Duplicate key | provider decoder → unique_object, duplicate_key, NULL audit actual |
| Mixed units | success_usage, unknown_units, NULL actual |
| Noninteger, negative, over cap | success_usage, usage_mismatch, NULL actual |
| Wrong thinking type | disable_thinking, thinking_type, zero rows |
| Changed exact endpoint, relative counter, missing counter | custody wrapper compares the approved path and checks counter identity before handle, zero rows |
| Malformed frame | handle → exact, incomplete_frame, zero rows |

On admission the harness injects a BytesIO client and provider connection, synthetic authorization, an in-memory count of one, an equivalent unexecuted counter script and temporary SQLite. The reviewed exchange has only the supplied connect callback. The sole real HTTPS constructor and socket bind are inside main, which the harness never calls. It compares observed exceptions by originating function, reopens audit costs, and writes exclusive 0600 JSONL with expected/observed/pass. A completed run with a mismatch returns 3 and its first vector name.

## Verification

| Command or dry-run operands | Exit | Result |
|---|---:|---|
| /usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests -p test_custody.py | 0 before/after | 13/13 passed before. After, 67 ran, 57 passed including all original tests, 10 broker-dependent vectors skipped. |
| /usr/bin/python3 -I -B -m unittest scripts/b4/tests/test_custody.py | 1 | Isolated module-path invocation cannot import scripts. Discovery above works. |
| /usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests | 0 before, 1 after | Before, 96 ran with one foreign-uid skip. After, 150 ran with 11 skips. Only test_parent_components failed, on both custody.py and tests/test_custody.py pins (test_observe.py:342,344). All other executed unit tests passed. |
| bash scripts/b4/tests/offline.sh | 1 before/after | 4 host checks each time. Crash cuts passed. Sandbox EPERM prevented SO_PASSCRED, inherited-socket reconstruction and TCP socket creation. The after run used a disposable copy of the same three files to keep bytecode out of the worktree. |
| render-config T,V → O | 0 | SHA-256 a23f0e58d779de90ed44483a3358e77ce80a333d97044d5c3b970ad761408c88. Repeat produced identical bytes. |
| compare-policy O,O and O,copy with changed model | 0, 3 | The second receipt marked only model different. |
| verify-broker-contract O → temporary V | 2 | broker_import_side_effect, V absent. |
| preflight with private temporary ancestor, absent leaves and 0700 script | 2 | Filesystem checks passed. Equation returned clock_disagreement. |
| No arguments / arm --packet 00 --key-store x | 2, 2 | action_required / digest before side effects. |
| git diff --check / git status --porcelain=v1 --untracked-files=all | 0, 0 | Five task paths and nine pre-existing paths below. |

The ambient python3 is 3.14 and exited 1 at the original fcntl seal constant before dispatch. The parent-style dry run used PATH=/usr/bin:/bin to select the custody interpreter. No counter ran. All disposable operands were removed. No owner value, real config, broker audit location, socket, arming or register transition was supplied.

The clock sample had realtime=1797256190398795738 ns, monotonic=2270126200313989 ns, boottime=2270126200314214 ns and btime=1794986064 s. The prescribed sides were 1794986064198481524 ns and 198481749 ns. Their difference, 1794986063999999775 ns, exceeds 5 seconds. The receipt includes boot ID. A unit test exercises acceptance using explicitly simulated clocks.

## Changed paths and recommendations

`git status` task paths (all allowed): scripts/b4/custody.py, scripts/b4/tests/test_custody.py, docs/acceptance/b4/w2/w2-broker-config.template.json, docs/acceptance/b4/w2/w2-broker-values.synthetic.json, docs/acceptance/b4/w2/w2-2c-report.md.

Pre-existing paths in the same status: scripts/b4/lane.py, scripts/b4/tests/test_lane.py, scripts/b4/tests/test_observe.py, docs/acceptance/b4/runbook.md, and under docs/acceptance/b4/w2/ the files w2-2a-report.md, w2-2b-report.md, w2-track-q-inventory.md, w2-task-repo-expect.template.json and w2-preparation-manifest.template.json. This task changed none of those nine paths.

The literal scan (rg exit 0) matched four occurrences within “task” followed by a hyphen: three pre-existing Python lines and the required frozen filename listed above. The token-boundary scan across all five task files and the literal scan of added Python lines each exited 1 with zero matches.

Recommend explicitly approving the reviewed, pinned regex and decoder initialization if the broker must stay unchanged. Review comparing realtime minus boottime with btime in nanoseconds and independently checking the monotonic residual against a stated suspend allowance. Then rerun the real vectors and clock preflight, re-pin both reviewed Python files and rerun the three socket checks on the parent host. DQ06 still needs the issuance-time comparisons from contract line 385.

Review inputs for the parent's re-pin are `172da11fe8524382824b867c1831b27c6eb8cb1920f16cd3cec103dfd881d4c3` (custody.py) and `33464b995aed65c464160d3b6ba97b646774de2f42711ebc44d2675d5fc9078c` (test_custody.py).

## Correction 1

On 2026-12-14 both corrected gates passed. The first specification rejected the broker's module-level regex and JSON decoder construction. The second compared a boot epoch with a residual, quantities that differ by approximately the Unix time of boot.

The AST check admits imports from `datetime`, `http.client`, `functools`, `json`, `os`, `pathlib`, `re`, `signal`, `socket`, `sqlite3`, `contextlib`, `subprocess`, `sys`, `time` and `urllib.parse`. It admits a leading docstring, function definitions with checked defaults and annotations, and undecorated classes with name or imported-attribute bases and checked class suites. Simple assignments accept literals, binary expressions over literals or names, and the two constructors `re.compile` and `json.JSONDecoder` with checked positional and named arguments. Import bindings are tracked. Exactly one final equality guard compares `__name__` with `"__main__"` in either order. Its body is opaque and an else suite refuses. A rejected statement reports `broker_import_side_effect`, its line and AST kind. The loader executes the inspected bytes after matching the source pin at line 41 and rechecks the file digest after loading.

Preflight accepts when `abs((R − B) − btime_ns) ≤ 5 × 10⁹`, where `btime_ns = btime × 10⁹`. It also records `R − M`, `abs((R − M) − btime_ns)`, `B − M` and boot ID. The simulated cases accepted the inclusive 5 s limit, refused a −6 s offset and accepted 12 s of suspend with a 13 s monotonic residual.
The temporary-layout receipt recorded boot ID `4f68d1cb-7d17-4cc2-9067-86404deaaf0f`. All clock quantities here are integer ns. R=1797256749085432788, M=2270684886950766, B=2270684886951002, btime_ns=1794986064000000000, boot epoch=1794986064198481786, boot difference=198481786, monotonic epoch=1794986064198482022, monotonic difference=198482022, sampled B−M=236.

Each row comes from the real command's temporary 0600 JSONL. Settlement gives input tokens, output tokens and actual micro-USD. Brackets show all audit actuals for that attempt. The boundary is the framed reply sender or the function that raised the exception.

| Vector | Expected | Observed | Boundary function | Pass |
|---|---|---|---|---|
| legacy | 2, 1, 7 [7] | 2, 1, 7 [7] | handle | yes |
| openai_minimal | 2, 1, 7 [7] | 2, 1, 7 [7] | handle | yes |
| openai_details | 2, 1, 7 [7] | 2, 1, 7 [7] | handle | yes |
| duplicate | duplicate_key [NULL] | duplicate_key [NULL] | unique_object | yes |
| mixed | unknown_units [NULL] | unknown_units [NULL] | success_usage | yes |
| noninteger | usage_mismatch [NULL] | usage_mismatch [NULL] | success_usage | yes |
| negative | usage_mismatch [NULL] | usage_mismatch [NULL] | success_usage | yes |
| over_cap | usage_mismatch [NULL] | usage_mismatch [NULL] | success_usage | yes |
| config_type | thinking_type [] | thinking_type [] | disable_thinking | yes |
| endpoint | endpoint_mismatch [] | endpoint_mismatch [] | require | yes |
| relative_counter | counter_path [] | counter_path [] | require | yes |
| missing_counter | missing_counter [] | missing_counter [] | run_broker_vector | yes |
| malformed_frame | incomplete_frame [] | incomplete_frame [] | exact | yes |

Line 54 identified the correct outer checks. Its collective label `wrapper` was too broad for the expected function in those three JSONL rows. The observed origins above refine that expectation. All 13 outcomes and audit expectations matched the first draft.

| Command | Exit | Observation |
|---|---:|---|
| `/usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests -p test_custody.py` | 0 → 0 | Before correction, 67 ran, 57 passed and 10 skipped. After, all 77 passed. |
| `/usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests` | 1 → 1 | Before, 150 ran, 138 passed and 11 skipped. After, 160 ran, 158 passed and the foreign-UID fixture skipped. In both runs only test_parent_components failed, on its two custody pin subtests. Every other executed test passed. |
| `bash scripts/b4/tests/offline.sh` | 1 → 1 | Both runs used disposable copies to contain bytecode. Of four checks, crash cuts passed. Sandbox EPERM blocked SO_PASSCRED and TCP socket creation (two errors) and inherited-socket reconstruction (one failed child check). |
| `render-config --template T --values V --out O` | 0 | Rendered SHA-256 matched line 67. Both fixture files retained their starting hashes. |
| `compare-policy --config O --policy P` | 0, 3 | P=O compared equal. A disposable policy with a changed model differed only on model. |
| `verify-broker-contract --config O --vectors-out J` | 0 | 13 JSONL records, first_mismatch null. |
| `preflight --audit-location A --socket S --counter C` | 0 | Private temporary parent, absent audit and socket leaves, 0700 counter. |
| Public selector comparison with `git show HEAD:scripts/b4/{custody,lane}.py` | 2 each | Under /usr/bin/python3 -I -B, stdout, stderr and exit matched byte for byte for both custody probes on line 71 and 24 lane probes, including all indexed actions. |
| `git diff --check` and `git status --porcelain=v1 --untracked-files=all` | 0, 0 | Same 14 entries as at intake. Only the three correction files changed bytes. Lines 1–88 retained SHA-256 8fc860d7c8e48cb7860adc40439086aa98a27a7526bf9c079933c293ba3bf653. |
| Credential-pattern rg scan over the three complete files | 1 | Zero matches using the token-boundary pattern from the W2-2a report, line 75. |

The four preparation commands above used `/usr/bin/python3 -I -B scripts/b4/custody.py`. The parent still needs to review and re-pin custody.py (`74a76398314be8f67a65b91799d5f3ec7774dd1d2bc5845389f64014170731b7`) and test_custody.py (`30cae51d36949984aa9182e748e2b78d8b130a0d1c45aeb76f8d25adde3c8e0e`), then rerun discovery and the three blocked host checks. DQ06 remains NOT-RUN pending the issuance-time comparisons in contract line 385.

## Correction 2 (review R1)

Acceptance is blocked on C-6. The reviewed broker has four top-level `from` imports at deploy/broker.py lines 36, 39, 44 and 48. Line 39 imports `Path` from `pathlib`. The specified three-pair rule therefore rejects the pinned source before vector execution. Recommend authorizing the exact fourth pair `("pathlib", "Path")`, then rerunning verification and discovery before re-pinning.

| Row | Rule adopted | Tests added |
|---|---|---|
| C-2 | Both absolute path fields pass `literal()` and a full ASCII component match. Each forbidden character or empty component gives `path` before output creation. | `test_absolute_path_characters` |
| C-4 | Both configurations pass `check_config`. Bare and framed policies use the same exact grant keys and field types. Frames require a dictionary request with an identifier provider before comparing the subscripted value. | `test_null_approved_provider`, `test_frame_request_shape`, `test_candidate_field_types` |
| C-6 | Only single absolute, unaliased imports of functools.partial, contextlib.closing and urllib.parse.urlsplit pass the from-import check. Other members refuse with the statement kind and line. | `test_broker_from_import_refusals`, `test_broker_from_import_members` |
| C-14 | The template begins with literal integer version 1. The renderer validates the version and the exact remaining three keys before writing. Only config enters the rendered bytes. | `test_template_version` |

Template SHA-256 changed from `5001951b84e521eeea3f1f9848a10577bf167d10aff923c629d66bf314a7038a` to `da93151b2499c9d0e75772ece91ff99bff7eeb8ad8e76fa4c6c8bc3d943ed7e2`. The synthetic values retained `a43a02756b9a1fde62aba378ad8e21ce0ecffa55f930c51bb94d86b4c1023ab7`. The rendered synthetic bytes and complete stdout receipt were unchanged. Receipt SHA-256 before and after was `3a4c08db57fe2643e7ab715ec3372bd82b3ffd5e817ae3ba2bf2bab3fdcc297b`.

The CLI commands used `/usr/bin/python3 -I -B scripts/b4/custody.py`. Discovery used `/usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests -p PATTERN -v`.

| Command or pattern | Exit | Result |
|---|---:|---|
| `sha256sum -c` on the reviewed input manifest | 0 | All 11 entries OK. |
| `test_custody.py` | 0 before, 1 after | 77/77 passed before. After, 84 ran, 71 passed, 12 errored and one test failed both digest subtests. All seven new tests passed. All 13 unsuccessful tests depend on broker admission. |
| `test_*.py` | 1 | 167 ran, 152 passed, 12 errored, two test methods failed (four subtests), one foreign-UID fixture skipped. The additional two failing subtests are the expected custody pins in test_parent_components. |
| `render-config --template T --values V --out O` | 0 | 476 bytes, mode 0600, SHA-256 `a23f0e58d779de90ed44483a3358e77ce80a333d97044d5c3b970ad761408c88`. |
| `compare-policy --config O --policy P` | 0, 3 | P=O gave all equal. A config copy with only the model changed gave only model different. |
| `verify-broker-contract --config O --vectors-out J` | 2 | broker_import_side_effect, line 39, ImportFrom. The vector file was absent. |
| `preflight --audit-location A --socket S --counter C` | 0 | Compliant disposable layout passed. Boot epoch difference was 198481692 ns. |
| `git diff --check`, `git status --porcelain=v1 --untracked-files=all`, `find scripts/b4 -name __pycache__` | 0 each | Same 15 status entries as intake, including the parent's offline.sh change. No bytecode directory. |
| Credential-pattern `rg --pcre2` over the four changed files | 1 | Zero hits with the W2-2a token-boundary pattern. |

Correction 1 recorded sandbox EPERM for SO_PASSCRED, inherited-socket reconstruction and TCP socket creation. Those three checks await the host. This run also skipped foreign-UID assignment. DQ06 remains NOT-RUN. No real-provider vector ran. The owner rendering path remains unimplemented.

Current SHA-256 for parent review: `32c1c21f26c65ff5f86713f43de87117a1c27032997ad77f54ea1a924654ae66` (custody.py) and `27c32a2b67af5d09a1b7ec3254d3e2c5a03717139661e67d76500bd45d115cae` (tests/test_custody.py). Defer re-pinning until C-6 is reconciled.

## Correction 3

Added the omitted `from pathlib import Path` at deploy/broker.py:39 to the four admitted pairs. The new `test_broker_from_imports_match_source` derives the pairs from every `ImportFrom` in the broker AST and requires exact equality with the whitelist.
Extended `test_broker_from_import_members` to admit `Path` and `test_broker_from_import_refusals` to refuse `PurePath` and `Path as P`.
Custody passed 85/85 (exit 0). Full discovery ran 168 (exit 1), with 166 passing methods, one foreign-UID skip and only the two custody-pin subtests failing in `test_parent_components`.
Render exited 0 (476 bytes, mode 0600, same SHA-256 as line 67). Self, model-only and R1 policy comparisons exited 0, 3 and 2 respectively.
Broker verification exited 0 with all 13 rows passing and vector mode 0600. Disposable-layout preflight exited 0 in the sandbox (boot epoch difference 198481856 ns).
Parent re-pin SHA-256 for `custody.py` is `5938dfcddc57d9e9d61a51a64e69523add9e9edb49b52614078d6d0a96afcc45`. For `tests/test_custody.py` it is `29383948eee8af55f9aae314b0a3e7ea08c4697a587d1392808a4d7992958b76`.
