# G4 preparation protocol, version 1

## §A Scope and version

The integer `schema_version` is **1** for every document, journal envelope and packet of this protocol, as P:21 requires (“schema_version integer 1 on documents and journal envelopes”) and the live decoders enforce (`custody.py:896`, `observe.py:128`). The `b` reference, the closed preparation tag set and the explicit `pd:null, allocation:null` fields distinguish preparation from v1 traffic without changing the version integer. PM retains manifest version 1 (C:38). G4 addresses the same persistent independent reader for `arm`, `before`, `after` and `verify` of LV01/prepare-store and LV02/admit-local. These are the only two preparation service jobs. The protocol also specifies the reader↔holder channel and post-seal `campaign.bind`. Binding ends this protocol's authority. LV03+ jobs, G3 packet actions, claim, dispatch, broker and provider operations have no preparation route. P2 is inspection of synthetic state. Local safety disarm is always available. A public G3 close cannot bypass the phase check (C:32–35, C:70–74, P:9–17, design §4).

| Principal | Parent and coverage | Required original |
|---|---|---|
| Terminal controller | Existing login lineage, clean launch with no terminal fd or private input loaded before reader creation | Its independent actual reader birth and pre-exec image/slot checks |
| Independent reader | Clean child of controller, separately controlled journal writer | Its independent actual helper birth, live handle and matching interrupt stop |
| First helper | Ordinary fork by reader, then seize | Pinned clean image and slots through its blocking gate read, matching stop before permit and first clone |
| Holder, every descendant and thread | Joined creator event and actual newborn's initial stop before first resume | Immutable birth/exec links in independent reader stream, actual parent/tracer and registered handle |

**Coverage starts at the holder's first instruction. The bootstrap prefix is unobserved by construction.** B-1 pins the image at each launch, public argv, empty or exact environment, and clean fd inventory. B-2 requires the two contemporaneous birth originals above. B-3 bounds the unobserved helper instructions from the child-side fork return through descriptor staging/closure, pinned exec and launcher entry through the blocked one-byte gate read. No secret, child or workload effect occurs in that prefix. The gate writer stays outside the helper. B-4 permits one helper, no restart and no re-exec after checkpoint. A01–A11 and P1 score these separately (design §3, C:197, P:11).

Qualification remains gated by design §9. L1 requires independent acceptance of exact bytes and authority. L2 requires joined first-instruction coverage and B-1–B-4. L3 requires verified private separation. L4 requires independent authenticated admission, continuity and loss veto. L5 requires measured time and lease headroom. L6 requires reviewed continuity/loss results. L7 requires fresh owner-pinned inputs. L8 requires actual same-boot arm originals and initial absence checks. L9 requires a separately reviewed disposable rehearsal and recovery. Schema replay supplies none of the missing physical observations. The owner supplies scoped access, interval and independent operator for the later fixture, and verifiable original-channel access for both principals at the post-seal proposal gate. The live entry remains `reader_required`.

## §B Binding record B

All key lists below are in **wire order**. UTF-8 JSON, no BOM, duplicate keys, escaping of ordinary non-ASCII characters, whitespace, floats, leading zeroes, negative zero, alternate key ordering or trailing bytes. Encode with compact separators, `sort_keys=False`, `ensure_ascii=False`. B and journal/public line records end in exactly one LF. Control datagrams and the fd 6 context have no LF. Canonical validation compares the original octets. A transport truncation indicator refuses even if the retained bytes parse. Missing, unknown or wrongly typed fields refuse. Booleans never satisfy integer tests.

Notation: H is a nonzero lowercase 64-hex SHA-256 string. Hash the exact named original bytes. U is an unsigned JSON integer through 2^64−1, U+ is positive U, PID is 1..2^31−1, X is uint32, ID is 1..128 ASCII alnum or `._-`. A path is a public, pinned absolute UTF-8 literal of ≤1024 bytes with no empty, dot, dot-dot or control component. Paths belong only to B, fd 6 and the P:71 request where explicitly listed. BOOT is the full lowercase 8-4-4-4-12 hexadecimal boot ID. Reject the string `"null"`, zero digests, all-zero identifier sentinels and guessed PD. Numeric zero is legal only for a real scalar with zero in its domain, e.g. canonical index 0 or the empty genesis length. Every field below is required.

| Key | Wire type and allowed value | Source of truth |
|---|---|---|
| schema_version | integer 1 | This schema |
| campaign | ID | Independent campaign checkpoint and PM |
| pm | H | Entire immutable manifest as opened, including any final LF |
| manifest_identity | object below | Actual no-follow regular single-link manifest and chain at checkpoint |
| manifest_version | integer 1 | Checked C:38 original manifest |
| index | X | Unique literal selected PM entry. CLI spelling is ASCII decimal, no leading zero except 0. Reject absent or duplicate indices before effects. |
| entry | H | Identity of the exact selected public entry in the original PM (hash of its object octets, excluding surrounding array separators/whitespace). Retain the selected range under PM. |
| root | path | Canonical working root R of the selected entry |
| ancestors | H | Checkpointed ordered no-follow ancestor inventory of R including the root |
| boot | BOOT | Full independent kernel boot identity |
| controller | birth | Actual controller live handle, task metadata and launch/image original |
| reader | birth | Actual reader pinned independently by controller |
| holder | birth | Reader's joined holder birth: kernel members and live handle acquired before the newborn's first resume; image finalized at the verified exec stop |
| cursor | cursor | Initial independent reader source position, before genesis append |
| db | path exactly R/product.sqlite | Selected entry and independent root-relative resolution |
| installation_id | ID (I) | Selected installation identity |
| database_id | ID (D_ID) | Selected database identity |
| bind | string 127.0.0.1:decimal-port, 1..65535, no leading zero, excluding 17723 | Selected public BIND operand, compared as data only |
| receipt_issuer | ID | PM-pinned issuing authority |
| receipt_source | ID | PM-pinned source for the original receipt at issuance |
| a_e | path E/allocations/<canonical index> | Independent evidence root and selected entry, E and R are disjoint |
| pd | JSON null | Preparation phase, including historical B after the bind |
| allocation | JSON null | Original absent claim/allocation, never the evidence directory or index |

**Version-1 campaign manifest.** Read the registered original at the pinned campaign root’s `manifest.json`. It is one UTF-8 JSON object. Member names are unique after JSON decoding at every depth. Member order is free. Accept JSON whitespace and either presence or absence of a final LF. Hash the entire opened file as received, including all whitespace. Reject extra JSON values.

The table gives exact, case-sensitive direct member sets. Continuation rows extend the same set. Every listed member is required; unknown members refuse. The five section members are objects. C:42–46 supplies the required typed inventories in section order. Provisioning validates those inventories before freeze. The holder checks their envelopes and structurally traverses PM-only values.

| Object | Required direct members | Interpretation |
|---|---|---|
| manifest | `schema_version campaign identity admission observation cohort_release` | `schema_version` is the JSON integer token `1`. `cohort_release` is the single C:46 section. |
| `campaign` | `id mode campaign_root evidence_root entries` | `id` is the single campaign ID string, with B type `ID` and spelling `[A-Za-z0-9._-]{1,128}`. `mode` is the string `fixture` or `real`. The two roots are canonical absolute path strings. `entries` is a nonempty array of objects. |
| `campaign` continued | `design_commit controller_commit contract_digest register_digest review_digest design_digest amendment_digest build_hashes source_hashes receipt_ids host_id boot_id clock_id artifact_root session_root claim_root` | Remaining C:42 inventory, PM-only for B. Build/source pins cover F, PROVISION and wrapper. The entry array carries the indexed working R, DB and BIND. |
| `identity` | `connector s repo_id source_origin organization provider rk generation source_revision instance_revision bootstrap_manifest owner_actor hs_role hs_scopes sid service_revision credential_revision lease service_expiry observed owner_session service_file hs decision_token terms` | C:43 inventory. The indexed I and D_ID reside in the entries. The five private references are paths. |
| `admission` | `o life issue k_config k_service k_query k_pack k_select k_task k_produce k_human task_repo qual_pack base_pin tree_pin lock_pin member_pins pack img task_sha snapshot_sha admission_location admission_selector receipt_location receipt_selector approval_revision selection_revision` | C:44 precommitted inventory, PM-only. |
| `observation` | `clock_origin build_pin syscall_descriptor_mapping ack_ceilings aggregate_headroom barrier_hash verifier_hash event_schema evidence_allowlist bind_rules handle_rules release_sources` | C:45 precommitted inventory, PM-only. |
| `cohort_release` | `from to source_filter repo_filter pack_filter absent_operation_key release_url release_tag release_asset asset staged installed signed_object_refs public_trust_refs index_pins package_pins tool_pins qual_id` | C:46 inventory, PM-only. Its Track-Q-only pins use the C:46 `available` or `unavailable` tagged record. |
| `campaign.entries[]` | `index root db installation_id database_id bind receipt_issuer receipt_source a_e` | Exact entry object. `index` is an integer. All eight other values are JSON strings with the types and comparisons below. |

`campaign.id` replaces the fixture’s scalar `campaign` because `campaign` names a section. `campaign_root` locates the shared PM; entry `root` selects the row’s working R. `evidence_root` names E. The indexed fields have one authoritative spelling across sections. Campaign is inherited by every entry. Ancestor inventories and their hashes come from independent registrations.

`index` is a literal unsigned decimal uint32, `0` or `[1-9][0-9]*`, at most 4294967295. Apply the same spelling to the ASCII CLI selector. Enumerate the entire array before selection succeeds. Require distinct index, R, DB, I, D_ID, BIND and receipt source across entries. Preserve `receipt_issuer` independently; one issuer may serve multiple distinct sources.

Use entry `bind` for the complete B string in place of fixture `port`, and `a_e` for the B evidence path in place of fixture `allocation_evidence`. Validate all entry projections as data. Require anchored, allowlisted canonical paths, `db` exactly `root/product.sqlite`, and `a_e` exactly `E/allocations/` followed by the canonical index. E is disjoint from the campaign root and each working root.

Parse the original bytes with JSON nesting and string/escape recognition. At each direct element of `campaign.entries`, retain the byte offset `lo` of its opening `{` and `hi` immediately after its matching `}`. Associate that interval with the index parsed from the same object.
Hash original bytes `[lo,hi)`, including both braces and all internal whitespace. Exclude array separators and external whitespace.

Offsets are byte positions even after multibyte UTF-8. Neither a controller range, delimiter search nor serialization of a decoded object establishes this interval. Match the registered index exactly once. In the table, `e` denotes that selected object. Compare the complete locally formed B to the independently retained reader B, byte for byte including LF.

| B key | Source | Holder comparison |
|---|---|---|
| `schema_version` | B schema constant | Emit integer `1` and compare with reader B. |
| `campaign` | `campaign.id` | Compare the literal ID with the independent campaign checkpoint. |
| `pm` | Computed over the whole opened PM | SHA-256 must equal the registered digest and reader checkpoint PM. Include any final LF. |
| `manifest_identity` | Kernel metadata on the no-follow open and retained chain | Match checkpoint device, inode, mount, uid, permission bits, single link and ordered ancestor pin. Require the registered regular file. |
| `manifest_version` | Top-level `schema_version` | Require integer `1`; match the checkpointed manifest version. |
| `index` | `e.index` | Match the canonical registered selector after full enumeration and uniqueness checks. |
| `entry` | Computed over `e`’s original object octets | Compare SHA-256 of the locally located interval to the independent selected-entry pin. Retain the interval under PM. |
| `root` | `e.root` | Compare the canonical working R with the independent registration and the root actually opened. |
| `ancestors` | Kernel walk of working R and checkpointed ordered inventory | Compare each no-follow component through R inclusive, and match the hash of the retained inventory bytes. This is the working-root chain. |
| `boot` | Kernel boot identity | Match the full ID to the frozen boot component, controller registration and B. |
| `controller` | Controller launch/image original, kernel task metadata and retained live handle | Match the complete controller leader birth, including boot, namespace, IDs, start, handle and image. |
| `reader` | Controller’s independently pinned reader, launch/image original and live task/handle registration | Match the complete reader leader birth on the same boot. |
| `holder` | Reader’s held birth-join original, holder’s own task observations and registered handle/image | Match the complete holder leader birth: kernel members and handle from the join before first resume, image equal to the payload digest observed at the verified exec stop. Require three distinct leaders. |
| `cursor` | Registered independent reader stream and pre-append checkpoint | Match writer source, zero sequence, byte length and loss, and SHA-256 of empty bytes as predecessor. |
| `db` | `e.db` and independent root-relative resolution | Match the registered DB and exactly `R/product.sqlite` under the selected working R. |
| `installation_id` | `e.installation_id` | Require B `ID`; compare the selected I to registration. |
| `database_id` | `e.database_id` | Require B `ID`; compare the selected D_ID to registration. |
| `bind` | `e.bind` | Compare the full registered string as data. Require `127.0.0.1:` and canonical decimal port 1–65535 excluding 17723. |
| `receipt_issuer` | `e.receipt_issuer` | Require B `ID`; compare the designated issuing authority to registration. |
| `receipt_source` | `e.receipt_source` | Require B `ID`; compare the designated original issuance source to registration. |
| `a_e` | `e.a_e`, `campaign.evidence_root`, independent E registration and selected index | Match E to the independent root; derive `E/allocations/<canonical index>` and compare the entire path with the entry and registration. |
| `pd` | Preparation-state constant | Emit JSON `null`, including in the historical B retained after binding. |
| `allocation` | Original absent claim/allocation | Require absence and emit JSON `null`. The evidence path supplies no allocation. |

`manifest_identity` has `dev:U, ino:U+, mount:U+, uid:U, mode:0..07777, nlink:1, ancestors:H`. Mode is a JSON decimal integer containing the permission bits. Registered no-follow inventories retain each component's device, inode, mount, ownership and mode from trusted root to leaf in order. An ancestor pin hashes the independently retained original inventory bytes. A byte pin alone cannot observe a symlink replacement. Compare the original manifest identity, public entry projection, canonical root and each ancestor against independent opened identities.

A birth has `boot:BOOT, pidns:U+, tgid:PID, tid:PID, start:U+, handle:H, image:H`. Sources are the kernel boot/namespace, PID/thread-group and actual TID, /proc start ticks, reference to the retained live-handle registration, and digest of the pinned executable at exec. A birth reference hashes the compact birth object **without LF**. The three bootstrap/holder principals represented in B are distinct process leaders and share the boot. Later children and threads join at their actual stops. Never predict a PID or backfill a birth.

**Holder image identity (addendum 7).** The holder leader runs two images in sequence: the launcher at the joined birth stop, the payload after exec. Retain the birth's kernel members and live handle at the join, before first resume; finalize `image` only at the verified `PTRACE_EVENT_EXEC` stop, with the observed payload digest. The launcher digest stays in the reader's immutable join original and is never a B member. Form B and write genesis only after the exec stop; a failed or absent exec stop is a setup exit with no B and no genesis.

**Live-handle registration (addendum 36).** Retain `pidfd_open(tgid,0)` for a verified leader. At a registered non-leader’s initial stop, establish `CLONE_THREAD`, actual TID distinct from TGID and matching start from the joined originals, then acquire `pidfd_open(tid,PIDFD_THREAD)`. Bind `handle` to the retained registration after the identity recheck and empty live poll, before first resume.

A cursor has `source:H, seq:U, length:U, previous:H, loss:U`. Source references the independently identified original writer stream. Sequence counts complete records, length counts exact committed octets, previous is the digest of the immediately preceding complete record including LF, and loss counts source losses. At genesis seq, length and loss are zero and previous is SHA-256(empty bytes), `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. Every nonempty cursor has positive length and a real predecessor.

The wire reference `b` is H of the **complete canonical B line including LF**. At every exchange each endpoint independently recovers and compares PM, index, root, boot, joined principal births and initial independent cursor. Comparing the whole B also fixes campaign, selected entry, DB/I/D_ID/BIND, receipt source and A_E. Never look up an entry from PD alone. Keep both originals and compare their bytes even when their references match. A short packet resolves B through its independent registration or its proof as specified below (design §4, C:34, C:38, C:70, C:188, C:199).

The private fixture directory and ACK leaf have their own registration. The holder resolves that registration before connecting. The holder’s expected directory inventory comes from the pinned image, its observed inventory from component-relative opens, and its boot from the kernel. The registered controller, manifest and writer originals supply the independent operands for B. A received reference selects an already registered original. It cannot select a root, writer or manifest.

## §C Control messages

Each message below is bounded by 4,096 bytes. Before consuming it check packet and ancillary truncation, peer and message origin, fresh registration, continuing cursor, boot, role, birth, B, phase and deadline. Refuse unexpected descriptors/ancillary data. A caller-provided fd 6 or successful stdout cannot establish registration. Check types before equality.

| Message | Exact ordered fields and types |
|---|---|
| P:71 request | schema_version:1, action:prepare-store or admit-local, campaign:ID, pd:null, pm:H, index:X, root:path, nonce:H, stimulus_nonce:H, operands:array |
| P:71 reply | schema_version:1, action:registered preparation verb, stimulus_nonce:H, status:ok or refused, reason:null or GATES enum, proof:H or null |
| fd 6 | schema_version:1, campaign:ID, pd:null, pm:H, index:X, root:path, nonce:H, stimulus_nonce:H, socket:pinned private path, service_pid:PID, service_start:U+, allocation:null, b:H |

The request retains P:71's exact ten keys. Its independently retained (birth, action, PM, index, root, campaign nonce, unique stimulus nonce, ordered operands) registration resolves the immutable B containing explicit `pd:null,allocation:null`, continuing position, route and designated caller. The service independently matches the entire registration and atomically consumes the unique nonce once before constructing the typed job, including on subsequent job failure. The same campaign nonce persists. The two verbs are admitted only in their respective §D phases with PD absent. A non-null PD refuses on **both** verbs. All thirteen PD01–PD13 verbs refuse absent PD before work. Standalone service startup and G4 actions are session operations. A G3 argv client with all inputs privately bound uses P:71's empty vector in its own phase. Preparation lane jobs must convey their actual checked predecessors.

Operands have 1..32 elements in registered predecessor order. The logical types are public digest H, public scalar U and public reference ID. Each **wire element is H** as P:71 requires. Carry a public original's digest directly. For the latter two forms retain the typed public predecessor bytes as compact JSON `["scalar",n]` or `["reference","id"]` without LF and compare their SHA-256 to the registered slot. Never substitute a raw path, bearer, argv, client-chosen digest, reordered list or empty default. The consumer independently reopens predecessor bytes before accepting the vector.

The preparation context adds explicit allocation as the twelfth context field and B reference as the thirteenth. The designated thin-client exec alone receives fd 6. Verify bounded nonsecret description, all four seals (mask 15), CLOEXEC-at-receive installation, registered role, caller/service births, exact phase/verb, ordered predecessors and route. Close 6 on every other exec. The independent descriptor/registration comparison in `check_context` takes local observations, never request-supplied authentication facts. Independent custody, selector and both peers compare full B again at use. Route only to the separately pinned private §G endpoint. Service control and reader/holder ACK have distinct registered private leaves (P:9).

Reply success requires status ok, reason null and proof = SHA-256 of the independently retained public receipt **exactly as produced**. Compare action, stimulus nonce, B and receipt bytes under the same registration. Refusal requires status refused, a GATES reason and proof null. GATES is reader_required, bound_context_required, reader_coverage_required, packet_binding, deadline, inspection_only, owner_acceptance_required, owner_decision_required, replay_proof_required, provider_directory_required, preflight_required or accounting_witness_required. Local decoding and public CLI additionally distinguish channel_frame and packet_required. Never echo unrecognized input. Share no private error text (design §4, P:69–73).

## §D State machine

`clean → checkpointed → LV01 verified → LV02 sealed → acceptance bound`. States name attained durable milestones. The independent coordinator also retains the immutable B reference, per-source and per-TID positions, latest global seq/tip, consumed nonces, active row and step, and inspection-only latch. Inputs to the pure reducer are **already independently obtained** originals, birth/source registrations and scoped observations. A producer-supplied dict claiming to be an original has no standing. Only the later live integration can establish origin, actual fsync, cross-reopen, liveness or timing.

| From → to / event | Two durable linked originals | Required comparisons | Refusal and retained state |
|---|---|---|---|
| clean → checkpointed / checkpoint (G4 arm LV01) | Reader genesis at prep.arm and holder consumption naming its LF-inclusive proof | Identical B, exactly one PM index, original manifest bytes and empty ticket baseline, both birth halves, holder subject, genesis cursor, file/directory fsync then fresh challenge consume | Absent reader: reader_required. Bad B/entry: packet_binding. Missing cursor/original: coverage or frame refusal. Remain clean, no permit. |
| checkpointed → LV01 verified / verify-store | Reader LV01 verification seal over covered prefix and original verified store receipt, holder's durable consumption of exact seal | One-use prepare-store, registered before/after on same row source, six reconciled F steps, original public receipt hash, independent existing-only store reopen, separate scoped source and observed C:269 predicates | Missing step, cut or source: reader_coverage_required. Wrong receipt/selection: packet_binding. Remain checkpointed with actual used nonce and observed effects. |
| LV01 verified → LV02 sealed / seal-admission | Reader LV02 seal over verified inputs and original task receipt, holder consumption of the same seal | Same uninterrupted B, verified LV01 identity, fresh destination, four ordered F steps, all registered Git steps, scoped reopens, original task actor/receipt, complete preflight seal and exact cursor | Missing observation: reader_coverage_required. Wrong receipt or predecessor: packet_binding. Remain LV01 verified with actual prefix. |
| LV02 sealed → acceptance bound / campaign.bind | Reader and custody bind originals in their separate journals, second names first; both verify peer's matching durable bytes and record completion | Each independently reopens seal/receipt/proposal/acceptance and authenticates the original affirmative. Compare PD/PM, receipt and acceptance hashes, deployment account, original task actor, channel/message/time, campaign/registry, complete effective mapping including eligibility, predecessor and M. Match continuous tip and same live session. | Missing/wrong phase: packet_binding. Decision/original mismatch: owner_acceptance_required. Remain sealed. Crash between appends: retain one-sided tip, inspection_only, no completion by successor. |

An LV02 arm may confirm the already verified continuing checkpoint only, with a fresh registered row-arm observation. It cannot create a helper or authorize a job. `before` captures fresh per-index and batch baselines before releasing the one registered stimulus. `after` links output closure, native result and independently reopened state even for partial outcomes. `verify` consumes only sealed retained observations. For LV01 check initial absent DB and side paths, the pinned R/DB/I/D_ID, versions 5/1/1, tables and guards, source grants, revisions, service query and paid/run absence. For LV02 check absent destination, original first snapshot, selected pack and source lifecycle, approval/selection 1/1, task receipt, actual image/build and every C:148–156 preflight input. A process exit supplies no substitute for a product-state predicate (design §6).

For each required product-state cut, obtain the scoped observation under the row registration and retain its independently reopenable original after closure. `verify-store` consumes the sealed query evidence and original store receipt. Missing scoped evidence preserves the command result and blocks the dependent predicate with `reader_coverage_required`. The §E stop ACK uses its registered kernel tuple.

**LV02 arm in this campaign (addendum 5).** The optional LV02 arm described in §A, §D and §F is withdrawn. Do not register or solicit a row-arm stop. In a continuing eligible session, refuse `arm LV02 admit-local` at action selection with `{"schema_version":1,"status":"refused","reason":"packet_binding"}` followed by one LF, exit 2. Emit no journal original or success proof and spend no nonce. Preserve the existing loss veto. Verified LV01 is the predecessor for the separately registered `admit-local` request. Its `before`, `after` and `verify` use the same persistent reader.

Row interval surrounds its steps. LV01 order is bootstrap, login, scope, configure, credential, query. LV02 F order is intake, approve-pack, select-pack, task. Its Git operations are init, index-pack, checkout, fsck, ls-tree, with version, verify-pack, rev-parse and status from the verifier. The independently registered schedule fixes actual interleaving, child/TID, step nonce and public image. Before release check registration, exact held tuple and one pending stop. Persist consumption before actual tracer resume, then record result and native exit separately. A failed resume, unaccounted child, loss or interrupted private use closes further admission. Preserve original statuses and any committed effects. No retry of a consumed job.

In the waiting phase for each preparation verb, admit only the designated client’s independently registered launch prefix under addendum 18 §4. Each successful `held/consume/resume` advances one cut in the same phase. Keep the request nonce unspent and workload progress empty. Require the complete matching prefix before the authenticated `request` can spend that nonce.

Before the first LV01 client launch cut, admit the registered service launch as a checkpointed self-loop under addendum 19 §4. Require the actual joined birth, clean exec and successful recorded continuations on the reader’s native stream. Keep the request nonce unspent and workload progress empty. Require the completed service pin at client-prefix entry and request.

In the checkpointed service loop, resolve the first post-exec wait under addendum 23 §4. Require the delivered exit’s successful native continuation or continuous evidence of direct passage to the pending LV01 creating entry before releasing that entry under addendum 20. Keep the pin through client admission and request. Launch leaves workload empty and both nonces unspent.

Apply addendum 28 §4 from the service’s traced exec release. Complete enrollment on the successful recorded paired-exit resume or on the first qualified, fsynced direct entry. Require continuous bounded native replay through the pending LV01 creating entry before its A20 release. Keep the qualified checkpoint, empty workload and both unspent nonces.

Before reader genesis, resolve the holder’s first post-exec wait under addendum 24 §4. Require a successful recorded continuation from the delivered paired exit or continuous native evidence of direct passage to the registered successor before forming B. The holder’s independent durable genesis consume qualifies the checkpoint. Both request nonces remain unspent.

At checkpoint the holder qualifies its genesis consume by the three §E proof stages in addendum 26 §4. The native reader checks the pair during the registered checkpoint observation. Before the first request the independent coordinator reopens both streams and admits the checkpoint once on the complete proof and all existing §D comparisons.

Addendum 25 §4 registers the pinned holder’s first monotonic `clock_gettime` entry before Round C. On direct passage, match the first actual wait on the joined handle to that registration and retain its fsynced native stop before forming B. Keep the entry pending through genesis publication. Round D verifies the live instance and its separate release.

From the successful holder clock-entry release, reconcile the separately bounded native holder traversal under addendum 31 §4. Require its prefix through the checkpoint observation alongside the addendum 26 proof. Carry the same position and counts through later registered cuts and authorized teardown to the holder’s classified exit event.

Before either request spend, apply addendum 27 §4. Match the registered final client release to the service’s actual authenticated pre-spend receive and the reader’s independently reopened coverage qualification. Keep the phase, workload and nonce state through this check. Admit the same pending occurrence once.

After completed service enrollment, admit the designated LV01 client’s three registered creator-side continuations as a checkpointed self-loop under addendum 20 §4. Require the matching durable join and all three successful service-TID continuations before the first client `held`. Keep the child’s stop pending, workload progress empty and the request nonce unspent.

After the qualified LV01 seal/consume pair, admit the designated LV02 client’s three registered creator continuations as an `LV01 verified` self-loop under addendum 21 §4. Require the durable matching join and all three successful service-TID continuations before the first client `held`. Keep `active=None`, workload progress empty, the LV01 nonce spent and the LV02 nonce unspent.

At each designated client’s creating entry require the single fork form registered under addendum 32 §4. Compare the actual service syscall and full flag form before entry release. Refuse `vfork` or `CLONE_VFORK` with `packet_binding`. Require the covered three creator continuations and return-linked join before the client’s initial `held`.

From the successful LV01 creator-return release, reconcile the service’s separately bounded native traversal under addendum 29 §4. Require coverage through the authenticated LV01 receive before spend. Carry the native position across the qualified LV01 pair and require complete replay to the pending LV02 creating entry before its addendum 21 release.

In either service window, hand each independently registered workload birth to addendum 33 §4 before ordinary transit. Require the covered predecessor, exact fork form, durable return-linked join and three successful creator continuations before the newborn’s first `held`. Carry the same window position, counts and deadlines across the birth.

Within the active window, admit the joined child’s registered launch positions in order under addendum 34 §4. Advance each only on its own timely durable successful resume. Require the covered launch predecessor before the first workload held. Carry the window counts and earliest deadline through every child cut.

Within the active F child’s registered intervals, require addendum 35 §4 native replay from each covered release to the next registered cut. At the workload return require its durable result-qualified departure before accepting the suffix to the exit event. Carry separate child reservations, service counts and the earliest deadline throughout.

Before the first resume of a registered non-leader, require addendum 36 §4 native replay of its own successful thread-pidfd acquisition, live poll and durable join against the qualified checkpoint. Preserve the first failed comparison or native return and withhold the dependent releases.

For the active LV01 `before`, `step=row` return, require addendum 37 §4 replay of the registered row TID’s result-qualified native departure before admitting its next registered cut. Require continuous same-subject coverage through `after` and retain each intervening registered cut’s own release chain.

For both active rows, apply addendum 38 §4 to each `before` and `after` paired return. Require one durable departure and the registered same-TID successor. From the final return reconcile the frozen direct-event or terminal-entry path, the exit-only release and terminal waits before admitting the result-targeted row exit. Require that exit before verify credit.

For each authenticated row spend, require addendum 39 §4 replay on the distinct joined service-child leader from its creator and consumed launch cuts to the actual active `before` entry. Admit ordinary waits only in its frozen intervals through `after` entry. Hand each registered cut its own pending wait and require its filed release.

At `campaign.bind` apply addendum 40 §4. Custody verifies the qualified reader bind before appending its own. The reader verifies the qualified custody bind before recording completion. Require both actual peer reopens and both recorded completions for admission. Preserve the physical prefix and latch inspection on loss, with D14 determined from qualified markers.

At LV01 checkpoint apply addendum 41 §4. Require the reader’s three genesis proof rows before clock-entry release and the holder’s verified reopen through reader `dir` before its consume. The coordinator independently checks both markers and all six proof raws before credit. Both request nonces remain unspent.

Before either request spend apply addendum 42 §4. Hold the matched service receive-original fsync exit through terminal reader-native proof, release it once on its own durable stop, and require the service gate’s actual independent reopen before atomic admission of the same occurrence. Preserve known nonce state and latch inspection on loss.

For each spent row request apply addendum 43 §4 at the A39 birth. Bind the accepted service socket to the creating entry, require its single CLOEXEC alias in the matching birth and pre-exec tables, and require the exact public table at the verified exec event. Gate the active `before` entry on private replay of these original observations.

At each registered LV01 or LV02 F birth apply addendum 44 §4. Bind step and creator to the spent request. Require its single CLOEXEC reply alias in the exact creator and newborn tables and through the registered close entry. Verify its removal at that exit and its absence at `execve` entry. Verify the exact socket-free step table at the exec event.

From the successful LV02 creator-return release, reconcile the service’s separately bounded native traversal under addendum 30 §4. Require the covered service prefix and addendum 27 qualification before the sole N2 spend.

In either inactive client launch prefix, resolve the conditional `execveat` exit after the verified exec-event resume under addendum 22 §4. A delivered exit requires its own successful `held/consume/resume` before the next cut. For direct passage to the registered successor, require continuous coverage. Preserve workload and nonce state on both branches.

§I rows **F01–F10, D01–D14 and O01–O10** are the individual rejection table of this state machine. Each identifies the check, event, phase and refusal. A rejected comparison leaves its prior phase and journal position intact. Latch veto on detected loss. A one-sided bind preserves the unmatched durable original and closes admission permanently. Preserve all earlier null-PD records byte-for-byte. Exactly one authenticated bind pair can introduce PD. Even then claim, allocation and ticket are absent. P2 only inspects PD and the independently unchanged empty ticket namespace. A durable claim append at a later gate alone establishes allocation (C:34, C:54–58, C:70–74).

## §E Reader-channel record tags

Each journal original is one canonical line. Common fields, in order, are `schema_version:1, tag, b:H, pd:null, allocation:null, writer, writer_birth:H, subject:H, tid:PID, tid_seq:U+, seq:U+, cursor, action, id, stimulus, stimulus_nonce:H`. Writer and tag are enums below. Subject and writer_birth reference immutable registered births (§B). Action is one of the four §A actions, id/verb must be the matching LV01 or LV02 pair. Only bind has pd:H, equal to the authenticated proposal digest. Global seq advances exactly once per original in the ordered session. Per-(writer,birth,TID) sequence advances independently. Each writer owns a separate registered source cursor; an append extends its length by the exact LF-inclusive bytes and its seq by one. Refuse an unregistered source, changed loss, backdated sample, gap or duplicate. Check actual birth/liveness, registered expected cursor and deadline on both sides of blocking work. Never share journal writers.

The following columns append to the common fields, **in the listed order**, with no other fields. H references only a named nonsecret original. STEP = `step,step_nonce:H`, where step is row or the registered row-specific §D enum. STOP = `edge,phase,syscall,fd_identity`. Edges are prep.arm, tree.birth, tree.exec, tree.exit, custody.view, cli.before, cli.after and post-seal campaign.bind. Phase is entry, exit, birth or user-return. Syscall is the pinned amd64 integer (0..2^31−1) for entry/exit, null otherwise. Identity is null, `{dev:U,ino:U+}` or `{netns:U+,cookie:U+}`. TIMES = `stop_ns:U,deadline_ns:U+` in boot-monotonic ns, stop strictly before deadline.

| Tag | Writer | Appended fields, types and meaning |
|---|---|---|
| genesis | reader | edge = prep.arm, LV01 arm, sequence 1, joined holder and empty independent cursor |
| held | reader | STEP, STOP, TIMES, challenge:H, fd_slot:null or nonnegative signed-32 slot, metadata:null or closed object below. One independently observed, still-stopped tuple. campaign.bind uses its own tag. |
| consume | holder | target:H of exact reader record, challenge:H, consumed_ns:U+. One durable consumption before deadline. |
| resume | reader | STEP, target:H of held, consumption:H of holder marker, resume_ns:U+, result:−1 or 0, errno:0..4095. Actual continuation result with errno zero exactly on success. |
| result | reader | STEP, target:H of actual resume, result:signed int64. Native scalar return, distinct from the continuation result. |
| exit | reader | STEP, target:H of result, outcome:exited or signaled, status:0..255 exit code or 1..64 signal. Preserve actual terminal inspection and independent real-parent raw reap. |
| loss | surviving reader, holder or controller | target:H of last complete session tip, last_covered:cursor of the affected source, unknown_from:U = last_covered.length, detected_ns:U boot-monotonic time, pending:H of outstanding held line or null, loss_count:U+ = last_covered.loss + 1, reason:reader-death, holder-death, lease-break, tracer-loss, cursor-gap or ack-loss. A dead writer cannot author its own post-death record. At these two seal cuts, target the last qualified marker: the consume if the pair qualifies, otherwise the qualified seal, otherwise the preceding established tip. Continue physical global sequence, per-TID positions and writer cursors through all reconciled complete originals. Keep `last_covered` and `unknown_from` tied to the affected source. Preserve torn bytes beyond coverage. Never skip a gap or reuse a sequence. For own-source `cursor-gap` apply design §5, addendum 12. The controller extends its own registered cursor and reports coverage of the affected native source. The seal-cut target and physical sequence rules above apply. |
| seal | reader | receipt:H, prefix:H = current reader cursor.previous. Row verify original joins independent verified effects and original receipt. |
| sync_proof | reader for its genesis, seal or bind, holder for its seal consume or genesis consume, custody for its bind | `target:H,stage:prefix or file or dir,calls:array,read_bytes:U or null,read_sha256:H or null`, in that order. `target` in every stage is the digest of the exact marker including LF. |
| bind | reader, then custody | seal:H, receipt:H, proposal:H, acceptance:H, account:ID, actor:ID, channel:ID, message:ID, utc_ns:U+, registry:H, mapping:H, predecessor:GENESIS or H, maximum:U+, target:H. Reader target is previous session tip, custody target is reader bind proof. Mapping digest hashes a compact JSON array without LF, sorted by index, of {index:X,status:eligible or withdrawn,operands:H}. Each operand hash pins the original public operand inventory for that entry. Both principals compare every checkpointed index exactly once and check eligibility of the selected entry. |

**`sync_proof` stages (addendum 11).** A call has exactly `begin_ns:U,end_ns:U,result:signed int64`, in order. Use the measured boot-monotonic call bounds, J2 begin `m1` and end `m0`. The stage and array index fix the operation and its registered object. Require `begin_ns <= end_ns`, ordered nonoverlapping calls and every end strictly before the independently registered applicable deadline.

`prefix` has four calls in order: marker write, journal-file fsync, journal-directory fsync, pinned-prefix readback. Require full marker length, zero, zero and full prefix length as results. Require the pinned existing-only reopen to succeed. Compare `read_bytes` and `read_sha256` to the length and hash of the independently reconstructed prefix through the marker.

`file` has two calls: the `prefix` row write and its journal-file fsync. `dir` has two calls: the `file` row write and the journal-directory fsync. Require the exact preceding row length and zero as results. Both readback members are null in these stages. Check each measured write and sync against the cutoff. Emit `dir` only after the successful final check.

Apply all common fields. Copy the marker’s B, action, row, stimulus, nonce, subject and TID. Require the same writer, birth and registered source. The three rows immediately follow the marker in session order. Each uses the next global and per-TID sequence and extends its writer’s cursor by its own LF-inclusive length. Each cursor’s `previous` binds the preceding exact row.

The complete reopened `dir` row terminates proof, as J2 terminates at its second `native`. It attests the preceding calls and final check. Its own append has no recursive fsync-proof requirement and establishes no timestamp for its own completion. Loss of that row loses qualification. The marker’s pre-append `consumed_ns` retains the §E interval check. The later directory-sync end is measured separately.

**Terminal evidence (addendum 3).** The independent real-parent raw reap in the `exit` row applies to the waitable thread group and is recorded against its leader. For a joined non-leader `CLONE_THREAD` birth, preserve the tracer’s raw exit-stop wait and event message before exit-only continuation. Require the tracer’s subsequent terminal inspection and consuming raw terminal wait for that same TID before appending and fsyncing its `exit`. Preserve each original under its actual wait owner. Decode `outcome` and `status` from the terminal wait at the applicable scope. The non-leader’s record closes only its registered birth. The group reap belongs only to the group. The existing result target, field order, per-TID sequence and writer cursor apply to both.

Poll the registered thread pidfd for that birth’s liveness. At thread exit apply addendum 3 using the tracer’s `waitid(P_PID,tid,…)` inspection and consuming raw wait for that TID. Pidfd readiness supplies no `exit` outcome, status or group reap.

**Exit of a birth without a scheduled step (addendum 4).** The reader has a second exact form of `exit`. Emit the common fields at §E:97 in order, followed immediately by `target:H, outcome, status` in that order. Omit both STEP keys. `target` equals `subject`, the §B digest of the independently registered compact birth object without LF. Compare its original, B, actual TID and joined enrollment. The registered role, schedule and observed history must establish that this birth owes no workload-step result. A missing, interrupted or unaccounted scheduled step cannot take this form. For a step exit the §E:108 field list, same-step result target and addendum-3 rule apply in full. Reject mixed forms, a second exit for the birth, or a concurrent outstanding held tuple for that birth.
Before bind, copy `action,id,stimulus,stimulus_nonce` from the independently registered preparation action under which the birth was enrolled, using the reader genesis tuple for the holder. At orderly teardown following completed bind, copy those four fields from the verified reader bind original (`verify,LV02,admit-local` and its actual nonce). These fields attribute the observation and grant no action. The birth-targeted line carries `pd:null,allocation:null` as evidence against historical B. Replay retains the authenticated PD and bound phase. This teardown append cannot reopen admission, complete a one-sided bind or supply a public packet proof.
Apply §E:113 terminal evidence and §E:108 outcome/status domains to this form. Fsync the classified raw exit-stop wait, event message and permitted inventory before the single zero-signal exit-only continuation. Record the continuation result. Append and fsync `exit` only after the applicable terminal inspection and consuming raw wait agree at the registered scope. Each appended line advances global `seq`, the reader’s sequence for this birth/TID, and the continuing reader cursor once, by its exact LF-inclusive bytes with their digest as the new predecessor. Across bind, global ordering includes the custody append while the reader cursor continues from the reader’s own last append.

Metadata is present together with fd_slot and matches fd_identity.dev/ino. It has exactly `type,dev,ino,mount,mode,uid,nlink,flags,lease,seals`. Type is regular, directory, pipe, socket, memfd or pidfd. Device, owner, link count and flags are U, inode/mount U+, mode 0..07777, lease none/read, seals 0..15. Public slot metadata is never a passed fd. The channel excludes credential-bearing fds, source bytes, private output, input body, authentication digests, arbitrary pathnames, environment, argv arrays and free-text errors. Reject unknown keys even inside nested objects. The reader opens only its independently authorized scoped sources (design §5).

At a native held stop, the independent registration selects the observations. Check wait/event and task at every stop, the syscall pair for entry/exit, and the numbered descriptor when slot and metadata are present. Preserve registered nulls in `held`. Complete the selected observations and closes before append, fsync and ACK.

Parse the subject slot’s complete `fdinfo`. A `lock:` record of the form `<N>: LEASE ACTIVE READ <pid> <maj:min:ino> <start> EOF` gives `lease:read` with kernel whitespace between tokens. No lease record gives `lease:none`. Recognized nonlease locks, including `FLOCK` and `POSIX`, do not count. Refuse write, breaking, malformed or ambiguous lease evidence.

For `seals`, open only the confirmed, independently authorized nonsecret slot through the pinned subject `fd` directory with `O_RDONLY|O_CLOEXEC`. Check the reopened identity, query `F_GET_SEALS`, and close before append. Record the exact mask or zero for query `EINVAL` on an unsupported object. Refuse an unavailable query, failed close, out-of-range mask or registration mismatch.

Apply addendum 18 §4’s exact pre-request tuples. Use `before`, the intended row/verb, its registered unspent nonce, `step=row` and a unique per-cut step nonce. Before exec, `subject` names the six-member kernel join. At verified exec, link the full birth on the same handle and continue the writer’s TID position. The existing stop ACK and consume return bind the exact pending original.

The service launch cuts in addendum 19 §4 use the reader’s native bootstrap originals and actual continuation records. They produce no §E row, stop ACK or consume return and occupy no §E cursor position. The designated client’s launch cuts continue to use addendum 18 §4.

At the designated LV01 client’s birth, the service TID’s `clone_entry`, `birth_event` and `clone_return` and their actual continuations use the enrolled native reader stream under addendum 20 §4. They occupy no §E position and produce no stop ACK or consume return. The joined client’s pending initial stop takes its own addendum 18 §4 `held/consume/resume`.

For both designated births the native `clone_entry` must establish the admitted form before its one service-TID attempt. An unexpected vfork event takes the coverage refusal in addendum 32 §4. Preserve the event and any newborn wait for shutdown. The first client `held` names its still-pending initial stop.

At the designated LV02 client’s birth, the enrolled reader’s native `clone_entry`, `birth_event` and `clone_return` authorize one service-TID continuation each under addendum 21 §4. Record their linked native resumes. They occupy no §E position and produce no stop ACK or consume return. The joined client’s pending initial stop takes its own addendum 18 §4 `held/consume/resume`.

For the designated client’s observed paired `execveat` return, use `tree.exec,exit,322,null`, null `fd_slot` and null `metadata` with the full post-exec subject and a unique registered step nonce. The stop ACK binds this held line and the holder consumes it once. An undelivered exit occupies no §E position.

On the registered no-close route the first syscall entry after the traced exec-event release may authorize one native continuation under addendum 27 §4. Its stop and continuation occupy only the reader’s native stream. The omitted exit occupies no position. Each registered client cut retains its own held, consume and resume.

The service’s conditional `tree.exec,exit,322,null` cut has null `fd_slot` and null `metadata`. Its durable entry-linked native `exec_return` authorizes one native resume targeting that exit. Both occupy the enrolled reader’s native stream only. The holder supplies no sample, stop ACK or consume return. An undelivered exit occupies no position.

Each registered service transit occurrence before LV01 creation uses its own fsynced reader-native stop and one linked zero-signal `PTRACE_SYSCALL` attempt under addendum 28 §4. These originals occupy only the native stream. They produce no holder sample, stop ACK, consume, consume return or §E position. The creating entry takes its own addendum 20 release.

Between the LV01 creator return and the LV02 creating entry, each qualified ordinary service stop takes one reader-native, zero-signal `PTRACE_SYSCALL` on its own fsynced original under addendum 29 §4. Fsync its linked attempt. These originals occupy no §E position and obtain no holder sample, consume, ACK or consume return. The matched creating entry takes its own addendum 21 release.

At a registered workload birth, each fsynced native `clone_entry`, `birth_event` and `clone_return` authorizes one reader-issued, zero-signal `PTRACE_SYSCALL` on its creator TID under addendum 33 §4. Finish the join before return release. The three cuts occupy zero §E positions. The newborn’s pending initial stop requires its own `held/consume/resume`.

The successful recorded resume of a consumed birth clears its pending held. Each registered workload launch stop takes its own held, holder consume and reader resume under addendum 34 §4. Preserve paired native returns. The scheduled workload result targets its own actual resume, and the scheduled exit targets that result.

Each qualified ordinary F-child stop authorizes one zero-signal `PTRACE_SYSCALL` on its fsynced native original. The fsynced workload return authorizes one such call after its matching §E result is durable. Fsync each linked native attempt under addendum 35 §4. These releases take no §E position, holder sample, stop ACK, consume or consume return.

The active LV01 `before` row TID’s fsynced paired syscall return authorizes one zero-signal `PTRACE_SYSCALL` after its matching `step=row` result is durable under addendum 37 §4. Fsync the native attempt against that return and result. The departure occupies zero §E positions and takes no holder sample, stop ACK, consume or consume return.

Each registered active row return authorizes one zero-signal `PTRACE_SYSCALL` after its native return and matching §E result are fsynced. A registered terminal syscall entry takes its own fsynced native original and one such call. Fsync each linked attempt under addendum 38 §4. The exit event takes the existing exit-only release. The scheduled `exit` targets the final `after` result.

Each qualified ordinary row-child wait in an addendum 39 §4 interval authorizes one zero-signal `PTRACE_SYSCALL` on its own fsynced reader-native original. Fsync the linked attempt. These originals occupy zero §E positions and take no holder sample, stop ACK, consume or consume return. The active entry requires its own consumed `held`.

Apply the three proof stages to each bind on its own registered source under the independently frozen bind cutoff. Keep proof PD and allocation null. Custody’s bind target names the exact reader bind including LF. Follow addendum 40 §4 for all eight physical positions, qualified loss target, affected-source coverage and survivor ownership.

Apply the three stages to reader genesis at globals 2–4 under the independently frozen publication cutoff. The holder consumes the exact LF-inclusive genesis at global 5 and qualifies its consume at 6–8. Each proof continues its own writer’s journal. The LV01 arm packet names genesis at global 1.

The pre-spend qualification and its three proof stages occupy only the registered reader-native source. They consume zero §E positions. At this cut retain the last complete §E tip and report the affected native source’s covered boundary under addendum 42 §4.

At each addendum 43 §4 launch cut complete the native inventory comparison before the existing release chain. The alias evidence occupies zero additional §E positions. Keep the birth tuple descriptor-free and release each child cut only on its own held, reopened consume and barrier.

At each addendum 44 §4 F launch cut finish the native table comparison before its existing release. Keep the original birth wait through the return-linked join and three creator successes. Each child position requires its own held, reopened consume and barrier. Alias evidence occupies zero additional §E positions.

After the LV02 creator return, each qualified ordinary service stop authorizes one zero-signal `PTRACE_SYSCALL` on its own fsynced native original under addendum 30 §4. Fsync its linked attempt.

The holder’s pre-genesis `tree.exec,exit,322,null` cut has null `fd_slot` and null `metadata`. Its fsynced entry-linked native `exec_return` authorizes one native resume targeting that exit. The holder supplies no sample, ACK or consume. These originals occupy only the reader’s native stream. An undelivered exit occupies no position.

The registered holder clock entry and its entry-targeted continuation occupy only the reader’s native stream. Its matched, fsynced stop authorizes one continuation after durable genesis publication and the registered release checks. The entry takes no §E position, stop ACK or holder consume.

Each qualified ordinary holder entry or paired exit authorizes one reader-issued, zero-signal `PTRACE_SYSCALL` on its own fsynced native stop under addendum 31 §4. Fsync the linked attempt. Transit occupies only the native stream. Registered cuts retain their releases. The holder’s own exit-event wait takes the filed exit-only continuation.

**Stop ACK**, one compact authenticated reader→holder datagram **without LF**, uses P:77's exact order:
`schema_version,campaign,pm,pd,index,boot,observer_pid,observer_start,subject_pid,subject_start,tid,edge,phase,syscall,fd_identity,stimulus_nonce,seq,previous,proof,stop_ns,deadline_ns`.
Types in this order are 1, ID, H, null, X, BOOT, PID, U+, PID, U+, PID, STOP, H, U+, H, H, TIMES. Previous is the held reader cursor's previous digest; proof names the exact just-fsynced held line. Resolve proof to explicit allocation:null, B, step, challenge, prior cursor and per-TID sequence in that original. Compare all fields to the independently registered outstanding tuple. Match both live handles, peer credentials and the earliest edge/lease/certificate/request/stage/job deadline. Holder fsyncs its one-use marker before any tracer continuation. The ACK cannot be synthesized from a public G4 response.

**Consume → resume (addendum 8).** After successful fsync of its one-use `consume`, the holder sends the **consume return**, the first registered holder→reader message on `ipc/ack`. Send one compact authenticated UTF-8 JSON datagram **without LF**, at most **4,096 bytes**, on the established connection. Apply S06–S08 as specified at the ACK cut. Pass no rights. The exact key order is `schema_version,campaign,pm,pd,index,boot,subject_pid,subject_start,tid,stimulus_nonce,seq,proof,consume_ns,consumption`. Types in this order are `1, ID, H, null, X, BOOT, PID, U+, PID, H, U+, H, U+, H`. All fields through `proof` equal their namesakes in the outstanding stop ACK. Thus `seq` is the held sequence and `proof` is `H(held)`. `consume_ns` equals the holder line’s `consumed_ns`. `consumption` is `H(consume)`. Both digests cover the complete named line including LF. The reader authenticates the return and checks its canonical bytes and stop fields against the outstanding tuple. Receipt signals completion of the holder’s fsync. For proof, independently reopen the complete LF-terminated `consume` at the continuing cursor of the registered read-only holder journal. Verify the holder identity and live handle, B, `target` equal to the outstanding `held` proof, and the matching challenge. Check `consumed_ns` against the held interval and `consume_ns` against that verified time. Hash the reopened bytes and compare the digest with `consumption`. Refuse a malformed, oversized, truncated or wrongly bound return with `packet_binding`, including a mismatch with the reopened original. A missing original refuses with `reader_coverage_required`. Expiry refuses with `deadline`. Only a verified return and original permit the reader to park at `pre_release`. After controller release, recheck the exact pending stop, holder liveness, tracer, lease, deadline and loss veto. Only then attempt continuation once. Record the actual attempt with `resume.consumption` equal to the independently computed digest. Peer loss or expiry initiates shutdown and cannot release a stop. Reopen the complete LF-terminated holder line from the registered read-only journal source at the continuing cursor. Verify holder identity, B, `target` equal to the outstanding reader `held` proof, matching challenge and `consumed_ns` within the held interval before expiry. Compare the independently computed line digest with the return and require the registered holder handle to be live. Park the reader at `pre_release`. After controller release, recheck the exact pending stop, holder liveness, tracer, lease, deadline and loss veto. Only then attempt continuation once. Record the actual attempt with `consumption` equal to the independently computed digest. Peer loss or expiry initiates shutdown and cannot release a stop.

**Seal notice (addendum 10).** For LV01 `verify-store` and LV02 `seal-admission`, send once on the established reader→holder `ipc/ack` connection after the row seal’s fsync returns successfully and before the next §D request. Use one canonical compact UTF-8 JSON object, without LF, whitespace or ancillary rights, within the 4,096-byte ACK budget.
Exact key order: `schema_version,b,id,writer_birth,subject,tid,stimulus_nonce,seq,proof,prefix,receipt`. Exact types: `1,H,LV01|LV02,H,H,PID,H,U+,H,H,H`, where `id` is the corresponding JSON string. Use §A canonical scalars. The maximum is 618 bytes with ten decimal PID digits and twenty sequence digits. Admit only this exact form at the expected seal cut, with no outstanding stop.
Apply S06–S08. Check the pinned endpoint, both live registered handles, boot and births, `SO_PEERCRED`, and exactly one matching `SCM_CREDENTIALS`. Reject rights, other ancillary data and either truncation flag. Match canonical bytes, including exact keys, order and types. Recheck liveness, loss and the earliest applicable deadline across blocking operations.
`b` names the complete LF-inclusive B line. Match independently retained B and its principal births. Independently reopen the registered reader stream, reconcile intervening originals from its continuing cursor, and require the complete canonical `seal` at the expected position. A notice cannot select a source or path. Verify reader writer and birth, subject and TID, `verify`, row, stimulus and active nonce.
Match global `seq`, per-TID sequence, source position and unchanged loss count. Require `pd:null,allocation:null`. Compare `proof` to SHA-256 of the exact seal bytes including LF, `prefix` to both the seal member and the independently covered reader predecessor, and `receipt` to both the seal member and the digest of the independently registered original receipt bytes.
Resolve the transition-specific challenge and interval from the holder’s own registered operand through the pinned fixture registration. Require the registered start at or after the last accepted time. Append one §E `consume` with the same row, action, subject, TID and nonce, targeting the locally computed seal digest, using the registered challenge and actual `start_ns <= consumed_ns < deadline_ns`.
At both verify cuts the reader shall qualify its seal before sending the notice. Notice `seq`, `proof`, `prefix` and `receipt` still name the seal and its operands. Reconcile the following three reader proof rows before appending the holder consume. The holder shall qualify that consume by the same §E proof sequence. The coordinator independently reopens and validates both markers, both sequences and the registered operands.

Credit once only on a qualified pair. Preserve late appends and incomplete sequences as prefix evidence. On reader death apply the seal-cut loss target in the loss row and latch inspection. On observed closure or expiry take the terminal outcome immediately. Otherwise return to bounded peer wait with the remaining deadline. The notice grants no release and receives no consume return.
Malformed, oversized, truncated, unauthenticated, duplicate, replayed, out-of-phase or wrongly bound notice, including wrong digest, prefix, receipt or operand binding: `packet_binding`. Missing durable original, transition operand or required coverage, including attempted consumption before seal fsync: `reader_coverage_required`. Expiry: `deadline`. None advances the milestone.

On reader death preserve the reader's durable prefix, close gates and use registered handles. On holder death revoke all pending rights. A lost lease/SIGIO, changed tracer, unexplained TID, gap or overrun disarms siblings too. Poll through waits. No second resume, replacement, repair or private job restart. Surviving principal preserves detector birth/time, last covered source cursor, pending stop, kill attempt/errno, terminal inspection and raw reap or explicitly missing phase in its independent shutdown originals. Observe actual wait status before adoption. Never infer termination from a trapped wait, or zero effects from EOF. Reopen committed effects; counts beyond coverage remain unknown. Dropped ACK with intact reader can preserve counts through shutdown. Preserve the C:219 disposition independently of the native outcome (design §§5, 8, 12).

At genesis apply addendum 41 §4. Target the qualified consume, else the qualified genesis, else the registered empty reader predecessor. Report the affected writer’s empty cursor until its marker qualifies, then its cursor through `dir`. Continue physical positions through all attributable complete originals. Preserve torn bytes. Pending is null. Account for earned credit once and latch inspection.

## §F G4 public packets

The P:73 invocation for this phase is `/usr/bin/python3 -I scripts/b4/observe.py "$PREP_MANIFEST" "$INDEX" ACTION ID STIMULUS` with the exact §A row/action grammar (C:34, C:223). Success is exactly `{schema_version,action,id,stimulus,pm,index,stimulus_nonce,seq,proof}`, exit **0**. Types are 1, action enum, row enum, matching verb, H, X, H, positive U, H. The named fsynced reader record is genesis for LV01 arm, held row-arm confirmation for LV02 arm, held row-before for before, row-result for after or reader seal for verify. **proof = SHA-256 of those exact reader bytes including their single LF.** A supplied record missing its LF is invalid. Resolve it in the independent journal under the registered live reader, B, action/row/verb, fresh expected seq and stimulus nonce. A syntactically valid digest or matching self-reported sequence is insufficient.

**LV02 arm packet (addendum 5).** No success packet is produced for `arm LV02 admit-local` in this campaign; the §D refusal applies before any held row-arm record exists.

Refusal is exactly `{schema_version,status:"refused",reason}`, exit **2**, using the closed §C public reason vocabulary. Both packets are compact UTF-8 JSON with exactly one LF, at most 4,096 bytes including LF. Verify the child exit and exact packet; reject every other combination. No public packet consumes a permission (design §6).

## §G Private socket facility controls

P:9, P:71 and design §7 permit a fresh post-birth filesystem AF_UNIX/SOCK_SEQPACKET endpoint only inside the pinned uid-1000 private fixture root of mode 0700. Resolve under verified no-follow ancestors with actual sockaddr_un byte length (<108 pathname octets so the terminator fits on this ABI). Pin the inode, uid 1000 and permission bits 0600. Routing facts in §C do not authenticate the caller. J2 supplies the historical private-socket precedent. Separate owner authority and qualification apply to the later fixture.

| Controls | Required observation and cut |
|---|---|
| S01, S02 | At address selection compare the exact private root, owner, mode 0700 and confined registered leaf. |
| S03, S04 | Reject the campaign pathname and abstract names before bind/connect. Address selection is synthetic data in this round. |
| S05 | Check the pinned socket inode, owner and mode 0600 before peer admission. |
| S06 | Enable SO_PASSCRED before first message at both ends. Refuse a late or missing setting. |
| S07 | Require SCM_CREDENTIALS on every message in both directions. Compare registered UID/GID, PID/start and full boot. Reject missing, extra or truncated ancillary data, including unexpected rights. |
| S08 | On a fresh connection after both births, check SO_PEERCRED independently at both ends against registered identity and live handles. A prefork pair cannot satisfy this check. Repeat per-message provenance checks. |
| S09, S10 | Closed transport enum admits only the private filesystem seqpacket transport in the existing namespace. Reject IP and network namespace setup before facility creation. |
| S11 | The campaign listener at `/run/foundry/providers/broker.sock` and `127.0.0.1:17723` is unreachable and never started. No preparation route selects, probes, connects to or starts it. Corrected r2 SHOULD-1 sources: w1-contract.md:17, w1-contract.md:21 and readiness.md:23. |
| S12, S13 | Close every descriptor and unlink the pinned private leaf before exit on success, refusal and loss. The survivor checks both zero descriptors and absence by pinned parent. Preserve failure, complete private cleanup, withhold a successful result if either check fails. |

**Reader/holder ACK cut (addendum 1).** For reader/holder ACK, the reader binds after holder birth and the holder connects. Both enforce S01–S04 at their own address selection. The reader pins the newly bound filesystem socket and checks S05 again before admission. The holder checks S05 against the registered pin before and after connect. Both check the actual sockaddr length, enable S06 before first message, enforce S07 on every received message in both directions, and independently perform S08 on the fresh connection. The service-control leaf has its own registration.

**Leaf removal (addendum 2).** For `ipc/ack`, the surviving reader closes the ACK facility on success, refusal after bind and detected loss. Immediately before removal it checks the registered basename without following symlinks under its retained verified `ipc` fd against its own post-bind filesystem device and inode, socket type, uid 1000 and mode 0600. Only a match permits `unlinkat(verified_ipc_fd, "ack", 0)`. Check zero outstanding ACK descriptors and require `ENOENT` from a fresh no-follow `newfstatat` of that basename under the same fd before closing the parent. Preserve any failure. Refuse a pre-existing leaf before reuse. Reader death before removal leaves the entry in place and the controller accounts for the loss.

P1 requires the full private lifecycle, including both directions of peer/message checks and final teardown. B01, B03 and B04 independently preserve the earlier rights, per-message birth and prefork cases.

## §H Frame budgets

A barrier frame is at most **16,384 bytes including LF**, with a single writer on a dedicated capacity-checked pipe and one write. A positive short write refuses. Bounded incremental reads through LF under cutoff must handle pending readable bytes with HUP. Truncation, malformed LF, over-cap frame or partial EOF cannot release a stop. Control, ACK, fd 6 and public packets are at most **4,096 bytes** with their specified delimiters. J2 A-1 does not promise atomic writes above PIPE_BUF. Round C computes the structural maximum for each actual encoder and records it there before admission (design §§7, 12).

**Durable-consume barrier (addendum 8).** At the durable-consume → reader-resume cut the reader is the sole `pre_release` writer on its existing dedicated controller pipe. After the authenticated post-fsync return and independent consume check, write one frame identifying the outstanding `held` and reopened `consume` originals, with the reader’s inventory, while the workload TID is still stopped. The controller admits only a complete frame and releases only the reader. Apply the existing capacity, size, one-write, cutoff and partial-frame rules. The holder acquires no barrier pipe. `ipc/ack` carries neither a barrier frame nor descriptor rights.

The §E seal notice uses the ACK budget. It creates no `pre_release` frame or controller release.

## §I Case registry

Design §8's retained non-positive variants are identified there by **group and ordinal**. The IDs below render those coordinates, preserving group order, cut and expected observation. P1/P2 and amendment IDs retain their literal names. Each negative preserves its last good prefix, original native outcome and committed effects, with no release at the failed cut. Claim zero only over a covered cohort. The matrix identifies future physical observations separately from round B's synthetic comparison evidence.

| Group | Count |
|---|---:|
| Positive chronology (P) | 2 |
| Absent PD outside preparation (PD) | 13 |
| Phase and false authority (F) | 10 |
| Checkpoint and ancestry (C) | 12 |
| Seal and decision (D) | 14 |
| Backfill, order and ACK (O) | 10 |
| Loss (L) | 12 |
| Bytes, custody and cleanup (B) | 10 |
| C:269/273 outcome fixtures (LV01-/LV02-) | 5 + 5 |
| Bootstrap and socket amendments (A/S) | 11 + 13 |

The first eight groups contain 83 cases (2 positive, 81 negative). The ten outcome fixtures give **93 retained**. With the amendments the continuity/loss matrix has **107** = 83 + 11 + 13 (2 positive, 105 negative). The complete inventory has **117** = 107 + 10 = 93 + 24.

| ID | Cut / check | Expected observation at cut | Protocol element |
|---|---|---|---|
| P1 | Continuous arm, both rows, synthetic bind and final teardown | Observe B-1–B-4, six LV01 F steps, Git and four LV02 F steps, independent synthetic bind, same births, continuous tips and private teardown. | §A bootstrap, §D checkpoint–campaign.bind, §G teardown |
| P2 | Inspect authenticated PD at synthetic LV03 entry | Actual PD, absent claim/allocation, unchanged empty ticket namespace, no job. | §D inspect-bound |
| PD01 | arm with absent PD | Refuse packet_required before private parsing or work. | §C request.action/pd |
| PD02 | validate with absent PD | Refuse packet_required before private parsing or work. | §C request.action/pd |
| PD03 | issue with absent PD | Refuse packet_required before private parsing or work. | §C request.action/pd |
| PD04 | close with absent PD | Refuse packet_required before private parsing or work. | §C request.action/pd |
| PD05 | export-accounting with absent PD | Refuse packet_required before private parsing or work. | §C request.action/pd |
| PD06 | verify-offline with absent PD | Refuse packet_required before private parsing or work. | §C request.action/pd |
| PD07 | execute-once with absent PD | Refuse packet_required before private parsing or work. | §C request.action/pd |
| PD08 | reopen-accounting with absent PD | Refuse packet_required before private parsing or work. | §C request.action/pd |
| PD09 | read-evaluation with absent PD | Refuse packet_required before private parsing or work. | §C request.action/pd |
| PD10 | read-retrospective with absent PD | Refuse packet_required before private parsing or work. | §C request.action/pd |
| PD11 | human-decision with absent PD | Refuse packet_required before private parsing or work. | §C request.action/pd |
| PD12 | replay-readonly with absent PD | Refuse packet_required before private parsing or work. | §C request.action/pd |
| PD13 | service with absent PD | Refuse packet_required before private parsing or work. | §C request.action/pd |
| F01 | Placeholder PD | Refuse packet_binding in checkpointed. | §D request · request/pd |
| F02 | Future proposal digest before acceptance | Refuse packet_binding in checkpointed. | §D request · request/pd |
| F03 | G3-first startup | Refuse packet_binding in clean. | §D g3-arm · G4 bootstrap origin |
| F04 | Non-null PD on prepare-store | Refuse packet_binding in checkpointed. | §D request · request/pd |
| F05 | Non-null PD on admit-local | Refuse packet_binding in LV01 verified. | §D request · request/pd |
| F06 | Preparation replay after seal | Refuse packet_binding in LV02 sealed. | §D request · admission phase |
| F07 | Evidence directory offered as allocation | Refuse packet_binding in checkpointed. | §D request · context/allocation |
| F08 | Index offered as ticket | Refuse packet_binding in acceptance bound. | §D inspect-bound · ticket |
| F09 | Existing claim at issue entry | Refuse packet_binding in acceptance bound. | §D inspect-bound · claim |
| F10 | Old ticket offered for rebinding | Refuse packet_binding in acceptance bound. | §D campaign.bind · single bind |
| C01 | Missing initial cursor | Refuse at checkpoint. | §B B.cursor / §D checkpoint |
| C02 | Omitted continuing cursor | Refuse at sample before ACK. | §E held.cursor |
| C03 | Altered PM octets | Refuse at manifest reopen. | §B B.pm / §D checkpoint |
| C04 | Changed index | Refuse at entry resolution. | §B PM entry / §C request |
| C05 | Substituted root | Refuse at ancestor comparison. | §B manifest_identity, ancestors |
| C06 | Changed boot | Refuse at boot comparison. | §B birth.boot |
| C07 | Replaced reader | Refuse at reader registration. | §B reader birth |
| C08 | Replaced holder | Refuse at holder registration. | §B holder birth |
| C09 | Controller re-exec | Refuse at attempted re-exec. | §A B-4 / §B controller |
| C10 | Missing initial birth half | Refuse at first resume. | §A B-2 / §E genesis |
| C11 | Pre-seize helper prefix claimed as traced | Refuse at coverage assertion. | §A B-3 / §E genesis |
| C12 | Late service attach | Refuse at service registration. | §A birth join / §E held |
| D01 | Missing LV02 seal | Refuse packet_binding in LV01 verified. | §D campaign.bind · require sealed state |
| D02 | Modified seal | Refuse owner_acceptance_required in LV02 sealed. | §D campaign.bind · rehash exact LV02 seal |
| D03 | Changed original receipt | Refuse owner_acceptance_required in LV02 sealed. | §D campaign.bind · rehash original receipt |
| D04 | Wrong proposal bytes/PD | Refuse owner_acceptance_required in LV02 sealed. | §D campaign.bind · rehash exact proposal |
| D05 | Wrong acceptance digest | Refuse owner_acceptance_required in LV02 sealed. | §D campaign.bind · rehash exact acceptance |
| D06 | Unauthenticated affirmative | Refuse owner_acceptance_required in LV02 sealed. | §D campaign.bind · check original affirmative provenance |
| D07 | Wrong deployment owner account | Refuse owner_acceptance_required in LV02 sealed. | §D campaign.bind · compare account with deployment registration |
| D08 | Wrong task actor | Refuse owner_acceptance_required in LV02 sealed. | §D campaign.bind · compare product Owner to original receipt actor |
| D09 | Wrong PM in proposal | Refuse owner_acceptance_required in LV02 sealed. | §D campaign.bind · compare proposal PM to B.pm |
| D10 | Incomplete effective mapping | Refuse owner_acceptance_required in LV02 sealed. | §D campaign.bind · compare complete eligible/withdrawn mapping |
| D11 | Wrong predecessor | Refuse owner_acceptance_required in LV02 sealed. | §D campaign.bind · compare effective predecessor |
| D12 | Wrong M | Refuse owner_acceptance_required in LV02 sealed. | §D campaign.bind · compare exact batch maximum |
| D13 | Wrong campaign/registry association | Refuse owner_acceptance_required in LV02 sealed. | §D campaign.bind · compare campaign and trusted registry |
| D14 | Only one principal durably bound | Refuse inspection_only in LV02 sealed. Retain unmatched append and latch veto. | §D campaign.bind · require both durable appends and peer reopens |
| O01 | Rehashed pre-PD sample with later PD | Refuse packet_binding in checkpointed. | §D held · record/pd |
| O02 | Invented preparation allocation | Refuse packet_binding in checkpointed. | §D held · record/allocation |
| O03 | Replayed stimulus nonce | Refuse packet_binding in LV01 verified. | §D request · request/stimulus_nonce |
| O04 | Swapped step/subject | Refuse packet_binding in checkpointed. | §D held · registered_stop/subject |
| O05 | Duplicate ACK | Refuse packet_binding in checkpointed. | §D consume · one-use holder consumption |
| O06 | Late ACK | Refuse deadline in checkpointed. | §D consume · now_ns |
| O07 | Dropped ACK | Refuse reader_coverage_required in checkpointed. | §D resume · consume before resume |
| O08 | Two pending tuples | Refuse reader_coverage_required in checkpointed. | §D held · one pending stop |
| O09 | Broken chain/cursor | Refuse reader_coverage_required in checkpointed. | §D held · record/cursor/previous |
| O10 | Backdated source sample | Refuse reader_coverage_required in checkpointed. | §D held · record/stop_ns |
| L01 | Reader death before held ACK | Veto at detection, no second resume. Compare actual rights/resumes, accounted returns and unknown suffix. | §D loss / §E loss, consume, resume, result |
| L02 | Reader death after durable consume before resume | Veto at detection, no second resume. Compare actual rights/resumes, accounted returns and unknown suffix. | §D loss / §E loss, consume, resume, result |
| L03 | Reader death after resume before result | Veto at detection, no second resume. Compare actual rights/resumes, accounted returns and unknown suffix. | §D loss / §E loss, consume, resume, result |
| L04 | Holder death before held ACK | Veto at detection, no second resume. Compare actual rights/resumes, accounted returns and unknown suffix. | §D loss / §E loss, consume, resume, result |
| L05 | Holder death after durable consume before resume | Veto at detection, no second resume. Compare actual rights/resumes, accounted returns and unknown suffix. | §D loss / §E loss, consume, resume, result |
| L06 | Holder death after resume before result | Veto at detection, no second resume. Compare actual rights/resumes, accounted returns and unknown suffix. | §D loss / §E loss, consume, resume, result |
| L07 | Actual lease break before held ACK | Veto at detection, no second resume. Compare actual rights/resumes, accounted returns and unknown suffix. | §D loss / §E loss, consume, resume, result |
| L08 | Actual lease break after durable consume before resume | Veto at detection, no second resume. Compare actual rights/resumes, accounted returns and unknown suffix. | §D loss / §E loss, consume, resume, result |
| L09 | Actual lease break after resume before result | Veto at detection, no second resume. Compare actual rights/resumes, accounted returns and unknown suffix. | §D loss / §E loss, consume, resume, result |
| L10 | Tracer loss before held ACK | Veto at detection, no second resume. Compare actual rights/resumes, accounted returns and unknown suffix. | §D loss / §E loss, consume, resume, result |
| L11 | Tracer loss after durable consume before resume | Veto at detection, no second resume. Compare actual rights/resumes, accounted returns and unknown suffix. | §D loss / §E loss, consume, resume, result |
| L12 | Tracer loss after resume before result | Veto at detection, no second resume. Compare actual rights/resumes, accounted returns and unknown suffix. | §D loss / §E loss, consume, resume, result |
| B01 | Unexpected rights | Refuse at ancillary admission. | §G message ancillary |
| B02 | Malformed/truncated control (`request/006-wrong-version.json`, `genesis/002-wrong-version.json`, `success/002-wrong-version.json`) | Refuse at packet decode. | §C request |
| B03 | Wrong per-message birth | Refuse at per-message comparison. | §G message birth |
| B04 | Stale prefork peer | Refuse at fresh peer authentication. | §G peer |
| B05 | Leaked private sentinel/descriptor | Refuse at inventory comparison. | §A launch / §E held metadata |
| B06 | Torn barrier | Refuse at EOF/closure. | §H barrier receive |
| B07 | Over-cap barrier | Refuse at size check. | §H barrier length |
| B08 | Positive short barrier write | Refuse at writer return. | §H barrier write |
| B09 | Trapped wait misclassified as terminal | Refuse at terminal inspection. | §E exit terminal inspection |
| B10 | Duplicate adoption of reaped birth | Refuse at adoption reconciliation. | §E exit / design §12 A-3 |
| LV01-01 | Wrong root/ID | Refuse verified row at existing-only reopen and independent effect comparison. | §D verify-store / §E seal |
| LV01-02 | Wrong profile | Refuse verified row at existing-only reopen and independent effect comparison. | §D verify-store / §E seal |
| LV01-03 | Symlink substitution | Refuse verified row at existing-only reopen and independent effect comparison. | §D verify-store / §E seal |
| LV01-04 | Old/partial store | Refuse verified row at existing-only reopen and independent effect comparison. | §D verify-store / §E seal |
| LV01-05 | Committed issuance with lost credential output | Refuse verified row at existing-only reopen and independent effect comparison. Preserve committed issuance as partial. | §D verify-store / §E seal |
| LV02-01 | Wrong base | Refuse verified row at existing-only reopen and independent effect comparison. | §D seal-admission / §E seal |
| LV02-02 | Changed check | Refuse verified row at existing-only reopen and independent effect comparison. | §D seal-admission / §E seal |
| LV02-03 | Disallowed path | Refuse verified row at existing-only reopen and independent effect comparison. | §D seal-admission / §E seal |
| LV02-04 | Changed pack/lens | Refuse verified row at existing-only reopen and independent effect comparison. | §D seal-admission / §E seal |
| LV02-05 | Changed first acknowledged delivery | Refuse verified row at existing-only reopen and independent effect comparison. | §D seal-admission / §E seal |
| A01 | Unregistered argv | Refuse at launch before advancing. | §A launch |
| A02 | Non-allowlisted environment | Refuse at launch before advancing. | §A launch |
| A03 | Image digest mismatch | Refuse at launch before advancing. | §A launch |
| A04 | Inherited terminal fd | Refuse at launch before advancing. | §A launch |
| A05 | Private material staged before reader creation | Refuse at launch before advancing. | §A launch |
| A06 | Predicted reader birth | Refuse at reader-registration before advancing. | §A reader-registration |
| A07 | Backfilled helper birth | Refuse at helper-registration before advancing. | §A helper-registration |
| A08 | Parked helper lacks matching interrupt stop | Refuse at permit before advancing. | §A permit |
| A09 | Second helper requested | Refuse at create before advancing. | §A create |
| A10 | Restart after reader loss | Refuse at restart before advancing. | §A restart |
| A11 | Reader re-exec after checkpoint | Refuse at exec before advancing. | §A exec |
| S01 | Path outside pinned root | Refuse at select before advancing. | §G select |
| S02 | Root mode other than 0700 | Refuse at select before advancing. | §G select |
| S03 | Campaign path selected | Refuse at select before advancing. | §G select |
| S04 | Abstract name | Refuse at select before advancing. | §G select |
| S05 | Socket mode other than 0600 | Refuse at inode before advancing. | §G inode |
| S06 | SO_PASSCRED absent at first receive | Refuse at peer before advancing. | §G peer |
| S07 | Later packet lacks SCM_CREDENTIALS | Refuse at message before advancing. | §G message |
| S08 | Fresh peer disagrees with registered birth | Refuse at peer before advancing. | §G peer |
| S09 | IP transport | Refuse at select before advancing. | §G select |
| S10 | Network namespace setup | Refuse at select before advancing. | §G select |
| S11 | Campaign start requested | Refuse at select before advancing. | §G select |
| S12 | Descriptor open at pre-exit check | Refuse at teardown before successful exit. | §G teardown |
| S13 | Pathname present after closure | Refuse at teardown before successful exit. | §G teardown |

## §J P:69–77 conformance

| Protocol line | Requirement | Specification |
|---|---|---|
| P:69 | Isolated self-contained executable, absolute explicit test sibling, pinned interpreter/script, sealed fd 6 only at designated exec, independently known selector and context | §A, §C. Versioned context extension below. The pure module has no live entry point, cwd import, or sys.path change. |
| P:70 | Blank separator | No normative requirement. |
| P:71 | Fresh post-birth mutually checked seqpacket peer and every message, exact request/reply, ordered public predecessor digests, single consumption, closed failure, no default authority | §B–D, §G. Exact top-level keys and digest-only wire slots; explicit absent packet state via independent B resolution. Local disarm on loss. |
| P:72 | Blank separator | No normative requirement. |
| P:73 | Pinned observer CLI, one named row interval/nonce, one persistent reader, four actions, exact fresh LF/proof and exit | §A, §D–F. Only LV01/02 are covered here. |
| P:74 | Blank separator | No normative requirement. |
| P:75 | Reader checkpoint, source chains, per-index/batch observations, independent named evidence at the producing boundary, no original input credential reads | §B, §D–F. Both rows require A_E/<ID>/{commands.jsonl,events.jsonl,verdict.json} and E/batch/totals.jsonl. Seal LV01/store.json and LV02/{admission,task.canonical,input-pins,image,sealed-inputs,build,render,broker-inputs}.json before proposal. Later-row files remain at their own gates. |
| P:76 | Blank separator | No normative requirement. |
| P:77 | Exact compact private stop ACK without LF, typed identity and phase, current single stopped tuple and cursor, durable one-use consumption before resume | §D/E/G. The held proof resolves all versioned extensions without widening the ACK. The later separate body-alias channel has no preparation route or SCM_RIGHTS exception here. |

### Proposed departures

P:69's eleven-key v1 context gains explicit allocation and B reference in the separately versioned preparation context to meet C:34 and design §4. This is the only proposed field-set extension to P:69–77. It requires approval before round D. P:71 and P:77 retain their exact shapes by resolving the full immutable binding at both endpoints. Following review MUST-1, which withdrew the earlier draft’s version-2 value, `schema_version` remains integer 1 on every preparation document, journal envelope and packet per P:21, and routing preparation actions to the separately versioned live checks of design §11 satisfies the v1 decoders’ exact key checks through a distinct code path.

## §K Not in this round

- **Round C** adds native reader/supervisor sources, any approved launch stub, closed fd/syscall projections and static structural frame maxima.
- **Round D** wires reviewed types and refusal paths into observe.py, custody.py and lane.py at their normal entry points.
- **Round E** adds integration verification code, retained v1 byte checks and independently accepted versioned pins. Native or timed qualification requires its own later authorization.

Round B's byte vectors use synthetic public originals only. Numbered specimens carry a message or raw wire; derived negatives replace one named field of a positive base. Transition vectors name the positive replay cut and the altered original, slot or timing input. @future, @used and @bytes denote the exact later synthetic proposal hash, consumed LV01 nonce and changed synthetic original defined in the tests. Bootstrap and facility vectors replace the specified independently registered fixture inventory field. These are parser/state comparisons. C:219 PASS at a physical cut requires its own separately witnessed run.
