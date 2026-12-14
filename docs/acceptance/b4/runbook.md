# B4 operator runbook

## 1. Scope and standing limits

The parent prepares the offline W2 materials. LV01/LV02 prepare one fresh local installation and admission. The owner decides A1 before W4 issuance, A2 after inspecting the collected result and A3 after the Track Q adjudication. Each decision has its own evidence. Standing approval covers preparation. This runbook never authorizes a second paid order, a change to the historical deployment on port 17723, a push, publication or release. Never inspect, probe or signal the historical serve process. [Plan:13–16,41,53,61–64]

**Execution boundary.** Sections 5–9 describe later operations. Today the public lane refuses preparation before opening the manifest and refuses all other register selectors without a bound context. The observer refuses enrollment and custody has only a fixture arm. Preserve those refusals. Direct execution of the child commands would bypass the evidence and custody requirements. [lane.py main selector, observe.py main, custody.py service and arm_controller]

C denotes `docs/acceptance/b4/w1-contract.md`, P denotes `docs/acceptance/b4/w2/w2-protocol.md`, Design denotes `docs/design/b4-live-release-qualification.md` and Plan denotes `.hermes/plans/b4-execution-plan.md`. Amendments denotes `docs/acceptance/b4/w1/amendments.md`. All command blocks are prospective. Custody passes the displayed product arguments directly, without shell evaluation. A redirection denotes a fresh confined descriptor. [C:27,223]

## 2. Identities and prerequisites

1. As parent, supply these **nonsecret** pins from independent build or acquisition records. Reopen each allowlisted file and measure its identity at LV02. Preserve the expected and observed values separately. Recheck them at LV03 and bind the executed files to their birth handles. [C:21–23,38–46,148–156]

| Files required | Expected identity supplied by parent (nonsecret) |
|---|---|
| Pristine Foundry controller `$F` and separate provisioning example `$PROVISION` | `$F_SHA256`, `$G1_SHA256`, exact tree/commit, lock, toolchain and embedded profile/launcher |
| Lane, custody, observer and isolated system Python | `$LANE_SHA256`, `$CUSTODY_SHA256`, `$OBSERVER_SHA256`, `$PYTHON_SHA256` |
| Unchanged broker source, reviewed parser and certified token counter | `$BROKER_SHA256`, `$PARSER_SHA256`, `$COUNTER_SHA256` from custodian's public attestations |
| Qualification Git pack, lock, approved review pack, first issue bytes, typed task | `$QUAL_PACK_SHA256`, `$LOCK_SHA256`, `$PACK`, `$ISSUE_SHA256`, `$TASK_SHA` |
| Sealed product OCI index, capture records, image toolchain and vendor archive | `$IMG` (full product descriptor), `$IMAGE_RECORD_SHA256`, `$BASE_RECORD_SHA256`, `$TOOLCHAIN_SHA256`, `$VENDOR_SHA256` |
| Sealed worker, Die, model client and stock rustain | `$WORKER_SHA256`, `$DIE_SHA256`, `$MODEL_CLIENT_SHA256`, `$RUSTAIN_SHA256` |

2. As parent, pin the absolute UTF-8 campaign path `$PREP_MANIFEST` ending in `/manifest.json` beneath a directory. Reject empty, dot or dot-dot components and the root-level filename. Supply `$INDEX` as a canonical unsigned 32-bit decimal (0–4294967295, digits only, no leading zeros except 0). Take the indexed working root `$R`, separate campaign evidence root `$E`, installation ID `$I`, database ID `$D_ID` and fresh loopback `$BIND` from the preparation record. Reserve separate fixture and real identities, private audits and registries. Use the existing independent owner record of the registry identity and bind it in A1. [C:21,27,38–50,56,70; observe.py parse]

3. Resolve each operand at the boundary below. Record a missing binding as the literal `$UNDEFINED_IN_CONTRACT` and stop the dependent step. Never use that marker as an executable operand.

**Host-selected paths.** Select and pin each path before use. [C:21–23,33,42–46,100,377]

| Path | Supplying record |
|---|---|
| `$KEY_STORE` | Key-store reference in the accepted A1 proposal. |
| `$OWNER_SESSION`, `$SERVICE_FILE`, `$HS`, `$DECISION_TOKEN_FILE` | Private path references in the PM identity record. Custody pins the login, issuance and grant output locations before use and binds issued files at those boundaries. Use the owner-controlled scoped session for `$HS`. |
| `$CONFIG` | Custody's issued broker policy record matched to A1. |
| `$ASSET` | PM release inventory and acquisition record. |
| `$EXPECT_JSON` | Parent's completed fixture expectation in section 4. The offline tool introduces this operand outside the contract. |
| Both private `$CARGO_TARGET_DIR` locations, `$F`, `$PROVISION` | Parent’s baseline and example build records, each naming its target directory and executable. |

**Runtime values.** These have no advance value. Bind each from its producing step. [C:38,45,305,355,389]

- Take `$CID` from DQ02 owned create stdout and the actual `$STAGE_SOCKET` from the witnessed LV04 producer mount ending in /model.sock.
- Take `$RID` from LV08 collection, `$REV` and `$RESULT_COMMIT` from LV10 product-result, and `$ATT`, `$RUN_ID`, `$GEN` and `$TUPLE` from that exact finalized result.
- Take `$DECISION_GRANT_ID` from the chosen LV10 product-grant stdout.

**Paths fixed by pinned roots.** Resolve `$A_E=$E/allocations/<index>` with the selected decimal index, `$DB=$R/product.sqlite`, `$RECEIPT=$A_E/LV10/approval.receipt` for the original approval and `$MINISIGN=$R/verifier/tool/usr/bin/minisign`. [C:42,70,115,305]

**Directory and socket preflight.** Parent and custodian perform these checks on the proposed host before A1, again after reboot and immediately before the owned listener starts. [Design:21,97–105; C:17,21,33,155; P:23,98]

1. Walk from `/` through `/run` to `/run/foundry` using no-follow directory handles. Record type, device, inode, UID, GID and mode for each ancestor. Require root or the trusted deployment UID and no group/other write. For `/run/foundry`, compare the exact owner/group and mode to the trusted host provisioning record. Custodian supplies `$FOUNDRY_PARENT_OWNER` and `$FOUNDRY_PARENT_MODE` (nonsecret). Their exact values are `$UNDEFINED_IN_CONTRACT` (C:33). The parent records this nonsecret marker wherever a binding is missing. Stop if the parent is absent, untrusted or unpinned.
2. Require `/run/foundry/providers` to be a real directory owned by `cosmo:cosmo`, mode `0755`. Check the fixed `broker.sock` leaf by no-follow metadata and independently check for a listening socket at that path in the intended namespace. Before birth require an absent leaf and no listener. A link, occupied path, foreign listener, wrong mode/owner or uncertain identity stops launch. Leave it alone.
3. **Owner action if needed.** Record **none** if suitable. Include the exact command in the owner decision only after verified absence under a trusted parent. Only the authorized administrator may perform it after A1. Reopen the chain and repeat the checks. The conditional command is copied from Design:105 (also C:33).

```sh
sudo install -d -m 0755 -o cosmo -g cosmo /run/foundry/providers
```

## 3. Builds

1. As parent, supply `$FOUNDRY_SOURCE_COMMIT` (frozen baseline) and separate private `$CARGO_TARGET_DIR` settings for the two builds, all nonsecret. In a pristine baseline checkout use Plan:45 verbatim.

```sh
FOUNDRY_SOURCE_COMMIT=b284442d52fa68d12ec6a4a5f3cfe7144480deba cargo build --locked --offline -j 1 -p foundry --features product-pack-pins --bin foundry
```

2. As custodian, supply the canonical absolute `$B4_REGISTRY_PATH` (nonsecret path) to the example's build environment, pointing to the reserved campaign registry under trusted ancestors. Make it an exported build input before invoking the following command in the separate W2 candidate tree. Record its compiled path, the two independent build receipts, binary metadata and hashes. Refuse a missing/changed pin or a fixture build. [C:23,50,153; crates/foundry/examples/b4-provision.rs:65–68]

```sh
cargo build --locked --offline -j 1 -p foundry --features product-pack-pins,b4-provision --example b4-provision
```

Use the amended example command above. Plan:45 retains the older example command. D1 selects the feature, M2 records the compiled registry pin and the later A1 amendment pins the sealed POST description handed to the example. [C:23; amendments:16,400,402,410]

## 4. Offline checks before any preparation

1. Resolve the custody command's interpreter to the pinned system `/usr/bin/python3` in its controlled environment (P:69). The default interpreter measured in the review environment lacked the fcntl file-seal constant needed to load custody.

2. As parent, run unit discovery and the separate host runner on the intended fixture host. The first argv is from `docs/acceptance/b4/w2/w2-1bc-report.md:39`. The second calls the executable runner whose lines 1–4 invoke the timed host checks. Retain both exits, counts and causes of refusals. Retain the reported discovery failure on the two frozen pins as an open integration prerequisite. A failed host check also leaves its prerequisite open.

```sh
/usr/bin/timeout 30s /usr/bin/python3 -I -B -m unittest discover -s scripts/b4/tests -v
scripts/b4/tests/offline.sh
```

3. As parent, run `verify-task-repo` only as a rehearsal. Supply a disposable absent absolute `$TASK_REPO` under an existing owned directory, the owned qualification pack `$QUAL_PACK` and the pinned completed `$EXPECT_JSON`, all nonsecret. Keep all section 4 receipts as fixture records. None qualifies as LV02 evidence. An existing destination refuses. Retain any refusal receipt and partial fixture state.

   Keep the actual LV02 destination absent until the bound `admit-local` selector creates it between the independent LV02 before and after observations in section 5, step 4. A repository created outside that interval does not qualify as LV02. Stop, retain the refusal evidence and discard that repository. Never reuse it for admission. [C:223,238–243,273]

Populate a copy of `docs/acceptance/b4/w2/w2-task-repo-expect.template.json` independently of the checkout under test. Source review below means `docs/acceptance/b4/w1/source-review.md`. C:238–243 fixes the pack import, detached checkout, strict check and recursive tree. The template’s comment objects may stay as they are, but a string-valued `_comment` entry in a completed expectation file is refused.

| Fixture expectation field | Independent source |
|---|---|
| Pack length and SHA-256 | Original pack bytes against source review:40,44 |
| Object count and every type/ID | Six decoded Git objects, commit, two trees and three blobs in source review:40,45–48 |
| Base and complete member list | Detached commit, trees, paths, modes and blob IDs at source review:45–48 |
| Package name, version and integer dependency count | Pinned root Cargo.toml and qualification at source review:47,50 |
| Lock length and SHA-256 | Original Cargo.lock at source review:46 |

4. As parent, supply `$F_SOURCE_COMMIT` and `$G1_SOURCE_COMMIT` from the respective independent build receipts (nonsecret). Use the two offline entry points in lane.py, `verify-task-repo` and `describe-executable`. No manifest or index is an operand here.

```sh
python3 -I scripts/b4/lane.py verify-task-repo --repo "$TASK_REPO" --pack "$QUAL_PACK" --expect "$EXPECT_JSON"
python3 -I scripts/b4/lane.py describe-executable --path "$F" --source-commit "$F_SOURCE_COMMIT" --expect-sha256 "$F_SHA256"
python3 -I scripts/b4/lane.py describe-executable --path "$PROVISION" --source-commit "$G1_SOURCE_COMMIT" --expect-sha256 "$G1_SHA256"
```

5. Retain the JSON receipts with the rehearsal records. Stop on refusal or mismatch. Require a verified repo, detached base, clean checkout, strict object check and all member/package/lock comparisons. Require each executable digest to match on the measured file descriptor. The executable receipt repeats the supplied commit. Its connection to the bytes comes from the build receipt. Exit 0 means verified/matching, 3 refused/mismatching, 2 invalid CLI grammar. [lane.py verify-task-repo and describe-executable]

## 5. Launch procedure (owned resources only)

Parent supplies the nonsecret launch settings in C:23. Set `$FOUNDRY_PRODUCT_PROFILE` to b3 and bind `$FOUNDRY_B3_ROOT`, `$FOUNDRY_INSTALLATION_ID`, `$FOUNDRY_DATABASE_ID`, `$FOUNDRY_REPO_PATH`, `$FOUNDRY_REVIEW_PACK` and `$FOUNDRY_PRODUCT_REVIEW_SOURCE` to the selected root, IDs, repo, approved pack directory and source. Use distinct private directories for `$FOUNDRY_PRODUCT_ARTIFACT_ROOT`, `$FOUNDRY_PRODUCT_SESSION_ROOT` and `$FOUNDRY_PRODUCT_CLAIM_ROOT`. Bind the full product image and baseline commit. Exclude alternate review registries, Die overrides and fixture broker settings. Keep the registry build pin out of the G1 runtime environment. [docs/acceptance/b4/w2/w2-1a-report.md:60]

1. **Parent, before LV01.** Check the private roots, absent DB and side files, fresh loopback bind and empty ticket/transport baseline. Arm the independent reader for LV01 first (observe.py arm action, LV01, prepare-store, using the section 2 manifest and index). Have that reader witness, persist and acknowledge the checkpoint of the exact manifest bytes and digest, version, index, roots, boot, births and first journal cursor. Require the fsynced reader record and its acknowledgment before allowing the first owned process to start. Require demonstrated coverage, time margins and continuous observation into authenticated A1. Stop before launch on a missing or late witness, retain the gap and block preparation. The pre-PD transition remains unavailable. Use `docs/acceptance/b4/w2/w2-preparation-manifest.template.json` only as an unfilled starting point. [P:11–17,73–75; C:38,54,186,223,269]

For the later qualified integration, the parent selects the first verb below. Custody runs its children, then the independent reader verifies the retained observations (C:32,34,223,269). Use the checkpointed manifest path and index from section 2 for both blocks. The observer command in step 3 verifies evidence only. [lane.py prepare-store, observe.py verify]

```sh
python3 -I scripts/b4/lane.py "$PREP_MANIFEST" "$INDEX" prepare-store
```

2. **Owner-controlled LV01.** The original Owner supplies actor and password through custody's private stdin. Custody supplies `$OWNER_SESSION` and `$SERVICE_FILE` (private path references, secret contents), `$DBA` and `$OA` (nonsecret argument arrays as defined below). Parent supplies `$SID`, `$S`, `$K_CONFIG`, `$K_SERVICE`, `$K_QUERY` (nonsecret service/source identities and distinct request keys). Use the existing owner-scoped preparation record for `$LEASE` and `$SERVICE_EXPIRY` (nonsecret UTC times covering collection and human decision), the single source and service scopes. Keep all private files outside `$E`. Only custody opens originals. In commands.jsonl retain only allowlisted public argv or reference labels. [C:35,43; P:71,75] Only custody runs the private children. Under the prepare-store selector use C:226–227,230–236 in order.

```bash
DBA=(--db "$DB" --installation-id "$I" --database-id "$D_ID")
OA=(--session-file "$OWNER_SESSION")
"$F" product-bootstrap "${DBA[@]}" --manifest "$R/bootstrap.json"
"$F" product-login "${DBA[@]}" --session-file "$OWNER_SESSION"
"$F" product-scope "${DBA[@]}" "${OA[@]}" --action sources
"$F" product-service "${DBA[@]}" "${OA[@]}" --action configure --service-id "$SID" --expected-revision 0 --request-key "$K_CONFIG" --source-instance "$S" --lease-until "$LEASE" --actions intake_read,admit_delivery,ack_delivery,drive_review
"$F" product-service "${DBA[@]}" "${OA[@]}" --action issue --service-id "$SID" --expected-revision 1 --request-key "$K_SERVICE" --expires-at "$SERVICE_EXPIRY" --credential-file "$SERVICE_FILE"
"$F" product-service "${DBA[@]}" "${OA[@]}" --action query --service-id "$SID" --request-key "$K_QUERY"
```

3. **Parent and custodian.** Verify LV01 in a separate existing-only reader. Require matching identity, active source grants, versions 5/1/1, four B3 tables, 12 guards and operator index/trigger, exact service ID, service/credential revisions 1/1 and lease/expiry. Confirm empty paid and run tables. Lost credential output can follow a committed issuance. Preserve the store and stop. [C:223,269]

```sh
python3 -I scripts/b4/observe.py "$PREP_MANIFEST" "$INDEX" verify LV01 prepare-store
```

4. **Owner-controlled LV02.** Reopen the LV01 manifest, index and working root. Take the LV02 before observation with the independent reader and require the actual pinned repo destination to be absent. Within that interval invoke the bound `admit-local` selector below once. Have custody use the original scoped Owner and service for its private operations. Create the repository with the five Git operations, admit the first acknowledged issue snapshot, approve/select the reviewed pack and bind the typed task to the original actor. Reopen the original receipt. [C:223,238–247,273]

   Match the current full product image and ten-layer base prefix, build receipts, dry render, sealed inputs and broker/counter certificates. Keep snapshot, admission, task and receipt digests distinct. Check actor, order, lifecycle, source, first admission, pack and typed task. Require zero paid effects. Take the LV02 after observation, verify the samples and seal the input comparison before A1. If the destination exists at the before observation, stop before creation. Stop on a missing observation or failed comparison. Retain partial evidence, discard any out-of-interval repository as an LV02 input and block the packet. [C:152–155,223,273]

```sh
python3 -I scripts/b4/lane.py "$PREP_MANIFEST" "$INDEX" admit-local
```

5. **Owner decision A1.** Parent presents one W3 packet with disclosure, named order and allocation, source/model/origin/path, caps, rates, strict exposure arithmetic, limits, certificates and expiry, private handoff, conditional directory decision and Q annex. Parent includes the certified values for `$OWNER_INPUT_RATE`, `$OWNER_OUTPUT_RATE`, `$OWNER_GRANT_CEILING` and `$OWNER_ORDER_LIMIT` (nonsecret decision fields, blank here) and the proposed key-store reference. Obtain affirmative acceptance of those exact bytes. A changed operand blocks issue until its certification and acceptance cover the revision. Bind affirmative account, UTC, message and exact proposal digest to the LV02 seal, original actor, registry and effective mapping. No paid allocation at W3. [C:54–62,82–113,119–125; Plan:57–72]

6. **Owner at private terminal, custodian at the bound supervisor.** Use the A1-selected `$KEY_STORE` (private path reference, secret contents). Custodian supplies `$PACKET_DIGEST` (nonsecret digest of the exact owner-accepted proposal). The reader must witness the service from birth under the same campaign. The service block identifies that same continuously witnessed service. Do not launch it again. If its birth or cursor cannot be matched, stop before arm and retain the gap as blocked. Keep the original key store outside `$E` under custody-only access. At the owner's arm step use a private terminal, with tracing off, no shell sourcing or secret argument. Hold the one-use handoff until issuance. Only the born broker child may receive `$FOUNDRY_PROVIDER_KEY` (custodian supplies this secret internally). [C:18,33–35; P:11–17,69–71]

```sh
python3 -I scripts/b4/custody.py service --packet "$PACKET_DIGEST"
```

```sh
python3 -I scripts/b4/custody.py arm --packet "$PACKET_DIGEST" --key-store "$KEY_STORE"
```

7. **Custodian, after A1 and before issue.** Repeat section 2 preflight, reopen LV02 pins and policy against the accepted packet, effective index, actor, remaining lease/certificates, allocation history and independent totals. Require observer acknowledgments for LV04/05/06/08 and birth/preflight barriers before launching either listener. Require time for all remaining phases, expected peers and independent readbacks. The reader persists its sign-off before allocation. All packet clients below require the supervisor's private bound context on fd 6. A packet digest alone grants no authority. [C:148–156,223,277; P:69–75]

```sh
python3 -I scripts/b4/custody.py validate --packet "$PACKET_DIGEST"
```

Before proceeding, confirm the maximum reservation per call times the accepted call count is strictly below both approved ceilings. Reserve the downstream time budget and require at least 65 seconds for transport after allowing for Cargo/commit and bounding by grant expiry. A missing certificate, comparison or acknowledgment stops issuance. [C:23,119–125,156,277]

8. **Custodian, inside issue.** Render the authorized POST and accepted terms into exclusive private files. Compare their exact bytes and fields to the accepted proposal and original receipt, and compare the broker policy. Seal the POST, bind the independent reader to its read-only description and pin the stable identities and both digests. Persist the registry operand pins, LV03/authorized-post.sha256 and terms digest durably. No allocation may precede the persisted pin. If any pin, comparison or acknowledgment is missing, stop before allocation and preserve preflight evidence. [C:60,156,277; P:75; custody.py issue action]

   Only then serialize allocation, fsync the claim and ticket, designate the sole G1 child and verify the committed terms receipt. Require readback and readiness before marking the ticket issued and starting the owned processes. On a partial issue preserve the consumed index and actual state, close and reconcile under section 6. Use the accepted packet digest from step 6. The second block identifies the issued children. Never launch these argv by hand. Use the section 2 executable, DB and bind for the serve argv. [C:33,250] Custody supplies the bound private `$CONFIG` path outside `$E`. Only custody opens originals. Record allowlisted public argv or reference labels only. [custody.py allocate and provision_child]

```sh
python3 -I scripts/b4/custody.py issue --packet "$PACKET_DIGEST"
```

```sh
"$F" serve --product --db "$DB" --bind "$BIND"
/usr/bin/python3 -I deploy/broker.py "$CONFIG"
```

9. **Parent and custodian.** Match both exec identities, births, owned bind/listen, fixed socket inode/namespace and expected peer. Reopen the store and audit to show the allocation's empty budgets, runs, stops, model grants, attempts and contacts against the independent batch baseline. Save LV03 readiness and issuance. Keep forwarding closed until the separately authorized LV04 `execute-once` selector revalidates the effective acceptance and issued ticket with LV05/06/08 witnesses armed. On mismatch, partial issuance, missing authority or witness loss, stop, disarm under section 6 and preserve the actual ticket, counters and liabilities. Never resend. [C:155–156,277,281; P:73–75]

10. Close at the producer cutoff or earlier stop in section 6. Require LV08 `verify-collection` to verify the phases, collected patch, finalized result/binding/tuple and immutable evaluation against its witnessed commit boundaries before section 7. On missing or partial collection, retain actual phase, patch, accounting and liability evidence. Block dependent inspection and A2. [C:74,281,297,305]

## 6. Stop procedure

1. As custodian, use the accepted packet digest from section 5 with the same bound holder. Disarm at the end of the paid producer phase or immediately on denial, completion, timeout, observer loss, failure or ambiguity, whichever comes first. Under the same holder gate as dispatch and fragment release, append and fsync irreversible closure. Refuse all further accepts, handoffs and provider writes, including pending fragments. The close path precedes ordinary job admission. [C:74; P:37,71,111; custody.py close action]

```sh
python3 -I scripts/b4/custody.py close --packet "$PACKET_DIGEST"
```

2. Stop the owned broker by its retained birth handle. For owned broker handlers only, drain already-admitted reads and journal completion until the earlier of the request deadline or five monotonic seconds from close. At that boundary stop and reap each remaining owned broker handler by its pinned handle. Record exits, accepted FD and listener closure. Confirm the namespace/inode has no listener and the owned path cannot accept, without a frame or upstream probe. Clean up only a proven stale owned socket. Keep the product serve and independent reader alive. On an ambiguous close retain exits, listener evidence and actual holds/debits as closed/unknown, forbid re-arm and block restart credit. [C:74; P:111,139–141]
3. Keep the independent reader and scoped accounting alive on the same audit inode, ticket and product DB. Reopen every allocated, issued, dispatch-started, closed or interrupted ticket **for inspection only**. Reconcile actual debits, holds, deliveries, unknowns and cumulative totals. No automatic refund, rerun, resend or second order. The accounting client uses `custody.py export-accounting action`.

```sh
python3 -I scripts/b4/custody.py export-accounting --packet "$PACKET_DIGEST"
```

4. Keep the owned product serve available for scoped inspection. At the LV12 restart in section 7, wait for a closure receipt, reaped phase children, completed applicable collection/decision writes, idle requests and closed snapshot readers. Sample twice across quiescence. Send TERM only through the retained B4 serve handle. Confirm exit and bind release by the earlier of five monotonic seconds or the approved restart deadline. Only a confirmed exit permits the identical serve argv on the same existing DB/bind, with a new birth and unchanged totals. Keep the paid broker closed. [C:319–320; P:111]

## 7. Inspection and the human decision

1. Custody reads the scoped evaluation for the actual order/run, then the same evaluation without bearer, then a valid known-absent run with the scoped bearer, then the retrospective for the precommitted source/repo/pack and UTC window. Bracket each denial independently. Require 200/no-store for the actual evaluation, 401 unauthenticated and opaque 404 unavailable for the controls. Compare to the immutable collection snapshot, exact result/binding/tuple, false findings flag, pending_human, empty approval fields and scoped 0/1 cohort. Each interval must preserve paid, decision and receipt counters. [C:263,297,301]
2. **Owner action A2.** Pause after collection and scoped read. The owner starts `human-decision` from the witnessed authenticated private login. Have the independent login witness bind the terminal, selector birth, start nonce and lineage before display. If the owner does not start the selector, record the absence and go directly to the pending branch in step 3. Stop on missing login evidence, retain actual state and mark human attribution blocked. With the witness present, custody runs the owner's result command below (C:256), then displays the actual collected patch, commit, tuple, operation operands, exact compact immutable cost snapshot and human-authored intent. Match the displayed cost and intent digests independently. [C:305–307; Plan:63,113]

Owner supplies `$HS` (private scoped human session reference, secret contents) and `$INTENT` (nonsecret human-authored intent). Custodian supplies `$DECISION_TOKEN_FILE` (private path, secret contents), `$DECISION_GRANT_ID` (nonsecret CLI-issued ID) and `$RECEIPT` (nonsecret exclusive LV10 approval receipt path). Parent supplies `$O`, `$K_HUMAN` from the checkpoint, `$RID` from the collected result, `$REV` and `$RESULT_COMMIT` from product-result, `$ATT`, `$RUN_ID`, `$GEN` and `$TUPLE` from that exact finalized result, all nonsecret. [C:43–45,305]

```sh
"$F" product-result "${DBA[@]}" --session-file "$HS" --order "$O" --result-id "$RID" --intent "$INTENT"
```

3. **Follow the owner's choice.** If pending or declined, retain the observed `pending_human` and record the choice or its absence. Omit grant, approval, approval reopening, attestation and positive replay. Continue only with eligible scoped reads and LV12 restart checks. If the owner chooses approval, have custody run product-grant and then product-approve, each at that terminal in its own witnessed interval. Use the grant ID returned by the first command. Keep the private files outside `$E`. Only custody opens originals. Record allowlisted public argv or reference labels only. [C:35,257–258,305–307,317–321]

```sh
"$F" product-grant "${DBA[@]}" --session-file "$HS" --order "$O" --token-file "$DECISION_TOKEN_FILE"
"$F" product-approve "${DBA[@]}" --session-file "$HS" --order "$O" --grant-id "$DECISION_GRANT_ID" --grant-file "$DECISION_TOKEN_FILE" --expected-source-revision "$REV" --expected-attempt "$ATT" --run-id "$RUN_ID" --generation "$GEN" --artifact-digest "$RESULT_COMMIT" --tuple-digest "$TUPLE" --intent "$INTENT" --idempotency-key "$K_HUMAN" --receipt-out "$RECEIPT"
```

4. **Approved branch only.** Reopen the one completed operation, consumed actor/order grant and matching tuple binding. Compare the CLI receipt to stored UTF-8 bytes plus one LF. Obtain the owner's contemporaneous authenticated-channel attestation binding nonce, operation, unframed receipt hash, tuple, result, cost and intent to the witnessed display. Re-read the scoped evaluation and retrospective and compare before/after. Missing output after a possible commit requires scoped read-only reconciliation. Preserve any observed operation and block attribution on a missing witness. Never repeat a decision to obtain evidence. [C:305–311]

5. For LV12 apply section 6's restart checks. On the approved branch only, verify one eligible prior completion, the exact consumed grant/result tuple and still-valid original authority before the owner replays only the final approval argv with the fresh LV12 receipt path. Use separate restart, replay, read and denial intervals. Missing or ambiguous completion blocks positive replay. [C:317–321]

## 8. Track Q procedures (not executed in W2)

1. Parent reserves a unique campaign label and fresh empty private destinations. Parent supplies `$QUAL_ID` (exclusive label), `$CID` (full exact ID from the owned create stdout) and the previously pinned `$IMG`, all nonsecret. Start the independent daemon event interval **before create**. Inspect the full product ID against the sealed index → platform manifest → config, 17 ordered diff IDs and ten-layer base prefix. C:351 supplies the image command. Repeat the identity check after extraction using a fresh confined output.

```sh
docker image inspect "$IMG" > "$A_E/DQ01/image.json"
```

2. Use C:358–363 verbatim. Capture create stdout, then pin the daemon name, full CID, campaign label and image from the first inspect. Require created, Running=false and zero StartedAt. Copy only from this CID.

```sh
docker create --pull=never --network=none --read-only --label "foundry.b4=$QUAL_ID" "$IMG"
docker inspect "$CID" > "$A_E/DQ02/created.json"
docker cp "$CID:/opt/foundry/worker.py" "$R/copy-work/worker.py"
docker cp "$CID:/opt/foundry/die" "$R/copy-work/die"
docker cp "$CID:/opt/foundry/model-client" "$R/copy-work/model-client"
docker cp "$CID:/opt/foundry/bin/rustain" "$R/copy-work/rustain"
```

3. Capture source name, regular type, sealed mode 0555 and size for each member. Reopen each working copy without following links. Stream it to a new exclusive no-follow 0600 file with the same basename in the pinned DQ02 evidence directory. Fsync, close, reopen and compare exact bytes, length and digest against working and sealed inputs. Require four regular single-link payloads with the expected names. Then use C:365–366.

```sh
sha256sum "$A_E/DQ02/worker.py" "$A_E/DQ02/die" "$A_E/DQ02/model-client" "$A_E/DQ02/rustain" > "$A_E/DQ02/binaries.sha256"
docker inspect "$CID" > "$A_E/DQ02/after-copy.json"
```

4. Match all four pinned identities and created-only state on the final inspect. Seal `events.jsonl` with continuous coverage and zero starts from before creation through that inspect. Recompare retained copies before any owned cleanup. A gap, start, extra file, substituted payload or changed identity invalidates the created-only comparison. [C:355–369]

5. **Owner approval required for acquisition.** Include this proposal, signer fingerprint confirmation and any owner-held original download record in the single W3 annex. Use the recorded A1 annex at W5. If acquisition approval is absent, stop acquisition and record the affected Q dependency as blocked. On the approved host use the private empty package directory. Authenticate the distribution's signed release index, the linked Packages digest, and the unique name/version/architecture/size/digest of the package. Verify dependencies by the same chain. Take `$VERIFIED_DEB` from the authenticated entry and actual download. Stop before extraction on a missing or mismatched digest and retain the comparison. Proposed commands from C:112–115 and Plan:111 use no root installation.

```sh
apt-get download minisign
sha256sum "$VERIFIED_DEB"
dpkg-deb -x "$VERIFIED_DEB" "$R/verifier/tool"
```

6. Parent supplies `$VERIFIED_DEB` (downloaded candidate at the compared path), `$MINISIGN` (privately extracted verified executable), `$ASSET`, `$STAGED`, `$INSTALLED` (retained download candidate, staging directory and installed stock binary), `$SIGNED_OBJECT` and `$RELEASE_MINISIG` (exact published bytes and detached signature), all nonsecret. Use the owner's recorded A1 annex confirmation of `$PUBLISHER_PUB` (public verification key, nonsecret). The concrete filenames bound to `$VERIFIED_DEB` (C:115), `$SIGNED_OBJECT`, `$RELEASE_MINISIG` and `$PUBLISHER_PUB` (C:381) are `$UNDEFINED_IN_CONTRACT`. Resolve them only from the authenticated package entry and original publication/owner evidence. Retain exclusive 0600 copies of the verified package and executable, original release sums, signature and public trust evidence. Pin verifier version, executable descriptor/hash and dependencies. [C:46,109–115,377,381]

7. Use the comparison commands from C:373,377,381. Join the controller bytes to its build and independently witnessed exec. Compare all four stock files to the unique full-name Linux entry on the original list. Report original acquisition custody separately from byte equality. For signature verification select only the exact original binary or exact original checksum list tied to that entry. Authenticate the full fingerprint/key ID independently. Require positive offline control, original success, rejection of a privately altered one-byte copy (separate negative output), and independent verification again on reopened originals. Missing originals, trust or verifier leave the comparison unresolved.

```sh
sha256sum "$F" > "$A_E/DQ03/controller.sha256"
sha256sum "$ASSET" "$STAGED/rustain" "$INSTALLED" "$A_E/DQ02/rustain" > "$A_E/DQ04/rustain.sha256"
"$MINISIGN" -Vm "$SIGNED_OBJECT" -x "$RELEASE_MINISIG" -p "$PUBLISHER_PUB" > "$A_E/DQ05/verification.txt" 2>&1
```

8. Within the DQ06 `verify-broker-contract` comparison interval, have custody run the confined vectors and then make a fresh scoped accounting export using the same accepted packet and audit identity. Reopen the export and join both directions to LV05/06 and the matched LV04 frame before verification. If the fresh export, witness or dispatch join is unavailable, retain the vectors, available accounting and missing edge, block the dependent comparison and further issuance on witness loss. Record contradictions as failed. [C:385; custody.py verify-offline and export-accounting actions]

```sh
python3 -I scripts/b4/custody.py verify-offline --packet "$PACKET_DIGEST"
python3 -I scripts/b4/custody.py export-accounting --packet "$PACKET_DIGEST"
```

9. For DQ07 use the pinned image and take `$STAGE_SOCKET` from the LV04 producer mount. Join both renders to that child, its render hash, effective argv, hardening and sole mount. Preserve the renders and block runtime qualification if the join is missing. [C:389]

```sh
FOUNDRY_W3_IMAGE="$IMG" FOUNDRY_W3_SOCKET="$STAGE_SOCKET" docker compose -f deploy/compose.yaml config --format json > "$A_E/DQ07/compose.json"
python3 -B scripts/check-deploy.py --image "$IMG" --socket "$STAGE_SOCKET" > "$A_E/DQ07/render.json"
```

Use the section 2 manifest and index for every DQ selector. As parent, supply `$SELECTOR` from the register (C:32,223 and the lane.py main selector). For DQ01–08 in order use `compare-image`, `extract-sealed`, `compare-controller`, `compare-release-sums`, `compare-signed-object`, `verify-broker-contract`, `compare-render`, `record-scope-limits`. The commands above are the corresponding child operations or comparison inputs within those intervals. Never run a stimulus twice to obtain the comparison.

```sh
python3 -I scripts/b4/lane.py "$PREP_MANIFEST" "$INDEX" "$SELECTOR"
```

## 9. Release decision (W5)

1. As parent, present the owner with both independently adjudicated registers, counts by disposition, evidence manifests, source/verifier identity, replay results, known/held/unknown exposure and the limitation attached to each proposed claim. Include any missing L-to-Q dispatch joins, original download/signature gaps, same-UID exclusivity, historical audit-mode uncertainty and historical lack of product approval bindings. Preserve each historical disposition. [C:347,393; Plan:64,104]

2. **Owner action A3.** Record the owner's local disposition, actor, time, exact scope and evidence reference. The choices are accept locally, accept a precisely named limitation, or withhold. If the owner has given no disposition, record pending. A2 product approval supplies no release decision. Stop locally. No push or publication. [Plan:64,104]

## 10. Record keeping

1. As parent, reserve separate owned 0700 working/evidence directories and exclusive single-link 0600 evidence files. At each indexed row under `$A_E`, keep commands.jsonl, events.jsonl, verdict.json and the named nonsecret evidence. Record only allowlisted public argv or reference labels in commands.jsonl. Retain tool/build pins, actual exit/signal/status, UTC and monotonic bounds, witness identity, before/after operands, comparisons, gaps and unknown counts. Never assign a zero across a gap. Place closure evidence with LV04/execution.json and the LV07 accounting reopen, retaining the exact audit identity and ticket prefixes through LV12. [C:21,70–74,184–186; P:69–75]

| Destination | What to retain |
|---|---|
| Private W2 evidence under `$E` | Separate fixture test outputs, repo/executable JSON receipts, build manifests and preflight metadata. Keep fixture originals distinct from the actual LV seal. |
| `$A_E` under LV01–03 | Store identity record, admission, canonical task/receipt and input pins, build/image/render and broker-input checks, observer/preflight checks, authorized POST digest and issuance receipts. |
| `$E/W3` and `$E/batch` | Proposal, separately authenticated acceptance, pinned registry history and independent totals. Keep the allocated ticket under its registry-pinned identity. |
| `$A_E` under LV04–12 | Scoped execution, reservation/settlement, audit projections, phases and collected patch, evaluation/denial and retrospective projections, login/anchor, decision and receipt, restart/replay comparisons. Preserve each original window. |
| `$A_E/LV13` | Historical comparison only: historical.json, four-key.tsv and file-identity.json for the three frozen projections. [C:334] |
| `$A_E` under DQ01–08 | Image/OCI comparisons, both CID inspections and event interval, retained payloads and hashes, public acquisition/verification evidence, renders, dispatch joins and scoped limitations. |
| W3 owner-decision.md, W4 measurement and W5 qualification.md / release-decision.md under docs/acceptance/b4 | Redacted proposal reference and owner decision, measurements, adjudicated registers and local disposition. Keep private handoffs outside Git. [Plan:66,78,98,104] |

2. Never write credential values, authentication digests, private headers, prompts, raw network bodies or unrestricted environment/DB dumps to reports or evidence. Custody alone manages private working inputs and bounded views. The prescribed scoped local product GET receipts are allowlisted product evidence. Exclude secret inputs from all hashes and inventories. [Plan:21; C:21,35,184,263,301]

**Any unexpected result: stop, keep the evidence, report.**
