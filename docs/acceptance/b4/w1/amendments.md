# B4 W1 amendments · 2026-12-10 to 2026-12-15

Round 1 withheld the candidate. The authority for each round-1 entry is the parent's corresponding M or S decision under Discord 1580236605610921985. The anchor authorized the round-1 scope correction. W3 D5 has separate preparatory authorization recorded below. A1, A2 and A3 remain separate owner decisions. Round 1 required independent re-adjudication before W2. All 21 rows remain NOT-RUN, so no B4 observation is invalidated. A future measurement against a superseded passage cannot qualify under this candidate.

C = docs/acceptance/b4/w1-contract.md, R = docs/acceptance/b4/w1/source-review.md, T = docs/acceptance/b4/register.tsv, D = docs/design/b4-live-release-qualification.md. In the round-1 entries, old line references address the round-1 candidate; new line references address this revision. R:129–139 records the cited source checks in finding order.

## M1 · Successful verify projection

**Old** D:126 “For the single lens-only pack has_findings is null.” C:214 “has_findings null for this lens”.
**New** D:126,189 and C:301 require “JSON boolean `has_findings=false` for the successful `lens-a` verify stage”. C:305 requires it before and after A2, C:313 in both reconstructed cohort inputs and C:330 in the replayed bytes. The separate no_verify fixture requires null.
**Reason and authority** The stage role, sealed output, retained artifact and distinct baseline tests agree. A null oracle would reject a correct paid result. Parent M1; affected LV09–12.

## M2 · Owner acceptance and one executable handoff

**Old** C:45 put “Signed A1 packet/actor/time/anchor” and “allocation index” in the preparation manifest. C:31 relied on “the caller holding the newly allocated ticket”; C:190 would “renders ModelGrant in the issued request” after allocation.
**New** C:54–58 fixes five byte domains and creation boundaries. C:50 pins the registry path in the build, C:60 pins terms and exact POST before allocation, C:64 requires the “open locked ticket as an inherited descriptor” and C:66 rehashes the retained body at the dispatch CAS. The example checks ticket inode/state, accepted actor, terms/POST and session identity, calls the method once and fsyncs its outcome. C:176–177 covers forgery/substitution, the other scoped Owner, concurrency and both sides of every crash boundary.
**Reason and authority** The unchanged method authenticates a current scoped Owner and idempotently accepts exact terms. The owner channel, task receipt and external ticket supply A1, original-actor equality and single use. Parent M2; affected LV02–05 and LV12.

## M3 · Campaign totals and provider closure

**Old** C:33 offered “validate, issue, export-accounting or verify-offline”. C:190 required “pre-send zero budget/run/stop/model grant/attempt/contacts” without an allocation scope.
**New** C:57,62 and C:68–74 require one append-only registry across roots and revisions, separate per-index evidence and cumulative totals. “Every LV01–03 empty-set check is zero for the prepared identity/order/grant”. C:74 fixes close, the in-flight deadline, exit/socket confirmation and ongoing independent accounting. C:209–210 enforces the live dispatch-started ticket, unique broker/product join, peer and current certificate/deadline at provider release.
**Reason and authority** The execution route does not inspect B4 tickets and the unchanged listener forks a handler for each connection. Closure must cover both generations. D:12,97,140 already require explicit individual additional authority; the design needs no M>1 edit. Parent M3; affected LV01–12, DQ06–07. Publisher-signature qualification stays at W5.

## M4 · Syscall stops and independent acknowledgements

**Old** C:127 required “W2-pinned executable/symbol offsets and reviewed read-only allowlisted callbacks around unchanged broker code”.
**New** C:195–217 specifies each stop, allowed fields, owned identity, independent reader, ACK recipient, deadline, failure disposition and independent journal/loss detection. C:199 requires a durable nonce-bound ACK “to the supervisor holding the listed syscall”. C:207–215 binds launcher, connect, decoded forked handler, journal, provider, return, CAS, bridge write/ACK, delivery, phase and commit stops to independent operands. C:217 blocks issue when the unchanged lane cannot meet the protocol.
**Reason and authority** Source confirms a listener thread, forked broker, non-dumpable processes, daemon-owned containers and a journal that omits the unit pair. A supervisor event alone proves none of the required joins. Parent M4; affected LV03–08, LV12, DQ03, DQ06–07.

## M5 · Before-money checks and fixture oracles

**Old** C:190 asked for a “current store/pack/task/image” and “independent preflight”. C:117 said “Select in order synthetic success, pre-reserve denial, missing/mixed/over-cap usage, malformed reply”.
**New** C:146–156 requires LV02 seals and LV03 readbacks “before starting the issued broker child”. C:158–180 assigns each fixture its own identity or predecessor, boundary, refusal, product/audit/transport deltas, interval and output. In particular the malformed provider body leaves audit actual NULL, whereas the malformed broker envelope can leave audit actual x with the whole product hold. The terminal-uncertain case ends that identity.
**Reason and authority** Source shows different commit points for audit pricing and product acceptance. Production F needs demonstrated socket and upstream confinement. W5 fixture evidence and a later release comparison cannot substitute for preflight. Parent M5; affected LV02–08, LV10–12 and DQ01–03, DQ06–07.

## M6 · Credential custody and personal decision

**Old** C:35 “Lane performs the two exact authenticated GETs”; C:136 “Use authenticated local HTTP in-process”; C:218 “At a private terminal the owner personally runs product-result”.
**New** C:35 makes custody the sole credential-bearing adapter for all authenticated CLI/HTTP operations. C:184 excludes credential inputs, outputs, contents and authentication digests from the common output rule. C:307 requires the witnessed interactive login and the authenticated owner-channel anchor binding the run, operation, receipt, tuple, commit, cost and intent. “Absence of either witness leaves human attribution BLOCKED and preserves actual product state”.
**Reason and authority** The CLI reads private operands and verifies a product actor. A bearer and a receipt cannot prove who personally made a decision. The owner may decline and leave the order pending_human. Parent M6; affected LV01–04, LV07, LV09–12.

## M7 · Literal register levels

**Old** The heading labels at C:180–301 were “local preparation”, “issuance/live/decision”, “historical comparison”, “deployment” and “limitations”.
**New** C:267–393 uses the exact corresponding five T:2–22 tokens, with the identical ordered (ID, level, NOT-RUN) triples. For example, C:267 reads “LV01 · W2-local-preparation · NOT-RUN”.
**Reason and authority** Literal equality permits comparison without a translation table. Parent M7; all 21 rows. Regenerate the manifest after these amendments.

## S1 · Collection commit and restart

**Old** C:210 “On opposite sides of CC:745–779 commit”; C:230 “Gracefully stop”.
**New** C:215 brackets the real CC:794 commit by writer DB fd identity, completing and closing each independent read before releasing the writer. C:319 requires quiescence, owned-handle stop, exit, old listener release and actual new-process bind reacquisition.
**Reason and authority** The original range contains mutations. The server awaits axum::serve without a graceful-shutdown hook. Parent S1; affected LV08, LV12.

## S2 · One-call consequence

**Old** C:92 “N=1 may preclude a tool continuation”.
**New** C:119 requires the owner display “A one-call grant makes a second paid tool-result turn impossible. The first turn can incur a debit even if the exact TASK.md task never completes.”
**Reason and authority** B3 enforces the slot limit and completion is checked later. This is conditional disclosure and selects no value for N. Parent S2; affected A1, LV03–06.

## S3 · Private executable and evidence copies

**Old** C:21 “Store, receipts and evidence files are 0600”; C:88 set “MINISIGN=$E/DQ05/tool/usr/bin/minisign”; C:271–275 copied the four image members directly into evidence before hashing.
**New** C:115 pins the private executable working verifier and retains separately reopened 0600 byte copies. C:356–369 requires source type/mode and size, exclusive private working copies, fresh 0600 evidence files and independent reopened byte checks.
**Reason and authority** The four archived regular members are 0555. Tool execution and evidence retention have different file-mode requirements. Parent S3; affected DQ02, DQ04–05.

## S4 · Historical input allowlist

**Old** C:21 “Exclude the entire W23 deployment ... from target selection, stop, recovery and cleanup”; C:186 required the original issue copy and C:245 the scoped historical read.
**New** C:21 permits only “the LV02 byte copy of subject/issue-create.json and LV13 scoped reads of product.sqlite and, by the custodian alone, custodian/broker-audit.sqlite” inside HIST. C:334–343 scopes the accounting projection, join and stable copy. Historical executable, writable, stop, recovery and cleanup targets remain excluded.
**Reason and authority** The two historical reads have named operands and purposes. A sealed consistent source is admissible when the original is changing. Parent S4; affected LV02, LV13.

## Falsifiability check

| Row | What could disprove the supervisor's claim |
|---|---|
| LV03 | An independently authenticated owner anchor that names a different PD or actor, a substituted registry/ticket inode, a prior allocation or missing original terms receipt contradicts issuance. Compare the external record and current store before release. |
| LV05 | The product reader can see no matching H/NULL row at Unix connect, the kernel peer can differ, or the custodian reader can lack a matching possible_dispatch row before provider release. Any disagreement prevents the handoff. |
| LV06 | An independently sampled unit pair can disagree with audit x. A successful broker write can coexist with an unmodified product hold. Kernel bridge/ACK events and a separate post-commit delivery read can contradict each other. Keep each observation and its actual liability. |
| LV10 | A completed product operation can lack either login lineage or an authenticated matching owner anchor. In that case preserve the completed product state and block the personal attribution. Decline/absence remains pending. |

The freeze candidate remains withheld pending independent review. W2 has to demonstrate the observation and refusal protocol with production F under deadline, W3 requires explicit owner acceptance, and W5 owns publisher-signature qualification.

<details>
<summary>Round-1 preimages and byte verification</summary>

The three untracked member preimages are retained as reverse line edits against the corrected files pinned by this manifest. Each range is a zero-based, half-open line range in the corrected member, followed by the original lines as a JSON array. Substituting the ranges in descending order and retaining the final LF reproduces the original file bytes. The original manifest below supplies independent SHA-256, Git blob, byte and line checks. The former design is the tracked blob at 1b2ff610.

`docs/acceptance/b4/w1-contract.md`

````jsonl
[390,391,["### DQ08 · limitations · NOT-RUN"]]
[388,389,["`FOUNDRY_W3_IMAGE=\"$IMG\" FOUNDRY_W3_SOCKET=\"$STAGE_SOCKET\" docker compose -f deploy/compose.yaml config --format json > \"$E/DQ07/compose.json\"`, then `python3 -B scripts/check-deploy.py --image \"$IMG\" --socket \"$STAGE_SOCKET\" > \"$E/DQ07/render.json\"`, then `b4 compare-render` = V(DQ07,compare-render). Evidence **DQ07/compare.json** plus both render outputs. STAGE_SOCKET is the literal producer source ending /model.sock from LV04, with independent owned child/socket/render-hash join. Compare the actual runtime render.json bytes using the receipt’s SHA-256 over json.dumps(cast_service, sort_keys=True).encode(), as in deploy/launcher.py:112–115,172. Compare full effective cast profile, hardening, argv and sole read-only mount to embedded profile and contemporaneous same-child inspect/receipt. Allow only equivalent memory value 536870912 vs 512m and null vs absent default command when effective argv is identical; validate actual mount and tmpfs. Reopen/recompare pinned output bytes. Negative fixture uses broker.sock or a second mount, fails equality/validation. Two zero-exit renders without the dispatch join block runtime qualification; any substantive mismatch fails. Zero incremental spend. Layer: independent compose/render tools plus measured child."]]
[386,387,["### DQ07 · deployment · NOT-RUN"]]
[382,383,["### DQ06 · deployment · NOT-RUN"]]
[380,381,["`\"$MINISIGN\" -Vm \"$SIGNED_OBJECT\" -x \"$RELEASE_MINISIG\" -p \"$PUBLISHER_PUB\" > \"$E/DQ05/verification.txt\" 2>&1`, then `b4 compare-signed-object` = V(DQ05,compare-signed-object). Evidence **DQ05/provenance.json**, DQ05/verification.txt, DQ05/negative.txt, DQ05/{package-index.json,signed-object,release.minisig,public-key-provenance.json}. Retain public verification material privately, including original filename-to-byte mapping and authenticated public key. Bind authenticated distribution tool to the Track Q annex and record executable/version/dependencies, verify offline positive control. Only two admissible signature targets: original binary bytes with the DQ04 digest, or exact original release SHA256SUMS bytes with precisely one anchored matching Linux asset entry. Choose by actual published signature/object inventory. Preserve bytes including newlines. Authenticate the complete signer fingerprint independently of the release channel, match key ID, require exit 0 on exact original bytes. On a private copy flip one byte and run the same argv with SIGNED_OBJECT=E/DQ05/altered-object, capture exit nonzero in negative.txt. Reopen retained bytes and independently repeat original verification with trusted tool/key. Keep authenticated index evidence, .deb SHA-256, extracted verifier SHA/version, runtime dependency identities, positive/negative exits and the public fingerprint relation with that result. A tag, staging manifest, locally signed list or co-downloaded unauthenticated key cannot close the chain. Missing trust/signature/target/verifier → BLOCKED; bad signature, inconsistent target/key or accepting altered object → FAIL. Zero incremental spend. Layer: public release cryptography, independent publisher identity, authenticated verifier."]]
[378,379,["### DQ05 · deployment · NOT-RUN"]]
[376,377,["`sha256sum \"$ASSET\" \"$STAGED/rustain\" \"$INSTALLED\" \"$E/DQ02/rustain\" > \"$E/DQ04/rustain.sha256\"`, then `b4 compare-release-sums` = V(DQ04,compare-release-sums). Evidence **DQ04/release-chain.json**, DQ04/rustain.sha256, DQ04/SHA256SUMS.original. ASSET is documented retained original-download candidate, STAGED=/home/cosmo/worktrees/w23-inputs, INSTALLED the owner's .local/bin/rustain, selected by absolute resolved paths. All four regular files must equal the SHA and uniquely anchored full filename at CAP/provenance.json:15–18 and the original list line 3 in the source review. Prove chain from original URL/tag/asset/receipt through staging/install and image. Record contemporaneous acquisition UTC if present, unknown dates explicitly; a new download has separate custody. Independently reopen/hash original bytes and reject duplicate/substring filename, stale binary/list or later fabricated receipt. Report byte equality and original custody separately. Missing chain blocks the full predicate, wrong bytes fail. Zero incremental spend. Layer: file equality and original acquisition records."]]
[374,375,["### DQ04 · deployment · NOT-RUN"]]
[372,373,["`sha256sum \"$F\" > \"$E/DQ03/controller.sha256\"`, then `b4 compare-controller` = V(DQ03,compare-controller). Evidence **DQ03/build-identity.json** plus controller.sha256. Match pristine baseline tree/lock, build env/features/toolchain, executable/embedded launcher and profile hashes, artifact and runtime roots. Join to *executed* F at LV03/LV04 by path/dev/inode/hash, PID and process start identity, campaign, served bind and J; compare reopened B4 executable at LV12 when that restart is available, or the initial LV03/LV04 pinned executable from a fresh independent handle. A matching on-disk path later is insufficient. Wrong build/fixture binary or stale historical retained file fails; missing dispatch-time witness blocks attribution. Report old W33 controller and host15 fixture separately. Zero incremental spend. Layer: host build, exec identity and live receipt."]]
[370,371,["### DQ03 · deployment · NOT-RUN"]]
[368,369,["Require State.Status=created, Running=false, zero StartedAt, same owned full CID/IMG/label on both inspects; observer spanning creation through final inspect records zero starts. Check four exact regular single-link outputs, no symlink/extra file accepted as payload, hash each by name against H15/source.sha256:20,22,24 and input-manifest.sha256:1. Reopen outputs and compare bytes/digests before any owned cleanup. Negative control substitutes swapped files/started timestamp in offline copies. Failure withholds binary/created-only attribution. No pulling, starting, rebuilding or paid retry. Layer: created-only container metadata, copied regular files and trusted sealed entries."]]
[358,366,["docker inspect \"$CID\" > \"$E/DQ02/created.json\"","docker cp \"$CID:/opt/foundry/worker.py\" \"$E/DQ02/worker.py\"","docker cp \"$CID:/opt/foundry/die\" \"$E/DQ02/die\"","docker cp \"$CID:/opt/foundry/model-client\" \"$E/DQ02/model-client\"","docker cp \"$CID:/opt/foundry/bin/rustain\" \"$E/DQ02/rustain\"","sha256sum \"$E/DQ02/worker.py\" \"$E/DQ02/die\" \"$E/DQ02/model-client\" \"$E/DQ02/rustain\" > \"$E/DQ02/binaries.sha256\"","docker inspect \"$CID\" > \"$E/DQ02/after-copy.json\""]]
[352,353,["### DQ02 · deployment · NOT-RUN"]]
[350,351,["`docker image inspect \"$IMG\" > \"$E/DQ01/image.json\"`, then `b4 compare-image` = V(DQ01,compare-image). Evidence **DQ01/identity.json**, image.json and seal-members.json under that ID. Compare current full ID, linux/amd64, creation instant and ordered 17 RootFS diff IDs (ten base prefix) with CAP/image.id:1, image.json:3–7,24–47, base.json:3,29–40. Independently link archive SHA → index descriptor IMG → linux/amd64 manifest → config + ordered layer descriptors/diff IDs as in source review. Validate individual allowlisted capture entries under trusted CAP/H15 manifest hashes (w23cand-adjudication15.md:77–97). Inspect by ID again after extraction; tags are metadata only. Reject tag/stale ID, reordered layer, wrong platform, config or tar substituted for IMG. Missing local bytes blocks; contradictory identity fails. Zero incremental spend. Layer: current daemon metadata and sealed OCI bytes."]]
[348,349,["### DQ01 · deployment · NOT-RUN"]]
[331,332,["### LV13 · historical comparison · NOT-RUN"]]
[329,330,["Require equal bytes including the CLI LF, matching cohort input_sha256, post-decision projection, no second completion. A mismatch or unexpected side effect fails. Unavailable identity/original bytes blocks comparison. Preserve all S/T and reconcile original caps. Layer: new B4 serve and CLI, two independent transport/product counter windows and raw byte pairs."]]
[323,327,["cmp \"$E/LV10/approval.receipt\" \"$E/LV12/approval.receipt\"","cmp \"$E/LV10/evaluation.after.json\" \"$E/LV12/evaluation.reopened.json\"","cmp \"$E/LV11/retro.after.json\" \"$E/LV12/retro.reopened.json\"","sha256sum \"$E/LV10/approval.receipt\" \"$E/LV12/approval.receipt\" \"$E/LV10/evaluation.after.json\" \"$E/LV12/evaluation.reopened.json\" \"$E/LV11/retro.after.json\" \"$E/LV12/retro.reopened.json\" \"$E/LV12/receipt.stored\""]]
[318,320,["1. **Restart only.** Persist before-restart totals/identities/receipt hashes and continuous custodian witness cursor. Gracefully stop via the retained owned B4 child handle, confirm that identity exited. Launch the identical LV03 serve argv with existing root/store and owned bind; record fresh PID/start identity, executed inode/hash, independent after-restart sample and unchanged counts. No POST, decision or denial in this bracket. Never select by historical PID, port search or process name.","2. **Separate replay and denial intervals.** With still-valid actor and original grant, owner replays only the final LV10 argv, fresh process, identical intent/key/tuple and a new RECEIPT=E/LV12/approval.receipt. Run GET-E(HS,O,J) and GET-R(HS) to their new raw paths. Independently repeat the no-bearer and known-absent GET-E controls of LV09. For each single action capture before/action/after with unchanged runs, attempts, frames, POSTs, contacts, ACKs, evaluations, decisions, allocations and liabilities. Each denial has its own comparison and expected body/status. No new product-grant, producer request or authority renewal. If A2 is pending, only reads/restart qualify for measurement and positive decision replay stays blocked. Before enabling that CLI command verify exactly one prior completed operation at the original actor/key and the exact consumed grant/result tuple. A missing or ambiguous prior completion forbids executing the command."]]
[314,315,["### LV12 · issuance/live/decision · NOT-RUN"]]
[312,313,["For the input SHA, serialize {query_id,version,installation_id,database_id,filters,inputs} in compact UTF-8, recursively sort object keys bytewise, standard literal Unicode/null/integer representation, no BOM or final LF. Normalize timestamps UTC Z to nine fractional digits. Sort operations by operation_key. Include order_id,lifecycle,operation_key,reserved_at,producer_state,pack_digest,eligibility; eligible inputs also include verified task_sha256,base_commit, full nullable evaluation and attempts sorted by grant_id/run/request_id/attempt with reserved,state,actual,held_microusd,delivered. Excluded active inputs contain only membership fields. Derive held from uncertain/NULL; join scoped attempts before aggregation. Response packs, runs, reproduction cohorts and patches follow the sort keys of W1:231. Compare input digest separately from SHA of actual HTTP bytes."]]
[308,309,["### LV11 · issuance/live/decision · NOT-RUN"]]
[306,307,["`b4 human-decision` brackets the LV10 argv and a new GET-E. **Pause after scoped read and collection.** At a private terminal the owner personally runs product-result with human-authored INTENT, inspects actual patch, result/tuple and immutable cost snapshot, and decides whether to run product-grant followed by product-approve. Bind CLI stdout grant ID to DECISION_GRANT_ID, REV/RESULT_COMMIT from product-result and ATT/RUN_ID/GEN/TUPLE from that exact finalized result. RECEIPT=E/LV10/approval.receipt. The selector observes, without authority to impersonate the owner. V(LV10,human-decision) consumes **LV10/approval.receipt**, LV10/evaluation.after.json and LV10/decision.json. Require fresh read of exactly one completed operation, one consumed actor/order-bound grant and one matching result/binding/tuple side row. Read stored receipt_json as UTF-8 bytes, verify CLI file = those bytes + exactly one LF. Approved projection links exact operation ID, sequence and SHA-256 of stored bytes excluding LF. No change to immutable evaluation, paid rows, producer, frames, POSTs or ACKs across each action. Declined or absent decision leaves pending_human, blocks positive approval and its replay. Missing CLI output after a possible commit requires scoped read-only reconciliation before classifying. Rejected/expired authority, conflicting or orphan binding cannot qualify. Zero incremental spend; preserve previous amounts. Layer: real owner CLI, committed operation, separately scoped GET."]]
[304,305,["### LV10 · issuance/live/decision · NOT-RUN"]]
[302,303,["`b4 read-evaluation` performs GET-E(HS,O,J), GET-E(no bearer,O,J), GET-E(HS,O,known-absent valid J), then GET-R(HS) on the precommitted window. Verify with V(LV09,read-evaluation). Evidence **LV09/evaluation.before.json**, LV09/denials.jsonl and LV11/retro.before.json. Require 200 no-store, exact W1:191–203 flat projection, matching stored snapshot, review passed, exit 0, has_findings null for this lens, exact RID/binding/tuple/generation/final artifact, pending_human with null approval fields. Require scoped cohort 0/1. Before **each** denial take independent product and transport sample, issue that single GET, require respectively 401 unauthenticated and opaque 404 unavailable, then sample again and close interval. Preserve both raw denial bodies; zero paid, decision or receipt delta per interval. Repeat denials under the same still-valid identity after restart in LV12. Other GET outcomes use the HTTP vocabulary above. Denial or missing result leaves spend and actual decision state intact. Layer: authenticated product GET and external counter readers."]]
[300,301,["### LV09 · issuance/live/decision · NOT-RUN"]]
[298,299,["`b4 verify-collection` = V(LV08,verify-collection). Evidence **LV08/collection.json**, LV08/phases.jsonl, LV08/collected.patch, LV08/commit-boundaries.jsonl. Validate all four owned phase receipts/process windows and zero additional paid traffic after producer stage. Require direct-parent detached result, exactly one new 100644 TASK.md, 37 bytes with one LF, full 221-byte patch and both digests in source review. Match produced/checked/collected/inspected result head, actual inspected commit, none/0 inspector, independent finalization result/binding/tuple. On opposite sides of CC:745–779 commit, observe sealed/no evaluation then collected/exactly one immutable DDL:27–54 row, matching event time/sequence/hash, verified task/base/pack, O/J/triple, patch length/SHA and call/delivery/known/held/uncertain snapshot n/n/S/0/0. Validate copy after reopen against those live observations. Uncollected uncertain has no evaluation, partial/mismatched patch/phase/finalizer or evaluation is reported. A postrun pair cannot prove atomic visibility. Paid unusable/orphaned output preserves liability. Layer: four owned runtimes, Git objects, collection transaction and finalizer."]]
[294,297,["### LV08 · issuance/live/decision · NOT-RUN"]]
[290,291,["### LV07 · issuance/live/decision · NOT-RUN"]]
[286,287,["### LV06 · issuance/live/decision · NOT-RUN"]]
[282,283,["### LV05 · issuance/live/decision · NOT-RUN"]]
[280,281,["`b4 execute-once` performs durable ticket CAS, sends the specified LV04 HTTP operation exactly once and closes its output interval, then V(LV04,execute-once). Evidence **LV04/execution.json**, LV04/trace.jsonl, LV04/request.sha256, LV04/claim.json, LV04/process.jsonl. Bind authenticated owner and service, allocation, exact request bytes, J and claim. Require HTTP 200 collected, null hold, exit 0 and one exact result; one (O,LIFE,J,grant,U,C,1) budget, one (O,1,1) consumed before launch, no stops; match IMG, original receipt, worker/stage, epoch/fence/lease and owned argv/PID/start/child. All LV05/06/08 witnesses already active. A duplicate, restart or client timeout cannot send. Fixture cuts and wrong authority must show the appropriate pre/post rows. Denied/forbidden, malformed input, 409 reserved/sealed/uncertain, held/failed review, HTTP error, dropped connection, unknown/out-of-time completion or partial collection: retain raw outcome, reopen for inspection and reconcile per-attempt money. HTTP error alone never proves zero. Layer: actual serve route, external allocation and launcher on approved B3."]]
[278,279,["### LV04 · issuance/live/decision · NOT-RUN"]]
[276,277,["`b4 issue` validates W3 decision and annex, executes G3 validate, exclusively allocates ticket and checks prior handoff, calls G1 exactly once, renders ModelGrant in the issued request and equal private broker policy, arms observers before enabling forward, invokes G3 issue and the LV03 serve argv, then V(LV03,issue). Evidence **LV03/issuance.json**, LV03/ticket.json, LV03/observer-ready.json, LV03/custody.json. Require accepted unexpired typed A1 fields/certificates, H/N/C/M bounds, lease headroom, exactly one guarded operator receipt, current store/pack/task/image, supervised broker/socket and pinned executable on owned bind. Read back pre-send zero budget/run/stop/model grant/attempt/contacts; grant installation is inside LV04. Reopen issued ticket inspection-only. Offline stale digest/actor/session, changed raw terms, injected limits, duplicate/concurrent allocation, crash, wrong namespace or expired cert must deny. A partial issue remains allocated. Stop before POST on any mismatch/unknown, report actual state. Layer: owner/custodian, registry, B3 method, serve and independent preflight."]]
[274,275,["### LV03 · issuance/live/decision · NOT-RUN"]]
[272,273,["`b4 admit-local` expands to the LV02 argv plus V(LV02,admit-local). Evidence **LV02/admission.json**, LV02/task.canonical.json, LV02/input-pins.json. Verify only the review's Git pack/member list, review-pack bytes and canonical example are selectable. Require first acknowledged snapshot, exact pack approval/selection 1/1, enabled source, actor, I/D_ID, O/LIFE, RK, SHA/seq of admission and original receipt in a fresh reader. Copy original issue-create.json bytes for this example into new local input. Preserve distinction among issue locator, payload SHA, typed task SHA, admission event hash and serialized receipt SHA. Stage pinned serve argv. Seal receipt and input comparison before A1. Wrong base/check/path/pack/digest or changed first delivery rejects in fixture; actual reopen must match bytes, all paid and run counts zero. Partial intake/selection remains visible. Block packet on mismatch. Layer: local Git objects, pack parser, service intake and Owner-bound ledger."]]
[270,271,["### LV02 · local preparation · NOT-RUN"]]
[266,267,["### LV01 · local preparation · NOT-RUN"]]
[260,261,["LV04 request body is the immutable UTF-8 serialized object `{order:O,lifecycle:LIFE,admission_hash:ADMISSION,request_key:K_PRODUCE,connector:CONNECTOR,repository_id:REPO_ID,api_origin:SOURCE_ORIGIN,operation:{action:\"produce\",task_sha256:TASK_SHA,image:IMG,grant:ModelGrant}}`. POST /api/product/execution, application/json ≤8192 bytes, original Owner Bearer and X-Foundry-Service from private local references. Create R/produce.json privately with exclusive permissions; pin its exact bytes/digest before allocating. The HTTP client consumes those same bytes once. Keep the original privately for independent comparison; export its digest and allowlisted identifiers only. Independently compute J = \"w3-\" + hex SHA256(serde_json::to_vec of the serde_json::Value array [\"isolated-produce-v2\",TaskReceipt,IMG,K_PRODUCE,ModelGrant] in the pinned build). Compare decision.json bytes/hash at the actual operation. Engine triple (O,1,1), activation 1/generation 0, claim epoch and fence are separate operands. No operator-specified worker, lease or fence. DIS:20–95,138–265."]]
[248,249,["# LV03 after A1, issued configuration and observer readiness"]]
[222,223,["In the register, b4 expands to `python3 -I scripts/b4/lane.py \"$R/manifest.json\"` followed by the single verb. The row specifies its ordered child argv or in-process operation. `V(ID,verb)` means `python3 -I scripts/b4/observe.py \"$R/manifest.json\" verify ID verb`. All stimuli use the corresponding before/after calls from G4. A phase qualifier such as human-decision.grant is one argument. For the pre-dispatch barrier call arm with the corresponding row/verb for LV04, LV05, LV06 and LV08 in LV03; use the same campaign observer for the rest. No verify command can initiate a missing stimulus. Use authenticated local HTTP in-process, pinned loopback BIND, proxy disabled, bounded body, single request, explicit timeout, redirects/retries disabled. The exact HTTP method/path/body and credential **reference** below are part of the selector, never product CLI flags."]]
[194,218,[]]
[188,190,["2. Durable external ticket keyed by packet digest + allocation index + O + grant ID + frozen POST digest. Serialize allocation with per-batch uniqueness (index, order, grant and request), enforce M across crashes/concurrency, fsync file/transaction and directory before arming. Ticket states are allocated, issued, dispatch-started, terminal or unknown. A partially allocated, issued, unknown or terminal index remains consumed. Each named transition requires the prior state and the original packet/request identity, with no reset path. Only a CAS from issued to dispatch-started on that exact ticket permits LV04 to hand bytes to its client; fsync before handoff, disable redirects, retries, refresh, alternate origins and recovery sends. Crash between CAS and send conservatively consumes allocation.","3. On LV04 witness server's consumed (O,1,1) before launcher entry, then candidate-bound paid Unix-connect entry after reserve commit and before connect/write. Via separate mode=ro query_only transaction confirm grant/budget/claim/one open uncertain attempt while execution is paused. Release only after receipt. At broker decode observe exactly one accepted frame per four-key tuple, then committed possible_dispatch visible to a custodian reader, barrier before POST, separate actual POST entry, status/contact history, usage/cost, audit actual, reply write, controller frame acceptance, committed settlement, subsequent delivery write, ACK and committed delivery bit. Use W2-pinned executable/symbol offsets and reviewed read-only allowlisted callbacks around unchanged broker code. No headers, raw TLS/body, private locals or prompts."]]
[183,184,["Under E/<ID>/ keep the row's named files plus commands.jsonl (effective public argv, executable/source, tool version, input identities, exit/signal/HTTP status), events.jsonl and verdict.json (actual operands, expected predicate, status and reason, S/T/A or explicit unavailable). For each individual command, output file and event record UTC start/end, boot ID and host monotonic ns before/after, observer identity, source PID/start identity or DB identity, byte count and SHA-256 of allowlisted bytes at close. Record file stat/mtime separately. Record application collected_at, receipt/event sequence/hash, claim lease and response/ACK times at origin. Do not assign export time to an earlier event. Retain raw evaluation/retro bodies and human receipt byte pairs only at named private paths. No blanket network, process, environment or database dumps."]]
[143,180,["**W2 rehearsal selector.** `b4 rehearse` accepts only a fixture manifest with synthetic credentials, distinct root/DB/bind/socket namespace and a controlled upstream with real egress excluded. Run the same host executable, launcher, selected none/0 inspector and unchanged broker. Select in order synthetic success, pre-reserve denial, missing/mixed/over-cap usage, malformed reply, late/lost reply, settled-undelivered, terminal uncertain, duplicate/concurrent allocation, restart after CAS, fixture human decision, scoped denials and byte replay. For each compare the relevant row's positive/refusal, timing and money predicates. This selector cannot arm a production key, issue a real allocation or qualify a B4 live row."]]
[118,119,["At W3 show representative turn counts/token ranges and documented source/time/cache assumptions, expected invoice range at dated prices and expected ledger range at rounded rates, alongside H, N×H, G, U, C and batch exposure in both whole µUSD and USD (divide by 1,000,000). Validate exact model/version, currency, quoted units and validity through expiry. Each integer rate = ceil(peak USD per pricing unit × 1,000,000 / tokens per unit), with exact rational arithmetic, maximum cache-miss input and all billable output/reasoning. Prove tools, cache, fees and every billable unit covered. No compatibility request. N=1 may preclude a tool continuation although the admitted grammar requires max_model_calls=2. The owner's positive batch order count M must cover exactly the authorized named allocations. Compute M×C for homogeneous limits (sum named ceilings for explicit individual allocations). No implicit second order."]]
[114,115,["Proposed acquisition, in a private empty E/DQ05/package working directory on the approved acquisition host: `apt-get download minisign`, match downloaded package name/version/architecture/size and SHA-256 to the Packages entry reached through independently trusted distribution signature (InRelease or Release + Release.gpg, verify digest of Packages). Compute the package digest with `sha256sum \"$VERIFIED_DEB\"` and compare to the unique authenticated package entry. Pin the exact acquired version, refuse ambiguity/stale index, verify runtime dependencies by the same chain. `dpkg-deb -x \"$VERIFIED_DEB\" \"$E/DQ05/tool\"`, then MINISIGN=$E/DQ05/tool/usr/bin/minisign. Record binary digest/version and offline controls. No root install. The proposed acquisition, signature verification and any release transfer are later actions."]]
[104,105,["**Non-money annex, carried in the same W3 packet.** W2 inventories public material and records availability/unknown for every edge. Owner-only evidence or approval gets an explicit field. Absence may leave Q blocked under the chosen L→Q sequence; unresolved money, usage or observer prerequisites prevent issuance."]]
[102,103,["| A1 affirmative decision, authenticated actor, UTC, anchor, exact accepted packet and annex digest | | D:3 records batch scope |"]]
[81,82,["One consolidated W3 reply binds **every** field below. Each empty owner-value cell is intentional. References identify precedents only. Show the full proposed operands in a separate dated attachment after certification. A blank, ambiguous, expired or amended packet blocks issuance. Neither A0 nor silence completes a cell. Anchor the single affirmative W3 reply in the authenticated owner channel with the exact packet digest and UTC. Pin the authorized actor independently of the submitted record. The parent and custodian retain the accepted packet bytes and authenticated decision reference separately from the CLI session. The bridge must verify that decision against its trusted registry, hash the same proposal bytes and compare its signed six operator fields to TERMS before calling the method. A caller-provided “approved” flag, path, unbound signature or matching digest without owner authentication is insufficient."]]
[47,75,[]]
[41,45,["| campaign | campaign ID, fixture/real enum, design and controller commits, contract/register/review digests, F/PROVISION and wrapper build/source hashes, acquisition or build receipt IDs, host/boot/clock ID, R,E,DB=R/product.sqlite,BIND, private artifact/session/claim roots. |","| identity | I,D_ID,CONNECTOR,S,REPO_ID,SOURCE_ORIGIN, normalized organization/provider, RK=framed repository identity SHA, generation, source/instance revisions, bootstrap manifest path, original Owner actor, HS role/scopes, SID, service/credential revisions, LEASE/SERVICE_EXPIRY/OBSERVED RFC3339 UTC. OWNER_SESSION, SERVICE_FILE, HS, decision token and TERMS are private path references. |","| admission | O ≤128 ASCII alnum/._-, positive LIFE, unique ISSUE locator, K_CONFIG/K_SERVICE/K_QUERY/K_PACK/K_SELECT/K_TASK/K_PRODUCE/K_HUMAN distinct operation-specific strings, TASK_REPO/QUAL_PACK, base/tree/lock/member pins, PACK, IMG, canonical task SHA, snapshot SHA, acknowledged admission hash/seq, task receipt bytes/hash, approval and selection revisions. Receipt-derived operands bind only after actual readback. Use the original admitted scope throughout. |","| issuance | Signed A1 packet/actor/time/anchor and non-money annex digest, grant + operator record hashes, now/valid-through, price/usage/counter proof references, allocation index and cap, approved grant ID/order mapping, request digest, exact path and disclosure, private supervisor handoff and audit reference. Pre-issuance blank owner fields render this section unarmable. The W3 handoff can stage an owner-approved secret reference in the waiting supervisor. Only W4 may enable forwarding after durable allocation, terms and barriers. |","| observation | Clock origin, candidate executable/symbol mapping, barrier and verifier hashes, phase/counter event schema below, evidence path allowlist, owned bind and process handles, release source inventory. Dynamic J, receipt/claim/fence/lease, runtime socket/IDs, result fields, grant ID for human approval and output paths are joined from their actual issuing boundaries. |"]]
[37,38,["**Manifest and template types.** UTF-8 JSON objects with unique keys, fixed schemas, exact integers, no defaults for absent owner fields. Use lowercase hex (Git object ID 40, SHA-256 64, image ID sha256: + 64). All path operands below are anchored, allowlisted absolute paths with ownership checks. Distinguish private file **references** from materialized secrets. R/manifest.json is nonsecret, versioned, bound to its own externally recorded SHA and has these closed sections. Freeze concrete values/argv/thresholds and their hashes before their first stimulus. Pin the reviewed manifest bytes on opening the lane. Later receipts, owner decision and claim observations are separate digest-linked records. Resolve an unbound operand only from its named predecessor. Never rewrite a pinned input to incorporate an observed result."]]
[30,35,["| G1 · bounded adapter | `\"$PROVISION\" --root \"$R\" --db \"$DB\" --session-file \"$OWNER_SESSION\" --record \"$TERMS\"`. PROVISION is the separately hash-pinned example executable built from crates/foundry/examples/b4-provision.rs. The issue selector delegates this internal provision step only for the caller holding the newly allocated ticket. The example exposes only these arguments. It verifies A1's authenticated, digest-bound packet through its pinned private manifest/registry, matches I/D_ID/O/LIFE/U/max_attempts and the exact original task actor, enforces B3 profile/root and opens **existing only** via ProductStore::open_b3(R,DB,ProductConfig{installation_id:I,database_id:D_ID}). Read a bounded private regular session with the CLI trim of trailing CR/LF, check owner/mode and 64 hex bearer, hash its ASCII bytes to lowercase SHA-256 hex *inside* the example. Call provision_b3_order(&session_digest,&record). The immediate transaction resolves the live session, requires role owner and current AuthorizeTask on O and matching lifecycle, compares persisted raw terms, inserts at most one actor-bound immutable receipt. Exact method replay is idempotent. A used allocation cannot invoke the issuer again. Reject invalid session, stale/revoked scope, foreign owner/order/store, changed raw U even with equal C, duplicate/unknown fields and max_attempts≠1. No SQL writer, user-supplied produce limits or service substitute. B:646–779, SR:561–575, M:669–736. |","| G2 · bounded selector of existing surfaces | `python3 -I scripts/b4/lane.py \"$R/manifest.json\" SELECTOR` (abbreviated `b4 SELECTOR`). Closed verb list consists of the row verbs below and rehearsal-only `rehearse`. It recomputes the typed task digest, calls product-task, privately constructs the authorized ModelGrant and performs the single original-owner + service execution POST. There is no paid product-grant command. Actual product-grant is exclusively the later human capability. |","| G3 · bounded custodian adapter | `python3 -I scripts/b4/custody.py arm --packet \"$PACKET_DIGEST\" --key-store \"$KEY_STORE\"` at the owner's private terminal. The selected format-specific parser uses an owned regular private file or concealed input, rejects symlink, duplicate/unknown fields, wrong owner/mode/format, uses no shell sourcing, tracing, echoes, copied key or argv secret. Hold handoff private until issued. Frozen supervisor actions `python3 -I scripts/b4/custody.py ACTION --packet \"$PACKET_DIGEST\"`, ACTION = validate, issue, export-accounting or verify-offline. validate/rehearse use non-forwarding inputs. issue starts the issued broker child with argv `/usr/bin/python3 -I deploy/broker.py \"$CONFIG\"` under pinned working tree and allowlisted instrumentation. Source, policy equality, origin restriction, counter, accounting wrapper, clock and parser certificates are separately qualified. No socket override, discovery or canary. Only if absent under verified trusted parent, include `sudo install -d -m 0755 -o cosmo -g cosmo /run/foundry/providers` in A1. Otherwise record suitable directory or blocker. Fail on occupied socket, symlink or foreign owner. |","| G4 · bounded observer and batch allocator | `python3 -I scripts/b4/observe.py \"$R/manifest.json\" ACTION ID STIMULUS`, where ACTION is arm, before, after or verify, ID is the exact row ID, STIMULUS the row's fixed verb or indexed phase/action described below. arm registers the ordered barriers below with the owned launch supervisor and attaches at process birth; before/after snapshot one named stimulus, verify consumes retained samples only. Custodian serializes the ticket CAS outside product. No mutable financial mirror or provider DB access by the reader. |","| G5 · existing HTTP/CLI surfaces through a bounded reader | Lane performs the two exact authenticated GETs below, records raw bodies before parsing, and brackets product-producer status and the human CLI. Only the owner can authorize the human operation. |"]]
[26,27,["These are proposed W2 interfaces. Each displayed command is an argv template. Quoted placeholders each supply one typed argument. Redirections designate an already confined input or a new private output descriptor. Use no shell evaluation. A selector with no external command performs the specified local typed reads/comparisons in its process. Keep an allowlisted argv/exit/timing record for every child. Separate unarmed templates from rendered, privately issued inputs."]]
[22,23,["The W2 server build is exactly `FOUNDRY_SOURCE_COMMIT=b284442d52fa68d12ec6a4a5f3cfe7144480deba cargo build --locked --offline -j 1 -p foundry --features product-pack-pins --bin foundry` in a pristine baseline tree, private CARGO_TARGET_DIR. The example uses a separate W2 tree/target and `cargo build --locked --offline -j 1 -p foundry --features product-pack-pins --example b4-provision`. Pin both build manifests independently. Set FOUNDRY_PRODUCT_PROFILE=b3, FOUNDRY_B3_ROOT=R, FOUNDRY_INSTALLATION_ID=I, FOUNDRY_DATABASE_ID=D_ID, FOUNDRY_REPO_PATH=TASK_REPO, FOUNDRY_REVIEW_PACK=absolute approved pack directory, FOUNDRY_PRODUCT_REVIEW_SOURCE=S, FOUNDRY_W3_IMAGE=IMG, FOUNDRY_SOURCE_COMMIT=baseline and FOUNDRY_PRODUCT_{ARTIFACT,SESSION,CLAIM}_ROOT to distinct private subdirectories of R. Leave FOUNDRY_REVIEW_PACK_REGISTRY, FOUNDRY_DIE_BINARY, W32_FIXTURE_BROKER and B3_W5_OWNED_PROVIDER_DIR absent on the real lane. Default launch ceiling 480 s, reserve 120 s for downstream phases, paid stage ≤360 s, subtract 180 s for Cargo/commit, require ≥65 s transport after bounding by grant expiry. See ISO:26–85,307–380, M:691–795,2290–2369 and deploy/{compose.yaml,launcher.py,worker.py,die.py,model-client.py}."]]
[20,21,["R and E are new, absolute, canonical 0700 directories owned by the deployment identity. Store, receipts and evidence files are 0600, with exclusive creation, regular single-link files and checked ancestors. Allocate separate roots, bind, database IDs, registry namespace and sockets for rehearsal and real use. Protect originals against aliasing via symlink, hard link, inherited descriptor, mount or environment. Exclude the entire W23 deployment, historical PID 1887128 and 127.0.0.1:17723 from target selection, stop, recovery and cleanup. Choose and freeze a new available loopback bind before A1. Separate the private operator/credential working area from E. Evidence inventories take explicit nonsecret paths only. Verify directory entries, file modes and UID with no-follow metadata, and exclude sensitive paths from all digests. A mode/owner/path attestation is sufficient for secret resources. Never hash, print, glob or inventory their contents. Paths for token files and secret-bearing configuration are not E outputs."]]
[17,18,["| Custodian | Owns one-use key handoff, supervisor, validated config, counter executable, private audit DB and batch tickets. Only broker child gets FOUNDRY_PROVIDER_KEY. Only broker contacts one certified HTTPS host/path. | Parent receives allowlisted policy comparison/attestation and accounting exports. Owner, product, child and observer get no custodian secrets through this interface. Same-UID host exclusivity is outside the proof. |"]]
[11,13,["| Parent on B4 host | Runs one pristine B3 executable F for CLI/serve, its compiled-in profile.py and launcher.py, one B4 installation and local loopback listener. Writes only owned working resources. | Source tree, lock, features, toolchain, F path/hash/dev/inode and actual owned exec identity. Serve PID plus process start identity and bind must join the execution receipt. |","| Service | Owner provisions one enabled SID for S with exactly intake_read, admit_delivery, ack_delivery, drive_review. Private service file and current credential revision. | Authenticate connector + API origin + stable repository ID, verify service revision, grants and lease at each use. Live owner authority and service lease/expiry must cover finalization and decision. |"]]
[4,5,["D means docs/design/b4-live-release-qualification.md. Use the source aliases at D:7 (in particular W1 and W5 mean the **B3** contract and implementation report). Plan means .hermes/plans/b4-execution-plan.md, including 106–115. Resolve product and historical citations at the executable baseline. The normative input identities, exact canonical task bytes, four-key comparator and W5 evidence levels are in [the W1 source review](w1/source-review.md). Before any fixture or live stimulus verify the SHA-256 and Git blob IDs of this contract, register and review against the separate W1 manifest. A dated, independently reviewed amendment must state old/new text, rationale, authority, invalidated observations and affected rows. Preserve originals. A price, scope, disclosure, expiry or allocation change requires renewed explicit issuance authority."]]
[2,3,["**Freeze at design HEAD 1b2ff610cb1dd428ef8b0f2051dcbd248d00fa76, branch w3-integration.** The executable baseline is its parent b284442d52fa68d12ec6a4a5f3cfe7144480deba. Discord 1580236605610921985 (“권고대로 a b”) selects a real order on B3 followed by local deployment qualification. In register.tsv the level encodes the execution wave and observation class. Evidence paths expand relative to the private E. The 21 entries carry NOT-RUN because W1 defines stimuli and no B4 specimen exists here. A0 authorizes the sequence. A1 binds a single owner packet before issuance, A2 is the owner's post-result product decision, and A3 is the separate local release disposition. This freeze conveys zero issuance, financial, publication or push authority."]]
````

`docs/acceptance/b4/register.tsv`

````jsonl
[1,22,["LV01\tW2-local-preparation\tNOT-RUN\t$E/LV01/store.json\tFresh private v5/1/1 store and scoped service reopen with the same identity and empty paid tables","LV02\tW2-local-preparation\tNOT-RUN\t$E/LV02/admission.json\tFirst acknowledged snapshot and owner receipt match the frozen crate, task and selected pack","LV03\tW4-issuance-live-decision\tNOT-RUN\t$E/LV03/issuance.json\tAccepted packet, certified bounds and exclusive allocation precede guarded provisioning and zero-contact issuance","LV04\tW4-issuance-live-decision\tNOT-RUN\t$E/LV04/execution.json\tOne dispatch CAS and one owner/service POST bind one consumed engine triple to the owned collected result","LV05\tW4-issuance-live-decision\tNOT-RUN\t$E/LV05/before-frame.jsonl\tEach committed uncertain reservation precedes its frame and each possible-dispatch commit precedes its POST","LV06\tW4-issuance-live-decision\tNOT-RUN\t$E/LV06/settlement.jsonl\tEach validated usage pair and four-key reply settle exactly once with separately witnessed ACK and delivery","LV07\tW4-issuance-live-decision\tNOT-RUN\t$E/LV07/reopen.json\tFresh status CLI and independent accounting read reproduce J, raw U, C, S, T and available C-S-T","LV08\tW4-issuance-live-decision\tNOT-RUN\t$E/LV08/collection.json\tFour owned phases bind the exact patch to atomic collection and one immutable evaluation","LV09\tW4-issuance-live-decision\tNOT-RUN\t$E/LV09/evaluation.before.json\tScoped pending evaluation and pre-decision cohort join; each 401 and opaque 404 has zero transport delta","LV10\tW4-issuance-live-decision\tNOT-RUN\t$E/LV10/approval.receipt\tOwner terminal decision yields one consumed grant and an exact stored-receipt-plus-LF byte match","LV11\tW4-issuance-live-decision\tNOT-RUN\t$E/LV11/retro.after.json\tScoped pre/post cohort ratios, canonical input digests and actual money agree under one frozen window","LV12\tW4-issuance-live-decision\tNOT-RUN\t$E/LV12/comparisons.json\tIsolated restart and individual receipt/GET replays give identical raw bytes and zero new effects","LV13\tW4-historical-comparison\tNOT-RUN\t$E/LV13/historical.json\tFive historical four-key joins yield 12498 known microUSD, zero held and four deliveries","DQ01\tW5-deployment\tNOT-RUN\t$E/DQ01/identity.json\tCurrent full image ID, ordered layers and OCI mapping match the sealed archive","DQ02\tW5-deployment\tNOT-RUN\t$E/DQ02/binaries.sha256\tFour regular payloads match their seals in one owned container observed created throughout","DQ03\tW5-deployment\tNOT-RUN\t$E/DQ03/build-identity.json\tExecuted host controller identity at dispatch matches the clean B3 build and reopened executable","DQ04\tW5-deployment\tNOT-RUN\t$E/DQ04/release-chain.json\tOriginal exact-filename checksum, custody and retained/staged/installed/image bytes agree","DQ05\tW5-deployment\tNOT-RUN\t$E/DQ05/provenance.json\tAuthenticated verifier and independently trusted publisher validate exact signed bytes and reject alteration","DQ06\tW5-deployment\tNOT-RUN\t$E/DQ06/contract.json\tApproved policy projection, endpoint, counter, parser and dispatch metadata match offline controls and live frames","DQ07\tW5-deployment\tNOT-RUN\t$E/DQ07/compare.json\tBoth renders match the actual producer stage socket, child identity, effective argv and isolation settings","DQ08\tW5-limitations\tNOT-RUN\t$E/DQ08/limitations.json\tSingle-UID, historical audit mode and absent historical decision bindings retain their exact scope"]]
````

`docs/acceptance/b4/w1/source-review.md`

````jsonl
[121,141,[]]
[115,116,["| LV10 | Owner terminal action after scoped read; observe consumed grant, completion/receipt and post-decision projection before replay. |"]]
[110,112,["| LV05 | Independent committed H/NULL read before controller Unix connect/frame; custodian commit acknowledgment before POST. One chain per request. |","| LV06 | Confirmed contact/time, units, reply IDs and CAS recorded before delivery; independently witness bridge write, ACK and delivery transition. |"]]
[107,109,["| LV02 | Compare original acknowledged snapshot, verified input bytes and task receipt while no model grant exists; seal before owner proposal. |","| LV03 | Original A1, certified caps/clock, ticket journal, empty scoped sets, executable and barrier acknowledgments persisted before release to execute. |"]]
````

`docs/acceptance/b4/w1/manifest.tsv` (original bytes)

````tsv
sha256	git_blob_sha1	bytes	lines	repository_path
e34b6082713ea67f5304a8b66aa6c23410b0ab31ad9f45f4dc752ce97388fcf0	8d6cf06e8c9dccdb240f2a7ec669c2c49e338bc8	79324	333	docs/acceptance/b4/w1-contract.md
6d507d4211bcb85c74390fe060674faa33cd5b1fac33960b11291fb9806495dd	0def366bea41b40a60b6d07321c6b898cbeae452	3360	22	docs/acceptance/b4/register.tsv
2e8afc36303af5d2303ff2ee02a22bf16d9f10b3ae44da09983763bd9d2b73f2	b74f0f1af558e11de4c2a56625e8387590e7755c	19506	121	docs/acceptance/b4/w1/source-review.md
````

</details>

## Round 2 · 2026-12-10

Scope authority for each entry is Discord 1580236605610921985 under the standing round-2 parent decisions. Old C lines refer to the 423-line round-1 candidate. New references use the file aliases above. This correction invalidates no observations: all 21 rows remain NOT-RUN. Independent freeze adjudication is pending.

| ID | Old text | Closing text and new locations | Rationale, affected rows and authority |
|---|---|---|---|
| M1 | C:74 “revokes the provider release gate” | C:74 “Once closed every as-yet-unreleased handoff is refused” C:66,74,201,210,447–448; R:149. | LV03–06. A single custody arbiter holds the ticket lock across admission and resume. The two race orders distinguish a zero handoff from a consumed triple/full H and an admitted fragment from an unreleased one. Parent M1. |
| M2 | C:64 “one-shot acknowledgement of this child, fd and ticket-prefix hash” | C:434 “Count exactly one such method transaction.” C:64,66,197,277,403,427–446; R:150–151. | LV03–04, LV12. Count exec, method-path write transaction, durable CAS, client handoff and F acceptance independently. Check the actual child sender and inherited description. Linux F_GETLK returns −1 on an OFD conflict. Retain the requested owner-PID check on a disjoint process-lock witness byte and independently compare open descriptions via KCMP_FILE. Count the B3 open-time validation transaction outside the method interval. These two source-required qualifications preserve the parent's identity and single-use predicates. Parent M2. |
| M3 | C:215 “successful return of lock downgrade/release” | C:215 “**successful return** of `F_UNLCK` covering PENDING and RESERVED” C:208–210,215,297; R:152–153. | LV05–06, LV08. At connect entry only a destination candidate exists. Validate the connected TLS peer before application writes. The DELETE journal's shared-range downgrade precedes the reader-admitting unlock; hold competing writers while each independent reader observes the required state. Parent M3. |
| M4 | C:162 “reopen within the original deadline” | C:162 “The observation window confers zero forwarding time.” C:160,162,172–177,438–448,459; R:154. | W2 matrix, LV03–06. Pin each reconciliation deadline before injection. Cut before the reserve method, after genuine response for the malformed return, and separately at the wrong-peer gate. Read the two handoff counts at every crash cut. Parent M4. |
| M5 | C:38 “Pin the reviewed manifest bytes on opening the lane.” | C:31 “Require exactly 64 ASCII hex characters or refuse before hashing.” C:31–34,38,54,62,70,176,223,269,273; R:155. | LV01–04 and all indexed operations. Restore bounded preimage validation, version and independent PM checkpoint before LV01. Bind INDEX to the selected entry, root, receipt and allocated ticket. Version/index refusal and malformed synthetic bytes are separate controls. Only the campaign lock and M check authorize allocation. Parent M5. |
| S1 | C:217 “interactive login/logind attribution” | C:457 “A postrun PID, ordinary TTY or supervisor log earns zero temporal credit.” C:197,213–217,307,450–457; R:156. | LV04, LV06, LV08, LV10. Enumerate bridge-write/ACK, daemon phase/birth and private-login alternatives by edge. Require timely independent proof, failure discrimination and loss accounting; preserve every uncovered dependency. Parent S1. |
| S2 | C:201 “two monotonic seconds from the syscall stop” | C:201 “No ceiling raises a product or broker deadline.” C:45,186,201,217; R:157. | LV03–08. Qualify and precommit each ACK ceiling under unchanged aggregate assurance budgets. Loss disarms immediately. Parent S2. |
| S3 | C:307 “exact displayed canonical cost-snapshot bytes” | C:307 “no spaces, BOM, LF, terminator or length prefix.” C:115,307; A:64; R:158. | LV10–12, DQ05. Define reproducible cost bytes from independently read EV fields before display, with a separate receipt and intent digest. Correct the earlier verifier reference from C:114 to C:115. Parent S3. |
| S4 | C:46 “Absolute path/identity required for each comparison.” | C:46 “Keep each dependency in the single W3 annex.” C:46,105–115,381; R:159. | LV01–03, DQ04–05. An explicit unavailable Q-only pin maintains a specific dependency and blocks its comparison. All mandatory Track L pins continue to gate issuance. Parent S4. |

R:163–166 records the renewed LV03, LV05, LV06 and LV10 falsifiability check. A mismatched count, chronology, amount or attribution remains disqualifying. W2 host access, offsets, scalar and stream coverage, aggregate latency and actual fixture behavior remain to be demonstrated.

<details>
<summary>Round-2 preimages and previous manifest</summary>

Apply these zero-based half-open reverse edits in descending order with final LF to reconstruct the inputs to this correction. R truncates to its original 141 lines. For A, retain its first 179 lines and restore `C:114 pins` in line 64. D did not change in round 2. The resulting files must match the five previous manifest entries below before applying the older reverse edits.

`docs/acceptance/b4/w1-contract.md`

````jsonl
[423,459,[]]
[402,403,["| LV03 | Issued exactly once; gate unready/expired/refused; allocated but unissued or partially provisioned/armed; replay/conflict | Reopen registry and store without enabling delivery. Compare grant absence and unique terms receipt with pre-POST count. |"]]
[306,307,["**A2 attribution.** Before displaying the scoped result, an independent login witness records controlling TTY, logind session identity, login UID, selector start UTC, process birth identity and lineage from the authenticated interactive login into the owner-invoked human-decision selector. Require a controlling terminal belonging to that login throughout the decision. Custody displays operation operands, actual result commit, tuple, patch, immutable cost snapshot and human-authored INTENT. Pin exact displayed canonical cost-snapshot bytes and exact UTF-8 INTENT bytes (no display framing), digests and start nonce with the login witness. After a chosen approval, obtain a contemporaneous affirmative attestation from the designated deployment-owner account in the authenticated owner channel, carrying the same nonce/login-run reference, product operation ID, SHA-256 of stored unframed receipt bytes (CLI file also verified with LF), tuple digest, result commit, cost-snapshot digest and INTENT digest. Record channel/message ID/UTC/account in LV10/owner-anchor.json and login witness in LV10/login.json. Independent reader verifies the original message/account against the operation and witnessed display before closing the A2 interval. A terminal alone, a product bearer, or a later endorsement cannot prove personal decision. Absence of either witness leaves human attribution BLOCKED and preserves actual product state, including a completed operation if observed. Decline or absence of a decision stays pending_human. Never issue another decision to obtain evidence."]]
[296,297,["`b4 verify-collection` = V(LV08,verify-collection). Evidence **LV08/collection.json**, LV08/phases.jsonl, LV08/collected.patch, LV08/commit-boundaries.jsonl. Validate all four owned phase receipts/process windows and zero additional paid traffic after producer stage. Require direct-parent detached result, exactly one new 100644 TASK.md, 37 bytes with one LF, full 221-byte patch and both digests in source review. Match produced/checked/collected/inspected result head, actual inspected commit, none/0 inspector, independent finalization result/binding/tuple. On opposite sides of the collection transaction's CC:794 commit at the pinned DB lock boundaries below, observe sealed/no evaluation then collected/exactly one immutable DDL:27–54 row, matching event time/sequence/hash, verified task/base/pack, O/J/triple, patch length/SHA and call/delivery/known/held/uncertain snapshot n/n/S/0/0. Validate copy after reopen against those live observations. Uncollected uncertain has no evaluation, partial/mismatched patch/phase/finalizer or evaluation is reported. A postrun pair cannot prove atomic visibility. Paid unusable/orphaned output preserves liability. Layer: four owned runtimes, Git objects, collection transaction and finalizer."]]
[276,277,["`b4 issue` verifies PD/PM and the separate W3 acceptance, G3 validate and the LV03 preflight below. Custody renders, compares and pins the authorized POST and matching broker policy before allocation. The winning caller allocates, CASes to provisioning and passes the inherited ticket to G1. Require one guarded terms receipt. After readback and ready barriers, issue the ticket, start the traced serve and owned broker with forwarding gated closed until LV04. V(LV03,issue) checks **LV03/issuance.json**, LV03/ticket.json, LV03/observer-ready.json and LV03/custody.json against independent records. Require unexpired typed A1 fields/certificates, H/N/C/M bounds, lease headroom, current store/pack/task/image, pinned executable on owned bind and broker/socket identity. Read back zero budgets/runs/stops/model grants/attempts/contacts for this order/grant. Grant installation is inside LV04. Report prior batch totals separately. Reopen the issued ticket inspection-only. Offline stale digest/actor/session, changed raw terms, injected limits, duplicate/concurrent allocation, crash, wrong namespace or expired cert must deny. A partial issue consumes its index. Close on any mismatch/unknown before POST and retain actual state. Layer: authenticated acceptance, campaign registry, B3 method, independent store and observer."]]
[272,273,["`b4 admit-local` expands to the LV02 argv plus V(LV02,admit-local). Evidence **LV02/admission.json**, LV02/task.canonical.json, LV02/input-pins.json. Verify only the review's Git pack/member list, review-pack bytes and canonical example are selectable. Require first acknowledged snapshot, exact pack approval/selection 1/1, enabled source, actor, I/D_ID, O/LIFE, RK, SHA/seq of admission and original receipt in a fresh reader. Copy original issue-create.json bytes for this example into new local input. Preserve distinction among issue locator, payload SHA, typed task SHA, admission event hash and serialized receipt SHA. Complete the LV02 preflight below. Stage pinned serve argv. Seal receipt and input comparison before A1. Wrong base/check/path/pack/digest or changed first delivery rejects in fixture; actual reopen must match bytes, all paid and run counts zero. Partial intake/selection remains visible. Block packet on mismatch. Layer: local Git objects, pack parser, service intake and Owner-bound ledger."]]
[268,269,["`b4 prepare-store` expands to the LV01 argv above then V(LV01,prepare-store). Evidence **LV01/store.json**. Before bootstrap attest R/E, parent dirs, absent DB/side paths and zero prior ticket/transport; bootstrap once. Require same verified identity on separate existing-only scope/service CLI reopen, active grants for S, versions 5/1/1, four B3 tables (budget/runs/stops/evaluations), 12 guards plus operator index/trigger, no paid grants, attempts, budgets, runs, stops or evaluations. Check actual scopes, SID revision/credential revision 1/1, lease and expiry. Query must yield exactly the requested SID. Wrong-ID/profile/symlink/old or partial store must refuse on disposable fixture without changes. Existing original owner controls HS. Lost credential output is a partial service issuance. Refusal, mismatch or alias blocks progression; prove zero paid effects independently. Layer: host product CLI, filesystem and committed v5 catalog."]]
[222,223,["In the register, b4 expands to `python3 -I scripts/b4/lane.py \"$PREP_MANIFEST\"` followed by the single verb. The row specifies its ordered child argv or in-process operation. `V(ID,verb)` means `python3 -I scripts/b4/observe.py \"$PREP_MANIFEST\" verify ID verb`. All stimuli use the corresponding before/after calls from G4. A phase qualifier such as human-decision.grant is one argument. Arm the serve/broker birth and preflight observers before starting either process. For the pre-dispatch barrier call arm with the corresponding row/verb for LV04, LV05, LV06 and LV08 in LV03; use the same campaign observer for the rest. No verify command can initiate a missing stimulus. Custody alone runs all authenticated argv below as private children and authenticated local HTTP in its own process, pinned loopback BIND, proxy disabled, bounded body, single request, explicit timeout, redirects/retries disabled. The exact HTTP method/path/body and credential **reference** below are part of the selector, never product CLI flags."]]
[216,217,["W3's host inventory requires owned-child process control including fail-closed tracing at birth, fork/clone/exec follow, syscall stops and fd identity, scoped independent kernel event delivery/loss accounting, pinned Python/Rust scalar readers, enforcement on supervisor exit, namespace/cgroup and owned daemon pre-start access compatible with disabled dumpability, scoped Docker inspect/events and socket ownership, counter and interpreter build identities, protected independent storage/ACK channel, short SQLite readers in both product and custody domains, interactive login/logind attribution and a trusted synchronized UTC/monotonic clock with measured headroom. Demonstrate dropped/late/reordered events, loss of observer and death of tracer on the unchanged fixture lane. If any observation cannot be stopped, sampled independently and released in time without changing the real lane, issuance remains BLOCKED."]]
[214,215,["| LV08 collection commit bracket, sealed → collected | Pin writer TID and open DB dev/inode from the verified working root; follow its own rollback-journal descriptor through creation, sync and deletion by parent-directory/entry identity. Require the rehearsed SQLite DELETE journal/locking sequence (fcntl write locks on the DB fd, journal unlink/unlinkat, then fcntl lock downgrade/unlock). Identify the collection writer after the sealed commit and before the next mutation. A sync or journal unlink alone never earns post-commit credit. For the collection transaction stop at entry to the first pending/exclusive write-lock escalation on **that DB fd** before it excludes readers. After commit's journal removal, stop at successful return of lock downgrade/release on the same DB fd before any next writer. | Product reader first sees sealed + no evaluation, closes transaction and ACKs. Allow that one transaction to finish; keep competing writers out. New reader then sees collected event/sequence and exactly one matching immutable evaluation, closes and ACKs. Bind both to same transaction, artifact, O/J and observed journal lifecycle. CC:748–775 performs the mutations and CC:794 commits. A busy reader, spill/unidentifiable lock sequence, early unlock or missing post-stop blocks credit. Zero further sends; preserve earlier debits/holds. |"]]
[209,210,["| LV05/06 one provider request, contact/status | At connect entry inside the pinned HTTPS request path and at first application-data write/send syscall entry on the handler's unique TLS connection, validate current dispatch-started ticket, four-key join, authorized host/path and connected peer, live approval/deadline. Record connection identity, POST entry, byte counts/results, no bytes. TLS setup is tracked separately. | Independent reader identifies application write from pinned request/TLS call context, distinct from handshake and retries/partial writes within that one request. Serialize and durably consume one release per (ticket,four keys) before application write. Match the TLS peer through the unchanged hostname/chain-validating HTTPS client and the accepted origin, using peer/socket identity and public validation outcome only. Recheck at application-write entry and on any later write fragment that the same released request, ticket, peer and deadline remain valid, permit only that in-flight request; a second request or different destination is refused. One TLS connection/write alone cannot prove contact. For each committed broker status update, stop before next read/write or closure, sample contacted/status/history by key and kernel response-read progress (deploy/broker.py:114–127,409–423). Loss before CAS retains H and reports contact unknown unless independently witnessed. |"]]
[207,208,["| LV05 before connect entry on fixed AF_UNIX broker socket (LIS:155–183, MG:193–198) | Paid-listener TID of F, J, stage and socket identity, scoped claim/triple, four keys, reserved H, actual NULL, delivered=0 | Separate product transaction finds exactly one committed outstanding uncertain reservation, live lease and unchanged ticket. Capture before connect and match both ends' cookies/peer credentials at accept. Deny connect, hold H. |"]]
[200,201,["**Deadline and failure** apply to every listed stop: use the earliest of the applicable grant/price/usage/counter certificate, service/claim lease, stage, handler alarm, request deadline and two monotonic seconds from the syscall stop. The ACK and journal fsync must both arrive inside that intersection. Budget all remaining barriers against stage/handler time using W2 measurements before W3, compare UTC/monotonic mappings at each release and never extend a running deadline. Arm/before/after/verify are clients of this persistent handshake. Disconnect, expired ACK, sequence gap, duplicate, ring overrun, unknown fd/CID, missing fork/phase, unexpected syscall or two outstanding candidate tuples keeps the stop closed. Custody closes the broker, marks the ticket consumed/unknown and reconciles original rows. Before reserve require witnessed zero send/effects; after reserve retain full H until actual product CAS. After a CAS, every refusal means **zero further sends** and the already committed x persists per the settled rows of the failure table. Never turn a known debit into a hold. No read lock crosses a permitted write."]]
[196,197,["Before starting serve or the issued broker, custody starts a fail-closed supervisor and a separately controlled reader. The supervisor launches each as its own traced child from birth and follows fork, vfork, exec and clone, including every broker handler and the host paid listener **thread within serve** (LIS:208–213,247–268). It stops the identified thread at syscall entry/exit and holds competing owned users of the same socket or writer state. It never attaches to an existing deployment. Daemon-created container tasks are outside this fork tree. At created-only inspect, require the owned runtime's namespace/cgroup-scoped start rendezvous so the exact CID's worker, Die/bridge and stock descendants are covered from birth, including their non-dumpable execution. The tracer must not relax child hardening or change argv, helpers, credentials or image. Loss of supervision closes egress and terminates the traced owned senders. W2 must demonstrate the actual kill-on-tracer-exit and daemon-side stop behavior."]]
[183,184,["Under A_E/<ID>/ keep the row's named files plus commands.jsonl (effective public argv, executable/source, tool version, input identities, exit/signal/HTTP status), events.jsonl and verdict.json (actual operands, expected predicate, status and reason, S/T/A or explicit unavailable). Exclude credential inputs, outputs, their contents and authentication digests from every hashing, copying and logging rule, including CLI outputs, negative cases and manifests. Only no-follow file metadata is eligible. Internal session SHA-256 over the private ASCII bearer after trailing CR/LF trimming is solely an authentication operand. For each individual public command record, allowlisted nonsecret output file and event record UTC start/end, boot ID and host monotonic ns before/after, observer identity, source PID/start identity or DB identity, byte count and SHA-256 of allowlisted bytes at close. Record file stat/mtime separately. Record application collected_at, receipt/event sequence/hash, claim lease and response/ACK times at origin. Do not assign export time to an earlier event. Retain raw evaluation/retro bodies and human receipt byte pairs only at named private paths. No blanket network, process, environment or database dumps."]]
[176,177,["| crash cuts, fresh per edge/side | Kill the sole fixture holder immediately before and after each durable transition: registry claim, ticket creation/allocated, provisioning, method commit, provisioned outcome, issued, dispatch-started, HTTP handoff, terminal/unknown and close. Include torn ticket/registry checkpoint. Reopen both identities and try the old handoff. | Before claim no allocation; after claim index consumed. Compare receipt absent/present on its own commit. Previously claimed index inspection-only; close outstanding children. Before HTTP zero P/audit/transport. Cut after HTTP at the pre-reserve stop, then repeat after reserve and after POST using reserve-only and terminal-uncertain oracles. For terminal/close retain predecessor's exact counters. Restart adds zero calls, zero method invocations, zero contacts and zero debits. |"]]
[175,176,["| authority/competition, fresh each | Substitute registry or root, second current scoped Owner, different TERMS/POST with same ceiling, wrong inherited descriptor, or race two independent provisioners at allocated → provisioning. Race dispatch clients separately on an issued predecessor. On a multi-allocation synthetic fixture also substitute a new working root or amended packet after a consumed index, try an exhausted batch, and reopen/close between allocations. The registry must retain every prior entry and cumulative total. Refuse reuse with zero incremental effects. | Substitution/loser refused before method/send. Provisioning winner alone can create one terms receipt, P=0/0/0, zero audit/transport. Dispatch winner alone can enter dispatch-started; hold before first HTTP handoff to prove zero sends for loser. |"]]
[171,172,["| malformed-broker-envelope, fresh | After valid 200 and independent audit-x commit, fixture-only return fault delivers a fixed malformed outer envelope to F in place of the return on this owned Unix connection. Pin/identify the fault endpoint; forward the request once, discard returned bytes without retention. | F refuses decode/key match before CAS. P=0/H/0, audit=1/1/200/x, transport=1/1/0. Never credit this fault endpoint as a real peer. |"]]
[166,167,["| denied, fresh prepared | Stale actor, wrong scope or invalid terms before reserve. Separately stop the observer before the initial release, and substitute each preflight operand above before issue. | Refuse the dependent step; P=0/0/0, no audit entry or frame/POST/ACK. Keep any already-consumed ticket. |"]]
[161,162,["For every row write `E/rehearsal/<case>/<variant>/` containing identity.json, inject.json, before.json, after.json, product.json, audit.json, transport.jsonl and verdict.json. Persist baseline before the named injection, bracket exactly its one operation through the indicated refusal/commit/exit, then reopen within the original deadline and seal counters. Trace every normal predecessor with the same matrix of barriers. Use fixture units and rates to compute H and x independently. Deltas below are per affected request. P is product known/held/delivered; audit columns are possible/contact/status/actual; transport is accepted frames/provider POSTs/bridge ACKs. Zero means independently observed zero. Audit contact zero denotes zero observed contacts; preserve SQL NULL for a broker field still unset. Preserve native refusal and existing holds or debits. Every variant named in a cell is a separate case identity."]]
[159,160,["Each case runs in its own empty fixture R/DB/I/D_ID, synthetic allocation and new audit, except an expressly named predecessor in the same case. No live price, grant, batch slot, key store or provider is an input. Use production F by reopened hash, with the real embedded launcher and broker. Give only these owned processes a private mount namespace with an empty private /run/foundry/providers at its literal path (no symlink or socket override), and a network namespace with loopback only, no external routes/interfaces or external DNS. Resolve the fixture-only approved hostname locally to the controlled TLS upstream, with fixture-only authenticated trust and a synthetic key. Keep the container's production network-none profile and its sole stage-socket mount. Use an owned fixture daemon/runtime mapping for the stage-socket bind so its source dev/inode matches the controller's private namespace. Pin namespace IDs, mount/socket inodes on both sides, routes, DNS/trust configuration identities, peer/socket owners and actual upstream accept counters. Independent synthetic wrong-peer, foreign mount and external-route substitutions must refuse before release. W5's fixture-directory symlink cannot supply this proof. Missing confinement, birth tracing or timing under the production F blocks issuance."]]
[73,74,["`custody.py close --packet \"$PACKET_DIGEST\"` revokes the provider release gate at the end of the paid producer phase, and immediately on denial, completion, observer loss, deadline, failure or ambiguity, whichever comes first. Reject further accepts/releases. Stop the owned listening broker by its pinned birth handle. For each tracked fork, cancel before any unreleased send. A handler already released may only finish its in-flight response/journal within the pre-pinned remaining deadline, with further provider requests denied. Allow at most the earlier of the existing request deadline and five monotonic seconds from close. At that deadline stop and reap it by its pinned handle. Record all child exits, wait for every accepted fd and the listener socket to close, verify namespace/inode has no listening owner and confirm the owned pathname cannot accept (no frame or upstream probe). Only a verified stale owned socket entry is eligible for private cleanup. Close is an idempotent disarm/inspection operation on that allocation and cannot enable a listener. On missing confirmation keep closed/unknown and forbid re-arm. Reader and custody export-accounting remain active independently of the broker, reading the same audit inode, product DB, ticket, stopped-socket evidence and continuous kernel counters across reads, denials and restart. A closed child never restarts for accounting."]]
[69,70,["Reserve `A_E=E/allocations/<index>` for each named preparation candidate, including a single candidate. Creating an evidence directory never allocates a ticket. All bare LVxx/ and DQxx/ paths in row specifications resolve there, including all comparisons and verdicts. Commands use the trusted campaign manifest path for selection and the selected private working root for data. Each prepared identity has its own independent admission, task receipt and isolated I/D_ID cohort. Preserve the same E/W3 history even when R changes. Use E/batch/totals.jsonl for independent per-index and cumulative before/after snapshots, with the last registry/ticket prefix hashes. Serialize allocations and broker lifetimes. A prior broker's confirmed closure is a prerequisite to the next explicitly authorized allocation. The registry appends per-allocation transitions and running totals for allocations, triples, attempts, frames, releases, contacts, deliveries, known and held amounts. The independent totals file is its comparison operand."]]
[65,66,["After independent receipt/readiness checks custody CASes `provisioned → issued`. The same continuously held custody service retains exclusive ownership across the issue and execute selectors. On the sole `issued → dispatch-started` CAS rehash the retained open body, compare PD, terms, POST, mapping and current time/actor, fsync ticket and registry checkpoint, then pass **those same bytes** once to custody's client. No redirects, resend, retry or credential refresh. Close to terminal on a known outcome or unknown on ambiguity. Reopening any previously allocated ticket is inspection-only, including an issued ticket before first send. A stale holder cannot resume. The unchanged method checks a live scoped Owner with AuthorizeTask, lifecycle and exact raw terms and makes equal record replay idempotent. A1, equality to the original task actor for provisioning and single use of the external allocation come from the surrounding checks. The paid produce method separately checks the original task actor. B:699–765, CC:603–610."]]
[63,64,["The uninterrupted custody invocation holds an exclusive open-file-description lock on the ticket. CAS `allocated → provisioning` under the campaign lock. Its sole winner passes the **open locked ticket as an inherited descriptor** at a fixed descriptor number to just one exec of the pinned four-argument example. No ticket pathname, descriptor number or registry selection comes from argv. All other children close this descriptor on exec. The still-running custody CAS winner records its birth identity, designates the one child at spawn and verifies the child's kernel peer identity on its inherited private control channel. The example requires that live winner's one-shot acknowledgement of this child, fd and ticket-prefix hash before the method call. Loss of either endpoint consumes the right. An independently opened inode or a new lock after a crash cannot recreate the handoff. The example compares fstat(dev,inode) to a no-follow open of the registry-pinned ticket path, checks the inherited open description owns the lock (an independent open would conflict), and requires the unique current state `provisioning`. Validate the registry prefix/anchor, R and DB identities, ticket PD/PM, TERMS digest, authorized POST digest and Owner-session identity. Rehash the pinned terms and POST. Resolve the current scoped actor from the private session and compare it to both acceptance and the original task actor. File identity alone cannot establish that equality. Recheck original receipt/order/lifecycle. Invoke `provision_b3_order` once on exact operands. The example appends success `provisioned` or refusal/unknown and fsyncs the ticket **before exiting**. A competing open cannot obtain provisioning. Failure or crash while provisioning leaves a consumed/unknown right, even if a B3 receipt exists."]]
[53,54,["| Before LV01 | `R/manifest.json`. PM = SHA-256 of the entire immutable UTF-8 preparation file, as stored, including any final LF. | Pins campaign, identity, admission, observation and cohort/release inputs and where later receipts must originate. LV02 seals actual receipt, original task actor and preflight separately. |"]]
[45,46,["| cohort and release | Precommitted UTC FROM,TO and source/repo/pack filter, known-absent well-formed operation key, release URL/tag/asset record, ASSET/STAGED/INSTALLED, signed-object and public trust references, authenticated index/package/tool pins, owned QUAL_ID. Absolute path/identity required for each comparison. |"]]
[44,45,["| observation | Clock origin, pinned build and syscall/descriptor mapping, barrier and verifier hashes, phase/counter event schema below, evidence path allowlist, owned bind and handle acquisition rules, release source inventory. Dynamic J, receipt/claim/fence/lease, runtime socket/IDs, result fields, grant ID for human approval and output paths are joined from their actual issuing boundaries. |"]]
[37,38,["**Manifest and template types.** UTF-8 JSON objects with unique keys, fixed schemas, exact integers, no defaults for absent owner fields. Use lowercase hex (Git object ID 40, SHA-256 64, image ID sha256: + 64). All path operands below are anchored, allowlisted absolute paths with ownership checks. Distinguish private file **references** from materialized secrets. Before LV01 freeze the exact nonsecret R/manifest.json bytes with SHA-256 PM and the following closed sections. For several expressly named identities use indexed preparation entries with distinct R/DB/I/D_ID/bind and receipt sources. R in a row command denotes its pinned working root. All selectors receive the same reviewed campaign manifest by pinned path. Indexed roots have no authority registry of their own. Freeze concrete values/argv/thresholds and their hashes before their first stimulus. Pin the reviewed manifest bytes on opening the lane. Later receipts, owner decision and claim observations are separate digest-linked records. Resolve an unbound operand only from its named predecessor. Never rewrite a pinned input to incorporate an observed result."]]
[33,34,["| G4 · bounded observer and batch allocator | `python3 -I scripts/b4/observe.py \"$PREP_MANIFEST\" ACTION ID STIMULUS`, where ACTION is arm, before, after or verify, ID is the exact row ID, STIMULUS the row's fixed verb or indexed phase/action described below. arm binds a persistent independent reader and the supervisor before the first owned process runs. Each invocation addresses that same live journal and private acknowledgement channel; before/after snapshot one named stimulus, verify consumes retained samples only. Custodian serializes the ticket CAS outside product. No mutable financial mirror or provider DB access by the reader. |"]]
[32,33,["| G3 · bounded custodian adapter | `python3 -I scripts/b4/custody.py arm --packet \"$PACKET_DIGEST\" --key-store \"$KEY_STORE\"` at the owner's private terminal. The selected format-specific parser uses an owned regular private file or concealed input, rejects symlink, duplicate/unknown fields, wrong owner/mode/format, uses no shell sourcing, tracing, echoes, copied key or argv secret. Hold handoff private until issued. Frozen supervisor actions `python3 -I scripts/b4/custody.py ACTION --packet \"$PACKET_DIGEST\"`, ACTION = validate, issue, close, export-accounting or verify-offline. PACKET_DIGEST is PD. All forwarding grants belong to the still-live issued child and expire on closure. validate/rehearse use non-forwarding inputs. issue starts the issued broker child with argv `/usr/bin/python3 -I deploy/broker.py \"$CONFIG\"` under pinned working tree and the syscall barriers below. Source, policy equality, origin restriction, counter, accounting wrapper, clock and parser certificates are separately qualified. No socket override, discovery or canary. Only if absent under verified trusted parent, include `sudo install -d -m 0755 -o cosmo -g cosmo /run/foundry/providers` in A1. Otherwise record suitable directory or blocker. Fail on occupied socket, symlink or foreign owner. |"]]
[31,32,["| G2 · bounded selector of existing surfaces | `python3 -I scripts/b4/lane.py \"$PREP_MANIFEST\" SELECTOR` (abbreviated `b4 SELECTOR`). Closed verbs are the row verbs and fixture-only `rehearse`. Lane verifies nonsecret operands and gives custody a typed verb, allocation, operand digests and stimulus nonce. Custody resolves its own credential references, runs the authenticated product-task and execution client and returns allowlisted records. Actual product-grant is exclusively the later human capability. |"]]
[30,31,["| G1 · bounded adapter | Inside custody only, `\"$PROVISION\" --root \"$R\" --db \"$DB\" --session-file \"$OWNER_SESSION\" --record \"$TERMS\"`. The separately built, hash-pinned example exposes only these four arguments. It performs the locked descriptor handoff below, checks B3 profile, configured I/D_ID and existing-only `ProductStore::open_b3(R,DB,ProductConfig{installation_id:I,database_id:D_ID})`, then resolves the internal session digest and requires the accepted actor and original task receipt actor to match. Require a current Owner, original scope/lifecycle, identical raw U even if C agrees, six exact fields and max_attempts=1. Deny invalid/stale session, foreign allocation/store, changed terms, duplicate/unknown fields, service substitution or injected produce limits. B:646–765, CC:603–610, P:3589–3617, SR:561–575, M:669–686. |"]]
[4,5,["D means docs/design/b4-live-release-qualification.md. Use the source aliases at D:7 (in particular W1 and W5 mean the **B3** contract and implementation report). Plan means .hermes/plans/b4-execution-plan.md, including 106–115. Resolve product and historical citations at the executable baseline. The normative input identities, exact canonical task bytes, four-key comparator and W5 evidence levels are in [the W1 source review](w1/source-review.md). Before any fixture or live stimulus verify the SHA-256 and Git blob IDs of this contract, register, review, design and amendment record against the separate W1 manifest. A dated, independently reviewed amendment must state old/new text, rationale, authority, invalidated observations and affected rows. Preserve originals. The 2026-12-10 [amendment record](w1/amendments.md) retains the round-1 preimages and dispositions. A price, scope, disclosure, expiry or allocation change requires renewed explicit issuance authority."]]
````

`docs/acceptance/b4/register.tsv`

````jsonl
[8,9,["LV08\tW4-issuance-live-decision\tNOT-RUN\t$A_E/LV08/collection.json\tFour owned phases bind the exact patch to atomic collection and one immutable evaluation"]]
[5,6,["LV05\tW4-issuance-live-decision\tNOT-RUN\t$A_E/LV05/before-frame.jsonl\tEach committed four-key hold and matched broker journal precede the peer- and ticket-bound single provider release"]]
[4,5,["LV04\tW4-issuance-live-decision\tNOT-RUN\t$A_E/LV04/execution.json\tOne dispatch CAS and one owner/service POST bind one consumed engine triple to the owned collected result"]]
[3,4,["LV03\tW4-issuance-live-decision\tNOT-RUN\t$A_E/LV03/issuance.json\tAuthenticated acceptance, campaign registry, inherited ticket, preflight and independent scoped zeros precede dispatch"]]
````

`docs/acceptance/b4/w1/manifest.tsv` (before round 2)

````tsv
sha256	git_blob_sha1	bytes	lines	repository_path
25fc8d445458593c2eb61683b0d643179b3a9ccca9241845c8865ebad4f601de	53c0e6f405e11b93b18635a88f4d89426f834b73	121472	423	docs/acceptance/b4/w1-contract.md
4d544c9feb6ef1f836e19fc0880c4ce76b4fedfda2546f3c3456774926cc2c51	d8c7bddd12f2dc322c0de3f6620418188399755b	3470	22	docs/acceptance/b4/register.tsv
f5007c67c37ec04e3e1aaa49544d2d1bd9636d91220c379e8ec0fa02d458a11c	d673d4231b688148ddc59dc923456bbea0dfc45a	25850	141	docs/acceptance/b4/w1/source-review.md
c80f1872670856ea083b7f57e7eb45ae8574b68e4142aaa9f054149c2a14f630	ee1e3c2f6a7d2172ba7bd55eda14795d54f11a81	56320	179	docs/acceptance/b4/w1/amendments.md
c0d71ff73c2edfe4d14d46385e1f6f8b5f417541d86b38135858fc2dfbd52b13	c3ce95dca44affd87f60a3b0a2938ff58990a8c4	56539	189	docs/design/b4-live-release-qualification.md
````

</details>

## Round 3 · 2026-12-10

The input was the withheld round-3 candidate. Scope authority for every entry is Discord 1580236605610921985 and the corresponding standing parent decision. C, TSV, R and D are the manifest paths identified above. All references in the closing column use the corrected line numbers. All 21 rows remain NOT-RUN. Independent freeze adjudication remains pending.

| ID | Old text | Closing text and new file:line | Rationale and authority |
|---|---|---|---|
| MUST 1 | C:62 “Authorized revisions retain their immutable proposal/acceptance” | C:62 “the terminal record of the longest fully authenticated chain rooted at GENESIS”; C:55–58,66,70,176,277,463; TSV:4; R:172. | Resolve current authority even for an unused index. Serialize revision publication with allocation and the last dispatch check. Preserve previously started liabilities. Parent N1. |
| MUST 2 | C:436 “expected/completed byte counts and pinned public request context” | C:465 “Refuse any plain send/write of body bytes and any alternative socket write at entry.” C:60,66,261,281,436,465,467; TSV:5; R:173. | Tie actual bytes to the approved open description. Equal lengths and typed requests cannot detect member-order substitution. Parent N2. |
| MUST 3 | C:209 “At setitimer(ITIMER_REAL) entry following successful bounded strict decode” | C:469 “Key every D, A and J record by that socket identity, forked handler birth and ordinal.” C:162,166–174,203,209,285,473–486; TSV:6; R:174. | Positive decode, deadline admission and journal commit have different failure boundaries. Retain unmatched ordinals and independent anti-joins. Parent N3. |
| MUST 4 | C:167 “stop the observer before allocation or dispatch (no local POST)”; C:169 “Lose reader” | C:493 “Every count for the lost interval is unknown.” C:162,167–169,201,219,488–493; R:175. | Separate dropped ACK from reader loss. Disarm in both, preserve the product liability and distinguish surviving audit and receiver observations from sender counts. Parent N4. |
| SHOULD 1 | C:201 “Before reserve require witnessed zero model attempts, broker frames and provider sends” | C:201 “zero new model attempts, broker D/A/J events and provider sends for this request against the retained order and batch baseline”; R:175. | A valid prior turn already has events and may have a debit. The later CAS is the matched product settlement CAS. Parent S1. |
| SHOULD 2 | C:179 “Present an identical amount or a conflicting amount to the exact four-key method” | C:179 “an integer 0 ≤ y ≤ H, y ≠ x for conflict”; R:176. | The fixture b04 driver exercises the ledger method on clean settled predecessors. Out-of-range input refuses before the conflict branch. Parent S2. |
| SHOULD 3 | D:110 `python3 -I scripts/b4/lane.py "$R/manifest.json" "$@"` | D:110 `python3 -I scripts/b4/lane.py "$PREP_MANIFEST" "$INDEX" VERB`; C:32,70,223; R:172. | The dated design convention passes the mandatory literal index for every selector. Parent S3. |
| SHOULD 4 | C:210 “Durably consume one release per (ticket,four keys) before first resume.” C:448 covered close versus resume. | C:495 “one consumed right, zero witnessed first resumes”; C:495 “unknown resumes and unknown send outcome”; R:175. | Isolate the crash between durable consumption and execution with and without surviving coverage. Preserve the spent right and actual liability. Parent S4. |

R:180–185 records the renewed falsifiability checks for LV03–06, LV10 and LV12. Keep the disjoint OFD/PID checks, five independent handoff counts, serialized fragment resumes, both SQLite snapshots, TLS peer gate, fixture reconciliation deadline, explicit unavailable Q inputs, credential boundary, owner attribution and original per-row refusal/reopen controls. Recommendation for independent freeze review: verify the chain/dispatch race, offset coverage, D/A/J ordering and unknown-interval accounting on these written oracles. W2 still owes the actual fixture, access, loss and timing qualifications before issuance.

<details>
<summary>Round-3 preimages and previous manifest</summary>

Recover A by retaining its first 263 lines, and R by retaining its first 166, each with the final LF. For the remaining members replace each zero-based half-open line range in descending order by its listed original lines and retain the final LF. Compare against the five input manifest entries before reversing round 2 or round 1.

`docs/acceptance/b4/w1-contract.md`

````jsonl
[458,495,["The separate foreign-peer-before-release fixture substitutes a different listener on the fixture Unix path after the genuine preflight. After the product reserve, deny F's first frame at the peer check. Expect (1,1,1,1,1), P=0/H/0, zero genuine accepted frames, no journal and zero upstream POSTs or ACKs. Preserve any local connect to the foreign listener as a distinct observation."]]
[447,448,["| Close versus first TLS write and versus a later fragment, both orders | Begin each at (1,1,1,1,1), one H, one frame, one journal. Close before first resume: zero admitted fragments/POST starts. Resume first then close before next: one admitted fragment and one request start, zero later releases. For a later fragment stop after k independently observed admitted fragments of that one request: close first leaves k, resume first gives k+1; zero further fragments or new request starts after close in either case. Track completed byte counts separately. Set k by a rehearsed nonfinal cut with a remaining body write; pin k and both stopped syscall identities before the race. For the still-incomplete fixture request require zero full requests at the fixture peer, no ACK and P=0/H/0. Separately race the final fragment: at most one completed request; preserve actual status, hold H before settlement or debit x after settlement. A lost syscall outcome stays unknown, never a zero count or a second release. |"]]
[435,436,["| Local execution POST | Reader follows the custody client birth/thread, its sole connect/send on pinned loopback BIND, socket tuple/cookies, expected/completed byte counts and pinned public request context. Independently follow the same connection through F's accept and one entry to the pinned execution handler with that request (DIS:53–94). Count one logical handoff only when both ends match. Neither TCP accept nor a self-reported send proves an accepted request. Record partial sends and server/client disagreement separately, block on loss, reconcile original rows. Record no headers or payload. Observe zero on both ends before handoff, and zero additional for every loser or restart. |"]]
[404,405,["| LV05 | No reservation; reserved only; frame with no dispatch; journaled possible dispatch; spent or still held at reopen; orphan/duplicate/misordered event | Preserve independent per-request keys and a visible hold before releasing the frame; reject snapshots captured after send. |"]]
[284,285,["`b4 verify-reservations` = V(LV05,verify-reservations) over **LV05/before-frame.jsonl** and LV04/trace.jsonl. For each of 1≤n≤N unique requests, independent pre-connect transaction must already see exact live claim/budget/triple and (grant,J,request,attempt) with H reserved, uncertain/NULL, delivered=0, sole outstanding hold and unexpired lease. Verify scope [O,fence as text,J], receipt/image/policy, frame acceptance and custodian commit-ack preceding the single matching POST. Check both anti-joins for attempts/frames/journals on the scoped sets. Duplicates, stale fence, prior stop or exhaustion are offline denials. Fresh post-run reader can cross-check keys only. Late/missing boundary blocks temporal credit; contrary order or orphan fails. Preserve known S and outstanding H per uncertain call. Layer: live independent SQLite, controller socket and custodian journal."]]
[280,281,["`b4 execute-once` performs durable ticket CAS, has custody rehash and send the same retained LV04 body once during the uninterrupted dispatch handoff and closes its output interval, calls custody close on completion, refusal, timeout or ambiguous outcome (earlier at producer cutoff), then V(LV04,execute-once). Evidence **LV04/execution.json**, LV04/trace.jsonl, LV04/request.sha256, LV04/claim.json, LV04/process.jsonl. Bind authenticated owner and service, allocation, exact request bytes, J and claim. Require HTTP 200 collected, null hold, exit 0 and one exact result; one (O,LIFE,J,grant,U,C,1) budget, one (O,1,1) consumed before launch, no stops; match IMG, original receipt, worker/stage, epoch/fence/lease and owned argv/PID/start/child. All LV05/06/08 witnesses already active. A duplicate, restart or client timeout cannot send. Fixture cuts and wrong authority must show the appropriate pre/post rows. Denied/forbidden, malformed input, 409 reserved/sealed/uncertain, held/failed review, HTTP error, dropped connection, unknown/out-of-time completion or partial collection: retain raw outcome, reopen for inspection and reconcile per-attempt money. HTTP error alone never proves zero. Layer: actual serve route, external allocation and launcher on approved B3."]]
[276,277,["`b4 issue` verifies PD/PM and the separate W3 acceptance, G3 validate and the LV03 preflight comparisons above. Custody renders, compares and pins the authorized POST and matching broker policy before allocation. The winning caller allocates, CASes to provisioning and passes the inherited ticket to G1. Require independently counted exec and method transaction, authenticated child handoff and one guarded terms receipt. Private policy equality is custody-attested; claim independent private equality only with a separately controlled in-custody comparison. After readback and ready barriers, issue the ticket, start the traced serve and owned broker with forwarding gated closed until LV04. V(LV03,issue) checks **LV03/issuance.json**, LV03/ticket.json, LV03/observer-ready.json and LV03/custody.json against independent records. Require unexpired typed A1 fields/certificates, H/N/C/M bounds, lease headroom, current store/pack/task/image, pinned executable on owned bind and broker/socket identity. Read back zero budgets/runs/stops/model grants/attempts/contacts for this order/grant. Grant installation is inside LV04. Report prior batch totals separately. Reopen the issued ticket inspection-only. Offline stale digest/actor/session, changed raw terms, injected limits, duplicate/concurrent allocation, crash, wrong namespace or expired cert must deny. A partial issue consumes its index. Close on any mismatch/unknown before POST and retain actual state. Layer: authenticated acceptance, campaign registry, B3 method, independent store and observer."]]
[260,261,["LV04 request body is the immutable UTF-8 serialized object `{order:O,lifecycle:LIFE,admission_hash:ADMISSION,request_key:K_PRODUCE,connector:CONNECTOR,repository_id:REPO_ID,api_origin:SOURCE_ORIGIN,operation:{action:\"produce\",task_sha256:TASK_SHA,image:IMG,grant:ModelGrant}}`. POST /api/product/execution, application/json ≤8192 bytes, original Owner Bearer and X-Foundry-Service from private local references. Custody creates R/produce.json privately with exclusive permissions; pin its exact bytes/digest before allocating. The HTTP client consumes those same bytes once. Keep the original privately for independent comparison; export its digest and allowlisted identifiers only. Independently compute J = \"w3-\" + hex SHA256(serde_json::to_vec of the serde_json::Value array [\"isolated-produce-v2\",TaskReceipt,IMG,K_PRODUCE,ModelGrant] in the pinned build). Compare decision.json bytes/hash at the actual operation. Engine triple (O,1,1), activation 1/generation 0, claim epoch and fence are separate operands. No operator-specified worker, lease or fence. DIS:20–95,138–265."]]
[218,219,["**Disposition lattice (applies to every row below).** NOT-RUN with reason if its assigned stimulus has not been invoked. BLOCKED with reason if a prerequisite, genuine decision, trusted artifact, authorized access, witness or causal edge is missing. FAIL with the observed counterexample if a measured positive predicate, negative refusal, uniqueness or byte/identity equality is contradicted. PASS requires every specified positive, control and reopen observation at the named layer. Preserve partial observations, original error/status/exit and amounts independently of the verdict. CLI success alone earns no credit. For all commands record success, explicit refusal, wrong/malformed/partial output, timeout/signal/unknown completion, missing operand/evidence and unexpected state/side effect. Each maps by this rule, including failures after a committed effect. For random or authority-dependent IDs record their actual issuer and full value; do not reverse-engineer them from a later by-name lookup. Negative controls with an expected refusal pass only with their specified zero deltas. W2 dry-run negatives below use separate fixture identities. Each actual row requires its specified live or local/reopened comparisons. Post-send missing evidence can block measurement even when the financial effect is known."]]
[208,209,["| LV05 accepted frame then journal before provider release (deploy/broker.py:394–423,460–473,499–511) | Forked handler inherits this accepted Unix fd from the pinned broker. At setitimer(ITIMER_REAL) entry following successful bounded strict decode, bind handler/accepted socket and frame sequence. At close exit of the pinned audit DB descriptor after its INSERT transaction, before the handler can enter conn.request, require a fresh committed journal read and its durable ACK. Hold again before provider connect. Allow four keys only from committed audit and product, possible_dispatch, policy equality and certificate/deadline identity. | Independent kernel reader tracks accept/fork, successful decode path and sealed counter invocation. Custodian reader sees the handler's newly committed unique possible_dispatch=1 and product reader joins exactly one still-held four-key row. Join the stock-to-bridge peer, stage socket, expected F listener peer and handler before release. A wrong peer, duplicate/unmatched frame, stale ticket or late journal closes without provider POST, retaining H. |"]]
[202,203,["Only the fields in each row plus the common identity, timing, syscall result/errno and byte **counts** are eligible. Use Linux syscall-entry/exit tracing with fork/clone following and exit-kill on the owned tracees. At entry the separate reader independently checks the stopped task's syscall number, fd identity, stop state and start identity through scoped kernel task metadata. It does not wait for a post-resume syscall-exit event to prove the pre-release stop. The reader's own scoped kernel stream corroborates the resumed syscall, result and lifecycle, with per-thread sequences, loss counters and exit tombstones. It records no syscall buffers. At the nominated stops the reader may project only the named typed public scalars from the pinned interpreter/controller execution context while paused, using a schema-locked accessor qualified on the actual build. W2 tests absent/ambiguous scalars and swapped values; unavailable bounded extraction blocks the corresponding edge. Never inspect general locals, argument arrays, environment, frame bodies, prompts, TLS bytes, request/response buffers or headers. Identify accepted frames by unique broker journal keys joined to the product reservation and socket, never by sniffing or hashing payload. Each independent reader persists the relevant kernel event/counter and actual source projection in its own journal. A later assertion by the supervisor cannot replace either operand."]]
[200,201,["**Deadline and failure** apply to every listed stop: use the earliest of the applicable grant/price/usage/counter certificate, service/claim lease, stage, handler alarm, request deadline and the assurance deadline (monotonic stop time plus the precommitted ceiling for this edge). Two seconds is the default; every ceiling must be qualified on the confined fixture and pinned in the live manifest before W3. Budget the full sequence including both turns, fragment stops, durable ACK/fsyncs, status updates and downstream work. Require measured aggregate headroom within unchanged request, handler, lease, certificate and stage budgets. No ceiling raises a product or broker deadline. The ACK and journal fsync must both arrive inside that intersection. Compare UTC/monotonic mappings at every release. If the total measured time cannot fit the remaining hard budgets, disarm. Arm/before/after/verify are clients of this persistent handshake. Disconnect, expired ACK, sequence gap, duplicate, ring overrun, unknown fd/CID, missing fork/phase, unexpected syscall or two outstanding candidate tuples keeps the stop closed. Loss disarms immediately regardless of time remaining. Custody closes the broker, marks the ticket closed with any unknown outcome and reconciles original rows. Before reserve require witnessed zero model attempts, broker frames and provider sends; record any existing execution budget/triple; after reserve retain full H until actual product CAS. After a CAS, every refusal means **zero further sends** and the already committed x persists per the settled rows of the failure table. Never turn a known debit into a hold. No read lock crosses a permitted write."]]
[178,179,["| settlement idempotence/conflict, fresh per variant after a matched fixture CAS | Present an identical amount or a conflicting amount to the exact four-key method on the disposable fixture; use a distinct fresh fixture held before its first CAS for the wrong-key case. Bracket the method only. | Equal replay retains x once, conflict retains x and adds settlement_conflict, wrong key refuses and retains H. No provider POST, new broker audit or ACK in the interval. |"]]
[175,176,["| authority/competition, fresh each | On separate fixtures use absent/stale/mixed INDEX, changed PM or unsupported version (zero incremental preparation effects); give G1 a wrong-length, interior CR/LF or nonhex synthetic bearer (refuse before hashing, zero method transactions). Substitute registry or root, second current scoped Owner, different TERMS/POST with same ceiling, wrong inherited descriptor, or race two independent provisioners at allocated → provisioning. Race dispatch clients separately on an issued predecessor. On a multi-allocation synthetic fixture also substitute a new working root or amended packet after a consumed index, try an exhausted batch, and reopen/close between allocations. The registry must retain every prior entry and cumulative total. Refuse reuse with zero incremental effects. | Substitution/loser refused before method/send. Provisioning winner alone can create one terms receipt, P=0/0/0, zero audit/transport. Dispatch winner alone can enter dispatch-started; hold before first HTTP handoff to prove zero sends for loser. Apply the exact reader counts, both close race orders and crash cuts in the matrix continuation below. |"]]
[165,174,["| success, fresh | Controlled valid 200 with certified counters and final response, from dispatch CAS to collection. Exercise valid legacy and OpenAI unit shapes and the authorized tool continuation as distinct fixtures. | Per call P=x/0/1, audit=1/1/200/x, transport=1/1/1; one consumed triple, correct patch, verify/false and pending human. Match n, sum(x), T=0 and reopen. |","| denied, fresh prepared | Stale actor, wrong scope or invalid terms before reserve. Separately stop the observer before allocation or dispatch (no local POST), and substitute each preflight operand above before issue. | Refuse the dependent step; P=0/0/0, no audit entry or frame/POST/ACK. Keep any already-consumed ticket. |","| reserve-only, fresh | Lose pre-connect acknowledgement after reserve and before connect. | Refuse connect, P=0/H/0, no frame/audit/POST/ACK. |","| journal-only, fresh | Lose reader, expire certificate or swap ticket/expected peer after journal and before provider release. | Close unreleased handler, P=0/H/0, audit=1/0/no status/NULL, transport=1/0/0. Also try a second release for that same tuple; no extra POST. |","| usage-missing, mixed, over-cap, fresh each | Return complete 200 with the named invalid unit shape at the controlled upstream. | Broker refuses validation before audit actual or reply; P=0/H/0, audit=1/1/200/NULL, transport=1/1/0. |","| malformed-provider-body, fresh | Controlled upstream sends final 200 with incomplete framing or invalid body JSON; close at provider read deadline. | Contact/status persists, no valid broker return; P=0/H/0, audit=1/1/200/NULL, transport=1/1/0. |","| malformed-broker-envelope, fresh | Fixture only. Use the genuine accepted Unix peer and handler through its real response. After independent audit-x commit, full broker reply write and complete framed read by F, stop F before PX:125–129 parses the envelope. A pinned disposable return-fault injector substitutes a same-length sequence of ASCII exclamation marks (invalid JSON) in F's received payload without reading or retaining the original. Require independently witnessed fault location, socket pair, handler, four keys and one upstream POST. | F refuses decode before CAS. P=0/H/0, audit=1/1/200/x, transport=1/1/0. The separate foreign-peer case below has its own earlier cut. |","| late or lost, fresh each | Delay provider's first response beyond handler deadline (fixture peer confirms POST), or drop the broker return after audit-x and before CAS. Separately pause after CAS past delivery deadline. | First: P=0/H/0, audit possible=1 with contacted/actual unset and independent fixture-side receipt, transport=1/1/0. Drop: P=0/H/0, audit=1/1/200/x, transport=1/1/0. Post-CAS: P=x/0/0 with same audit and transport; delivery refuses. Classify any observed race by actual CAS. |","| settled-undelivered, fresh | After matching CAS, fail loopback write, or lose ACK before F accepts it. | P=x/0/0, audit=1/1/200/x, one frame and POST; no completed write/ACK in first case, completed write but no matched ACK in second. Split bridge emission from controller receipt. |"]]
[161,162,["For every row write `E/rehearsal/<case>/<variant>/` containing identity.json, inject.json, before.json, after.json, product.json, audit.json, transport.jsonl and verdict.json. Persist baseline before the named injection, bracket exactly its one operation through the indicated refusal/commit/exit, then reopen and seal counters by a separate finite monotonic observation/reconciliation deadline pinned in identity.json before each case and variant. Fix the absolute observation cutoff and clock origin before injection and bind each original forwarding cutoff as its timer arms; budget post-expiry shutdown, fsync and read-only inspection. The observation window confers zero forwarding time. Late reconciliation blocks credit and preserves actual liabilities. Trace every normal predecessor with the same matrix of barriers. Use fixture units and rates to compute H and x independently. Deltas below are per affected request. P is product known/held/delivered; audit columns are possible/contact/status/actual; transport is accepted frames/provider POSTs/bridge ACKs. Zero means independently observed zero. Audit contact zero denotes zero observed contacts; preserve SQL NULL for a broker field still unset. Preserve native refusal and existing holds or debits. Every variant named in a cell is a separate case identity."]]
[71,72,["For each entry record orders consumed/issued/dispatched, engine triples, four-key reservations/holds, frames, possible dispatches, provider POSTs, confirmed contacts/status, actual S, held T, deliveries and decisions. Append the cumulative totals to the registry under its lock, reconciling to all tickets, product identities and independent custodian journals. A missing counter stays unknown. Every LV01–03 empty-set check is zero for the prepared identity/order/grant; a fresh audit for this allocation and an unchanged cumulative baseline are both required. Each subsequent zero-delta check brackets that one action for both the allocation and batch. For explicitly accepted M>1 compare each isolated cohort to its own LV09–12 oracle and report all cohorts, eligible/excluded operations, decisions, known/held totals and aggregate numerator/denominator. If a query sees multiple operations enumerate all before computing it; it cannot earn the single-order predicate by filtering an extra operation away. Never overwrite an earlier allocation's bytes. No additional order follows from this convention."]]
[69,70,["Reserve `A_E=E/allocations/<index>` for each named preparation candidate, including a single candidate. Creating an evidence directory never allocates a ticket. All bare LVxx/ and DQxx/ paths in row specifications resolve there, including all comparisons and verdicts. INDEX is the manifest entry's canonical decimal identifier (ASCII digits, no leading zero except `0`), required even for one candidate. It grants no authority. At LV01/LV02 resolve its unique literal entry under checkpointed PM; verify campaign, canonical working root/DB/I/D_ID/bind and A_E. Bind every later verb, observer interval and custody invocation to that same (PM,index,entry,root) and its receipt baseline. Once claimed also match the registry mapping, PD, ticket inode and durable prefix. Refuse missing, ambiguous, stale, mixed-root or mismatched selection before effects. Custody resolves issue/close in that bound context. INDEX cannot bypass the campaign lock, history or accepted M check. Each prepared identity has its own independent admission, task receipt and isolated I/D_ID cohort. Preserve the same E/W3 history even when R changes. Use E/batch/totals.jsonl for independent per-index and cumulative before/after snapshots, with the last registry/ticket prefix hashes. Serialize allocations and broker lifetimes. A prior broker's confirmed closure is a prerequisite to the next explicitly authorized allocation. The registry appends per-allocation transitions and running totals for allocations, triples, attempts, frames, releases, contacts, deliveries, known and held amounts. The independent totals file is its comparison operand."]]
[65,66,["After independent receipt/readiness checks the uninterrupted holder uses the serialized ticket gate and CASes `provisioned → issued`. The same continuously held custody service retains exclusive ownership across the issue and execute selectors. Under the same exclusive ticket OFD lock as close and fragment admission, require current state `issued`. On the sole `issued → dispatch-started` CAS rehash the retained open body, compare PD, terms, POST, mapping and current time/actor, fsync ticket and registry checkpoint, then admit exactly one local execution POST of **those same bytes**. Keep this critical section through the single client handoff on the pinned socket, including the release of its last required send or an aborted/unknown send. No queued send permission survives close. A crash after the durable prefix but before handoff has one CAS and zero requests. No redirects, resend, retry or credential refresh. Record known or unknown outcome separately from the irreversible state `closed`. Reopening any previously allocated ticket is inspection-only, including an issued ticket before first send. A stale holder cannot resume. The unchanged method checks a live scoped Owner with AuthorizeTask, lifecycle and exact raw terms and makes equal record replay idempotent. A1, equality to the original task actor for provisioning and single use of the external allocation come from the surrounding checks. The paid produce method separately checks the original task actor. B:699–765, CC:603–610."]]
[61,62,["Under one exclusive campaign lock check the entire durable history, accepted M, unique index/O/grant/request and every prior liability. Append and fsync the allocation claim in the registry before creating the ticket. The earliest durable claim consumes the index. A torn prefix, orphan file, disagreement between journals, lost holder or unexplained gap closes the campaign to sends. Retain both prefixes for inspection. No repair to an earlier state. Authorized revisions retain their immutable proposal/acceptance under E/W3/revisions/<revision>/ with new PD and authenticated anchor linked from this same registry. Old tickets never move to the new PD. An amendment cannot reset totals or free a spent slot."]]
[59,60,["All file SHA-256 domains use original octets, without JSON reserialization or digest fields that refer to the containing bytes. The terms digest covers the exact six-field TERMS file; B3's internal framed receipt digest is a separate comparison. The authorized POST digest covers exactly the retained body of the one specified POST at the pinned loopback origin, method, path and content type. It excludes authentication headers. Custody renders the accepted grant/terms and body into exclusive files, verifies every field against the accepted proposal and original receipt, compares broker policy, pins stable open identities and both hashes in the registry **before allocation**. Persist LV03/authorized-post.sha256 and the terms digest before allocation. The original body stays private and immutable. No later render is a dispatch operand."]]
[54,58,["| W3 before decision | `E/W3/proposal.json`. PD = SHA-256 of the exact immutable proposal file bytes. Include PM, LV02 seal/receipt digest, deployment account, authorized original product Owner, all proposed owner terms and annex answers, certificate identities, batch ceiling and individually named mappings. | Owner sees the proposal, arithmetic, disclosure and one-call consequence where applicable. The affirmative binds this PD. |","| W3 after decision | `E/W3/acceptance.json`. Hash the exact acceptance file separately. Record PD, PM, authenticated channel, original message ID and UTC, deployment-owner account, authorized product Owner actor and trusted registry identity. | Custody and independent reader verify the original affirmative in its authenticated channel, account against designated deployment owner, and actor against the original task receipt. Retain independently of every CLI session. Missing or conflicting proof blocks W4. |","| On accepted terms, before allocation | `E/W3/registry.json`. One locked append-only stream of complete UTF-8 JSON records, one per LF, despite the filename. Each record binds its sequence, previous prefix SHA-256, byte length of that prefix and campaign identity. Hash the exact new prefix through its LF. | Pin PM, PD, acceptance hash, six-field terms-file SHA-256, authorized POST-body SHA-256, allocation index, grant/order/lifecycle, expected R/DB/I/D_ID, ticket directory and private Owner-session file identity (dev/inode/owner/mode; custody also pins its sealed CLI view). A session file identity is metadata. Retain previous entries and totals. |","| W4 allocation and every transition | `E/W3/tickets/<index>.json`. Custody creates one exclusive single-link regular inode per named index in the pinned directory. Journal each CAS/outcome as an appended LF-terminated JSON record. Hash each exact durable prefix including LF, with sequence, predecessor digest, registry-entry digest, PD, terms and POST digests. | Only the next expected state can append. Ticket and registry checkpoints are append-only. Fsync each write and containing directory before handoff. Inspection identifies the precise committed prefix, including after a crash. |"]]
````

`docs/acceptance/b4/register.tsv`

````jsonl
[3,6,["LV03\tW4-issuance-live-decision\tNOT-RUN\t$A_E/LV03/issuance.json\tAuthenticated acceptance, campaign registry, inherited ticket, preflight and independent scoped zeros precede dispatch with one reader-counted PROVISION exec and one method transaction","LV04\tW4-issuance-live-decision\tNOT-RUN\t$A_E/LV04/execution.json\tOne dispatch CAS and one owner/service POST bind one consumed engine triple to the owned collected result with the client handoff independently matched at F under the ticket close gate","LV05\tW4-issuance-live-decision\tNOT-RUN\t$A_E/LV05/before-frame.jsonl\tEach committed four-key hold and matched broker journal precede the peer- and ticket-bound single provider release, with ticket-locked admission for each TLS application fragment"]]
````

`docs/design/b4-live-release-qualification.md`

````jsonl
[109,110,["**Command convention for both registers.** `b4()` below means `python3 -I scripts/b4/lane.py \"$R/manifest.json\" \"$@\"`, a **proposed W2 harness**, absent at baseline. `provision` delegates to the proposed separate `b4-provision` example compiled from accepted ledger code. These are specified selector contracts, never current Foundry flags. Each command must retain effective child argv (secret values excluded by construction), exit, UTC start/end, before/after observations, byte lengths and hashes at `$E/<ID>/`. Each row names its principal evidence file below. W1 freezes these command expansions, input schema, predicates and evidence paths. W2 proves them on offline positive, denial and missing-witness cases. A bare zero exit or an unexercised selector cannot close a row. [W1:244–246, .hermes/plans/b3-execution-plan.md:9–11]"]]
````

`docs/acceptance/b4/w1/manifest.tsv` (before round 3)

````tsv
sha256	git_blob_sha1	bytes	lines	repository_path
1cab3dd3ab4210a48c496b0e4ae2e7343c1fe0fb98e503fece3a90e213f4bdb5	27ad8de933f83e6dec062ef02ee3c9052ff5c082	140626	459	docs/acceptance/b4/w1-contract.md
f764875c4e1db34ec8921b18b619227f32d4592587f69dbdf41d88c541b21f22	3a4d224c6a3bb24aa186079b0b465a6b05b638a9	3738	22	docs/acceptance/b4/register.tsv
11fbd2b7c711f528ec486247f88b3ff29fd57da0cdc25c36344c5ab90c45a1da	54745275f718b0949b2bbec1a83c3f548627d689	33102	166	docs/acceptance/b4/w1/source-review.md
727a1a572491ba83d86bfdb41e7ff7964ba855d7cbc5420c961441b49bcc38d7	a4da6852472521b8c6be3408bf9ec59cc51d95e3	95030	263	docs/acceptance/b4/w1/amendments.md
c0d71ff73c2edfe4d14d46385e1f6f8b5f417541d86b38135858fc2dfbd52b13	c3ce95dca44affd87f60a3b0a2938ff58990a8c4	56539	189	docs/design/b4-live-release-qualification.md
````

</details>

## Round 4 · 2026-12-10

Authority for every entry is the binding parent decision under Discord `1580236605610921985`. C, TSV, R and D denote the manifest paths above. The incoming adjudication withheld the freeze. All 21 rows are NOT-RUN. These edits qualify future evidence for the indicated rows. Independent adjudication is pending.

| ID | Old text | New file:line and closing text | Rationale and authority |
|---|---|---|---|
| MUST 1 | C:62 “the terminal record of the longest fully authenticated chain rooted at GENESIS” and “Ambiguous longest tips” | C:57,62,66,70,176,277,281,463,503–505, TSV:4–5, R:193. “Retain any authenticated record naming another predecessor as an off-branch record for inspection only.” | A delayed older branch cannot undo an effective withdrawal. Resolve competing current successors by original owner-channel affirmation and checkpoint the resolution. Require the genuine successor and cumulative bounds for express reauthorization. Parent P1. |
| MUST 2 | C:64 “Validate the registry prefix/anchor” and “Invoke `provision_b3_order` once on exact operands.” C:66 next checked the digest at dispatch. | C:62,64,66,70,176,277,463,499,506–508, TSV:4, R:194. “Refuse publication while the supervisor holds the lock.” | The B3 method can commit terms without a B4 acceptance operand. Order the final recheck and designated method release against publication through durable commit or refusal. The C:434 transaction count and independent readback distinguish both orders. Parent P2. |
| SHOULD 1 | C:179 “on separate clean settled predecessors” and “Supply x for equal replay, or an integer 0 ≤ y ≤ H, y ≠ x for conflict” | C:179, R:195. “The fixture cannot inject an arbitrary y into an F-created predecessor.” | The ordinary test constructs its own Case and exercises equal then conflict. Count only the selected method bracket in each fresh instance. Parent S1. |
| SHOULD 2 | C:465 “Qualify the header serializer and its bounded length” and “A short positive return advances only by bytes actually transferred” | C:105,203,465, R:196. “Refuse the NULL-offset form before release.” | Close the header/body boundary at the first terminator and check the actual offset scalar at kernel use and continuation. A header-only call label or a pointer address cannot prove byte coverage. Parent S2. |
| SHOULD 3 | C:463 “after dispatch-started (retain original acceptance, consumed right and observed H or x)” | C:445,463,509, R:197. “Before the first reserve, report no reservation and a consumed dispatch right.” | A completed local handoff can precede the first reservation. Require the committed hold witness before expecting H and retain a witnessed settled debit. Parent S3. |

Recommendation for independent adjudication is to challenge both authority schedules at the authenticated checkpoint, method boundary and dispatch CAS. W2 owes the actual host qualifications and rehearsals. The previous disposition's closed controls and per-row reopen comparisons remain binding.

<details>
<summary>Round-4 preimages and previous manifest</summary>

Restore A and R to their first 337 and 187 LF-terminated lines respectively. D is identical to its input. Apply the following zero-based half-open reverse line edits in descending order to C and TSV, retaining the final LF. Verify all five members against the input manifest before reversing earlier rounds.

`docs/acceptance/b4/w1-contract.md`

````jsonl
[495,509,[]]
[464,465,["**LV04 body provenance.** Use the supervisor-opened immutable description pinned before allocation. Verify the inherited in_fd by uninterrupted lineage and stable KCMP_FILE comparison. The reader hashes through that description before allocation and after shutdown and requires equality with the authorized POST digest and length. Pin the local out_fd socket cookie, peer and client birth. Gate all writers and aliases to that socket. Permit only the pinned header-only emission path through its end-of-headers boundary, followed by explicit-offset Linux sendfile(2) calls. Qualify the header serializer and its bounded length against the approved method/path, Content-Length and header-only call context. Record no header bytes, credential, digest of headers or body buffers. Refuse any plain send/write of body bytes and any alternative socket write at entry. For every sendfile record only (in_fd identity, out_fd identity, offset, count, returned count) plus common timing/result metadata. Require positive counts bounded by the remaining length and contiguous successful returned ranges starting at zero, covering exactly the file length once. A short positive return advances only by bytes actually transferred on that request. A stopped short transfer stays partial, a missing result unknown. Close on error, ambiguity or loss. No second handoff. Python 3.13.7 exposes os.sendfile(out_fd, in_fd, offset, count) on this host (R, Round 3)."]]
[462,463,["**Effective acceptance rehearsal (LV03/LV04).** In an isolated synthetic campaign, authenticate an original acceptance naming two indices. Leave the second unused. Append and authenticate a successor withdrawing the second, then present that index with its still-authentic old PD, PM, root and receipt. Verify the winning tip, refusal at allocation and zero new claims, method transactions, local handoffs or provider sends against both baselines. Preserve all consumed slots, totals and liabilities. On separate issued predecessors order revision publication before dispatch CAS (refuse, close, zero handoffs, including a revision retaining eligibility) and after dispatch-started (retain original acceptance, consumed right and observed H or x). A missing or unauthenticated predecessor cannot authorize a claim."]]
[280,281,["`b4 execute-once` revalidates the effective acceptance under the ticket lock immediately before durable dispatch CAS, has custody rehash and transfer the retained LV04 body once by witnessed sendfile during the uninterrupted dispatch handoff and closes its output interval, calls custody close on completion, refusal, timeout or ambiguous outcome (earlier at producer cutoff), then V(LV04,execute-once). Evidence **LV04/execution.json**, LV04/trace.jsonl, LV04/request.sha256, LV04/claim.json, LV04/process.jsonl. Bind authenticated owner and service, allocation, exact request bytes, J and claim. Require HTTP 200 collected, null hold, exit 0 and one exact result; one (O,LIFE,J,grant,U,C,1) budget, one (O,1,1) consumed before launch, no stops; match IMG, original receipt, worker/stage, epoch/fence/lease and owned argv/PID/start/child. All LV05/06/08 witnesses already active. A duplicate, restart or client timeout cannot send. Fixture cuts and wrong authority must show the appropriate pre/post rows. Denied/forbidden, malformed input, 409 reserved/sealed/uncertain, held/failed review, HTTP error, dropped connection, unknown/out-of-time completion or partial collection: retain raw outcome, reopen for inspection and reconcile per-attempt money. HTTP error alone never proves zero. Layer: actual serve route, external allocation and launcher on approved B3."]]
[276,277,["`b4 issue` verifies effective chain tip, eligibility, PD/PM, M and the separate W3 acceptance, G3 validate and the LV03 preflight comparisons above. Custody renders, compares and pins the authorized POST and matching broker policy before allocation. The winning caller allocates, CASes to provisioning and passes the inherited ticket to G1. Require independently counted exec and method transaction, authenticated child handoff and one guarded terms receipt. Private policy equality is custody-attested; claim independent private equality only with a separately controlled in-custody comparison. After readback and ready barriers, issue the ticket, start the traced serve and owned broker with forwarding gated closed until LV04. V(LV03,issue) checks **LV03/issuance.json**, LV03/ticket.json, LV03/observer-ready.json and LV03/custody.json against independent records. Require unexpired typed A1 fields/certificates, H/N/C/M bounds, lease headroom, current store/pack/task/image, pinned executable on owned bind and broker/socket identity. Read back zero budgets/runs/stops/model grants/attempts/contacts for this order/grant. Grant installation is inside LV04. Report prior batch totals separately. Reopen the issued ticket inspection-only. Offline stale digest/actor/session, changed raw terms, injected limits, duplicate/concurrent allocation, crash, wrong namespace or expired cert must deny. A partial issue consumes its index. Close on any mismatch/unknown before POST and retain actual state. Layer: authenticated acceptance, campaign registry, B3 method, independent store and observer."]]
[202,203,["Only the fields in each row plus the common identity, timing, syscall result/errno and byte **counts** are eligible. Use Linux syscall-entry/exit tracing with fork/clone following and exit-kill on the owned tracees. At entry the separate reader independently checks the stopped task's syscall number, fd identity, stop state and start identity through scoped kernel task metadata. It does not wait for a post-resume syscall-exit event to prove the pre-release stop. The reader's own scoped kernel stream corroborates the resumed syscall, result and lifecycle, with per-thread sequences, loss counters and exit tombstones. It records no syscall buffers. At the nominated stops the reader may project only the named typed public scalars from the pinned interpreter/controller execution context while paused, using a schema-locked accessor qualified on the actual build. W2 tests absent/ambiguous scalars and swapped values; unavailable bounded extraction blocks the corresponding edge. Never inspect general locals, argument arrays, environment, frame bodies, prompts, TLS bytes, request/response buffers or headers. Count D, A and J independently on the pinned accepted socket and handler. Obtain frame keys only at the bounded decode-return accessor below. Preserve every unmatched frame and every orphan journal for both anti-joins. Each independent reader persists the relevant kernel event/counter and actual source projection in its own journal. A later assertion by the supervisor cannot replace either operand."]]
[178,179,["| settlement idempotence/conflict, fresh per variant after a matched fixture CAS | Use the fixture-only b3_budget::b04 method driver, Case::settle → ProductStore::settle_model_exchange, on separate clean settled predecessors with debit x and no stop. Supply x for equal replay, or an integer 0 ≤ y ≤ H, y ≠ x for conflict, on the exact original four keys; use a distinct fresh fixture held before its first CAS for the wrong-key case. Bracket the method only. | Equal replay retains x once, conflict retains x and adds settlement_conflict, wrong key refuses and retains H. No provider POST, new broker audit or ACK in the interval. |"]]
[175,176,["| authority/competition, fresh each | On separate fixtures use absent/stale/mixed INDEX, changed PM or unsupported version (zero incremental preparation effects); give G1 a wrong-length, interior CR/LF or nonhex synthetic bearer (refuse before hashing, zero method transactions). Substitute registry or root, second current scoped Owner, different TERMS/POST with same ceiling, wrong inherited descriptor, or race two independent provisioners at allocated → provisioning. Race dispatch clients separately on an issued predecessor. On a multi-allocation synthetic fixture also substitute a new working root or amended packet after a consumed index, exercise the unused-index withdrawal and issued-ticket revision races below, try an exhausted batch, and reopen/close between allocations. The registry must retain every prior entry and cumulative total. Refuse reuse with zero incremental effects. | Substitution/loser refused before method/send. Provisioning winner alone can create one terms receipt, P=0/0/0, zero audit/transport. Dispatch winner alone can enter dispatch-started; hold before first HTTP handoff to prove zero sends for loser. Apply the exact reader counts, both close race orders and crash cuts in the matrix continuation below. |"]]
[104,105,["**Non-money annex, carried in the same W3 packet.** W2 inventories public material and records availability/unknown for every edge. Owner-only evidence or approval gets an explicit field. Absence may leave Q blocked under the chosen L→Q sequence; unresolved money, usage or observer prerequisites prevent issuance. The same W3 dependency inventory must name the host/operator, access scope, tested version, readiness artifact, clock/lease margin and expiry for every facility in the syscall protocol. Record missing facilities in the annex before asking for issuance."]]
[69,70,["Reserve `A_E=E/allocations/<index>` for each named preparation candidate, including a single candidate. Creating an evidence directory never allocates a ticket. All bare LVxx/ and DQxx/ paths in row specifications resolve there, including all comparisons and verdicts. INDEX is the manifest entry's canonical decimal identifier (ASCII digits, no leading zero except `0`), required even for one candidate. It grants no authority. At LV01/LV02 resolve its unique literal entry under checkpointed PM; verify campaign, canonical working root/DB/I/D_ID/bind and A_E. Bind every later verb, observer interval and custody invocation to that same (PM,index,entry,root) and its receipt baseline. At allocation and immediately before the dispatch CAS resolve the effective acceptance as above. Once claimed also match the registry mapping, PD, ticket inode and durable prefix. Refuse missing, ambiguous, stale, mixed-root or mismatched selection before effects. Custody resolves issue/close in that bound context. INDEX cannot bypass the campaign lock, history or accepted M check. Each prepared identity has its own independent admission, task receipt and isolated I/D_ID cohort. Preserve the same E/W3 history even when R changes. Use E/batch/totals.jsonl for independent per-index and cumulative before/after snapshots, with the last registry/ticket prefix hashes. Serialize allocations and broker lifetimes. A prior broker's confirmed closure is a prerequisite to the next explicitly authorized allocation. The registry appends per-allocation transitions and running totals for allocations, triples, attempts, separate decode/admission/journal counts, releases, contacts, deliveries, known and held amounts. The independent totals file is its comparison operand."]]
[65,66,["After independent receipt/readiness checks the uninterrupted holder uses the serialized ticket gate and CASes `provisioned → issued`. The same continuously held custody service retains exclusive ownership across the issue and execute selectors. Serialize revision publication against dispatch: under the campaign lock enter the sole holder’s ticket gate under the same exclusive ticket OFD lock as close and fragment admission. Immediately before the dispatch CAS independently resolve the effective chain tip again, including PD, PM, M and selected eligible mapping, and require state `issued` and exact equality of the ticket’s acceptance digest with that tip. Hold the campaign lock through the durable CAS so the two decisions have one order. If a revision became effective while still issued, refuse CAS and route the issued ticket to close with zero handoffs, even if its entry stayed eligible. A ticket already dispatch-started remains bound to its dispatch acceptance and keeps its liability. At that last locked check rehash the retained open body, compare PD, terms, POST, mapping, original receipt and current time/actor, commit the sole `issued → dispatch-started` CAS and fsync ticket and registry checkpoint, then admit exactly one local execution POST of **those same bytes** using only the inherited body description and the sendfile witness below. Keep this critical section through the single client handoff on the pinned socket, including the release of its last required send or an aborted/unknown send. No queued send permission survives close. A crash after the durable prefix but before handoff has one CAS and zero requests with continuous coverage through shutdown. Apply the reader-loss oracle to any gap. No redirects, resend, retry or credential refresh. Record known or unknown outcome separately from the irreversible state `closed`. Reopening any previously allocated ticket is inspection-only, including an issued ticket before first send. A stale holder cannot resume. The unchanged method checks a live scoped Owner with AuthorizeTask, lifecycle and exact raw terms and makes equal record replay idempotent. A1, equality to the original task actor for provisioning and single use of the external allocation come from the surrounding checks. The paid produce method separately checks the original task actor. B:699–765, CC:603–610."]]
[63,64,["The uninterrupted custody invocation holds an exclusive open-file-description lock on the ticket. CAS `allocated → provisioning` under the campaign lock and the sole ticket holder's serialized gate. Its sole winner passes the **open locked ticket as an inherited descriptor** at a fixed descriptor number to just one exec of the pinned four-argument example. No ticket pathname, descriptor number or registry selection comes from argv. All other children close this descriptor on exec. The still-running custody CAS winner records its birth identity, designates the one child at spawn and verifies the child's kernel peer identity on a private per-child channel established after birth as specified in the independent handoff protocol below. The example requires that live winner's one-shot acknowledgement of this child, fd and ticket-prefix hash before the method call. Loss of either endpoint consumes the right. An independently opened inode or a new lock after a crash cannot recreate the handoff. The example compares fstat(dev,inode) to a no-follow open of the registry-pinned ticket path, checks the inherited open description owns the lock using the independent descriptor-identity and lock queries below, and requires the unique current state `provisioning`. Validate the registry prefix/anchor, R and DB identities, ticket PD/PM, TERMS digest, authorized POST digest and Owner-session identity. Rehash the pinned terms and POST. Resolve the current scoped actor from the private session and compare it to both acceptance and the original task actor. File identity alone cannot establish that equality. Recheck original receipt/order/lifecycle. Invoke `provision_b3_order` once on exact operands. Close and the child's outcome append also use the holder's one-at-a-time gate. Refuse any forward transition from closed; record a late observed outcome only as evidence. The example appends success `provisioned` or refusal/unknown and fsyncs the ticket **before exiting**. A competing open cannot obtain provisioning. Failure or crash while provisioning leaves a consumed/unknown right, even if a B3 receipt exists."]]
[61,62,["Under one exclusive campaign lock resolve the effective acceptance as the terminal record of the longest fully authenticated chain rooted at GENESIS. Validate every predecessor digest, complete mapping and owner affirmative. A record with a missing or unauthenticated predecessor is never effective. Ambiguous longest tips or inconsistent checkpoints block allocation and dispatch. Check the selected entry is eligible under that tip, its PD, PM, M, root and receipt agree, and the entire durable history permits the unique index/O/grant/request with every prior liability retained. A withdrawn index refuses before allocation with zero new claims, method transactions and sends. Append and fsync the allocation claim in the registry before creating the ticket. The earliest durable claim consumes the index. A torn prefix, orphan file, disagreement between journals, lost holder or unexplained gap closes the campaign to sends. Retain both prefixes for inspection. No repair to an earlier state. Authorized revisions retain their immutable proposal/acceptance under E/W3/revisions/<revision>/ with new PD and authenticated anchor linked from this same registry. Old tickets never move to the new PD. An amendment cannot reset totals or free a spent slot. Serialize publication of each effective revision under this same campaign lock. Withdrawal never frees a slot, resets a total or releases a liability."]]
[56,57,["| On accepted terms, before allocation | `E/W3/registry.json`. One locked append-only stream of complete UTF-8 JSON records, one per LF, despite the filename. Each record binds its sequence, previous prefix SHA-256, byte length of that prefix and campaign identity. Hash the exact new prefix through its LF. | Append and independently checkpoint each authenticated acceptance, including its predecessor and complete mapping, before it can take effect. Pin PM, PD, acceptance hash, six-field terms-file SHA-256, authorized POST-body SHA-256, allocation index, grant/order/lifecycle, expected R/DB/I/D_ID, ticket directory and private Owner-session file identity (dev/inode/owner/mode; custody also pins its sealed CLI view). A session file identity is metadata. Retain previous entries and totals. |"]]
````

`docs/acceptance/b4/register.tsv`

````jsonl
[3,5,["LV03\tW4-issuance-live-decision\tNOT-RUN\t$A_E/LV03/issuance.json\tEffective authenticated acceptance and eligible mapping, campaign registry, inherited ticket, preflight and independent scoped zeros precede dispatch with one reader-counted PROVISION exec and one method transaction","LV04\tW4-issuance-live-decision\tNOT-RUN\t$A_E/LV04/execution.json\tOne revalidated dispatch CAS and one owner/service POST bind one consumed engine triple to the owned collected result with the inherited immutable body transferred by witnessed sendfile and independently matched at F under the ticket close gate"]]
````

`docs/acceptance/b4/w1/manifest.tsv` (before round 4)

````tsv
sha256	git_blob_sha1	bytes	lines	repository_path
5a2b5b16fac6173a5832db58b19e785a5ad4d66da677899a8c3c6f0244752126	ad6ae08f13c539577dcff1c5346b38e4d1cad8c7	154083	495	docs/acceptance/b4/w1-contract.md
712384572c16e501244756898203059155973e3d6c5dad442cee3ca5103a17dc	063ad3adfd8a68b1b72e2db8c3204c04739b3c8f	3873	22	docs/acceptance/b4/register.tsv
58c6f782717100e726d278b07f96e85a8eea8f660bc96e858a48ccddafc99f7a	8176589539986b4823c9ed6437f48c9c65a932be	38033	187	docs/acceptance/b4/w1/source-review.md
0b66df278a703d1204450d825d25618e249aa69b3efc910b7afca09b8906aab0	b165972737f334ba2b3149f5e7280c420be29d7a	129304	337	docs/acceptance/b4/w1/amendments.md
8c96b41b2b3edeb72545e464a76301ad896a78491cc2687300e03ca6a862bd2d	9f41aed39cd25264e33dc1cd8aa27693e068e37a	56755	189	docs/design/b4-live-release-qualification.md
````

</details>

## W2-1a-D1 · 2026-12-10 · Select the pinned provisioning example explicitly

**Old (C:23)** The example uses a separate W2 tree/target and `cargo build --locked --offline -j 1 -p foundry --features product-pack-pins --example b4-provision`.

**New (C:23)** The example uses a separate W2 tree/target and `cargo build --locked --offline -j 1 -p foundry --features product-pack-pins,b4-provision --example b4-provision`.

**Rationale** Unfiltered package tests build examples. The separate required feature lets the existing regression lane compile its selected targets without a campaign registry pin. Selecting G1 requires the build-time pin.

**Authority** Parent D1 under Discord 1580236605610921985 (“권고대로 a b”). Independent review pending under C:5. Affected rows: none. Invalidated observations: none. The preimage and its manifest are retained in commit d1595162c0ff1dde8b0389a3ec00e1635928d8dd.

## W2-1b-a-A1 · 2026-12-10 · Pin the authorized POST description before allocation

**Old** C:31,57–60,64 required a pinned POST digest, immutable read-only backing and an inherited description. W2-1a opened the private POST pathname for the G1 rehash. The descriptor table specified ticket 3 and acknowledgement 4.

**New** C:31,57–60,64 add the body on fd 5 to the fixed child ABI. Custody seals the authorized bytes on a 0600 memfd before allocation and retains an O_RDONLY description. G1 verifies all four required seal bits, regular type, tmpfs, zero links, euid, mode, exact dev/inode, byte length up to 8192, actual seal mask and authorized SHA-256. It hashes with positional reads. The original private path retains its chain pin and G1 opens it only with O_PATH and O_NOFOLLOW. Registry operands and each ticket binding carry the required closed object `body_description = {dev,ino,len,seals}`. The independent reader must still prove open-description continuity through dispatch under C:60,66,436.

**Rationale and authority** Host probe 8 measured immutable backing with the seal set on tmpfs. It also found that a writable open can succeed while writes return EPERM, so an open refusal would be the wrong body test. The O_RDONLY survivor realizes C:60 and leaves one description for G1, the independent reader's KCMP_FILE comparison and LV04. The parent specified A1 under Discord 1580236605610921985. Affected rows LV03, LV04 and their negative rehearsals. Invalidated B4 observations: none. Independent review under C:5 is pending.

See W2-1b-a-A1-R1 below for the 2026-12-13 correction.

## W2-1b-a-A2 · 2026-12-10 · Witness the private CLI view on tmpfs

**Old** C:35 required custody to “seal the view against changes”. W2-1a accepted write/grow/shrink seals or a read-only mount. F requires a real regular pathname at M:669–687.

**New** C:35 specifies the private 0700 directory, distinct pinned single-link owner file, exact mode 0400, tmpfs, custody read lease and G1's same-parent no-follow nonblocking write-open refusal with EACCES or EAGAIN. A successful write open refuses as `writable_view`. Any other write-open errno refuses as `view_write_errno`. The no-follow identity recheck precedes bearer use. Only custody opens the original session for bytes. Custody handles or ignores SIGIO and must retain and verify the lease across child use.

**Rationale and authority** Host probes 2, 6 and 7 rule out the proposed unprivileged mount procedure. Probe 8 shows that a proc memfd operand is a magic link. Probes 9 and 9c establish a CLI-compatible regular-file operand, mode-based EACCES and a lease conflict returning EAGAIN. Together the pinned owner-only file, read lease and measured refusal realize G5 within the controlled custody lifetime. EACCES alone cannot attest a lease. The owner UID can chmod the inode. A lease can break, so custody must close admission on lease loss. G6 excludes single-UID exclusivity. Parent A2 under the same scope anchor. Affected rows LV01–04, LV10 and LV12 where private CLI operands are used. Invalidated B4 observations: none. Independent review pending.

See W2-1b-a-A2-R1 below for the 2026-12-13 correction.

## W2-1b-a-A3 · 2026-12-10 · Exercise the G1 predicates on real fixture backings

**Old** The W2-1a serial example suite used ordinary worktree scratch files for journals and locks. It did not exercise the C:35 CLI view predicate or the C:60 inherited body.

**New** The example exercises the memfd and session predicates with synthetic data. View tests look for a writable tmpfs in order at /run/user/<euid>, /dev/shm, TMPDIR and /tmp, create an owned 0700 test directory and remove it on exit. Absence fails the suite. The lease test ignores SIGIO during the lease. The fallback locations are fixture parents. All production ancestor and identity checks in C:35,50 still apply.

**Rationale and authority** Parent A3 realizes the C:182–203 measurement distinction between a bounded fixture and a witnessed live row. A4 retains the W2-1a ticket protocol, campaign lock, CAS and compile-time selection under C:23,62–66. Affected fixture rehearsals for LV03–04. Invalidated B4 observations: none. Independent review pending. The W2-1a contract preimage is HEAD d1595162c0ff1dde8b0389a3ec00e1635928d8dd with the W2-1a-D1 amendment above applied at C:23.

See W2-1b-a-A3-R1 below for the 2026-12-13 correction.

## W2-1b-a-R1 · 2026-12-13 · Correction after amendment review R1

**Authority and rationale.** Owner continuation 1581637348616048862 under 1580236605610921985 authorizes this correction. Independent amendment review R1 withheld acceptance. A1 and A2 require line-exact old and new text under C:5. LV07 depends on A2. A3 requires a confined tmpfs fixture and an accurate implementation record. The corrected entries await independent adjudication.

**Changes.** This ledger adds one pointer to each original A1, A2 and A3 entry and the three sub-entries below. In `crates/foundry/examples/b4-provision.rs`, test-only `Scratch::view_tmpfs`, `fixture_parent`, `fixture_openat`, `ViewScratch` and its two session-view callers bind fixture selection, use and cleanup to verified directories. The W1 manifest refreshes the ledger member. The W2-1b-a report records the verification and outstanding host measurement.

**Rows and observations.** A1 concerns LV03 and LV04 and their negative rehearsals. A2 concerns LV01, LV02, LV03, LV04, LV07, LV10 and LV12. A3 concerns the LV03 and LV04 fixture rehearsals. Invalidated B4 row observations: none. All 21 rows are NOT-RUN. The earlier 23-test result belongs to the pre-correction source. It supplies no confinement measurement for the corrected fixture.

### W2-1b-a-A1-R1 · 2026-12-13 · Authorized POST description

For A1 and A2, old text comes from `d1595162c0ff1dde8b0389a3ec00e1635928d8dd:docs/acceptance/b4/w1-contract.md`. New text comes from the working copy of the same file (SHA-256 `c5f438a78f7ef2ffc49fd9d9d6f407d0bfc435e89ff57dd618bdef04a0f2f4b9`). Each block contains one complete contract line. The original A1 rationale, authority and affected rehearsals apply. Invalidated B4 observations: none.

**C:31 old**

````text
| G1 · bounded adapter | Inside custody only, `"$PROVISION" --root "$R" --db "$DB" --session-file "$OWNER_SESSION" --record "$TERMS"`. The separately built, hash-pinned example exposes only these four arguments. It performs the locked descriptor handoff below, checks B3 profile, configured I/D_ID and existing-only `ProductStore::open_b3(R,DB,ProductConfig{installation_id:I,database_id:D_ID})`, then reads the owned private regular bearer view with a 1024-byte bound and trims trailing CR/LF only. Require exactly 64 ASCII hex characters or refuse before hashing. Hash the accepted bytes unchanged inside G1. The example resolves the internal session digest and requires the accepted actor and original task receipt actor to match. Require a current Owner, original scope/lifecycle, identical raw U even if C agrees, six exact fields and max_attempts=1. Deny invalid/stale session, foreign allocation/store, changed terms, duplicate/unknown fields, service substitution or injected produce limits. B:646–765, CC:603–610, P:3589–3617, SR:561–575, M:669–686. |
````

**C:31 new**

````text
| G1 · bounded adapter | Inside custody only, `"$PROVISION" --root "$R" --db "$DB" --session-file "$OWNER_SESSION" --record "$TERMS"`. The separately built, hash-pinned example exposes only these four arguments. It inherits the locked ticket on fd 3, child acknowledgement channel on fd 4 and sealed authorized body description on fd 5. It performs the locked descriptor handoff below, checks B3 profile, configured I/D_ID and existing-only `ProductStore::open_b3(R,DB,ProductConfig{installation_id:I,database_id:D_ID})`, then reads the owned private regular bearer view with a 1024-byte bound and trims trailing CR/LF only. Require exactly 64 ASCII hex characters or refuse before hashing. Hash the accepted bytes unchanged inside G1. The example resolves the internal session digest and requires the accepted actor and original task receipt actor to match. Require a current Owner, original scope/lifecycle, identical raw U even if C agrees, six exact fields and max_attempts=1. Deny invalid/stale session, foreign allocation/store, changed terms, duplicate/unknown fields, service substitution or injected produce limits. B:646–765, CC:603–610, P:3589–3617, SR:561–575, M:669–686. |
````

**C:57 old**

````text
| On accepted terms, before allocation | `E/W3/registry.json`. One locked append-only stream of complete UTF-8 JSON records, one per LF, despite the filename. Each record binds its sequence, previous prefix SHA-256, byte length of that prefix and campaign identity. Hash the exact new prefix through its LF. | Append each authenticated record with its predecessor and complete mapping. Independently checkpoint the registry prefix and the single effective digest and mapping. Appending an off-branch record preserves the effective checkpoint. Pin PM, PD, acceptance hash, six-field terms-file SHA-256, authorized POST-body SHA-256, allocation index, grant/order/lifecycle, expected R/DB/I/D_ID, ticket directory and private Owner-session file identity (dev/inode/owner/mode; custody also pins its sealed CLI view). A session file identity is metadata. Retain previous entries and totals. |
````

**C:57 new**

````text
| On accepted terms, before allocation | `E/W3/registry.json`. One locked append-only stream of complete UTF-8 JSON records, one per LF, despite the filename. Each record binds its sequence, previous prefix SHA-256, byte length of that prefix and campaign identity. Hash the exact new prefix through its LF. | Append each authenticated record with its predecessor and complete mapping. Independently checkpoint the registry prefix and the single effective digest and mapping. Appending an off-branch record preserves the effective checkpoint. Pin PM, PD, acceptance hash, six-field terms-file SHA-256, authorized POST-body SHA-256, original private body path/chain and sealed body_description (dev, ino, len, seals), allocation index, grant/order/lifecycle, expected R/DB/I/D_ID, ticket directory and private Owner-session file identity (dev/inode/owner/mode; custody also pins its sealed CLI view). A session file identity is metadata. Retain previous entries and totals. |
````

**C:58 old**

````text
| W4 allocation and every transition | `E/W3/tickets/<index>.json`. Custody creates one exclusive single-link regular inode per named index in the pinned directory. Journal each CAS/outcome as an appended LF-terminated JSON record. Hash each exact durable prefix including LF, with sequence, predecessor digest, registry-entry digest, effective acceptance digest at claim, PD, terms and POST digests. | Only the next expected state can append. Ticket and registry checkpoints are append-only. Fsync each write and containing directory before handoff. Inspection identifies the precise committed prefix, including after a crash. |
````

**C:58 new**

````text
| W4 allocation and every transition | `E/W3/tickets/<index>.json`. Custody creates one exclusive single-link regular inode per named index in the pinned directory. Journal each CAS/outcome as an appended LF-terminated JSON record. Hash each exact durable prefix including LF, with sequence, predecessor digest, registry-entry digest, effective acceptance digest at claim, PD, terms and POST digests, and the exact registry body_description in the ticket binding. | Only the next expected state can append. Ticket and registry checkpoints are append-only. Fsync each write and containing directory before handoff. Inspection identifies the precise committed prefix, including after a crash. |
````

**C:60 old**

````text
All file SHA-256 domains use original octets, without JSON reserialization or digest fields that refer to the containing bytes. The terms digest covers the exact six-field TERMS file; B3's internal framed receipt digest is a separate comparison. The authorized POST digest covers exactly the retained body of the one specified POST at the pinned loopback origin, method, path and content type. It excludes authentication headers. Custody renders the accepted grant/terms and body into exclusive files, verifies every field against the accepted proposal and original receipt, compares broker policy, pins stable open identities and both hashes in the registry **before allocation**. Persist LV03/authorized-post.sha256 and the terms digest before allocation. The original body stays private and immutable. No later render is a dispatch operand. For LV04 the supervisor opens the authorized regular body read-only before allocation. Pin owner, mode, length, dev/inode and read-only backing for the entire run, excluding all writable aliases, mappings and backing-store mutation. The independent reader hashes through this open file description or a stable KCMP_FILE-identical alias and compares the accepted digest. The client inherits that description. An equal pathname or inode alone is insufficient.
````

**C:60 new**

````text
All file SHA-256 domains use original octets, without JSON reserialization or digest fields that refer to the containing bytes. The terms digest covers the exact six-field TERMS file; B3's internal framed receipt digest is a separate comparison. The authorized POST digest covers exactly the retained body of the one specified POST at the pinned loopback origin, method, path and content type. It excludes authentication headers. Custody renders the accepted grant/terms and body into exclusive files, verifies every field against the accepted proposal and original receipt, compares broker policy, pins stable open identities and both hashes in the registry **before allocation**. Persist LV03/authorized-post.sha256 and the terms digest before allocation. The original body stays private and immutable. No later render is a dispatch operand. Before allocation custody copies the exact authorized bytes into a memfd created with MFD_ALLOW_SEALING, sets mode 0600 and adds F_SEAL_SEAL|F_SEAL_WRITE|F_SEAL_GROW|F_SEAL_SHRINK. The supervisor retains one O_RDONLY description of that sealed inode and closes the creating writer. Require fstatfs tmpfs, regular type, nlink 0, owner equal to euid, exact mode 0600, and at most 8192 bytes. The preallocation operands record pins the actual dev, ino, byte length and complete F_GET_SEALS mask, and the ticket repeats them. Pin owner, mode, length, dev/inode and read-only backing for the entire run, excluding all writable aliases, mappings and backing-store mutation. The independent reader hashes through this open file description or a stable KCMP_FILE-identical alias and compares the accepted digest. G1 and the LV04 client inherit that description. G1 checks the original body path only by its pinned no-follow O_PATH metadata. An equal pathname or inode alone is insufficient.
````

**C:64 old**

````text
The uninterrupted custody invocation holds an exclusive open-file-description lock on the ticket. CAS `allocated → provisioning` under the campaign lock and the sole ticket holder's serialized gate. Its sole winner passes the **open locked ticket as an inherited descriptor** at a fixed descriptor number to just one exec of the pinned four-argument example. No ticket pathname, descriptor number or registry selection comes from argv. All other children close this descriptor on exec. The still-running custody CAS winner records its birth identity, designates the one child at spawn and verifies the child's kernel peer identity on a private per-child channel established after birth as specified in the independent handoff protocol below. The example requires that live winner's one-shot acknowledgement of this child, fd and ticket-prefix hash before the method call. Loss of either endpoint consumes the right. An independently opened inode or a new lock after a crash cannot recreate the handoff. The example compares fstat(dev,inode) to a no-follow open of the registry-pinned ticket path, checks the inherited open description owns the lock using the independent descriptor-identity and lock queries below, and requires the unique current state `provisioning`. Validate the registry prefix/anchor, R and DB identities, ticket PD/PM, TERMS digest, authorized POST digest and Owner-session identity. Rehash the pinned terms and POST. Resolve the current scoped actor from the private session and compare it to both acceptance and the original task actor. File identity alone cannot establish that equality. Recheck original receipt/order/lifecycle. Publication of any acceptance record and admission of the designated child into the method serialize on the same campaign lock. The supervisor takes that lock, re-resolves the effective digest and index eligibility, and requires an exact match to the claimed digest and mapping. Only then may it release the child into the method. It keeps the lock until the method commit or refusal is durable. A lost holder or uncertain outcome closes the consumed ticket to further admission. Refuse publication while the supervisor holds the lock. The unchanged B3 method has no acceptance operand. This ordering is a custody and registry requirement. Invoke `provision_b3_order` once on exact operands after release. If withdrawal wins before method admission, close the claimed ticket with zero method entries, new receipts and sends. The claim stays consumed. If the method commits first, retain the observed receipt and consumed slot. A withdrawal published afterwards, before dispatch, makes the dispatch CAS refuse under the superseded digest. Route the ticket to close with zero handoffs. Close and the child's outcome append also use the holder's one-at-a-time gate. Refuse any forward transition from closed; record a late observed outcome only as evidence. The example appends success `provisioned` or refusal/unknown and fsyncs the ticket **before exiting**. A competing open cannot obtain provisioning. Failure or crash while provisioning leaves a consumed/unknown right, even if a B3 receipt exists.
````

**C:64 new**

````text
The uninterrupted custody invocation holds an exclusive open-file-description lock on the ticket. CAS `allocated → provisioning` under the campaign lock and the sole ticket holder's serialized gate. Its sole winner passes the **open locked ticket as an inherited descriptor** at a fixed descriptor number to just one exec of the pinned four-argument example. No ticket pathname, descriptor number or registry selection comes from argv. All other children close this descriptor on exec. The still-running custody CAS winner records its birth identity, designates the one child at spawn and verifies the child's kernel peer identity on a private per-child channel established after birth as specified in the independent handoff protocol below. The example requires that live winner's one-shot acknowledgement of this child, fd and ticket-prefix hash before the method call. Loss of either endpoint consumes the right. An independently opened inode or a new lock after a crash cannot recreate the handoff. The example compares fstat(dev,inode) to a no-follow open of the registry-pinned ticket path, checks the inherited open description owns the lock using the independent descriptor-identity and lock queries below, and requires the unique current state `provisioning`. Validate the registry prefix/anchor, R and DB identities, ticket PD/PM, TERMS digest, authorized POST digest and Owner-session identity. Rehash the pinned terms file and pread the entire inherited fd 5 from offset zero, matching its registry/ticket identity, length, full seal mask and authorized POST SHA-256. Resolve the current scoped actor from the private session and compare it to both acceptance and the original task actor. File identity alone cannot establish that equality. Recheck original receipt/order/lifecycle. Publication of any acceptance record and admission of the designated child into the method serialize on the same campaign lock. The supervisor takes that lock, re-resolves the effective digest and index eligibility, and requires an exact match to the claimed digest and mapping. Only then may it release the child into the method. It keeps the lock until the method commit or refusal is durable. A lost holder or uncertain outcome closes the consumed ticket to further admission. Refuse publication while the supervisor holds the lock. The unchanged B3 method has no acceptance operand. This ordering is a custody and registry requirement. Invoke `provision_b3_order` once on exact operands after release. If withdrawal wins before method admission, close the claimed ticket with zero method entries, new receipts and sends. The claim stays consumed. If the method commits first, retain the observed receipt and consumed slot. A withdrawal published afterwards, before dispatch, makes the dispatch CAS refuse under the superseded digest. Route the ticket to close with zero handoffs. Close and the child's outcome append also use the holder's one-at-a-time gate. Refuse any forward transition from closed; record a late observed outcome only as evidence. The example appends success `provisioned` or refusal/unknown and fsyncs the ticket **before exiting**. A competing open cannot obtain provisioning. Failure or crash while provisioning leaves a consumed/unknown right, even if a B3 receipt exists.
````

### W2-1b-a-A2-R1 · 2026-12-13 · Private CLI view and LV07

**Corrected affected rows.** LV01, LV02, LV03, LV04, LV07, LV10 and LV12. C:228 puts `--service-file "$SERVICE_FILE"` in `SA`. C:252-253 invokes LV07 status using `"${SA[@]}"`. In `scripts/b4/custody.py`, line 569 binds `--service-file $SERVICE_VIEW` in `SA`, and line 594 expands `*SA` in the status template. The fresh status CLI therefore consumes a private service view. The original A2 rationale and authority apply. Invalidated B4 observations: none.

**C:35 old**

````text
| G5 · authenticated client | `custody.py` is the sole credential-bearing adapter. It alone reads the owner/custodian session, service, decision-token, password and key stores and performs every authenticated CLI and HTTP operation, including LV01 bootstrap/login, service configuration, LV02 intake/pack/task, G1 provisioning, LV04 POST, LV07 status, GET-E/GET-R, A2 and the approved replay. Its unchanged private F/PROVISION subprocesses are inside this boundary. Only custody opens original input stores. For a CLI that requires a regular file, custody presents the necessary bounded bytes through a private read-only memory-backed regular-file view under the pinned operand path for that invocation. Check type, owner, mode and identity of source and view, seal the view against changes, give it only to the designated child, then close it. Pin the Owner view through provisioning. Bootstrap/login stdin is private. Login/service/grant outputs go directly to exclusive private paths. Only the issued broker receives its key through the private handoff. No CLI session, credential descriptor, password, key, auth header or session digest reaches lane, observer or E. The human selector is available only at the owner terminal. |
````

**C:35 new**

````text
| G5 · authenticated client | `custody.py` is the sole credential-bearing adapter. It alone reads the owner/custodian session, service, decision-token, password and key stores and performs every authenticated CLI and HTTP operation, including LV01 bootstrap/login, service configuration, LV02 intake/pack/task, G1 provisioning, LV04 POST, LV07 status, GET-E/GET-R, A2 and the approved replay. Its unchanged private F/PROVISION subprocesses are inside this boundary. Only custody opens original input stores. For a CLI that requires a regular file, custody presents the necessary bounded bytes through a private read-only memory-backed regular-file view under the pinned operand path for that invocation. Custody pins separate source and view identities. Create an owned, single-link regular view in a private 0700 tmpfs directory under checked ancestors, close the writer, set mode 0400 and hold a read lease on a read-only fd through child use. Handle or ignore SIGIO before taking the lease and fail closed on loss of the lease. G1 checks its source by no-follow O_PATH metadata and opens only the distinct pinned view for bearer bytes. Its sealed_view predicate requires tmpfs by fstatfs, regular type, nlink 1, euid owner, exact mode 0400 and an O_WRONLY|O_NONBLOCK|O_CLOEXEC|O_NOFOLLOW openat of the same leaf through the same checked parent refused with EACCES or EAGAIN. Success refuses as writable_view and every other write-open errno refuses as view_write_errno. Recheck the leaf identity. Give the view only to the designated child and close it after use. The holder and reader must establish lease continuity independently. Same-UID chmod is within the G6 limitation. Pin the Owner view through provisioning. Bootstrap/login stdin is private. Login/service/grant outputs go directly to exclusive private paths. Only the issued broker receives its key through the private handoff. No CLI session, credential descriptor, password, key, auth header or session digest reaches lane, observer or E. The human selector is available only at the owner terminal. |
````

### W2-1b-a-A3-R1 · 2026-12-13 · Session-view fixture confinement

See W2-1b-a-A3-R2 below for the corrected parent selection, cleanup and scope of the child-open rule.

A3 changes no W1 contract line. C:5 prescribes the contents and independent review of a dated amendment. No contract clause expressly authorizes an implementation-only amendment. C:182-203 describe measurement obligations. Authority for the test change comes from Parent A3 and this owner continuation. A4 retains the ticket protocol, campaign lock, CAS and compile-time selection. Affected fixture rehearsals: LV03 and LV04. Invalidated B4 observations: none.

**Old implementation.** The pre-correction example (SHA-256 `d85020cd9f395f08382af1b82192496f7b866bb9e5c03eceff624a13ff8c4d7d`) opened candidates before checking tmpfs, then created and inspected the child by pathname. Its view fixture used the ordinary `Scratch` destructor.

```rust
        fn view_tmpfs() -> Self {
            use std::os::unix::fs::DirBuilderExt;
            let candidates = [
                Some(PathBuf::from(format!("/run/user/{}", uid()))),
                Some(PathBuf::from("/dev/shm")),
                std::env::var_os("TMPDIR").map(PathBuf::from),
                Some(PathBuf::from("/tmp")),
            ];
            for base in candidates.into_iter().flatten() {
                let Ok(parent) = File::open(&base) else {
                    continue;
                };
                if !tmpfs(&parent) {
                    continue;
                }
                let dir = base.join(format!("b4-view-{:016x}", OsRng.next_u64()));
                if fs::DirBuilder::new().mode(0o700).create(&dir).is_ok() {
                    let scratch = Self(dir);
                    assert_eq!(fs::metadata(&scratch.0).unwrap().mode() & 0o7777, 0o700);
                    return scratch;
                }
            }
            panic!(
                "session-view tests require a writable tmpfs in /run/user/<uid>, /dev/shm, TMPDIR or /tmp"
            );
        }
```

```rust
    impl Drop for Scratch {
        fn drop(&mut self) {
            fs::remove_dir_all(&self.0).unwrap();
        }
    }
```

**Corrected implementation.** The only candidates are the effective user's runtime directory and `/dev/shm`, in that order. `fixture_parent` checks canonical spelling and mount metadata before open, rejects mount aliases and uses `openat2` with symlink traversal disabled throughout resolution. The opened inode must match the metadata lookup. The descriptor must identify tmpfs and satisfy the owner/mode rule (effective UID and no group/other access for the runtime directory, root ownership and the sticky bit for shared memory).

```rust
        fn view_tmpfs() -> ViewScratch {
            let runtime = PathBuf::from(format!("/run/user/{}", uid()));
            for (base, shared) in [(runtime.as_path(), false), (Path::new("/dev/shm"), true)] {
                let Some(parent) = fixture_parent(base, shared) else {
                    continue;
                };
                let name = CString::new(format!("b4-view-{:016x}", OsRng.next_u64())).unwrap();
                if unsafe { libc::mkdirat(parent.as_raw_fd(), name.as_ptr(), 0o700) } != 0 {
                    continue;
                }
                let dir = fixture_openat(parent.as_raw_fd(), &name, DIR_FLAGS, 0).unwrap();
                let m = dir.metadata().unwrap();
                assert_eq!((m.uid(), m.mode() & 0o7777), (uid(), 0o700));
                return ViewScratch {
                    parent,
                    name,
                    dir,
                    identity: (m.dev(), m.ino()),
                };
            }
            panic!(
                "session-view tests require a permitted writable tmpfs at /run/user/<euid> or /dev/shm"
            );
        }
```

The view tests operate relative to the retained child descriptor. Child opens refuse symlinks and mount crossings. Cleanup checks the named child against its recorded device and inode before unlinking the two known fixture leaf names and again immediately before removing the directory through the retained parent. A failed identity check stops cleanup and fails the test.

```rust
        fn check_identity(&self) {
            let current =
                fixture_openat(self.parent.as_raw_fd(), &self.name, DIR_FLAGS, 0).unwrap();
            let m = current.metadata().unwrap();
            assert_eq!((m.dev(), m.ino()), self.identity, "view fixture replaced");
        }
```

```rust
    impl Drop for ViewScratch {
        fn drop(&mut self) {
            self.check_identity();
            for leaf in [c"view", c"other"] {
                if unsafe { libc::unlinkat(self.dir.as_raw_fd(), leaf.as_ptr(), 0) } != 0 {
                    assert_eq!(
                        io::Error::last_os_error().raw_os_error(),
                        Some(libc::ENOENT)
                    );
                }
            }
            self.check_identity();
            assert_eq!(
                unsafe {
                    libc::unlinkat(
                        self.parent.as_raw_fd(),
                        self.name.as_ptr(),
                        libc::AT_REMOVEDIR,
                    )
                },
                0
            );
        }
    }
```

### W2-1b-a-A3-R2 · 2026-12-13 · Bind fixture selection and cleanup to directory descriptors

See W2-1b-a-A3-R3 below for the exact-mount-point visibility rule and cleanup of the original name.

**Scope and authority.** This task implements Parent A3 under owner continuation `1581637348616048862` (“do as suggested”), under `1580236605610921985` (“권고대로 a b”). The change concerns the synthetic LV03/LV04 session-view rehearsals in `crates/foundry/examples/b4-provision.rs`. Affected register rows and invalidated B4 observations are both **none**. R2 closed the absence of an express C:5 implementation-only clause as an authority qualification covered by Parent A3 and the continuation.

**Binding sentence from R2.** “The correction must exclude protected targets and aliases before opening them, bind creation and cleanup to the verified directory identity, and retain the hard failure when no permitted writable tmpfs exists.”

**Rationale and search rule.** The old `canonicalize` traversed symlinks. Its mount-table check preceded a separate absolute directory open, and the later inode comparison could detect a substitution only after that open. The two candidate spellings are fixed, first `/run/user/<euid>` and then `/dev/shm`. The search takes no directory from the environment. It consults its mount namespace before looking up either candidate. It selects a covering whole-tmpfs mount, excludes intervening or stacked mount points and rejects another entry on the same device whose filesystem root also presents the candidate directory.

The first lookup acquires only a metadata descriptor for that mount point. `O_PATH|O_DIRECTORY` suffices for descriptor stat, descent and relative creation. `openat2` refuses symlink traversal. An empty-path `statx` must confirm mount-root attribute support, the mount-root bit, the table's mount ID and its device. `fstatfs` must identify tmpfs. Each remaining component opens relative to the preceding descriptor with symlinks and mount crossings forbidden. At the final descriptor, the runtime directory must belong to the effective UID and grant no group or other permissions. Shared memory must belong to UID 0 and have the sticky bit. The descriptor must identify tmpfs on the acquired mount. Its mount ID selects the entry in a fresh mount table, where its device, mount point and single presentation are checked again. A successful `mkdirat` on this same descriptor establishes writability. Exhaustion still panics with the required message in both tests.

**Wording correction to A3-R1.** Replace “Child opens refuse symlinks and mount crossings.” with “Fixture helper opens relative to a directory descriptor refuse symlinks and mount crossings.” The production `sealed_view` write probe uses `openat` with `O_NOFOLLOW` and has no mount-crossing restriction.

**Cleanup and residual limits.** After checking the original name against the retained child's device and inode, cleanup claims the name with `renameat2(RENAME_NOREPLACE)` under the retained parent. A collision fails before any leaf removal. The claimed name must match the retained child before removal of the two known leaves through the child descriptor. Cleanup checks the claimed name again immediately before `unlinkat(AT_REMOVEDIR)`. A failed claim or identity check stops further removal and fails the test. Claiming the entry moves cleanup away from the original name, so a subsequent replacement at the original name is outside the removal operation.

A same-UID process can still replace the tombstone between the last identity check and removal. Linux takes a name for this operation. It removes only an empty directory and refuses a mount point. The permitted fixture parents are tmpfs filesystems that hold no protected path as an empty directory under the stated fixture layout. Mount-table checks describe presentations visible in this namespace at inspection time. A mount change during initial acquisition can cause a metadata-only descriptor for a different mount to be obtained and rejected. A later change to mount topology can add a presentation after the last check. The retained descriptors continue to identify the objects on which the fixture operates.

**Exact Rust text.** The old blocks come from the preserved `b4-w2-amd-corr2-pre/b4-provision.rs` (SHA-256 `a1c8406c282bacc5539e0111c01e4718b72528e1fc17f47339b2062b0c0fbd5d`). The new blocks come from the working example (SHA-256 `bb5458d60b06024224598dce7432095b7401570165b859b5c51269e67845e23b`). The blocks include their source indentation and terminating LF.

**Parent selection · Old**

```rust
    fn fixture_parent(base: &Path, shared: bool) -> Option<File> {
        if base.canonicalize().ok()? != base {
            return None;
        }
        let before = base.symlink_metadata().ok()?;
        // A bind mount can have a canonical spelling. Locate the whole filesystem
        // at its namespace mount and exclude other presentations of this directory.
        let device = format!(
            "{}:{}",
            libc::major(before.dev()),
            libc::minor(before.dev())
        );
        let info = fs::read_to_string("/proc/self/mountinfo").ok()?;
        let mounts = info.lines().filter_map(|line| {
            let mut fields = line.split_ascii_whitespace();
            if fields.nth(2)? != device {
                return None;
            }
            Some((fields.next()?, fields.next()?))
        });
        let relative = mounts.clone().find_map(|(root, point)| {
            if root == "/" {
                base.strip_prefix(point).ok()
            } else {
                None
            }
        })?;
        let inside = Path::new("/").join(relative);
        if mounts
            .filter(|(root, point)| inside.starts_with(root) || base.starts_with(point))
            .count()
            != 1
        {
            return None;
        }
        let path = CString::new(base.as_os_str().as_encoded_bytes()).ok()?;
        let parent = fixture_openat(libc::AT_FDCWD, &path, DIR_FLAGS, 0).ok()?;
        let m = parent.metadata().ok()?;
        let permitted = if shared {
            m.uid() == 0 && m.mode() & libc::S_ISVTX != 0
        } else {
            m.uid() == uid() && m.mode() & 0o077 == 0
        };
        (permitted && (m.dev(), m.ino()) == (before.dev(), before.ino()) && tmpfs(&parent))
            .then_some(parent)
    }
```

**Parent selection · New**

```rust
    struct FixtureMount<'a> {
        id: u64,
        device: (u32, u32),
        root: &'a Path,
        point: &'a Path,
        fs_type: &'a str,
    }

    fn fixture_mounts(info: &str) -> Option<Vec<FixtureMount<'_>>> {
        info.lines()
            .map(|line| {
                let (mount, filesystem) = line.split_once(" - ")?;
                let mut fields = mount.split_ascii_whitespace();
                let id = fields.next()?.parse().ok()?;
                let (major, minor) = fields.nth(1)?.split_once(':')?;
                Some(FixtureMount {
                    id,
                    device: (major.parse().ok()?, minor.parse().ok()?),
                    root: Path::new(fields.next()?),
                    point: Path::new(fields.next()?),
                    fs_type: filesystem.split_ascii_whitespace().next()?,
                })
            })
            .collect()
    }

    impl FixtureMount<'_> {
        fn permits(&self, base: &Path, mounts: &[FixtureMount<'_>]) -> bool {
            let Ok(relative) = base.strip_prefix(self.point) else {
                return false;
            };
            let inside = Path::new("/").join(relative);
            self.root == Path::new("/")
                && self.fs_type == "tmpfs"
                && !mounts.iter().any(|other| {
                    other.id != self.id
                        && ((other.point.starts_with(self.point) && base.starts_with(other.point))
                            || (other.device == self.device && inside.starts_with(other.root)))
                })
        }
    }

    fn fixture_statx(dir: &File) -> Option<libc::statx> {
        let mut stat = unsafe { mem::zeroed() };
        let rc = unsafe {
            libc::statx(
                dir.as_raw_fd(),
                c"".as_ptr(),
                libc::AT_EMPTY_PATH,
                libc::STATX_BASIC_STATS | libc::STATX_MNT_ID,
                &mut stat,
            )
        };
        (rc == 0 && stat.stx_mask & libc::STATX_MNT_ID != 0).then_some(stat)
    }

    fn fixture_parent(base: &Path, shared: bool) -> Option<File> {
        let info = fs::read_to_string("/proc/self/mountinfo").ok()?;
        let mounts = fixture_mounts(&info)?;
        let mount = mounts.iter().find(|m| m.permits(base, &mounts))?;
        let path = CString::new(mount.point.as_os_str().as_encoded_bytes()).ok()?;
        let flags = libc::O_PATH | libc::O_DIRECTORY;
        let mut parent = fixture_openat(libc::AT_FDCWD, &path, flags, 0).ok()?;
        let root = fixture_statx(&parent)?;
        let attr = libc::STATX_ATTR_MOUNT_ROOT as u64;
        if root.stx_attributes_mask & root.stx_attributes & attr == 0
            || root.stx_mnt_id != mount.id
            || (root.stx_dev_major, root.stx_dev_minor) != mount.device
            || !tmpfs(&parent)
        {
            return None;
        }
        for component in base.strip_prefix(mount.point).ok()?.iter() {
            let name = CString::new(component.as_encoded_bytes()).ok()?;
            parent = fixture_openat(parent.as_raw_fd(), &name, flags, 0).ok()?;
        }

        let stat = fixture_statx(&parent)?;
        let m = parent.metadata().ok()?;
        let permitted = if shared {
            m.uid() == 0 && m.mode() & libc::S_ISVTX != 0
        } else {
            m.uid() == uid() && m.mode() & 0o077 == 0
        };
        if !permitted || !tmpfs(&parent) || stat.stx_mnt_id != root.stx_mnt_id {
            return None;
        }
        // Recheck presentations by the retained descriptor's mount ID before mkdirat.
        let info = fs::read_to_string("/proc/self/mountinfo").ok()?;
        let mounts = fixture_mounts(&info)?;
        let current = mounts.iter().find(|m| m.id == stat.stx_mnt_id)?;
        (current.device == (stat.stx_dev_major, stat.stx_dev_minor)
            && current.point == mount.point
            && current.permits(base, &mounts))
        .then_some(parent)
    }
```

**ViewScratch::check_identity · Old**

```rust
        fn check_identity(&self) {
            let current =
                fixture_openat(self.parent.as_raw_fd(), &self.name, DIR_FLAGS, 0).unwrap();
            let m = current.metadata().unwrap();
            assert_eq!((m.dev(), m.ino()), self.identity, "view fixture replaced");
        }
```

**ViewScratch::check_identity · New**

```rust
        fn check_identity(&self, name: &CStr) {
            let current = fixture_openat(self.parent.as_raw_fd(), name, DIR_FLAGS, 0).unwrap();
            let m = current.metadata().unwrap();
            assert_eq!((m.dev(), m.ino()), self.identity, "view fixture replaced");
        }
```

**Drop for ViewScratch · Old**

```rust
    impl Drop for ViewScratch {
        fn drop(&mut self) {
            self.check_identity();
            for leaf in [c"view", c"other"] {
                if unsafe { libc::unlinkat(self.dir.as_raw_fd(), leaf.as_ptr(), 0) } != 0 {
                    assert_eq!(
                        io::Error::last_os_error().raw_os_error(),
                        Some(libc::ENOENT)
                    );
                }
            }
            self.check_identity();
            assert_eq!(
                unsafe {
                    libc::unlinkat(
                        self.parent.as_raw_fd(),
                        self.name.as_ptr(),
                        libc::AT_REMOVEDIR,
                    )
                },
                0
            );
        }
    }
```

**Drop for ViewScratch · New**

```rust
    impl Drop for ViewScratch {
        fn drop(&mut self) {
            let parent = self.parent.as_raw_fd();
            let tombstone =
                CString::new(format!("{}.removing", self.name.to_str().unwrap())).unwrap();
            self.check_identity(&self.name);
            assert_eq!(
                unsafe {
                    libc::renameat2(
                        parent,
                        self.name.as_ptr(),
                        parent,
                        tombstone.as_ptr(),
                        libc::RENAME_NOREPLACE,
                    )
                },
                0,
                "claim view fixture: {}",
                io::Error::last_os_error()
            );
            self.check_identity(&tombstone);
            for leaf in [c"view", c"other"] {
                if unsafe { libc::unlinkat(self.dir.as_raw_fd(), leaf.as_ptr(), 0) } != 0 {
                    assert_eq!(
                        io::Error::last_os_error().raw_os_error(),
                        Some(libc::ENOENT)
                    );
                }
            }
            self.check_identity(&tombstone);
            assert_eq!(
                unsafe { libc::unlinkat(parent, tombstone.as_ptr(), libc::AT_REMOVEDIR) },
                0
            );
        }
    }
```

### W2-1b-a-A3-R3 · 2026-12-13 · Verify the visible mount root before lookup and remove the cleanup rename

See W2-1b-a-A3-R4 below for the mountinfo field boundaries and the scope of the cleanup identity check.

**Authority and scope.** This task implements the remaining part of Parent A3 MUST 1 under owner continuation `1581637348616048862` (“do as suggested”), under `1580236605610921985` (“권고대로 a b”). It changes the synthetic LV03/LV04 session-view fixture in `crates/foundry/examples/b4-provision.rs`. Affected register rows and invalidated B4 observations are both **none**.

**Binding sentence.** “The correction must exclude protected targets and aliases before opening them, bind creation and cleanup to the verified directory identity, and retain the hard failure when no permitted writable tmpfs exists.”

| R3 finding | Check against the preserved example and correction |
|---|---|
| Pre-open visibility | Confirmed. Line 1978 skipped the parent ID. Line 2000 tested mount points at or below the selected point, which missed a covering mount at a strict ancestor. Line 2030 could detect the wrong mount only after line 2026 opened it. `FixtureMount` and `fixture_mounts` now retain the parent ID. `FixtureMount::permits` checks the exact mount point, its aliases and its visible ancestry before any candidate lookup. |
| Descriptor and spelling | Confirmed. Lines 2036–2039 descended from the selected mount. A rename within that mount could keep the descriptor's mount ID while changing which subtree presented its directory. Line 2057 rechecked the original spelling. `fixture_parent` now opens only the exact mount root and verifies that descriptor throughout. |
| Rename side effect | Confirmed. The check at line 2115 preceded the source lookup in the rename at line 2118. `RENAME_NOREPLACE` protected the destination. Line 2130 could detect a different source after moving it. `Drop for ViewScratch` now checks and removes the original name. Cleanup performs no rename. |

**Search rule.** Try only `/run/user/<euid>`, then `/dev/shm`. Before a candidate open, its spelling must equal the mount point of a tmpfs with filesystem root `/`. Reject any second entry at that spelling, including one stacked below the candidate. This retains the earlier refusal of stacked candidates and avoids dependence on table order. Reject any other presentation of `/` on the same device. Follow the candidate's mount-parent IDs to a mount at `/` and require every strict mount-point prefix of the spelling to belong to that chain. A covering mount outside the chain disqualifies the candidate even if the table still lists the hidden mount. If the runtime directory exists inside another mount, the search refuses it before lookup and tries `/dev/shm`.

A qualifying spelling gets one absolute `openat2` with `O_PATH|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC` and `RESOLVE_NO_SYMLINKS`. On that descriptor, check mount-root attribute support and value, mount ID, device, tmpfs, owner and mode. The runtime root must belong to the effective UID and grant no group or other access. The shared root must belong to UID 0 and have the sticky bit. In fresh mountinfo, find the descriptor's mount ID and recheck the device and the full visibility and alias rule at the same spelling. Create through that descriptor with `mkdirat`. Exhausting both candidates still fails each view test with “session-view tests require a permitted writable tmpfs at /run/user/<euid> or /dev/shm”.

**Cleanup guarantee and limits.** Reopen the original child name under the retained parent and compare its device and inode with the retained child. Remove the two known leaves through the retained child descriptor. Repeat the original-name check immediately before `unlinkat(parent, name, AT_REMOVEDIR)`. A failed identity check stops further cleanup. This kernel offers neither an expected-inode condition nor removal through the directory fd. A same-UID process can replace the original entry between the last check and the call. The call removes only an empty directory and refuses a mount point.

Mountinfo describes this namespace at inspection time. A topology change before the absolute lookup can expose a different mount to the metadata open. A change after the fresh inspection can introduce another presentation. Retained descriptors identify the objects used for fixture operations. Actual host candidate selection, syscall operands, successful creation and cleanup, residue and forced exhaustion require measurement. A trace without concurrent replacement cannot demonstrate atomic final removal. Live descriptor continuity, lease continuity and independent reader acknowledgements remain unmeasured.

**Exact Rust text.** The old source is `/home/cosmo/foundry/.hermes/evidence/plan-review-20261129/b4-w2-amd-corr3-pre/b4-provision.rs` (SHA-256 `bb5458d60b06024224598dce7432095b7401570165b859b5c51269e67845e23b`). The new source is `crates/foundry/examples/b4-provision.rs` (SHA-256 `405e53f64918afb8cb693d8efe2c95e699db62b7c39c5529babe9215d7a9ebc9`). Each quotation includes its source indentation and final LF.

**Mount table and visibility · old**

```rust
    struct FixtureMount<'a> {
        id: u64,
        device: (u32, u32),
        root: &'a Path,
        point: &'a Path,
        fs_type: &'a str,
    }

    fn fixture_mounts(info: &str) -> Option<Vec<FixtureMount<'_>>> {
        info.lines()
            .map(|line| {
                let (mount, filesystem) = line.split_once(" - ")?;
                let mut fields = mount.split_ascii_whitespace();
                let id = fields.next()?.parse().ok()?;
                let (major, minor) = fields.nth(1)?.split_once(':')?;
                Some(FixtureMount {
                    id,
                    device: (major.parse().ok()?, minor.parse().ok()?),
                    root: Path::new(fields.next()?),
                    point: Path::new(fields.next()?),
                    fs_type: filesystem.split_ascii_whitespace().next()?,
                })
            })
            .collect()
    }

    impl FixtureMount<'_> {
        fn permits(&self, base: &Path, mounts: &[FixtureMount<'_>]) -> bool {
            let Ok(relative) = base.strip_prefix(self.point) else {
                return false;
            };
            let inside = Path::new("/").join(relative);
            self.root == Path::new("/")
                && self.fs_type == "tmpfs"
                && !mounts.iter().any(|other| {
                    other.id != self.id
                        && ((other.point.starts_with(self.point) && base.starts_with(other.point))
                            || (other.device == self.device && inside.starts_with(other.root)))
                })
        }
    }
```

**Mount table and visibility · new**

```rust
    struct FixtureMount<'a> {
        id: u64,
        parent_id: u64,
        device: (u32, u32),
        root: &'a Path,
        point: &'a Path,
        fs_type: &'a str,
    }

    fn fixture_mounts(info: &str) -> Option<Vec<FixtureMount<'_>>> {
        info.lines()
            .map(|line| {
                let (mount, filesystem) = line.split_once(" - ")?;
                let mut fields = mount.split_ascii_whitespace();
                let id = fields.next()?.parse().ok()?;
                let parent_id = fields.next()?.parse().ok()?;
                let (major, minor) = fields.next()?.split_once(':')?;
                Some(FixtureMount {
                    id,
                    parent_id,
                    device: (major.parse().ok()?, minor.parse().ok()?),
                    root: Path::new(fields.next()?),
                    point: Path::new(fields.next()?),
                    fs_type: filesystem.split_ascii_whitespace().next()?,
                })
            })
            .collect()
    }

    impl FixtureMount<'_> {
        fn permits(&self, base: &Path, mounts: &[FixtureMount<'_>]) -> bool {
            let root = Path::new("/");
            if self.point != base || self.root != root || self.fs_type != "tmpfs" {
                return false;
            }
            // A stacked candidate is ambiguous. Another whole-root presentation is an alias.
            if mounts.iter().any(|other| {
                other.id != self.id
                    && (other.point == base || (other.device == self.device && other.root == root))
            }) {
                return false;
            }

            // Every covering mount must lie on the candidate's route to the namespace root.
            let mut ancestors = HashSet::new();
            let mut current = self;
            while let Some(parent) = mounts.iter().find(|m| m.id == current.parent_id) {
                if parent.id == current.id {
                    break;
                }
                if !ancestors.insert(parent.id) {
                    return false;
                }
                current = parent;
            }
            current.point == root
                && mounts.iter().all(|other| {
                    other.id == self.id
                        || !base.starts_with(other.point)
                        || ancestors.contains(&other.id)
                })
        }
    }
```

**Candidate descriptor · old**

```rust
    fn fixture_parent(base: &Path, shared: bool) -> Option<File> {
        let info = fs::read_to_string("/proc/self/mountinfo").ok()?;
        let mounts = fixture_mounts(&info)?;
        let mount = mounts.iter().find(|m| m.permits(base, &mounts))?;
        let path = CString::new(mount.point.as_os_str().as_encoded_bytes()).ok()?;
        let flags = libc::O_PATH | libc::O_DIRECTORY;
        let mut parent = fixture_openat(libc::AT_FDCWD, &path, flags, 0).ok()?;
        let root = fixture_statx(&parent)?;
        let attr = libc::STATX_ATTR_MOUNT_ROOT as u64;
        if root.stx_attributes_mask & root.stx_attributes & attr == 0
            || root.stx_mnt_id != mount.id
            || (root.stx_dev_major, root.stx_dev_minor) != mount.device
            || !tmpfs(&parent)
        {
            return None;
        }
        for component in base.strip_prefix(mount.point).ok()?.iter() {
            let name = CString::new(component.as_encoded_bytes()).ok()?;
            parent = fixture_openat(parent.as_raw_fd(), &name, flags, 0).ok()?;
        }

        let stat = fixture_statx(&parent)?;
        let m = parent.metadata().ok()?;
        let permitted = if shared {
            m.uid() == 0 && m.mode() & libc::S_ISVTX != 0
        } else {
            m.uid() == uid() && m.mode() & 0o077 == 0
        };
        if !permitted || !tmpfs(&parent) || stat.stx_mnt_id != root.stx_mnt_id {
            return None;
        }
        // Recheck presentations by the retained descriptor's mount ID before mkdirat.
        let info = fs::read_to_string("/proc/self/mountinfo").ok()?;
        let mounts = fixture_mounts(&info)?;
        let current = mounts.iter().find(|m| m.id == stat.stx_mnt_id)?;
        (current.device == (stat.stx_dev_major, stat.stx_dev_minor)
            && current.point == mount.point
            && current.permits(base, &mounts))
        .then_some(parent)
    }
```

**Candidate descriptor · new**

```rust
    fn fixture_parent(base: &Path, shared: bool) -> Option<File> {
        let info = fs::read_to_string("/proc/self/mountinfo").ok()?;
        let mounts = fixture_mounts(&info)?;
        let mount = mounts.iter().find(|m| m.permits(base, &mounts))?;
        let path = CString::new(mount.point.as_os_str().as_encoded_bytes()).ok()?;
        let flags = libc::O_PATH | libc::O_DIRECTORY;
        let parent = fixture_openat(libc::AT_FDCWD, &path, flags, 0).ok()?;
        let stat = fixture_statx(&parent)?;
        let attr = libc::STATX_ATTR_MOUNT_ROOT as u64;
        let m = parent.metadata().ok()?;
        let permitted = if shared {
            m.uid() == 0 && m.mode() & libc::S_ISVTX != 0
        } else {
            m.uid() == uid() && m.mode() & 0o077 == 0
        };
        if stat.stx_attributes_mask & stat.stx_attributes & attr == 0
            || stat.stx_mnt_id != mount.id
            || (stat.stx_dev_major, stat.stx_dev_minor) != mount.device
            || !tmpfs(&parent)
            || !permitted
        {
            return None;
        }
        // Recheck presentations by the retained descriptor's mount ID before mkdirat.
        let info = fs::read_to_string("/proc/self/mountinfo").ok()?;
        let mounts = fixture_mounts(&info)?;
        let current = mounts.iter().find(|m| m.id == stat.stx_mnt_id)?;
        (current.device == (stat.stx_dev_major, stat.stx_dev_minor)
            && current.permits(base, &mounts))
        .then_some(parent)
    }
```

**Directory cleanup · old**

```rust
    impl Drop for ViewScratch {
        fn drop(&mut self) {
            let parent = self.parent.as_raw_fd();
            let tombstone =
                CString::new(format!("{}.removing", self.name.to_str().unwrap())).unwrap();
            self.check_identity(&self.name);
            assert_eq!(
                unsafe {
                    libc::renameat2(
                        parent,
                        self.name.as_ptr(),
                        parent,
                        tombstone.as_ptr(),
                        libc::RENAME_NOREPLACE,
                    )
                },
                0,
                "claim view fixture: {}",
                io::Error::last_os_error()
            );
            self.check_identity(&tombstone);
            for leaf in [c"view", c"other"] {
                if unsafe { libc::unlinkat(self.dir.as_raw_fd(), leaf.as_ptr(), 0) } != 0 {
                    assert_eq!(
                        io::Error::last_os_error().raw_os_error(),
                        Some(libc::ENOENT)
                    );
                }
            }
            self.check_identity(&tombstone);
            assert_eq!(
                unsafe { libc::unlinkat(parent, tombstone.as_ptr(), libc::AT_REMOVEDIR) },
                0
            );
        }
    }
```

**Directory cleanup · new**

```rust
    impl Drop for ViewScratch {
        fn drop(&mut self) {
            let parent = self.parent.as_raw_fd();
            self.check_identity(&self.name);
            for leaf in [c"view", c"other"] {
                if unsafe { libc::unlinkat(self.dir.as_raw_fd(), leaf.as_ptr(), 0) } != 0 {
                    assert_eq!(
                        io::Error::last_os_error().raw_os_error(),
                        Some(libc::ENOENT)
                    );
                }
            }
            self.check_identity(&self.name);
            assert_eq!(
                unsafe { libc::unlinkat(parent, self.name.as_ptr(), libc::AT_REMOVEDIR) },
                0
            );
        }
    }
```

### W2-1b-a-A3-R4 · 2026-12-14 · Preserve mountinfo pathname fields before lookup

**Authority and scope.** This task implements the remaining part of Parent A3 MUST 1 under owner continuation `1581637348616048862` (“do as suggested”), under `1580236605610921985` (“권고대로 a b”). In the test module of `crates/foundry/examples/b4-provision.rs`, `fixture_mounts` now splits the fields before `" - "` on a single ASCII space. The new test `fixture_mounts_preserves_carriage_return_in_root` checks both pathname fields of one synthetic record. Affected register rows and invalidated observations are both **none**.

**Rationale.** Linux mountinfo separates fields with single ASCII spaces. A carriage return or form feed within field 4 belongs to the filesystem root. R4 correctly found that the old tokenizer could consume the suffix of that root as field 5, the mount point. The visibility check could then miss a covering prefix even in a stable namespace. The mount-ID check would detect the mismatch only after the candidate open. The R3 sentence “A covering mount outside the chain disqualifies the candidate” holds for records parsed by the R4 tokenizer. R4 found that claim too strong for the R3 bytes.

**Conservative refusal.** The predicate checks every strict-prefix mount point in the table. An older, already hidden mount outside the visible parent chain can therefore disqualify a visible candidate. That refusal can force the second candidate or the existing hard failure on exhaustion.

**Cleanup.** In R3, “Remove the two known leaves” and “A failed identity check stops further cleanup” refer to a check on the directory. Cleanup compares the device and inode of the original child name under the retained parent with the retained child's identity. It removes `view` and `other` by name through that verified child directory, tolerating an absent leaf. The leaves' own identities are not re-checked. Cleanup repeats the directory identity check immediately before final removal.

**Limits.** A topology change after inspection can change what the absolute lookup opens or introduce another presentation after the fresh check. A same-UID replacement between the last identity check and the final name-based removal remains possible. Host candidate selection, actual syscall operands, successful fixture creation and removal, and residue require measurement. A synthetic record tests field assignment. Live descriptor and lease continuity and independent reader acknowledgements require separate observations.

**Exact Rust text.** Old text comes from `/home/cosmo/foundry/.hermes/evidence/plan-review-20261129/b4-w2-amd-corr4-pre/b4-provision.rs` (SHA-256 `405e53f64918afb8cb693d8efe2c95e699db62b7c39c5529babe9215d7a9ebc9`). New text comes from `crates/foundry/examples/b4-provision.rs` (SHA-256 `1071d0f78519794dd3f618977a71ef06db621db03afa4f33045a6e0ebe8e8dd2`). The insertion is immediately before `impl FixtureMount<'_>`. Its old block is zero bytes. Its new block includes the separating blank line.

**Mount fields · old**

```rust
                let mut fields = mount.split_ascii_whitespace();
```

**Mount fields · new**

```rust
                let mut fields = mount.split(' ');
```

**Regression test · old**

```rust
```

**Regression test · new**

```rust
    #[test]
    fn fixture_mounts_preserves_carriage_return_in_root() {
        let info = "42 1 0:7 /one\rtwo /mounted rw - tmpfs tmpfs rw\n";
        let mounts = fixture_mounts(info).unwrap();
        assert_eq!(mounts[0].root, Path::new("/one\rtwo"));
        assert_eq!(mounts[0].point, Path::new("/mounted"));
    }

```

## W3-D5 · 2026-12-15 · Bind G4 before LV01 and carry the binding through LV03 issue

**Old** The G4 requirement cell at C:34 previously read as follows.

> `python3 -I scripts/b4/observe.py "$PREP_MANIFEST" "$INDEX" ACTION ID STIMULUS`, where ACTION is arm, before, after or verify, ID is the exact row ID, STIMULUS the row's fixed verb or indexed phase/action described below. arm binds a persistent independent reader and the supervisor before the first owned process runs. Each invocation addresses that same live journal and private acknowledgement channel; before/after snapshot one named stimulus, verify consumes retained samples only. Custodian serializes the ticket CAS outside product. No mutable financial mirror or provider DB access by the reader.

**New** Append the following text in the same C:34 cell, one space after “No mutable financial mirror or provider DB access by the reader.” and before the closing table delimiter.

> Before the first LV01 subject runs, G4 binds the reader and custody supervisor to PM, index, root, boot, births and the initial journal cursor. Only G5’s designated LV01/LV02 preparation operations may run with PD absent. For the C:32 G2-to-custody handoff of those operations, pass the checked, checkpointed index entry and existing non-authorizing operands with PD and allocation explicitly absent. For their G4 samples and acknowledgements, the packet state in C:188 and the common identity in C:199 record PM and the bound index with PD absent and no allocation. After the LV02 seal, custody and reader independently verify the original authenticated acceptance and append its PD and acceptance digest to that same uninterrupted binding before G3 arm. At the C:32 handoff for LV03 issue, require that authenticated PD and verify the claim and allocation are absent at entry; allocation is established only by the durable claim append. The checkpointed index or evidence directory never substitutes for an allocated ticket. Missing continuity closes admission.

**Reason and authority** G4 must observe the first LV01 subject before an authenticated PD exists. Binding the later acceptance to the original preparation lets custody and the reader verify continuity through issue. The wording and transition table are in `w2/w2-1c-b-candidate.md:34–47`. D5 in `w2/w3-decision-attachment.md:47–54` identifies the affected rows and the dated C:5 amendment and review. Owner `lunarpulse_` expressly authorized preparatory adoption at 2026-12-15T08:14:47.702Z in Discord message `1582309940456849501`, following continuation `1582170457300533259` under approval `1580236605610921985`, as recorded in `E/b4-w3-preparatory-authorization.md`. This preparatory authorization binds no amount and is not an A1 affirmative.

**Invalidated observations** None. All 21 register rows are NOT-RUN.

**Affected rows** LV01/LV02 preparation uses the checkpointed PM and index through store preparation, admission and the original receipt seal (C:38,54,70,148,269,273). LV03 binds the authenticated acceptance to that history and checks preflight before allocation (C:55–58,156,277). Downstream provisioning and dispatch rely on the ticket winner and uninterrupted issued holder, with packet-state samples, supervision from birth, independent identity and acknowledgements, and witnesses armed before the dependent operations (C:188–189,197,199,223).

**Review condition** A dated independent C:5 review of this amendment must precede any dependent wiring. The review is pending. Its log is `E/b4-w3-d5-amendment-review.log`.
