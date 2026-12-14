# B4 W3 decision attachment · prepared, not sendable until W3 entry is evidenced · 2026-12-15

Prepared for the single W3 owner round trip. W2's record is `w2-completion.md`. **W3 entry is blocked** (`.hermes/plans/b4-execution-plan.md:57`): the fresh target and task receipt are unfixed, the grant/counter/price certification and exposure math are incomplete, custodian setup is prepared offline only, socket availability and the owned listener start are unconfirmed, and the independent acceptance of the W2 completion record itself is still open. Nothing here is sent until those are evidenced. This attachment proposes **no amount** and confers **no spend authority**. Every money cell stays blank: the preparer supplies certified values in a dated proposal and the owner either expressly accepts those exact bytes or requires revised, recertified bytes (`docs/acceptance/b4/w1-contract.md:82`).

**How an owner reply works.** "recommendation" or "see values" is not a valid reply. The single prelaunch reply (A1) binds every owner field in `docs/acceptance/b4/w1-contract.md:82–105` and the non-money annex as one indivisible proposal: provider; served model and version; pure HTTPS origin; exact endpoint path and thinking setting; peak input and output rates; max input and output tokens per call; N; G; U; maximum distinct engine attempts; expiry and certificate/lease validity; max paid orders with the order/allocation/grant mapping; key-store selection; custodian identity, private arm and directory disposition; permitted disclosure; the **original task actor** (distinct from the actor who authenticates A1); the installation/database identities (`I/D_ID`); source/repository/first snapshot; order/lifecycle; task/base/pack/image/receipt; artifact permission; service/claim policy (`:102`); and the affirmative itself with actor, UTC and anchor (`:103`). W2 supplies none of these values. A1 is deferred until one dated, certified proposal and annex exists; the owner then expressly accepts it by digest with actor, UTC and anchor. A changed value requires re-certification and express acceptance of the new bytes (`:82`). Items D2–D7 are the non-money decisions and dependencies the packet will carry.

## Facts the decisions rest on

- Rates on the public card captured 2026-12-14T12:10:20Z: **1 µUSD per input token, 2 µUSD per output token** — integer ceilings of the peak cache-miss **input** tariff ($0.30 per 1M tokens) and the peak **output** tariff ($1.20 per 1M tokens) (`sources/pricing.txt:55–61`, `w2-2e-price-certificate.md:19–21,42–43`). Input rounding is 10/3 times the peak cache-miss input tariff (`:45`). The certificate **recommends** a window ending at the earlier of 2027-01-13T12:10:20Z or any change of the price page, with a re-capture at most seven days old at W3 entry (`:70`). These are recommendations: no expiry is adopted and forward price coverage is not established; coverage through the proposed expiry must be supplied.
- Exposure, as the contract defines it: per order, `H = max_input_tokens × 1 + max_output_tokens × 2`; N is the call count per order; G is the grant ceiling; U is the operator's monetary limit per order; `C = min(G, U)`; an order is admitted only if `N × H < C` (strict). For orders that share one ceiling the batch maximum is `M_orders × C`; for different named allocations the batch exposure is the sum of their individual effective ceilings, `Σ min(Gᵢ, Uᵢ)` over the named orders (`w2-2e-price-certificate.md:51–58`, `docs/acceptance/b4/w1-contract.md:119–121`).
- Historical reference only, not a proposal: the W23 two-turn grant had `max_input 100,000`, `max_output 8,192`, `H = 116,384`, `N × H = 232,768 < G = 250,000`; historical v4 supplies no U (`:65`). 4,976 and 5,083 µUSD are the totals of two distinct historical orders (run.4: 2,453 + 2,523; run.5 under a distinct grant: 2,483 + 2,600), each comprising two settlements (`:66`).
- Synthetic example only: caps 4 and 3 at rates 1 and 2 give `H = 10`, `N × H = 20 < 39`.
- The captured card maps `deepseek-flash` to DeepSeek-V4.1-Flash-1214 (mapping documented on the capture date; the tariff's effective date and the alias switch date are not established — `w2-2e-price-certificate.md:15`). The version W23 received is not established (LV13 caveat). Thinking mode is on by default. The frozen image bridge cannot round-trip `reasoning_content` (`w2-2e-usage-certificate.md:34`); the broker applies the `disable_thinking=true` override before serialization and counting (`:23`), and the override must be bound on both turns.
- W2 spent nothing: no provider contact, no payable grant, 21 of 21 acceptance rows `NOT-RUN`.

## D1 — W3 entry (status; no decision requested)

**Blocked.** Not yet evidenced: the fresh target and task receipt; complete grant/counter/price certification and exposure math (see D2); custodian setup beyond offline preparation — custody `service` requires an independently bound reader and `require_reader` refuses unconditionally (`w2-2e-attestation.md:41`); socket pathname availability and the ability to start the owned listener — creating the fixed listener directory if absent is a conditional root step and was not measured (`:43`); the joined live-lane rehearsal (`:17`); and the independent acceptance of the W2 completion record itself — its review chain is recorded in `w2-completion.md` section 6, and the R5 amendment verdict covers only the amended ledger and corrected example (`E/b4-w2-amendment-review-r5.log:4629–4631`). The parent records the gate BLOCKED until each is evidenced (`.hermes/plans/b4-execution-plan.md:57`).

## D2 — Counter blocker (`BLOCKS-ISSUANCE`)

Only synthetic executables ran under `qualify_counter`; the historical counter named in the design was never opened. Two equal runs on one probe establish repeatability for that executable and probe, not a conservative tokenizer bound and not an upper bound on what the provider bills for input (template overhead, tool schemas, continuations) (`w2-2d-report.md:46`, `w2-2e-usage-certificate.md:40`). The contract allows exactly two remedies:

- **a. Documented inequality** — a published model/tokenizer/template-bound inequality covering every admitted input, bound to the exact model/tokenizer/template and term; certify it; no spend.
- **b. Independent conservative counter** — qualify a counter outside the sealed broker with the same coverage.
- **c. Both** — select both permitted remedies.

Either remedy must cover every admitted input through the proposed expiry, with proof, version and executable pins and boundary/refusal cases for both turns (`w2-2e-usage-certificate.md:53`). Until one is demonstrated, LV03 and the W3 request to issue stay closed (`docs/design/b4-live-release-qualification.md:93`).

## D3 — Live witness blocker (`HELD-TRACK-L`)

Witness map (`w2-2e-attestation.md:25–37`, eleven points): four are implemented offline on owned components (possible_dispatch commit, confirmed contact, token counter and price, response amount); two are frozen and not exercised (settlement, durable delivery); five are held with no independent source (independent DB visibility before the first frame, accepted broker frame, provider POST, ACK, collection). A root-only directory action, a supervisor log or a post-run audit export cannot supply the missing observations.

- **a. Qualify a controlled observer** — start with the single bounded fixture measurement the held-track record names: can a named independent reader witness a disposable subject closing its read-only descriptor for a public fixture file, from subject birth through the held close, its return and subject exit, under existing permissions? (`w2-1c-b-candidate.md:5,60`). Access alone does not qualify the reader; no authorized source or no independently observed result means hold. Any further access grant (host/operator, independent source, protected storage, build pins, trusted clock) is identified before a complete observer is attempted (`:17`). *(Recommended first step; it needs the owner's authorization for that one measurement.)*
- **b. Keep L held and prepare independent Q evidence** — inventory public sealed image/OCI identities, the retained stock asset, original download and transfer records, signed-object availability, publisher fingerprint provenance and the authenticated verifier (`:18`). LV04–LV08 then stay unwitnessed and custody `service` keeps refusing.

## D4 — Two-turn request evidence (issuance prerequisite)

The offline vector establishes broker parsing and pricing for the supplied bytes only (assistant `content` absent, no `tools`, memory peer checks method and path only). The contract requires **zero compatibility probe calls** (`docs/design/b4-live-release-qualification.md:88,90`); no paid call is offered as an option. Certification inputs are the deployed parser bytes, the official schema, retained approved examples and nonbillable offline vectors (`:90–92`); the existing vector alone cannot establish endpoint acceptance (`w2-2e-usage-certificate.md:32–34,103`).

- **a. Version-bound evidence, zero calls** — bind `disable_thinking=true` on both turns and require version-bound evidence for the actual serialized body, the disabled-thinking mode and the `max_tokens` limit on each turn, as the broker serializes them (`w2-2e-usage-certificate.md:34,103`). Residual: service-side behaviour stays unobserved until the first paid turn. *(Recommended; the only permitted route.)*

Without it, issuance stays blocked.

## D5 — Contract clarification queued from W1 (one proposed insertion)

The candidate identifies **one** wording addition at C:34 (`w2-1c-b-candidate.md:34–47`). Its operative text (`:36`):

> Before the first LV01 subject runs, G4 binds the reader and custody supervisor to PM, index, root, boot, births and the initial journal cursor. Only G5's designated LV01/LV02 preparation operations may run with PD absent. For the C:32 G2-to-custody handoff of those operations, pass the checked, checkpointed index entry and existing non-authorizing operands with PD and allocation explicitly absent. For their G4 samples and acknowledgements, the packet state in C:188 and the common identity in C:199 record PM and the bound index with PD absent and no allocation. After the LV02 seal, custody and reader independently verify the original authenticated acceptance and append its PD and acceptance digest to that same uninterrupted binding before G3 arm. At the C:32 handoff for LV03 issue, require that authenticated PD and verify the claim and allocation are absent at entry; allocation is established only by the durable claim append. The checkpointed index or evidence directory never substitutes for an allocated ticket. Missing continuity closes admission.

Affected rows: LV01/LV02 preparation, LV03 binding and downstream reliance (`:47`). C:144/160 supply the separate fixture-rehearsal confinement requirements (`:62`).

- **Adopt by dated C:5 amendment** — express authority, old/new text, rationale, invalidated observations and affected rows; the dated independent C:5 review is an explicit condition before any dependent wiring (`:47,59`). *(Recommended before any dependent wiring.)*
- **Leave as a scope limitation** — the rehearsal then stays held.

## D6 — Owner cells (W2 proposes nothing; all blank)

| Cell | Meaning | Owner value |
|---|---|---|
| Provider | | ______ |
| Served model and version | | ______ |
| Pure HTTPS origin | | ______ |
| Exact endpoint path and thinking setting | | ______ |
| Peak input rate | integer µUSD per input token | ______ |
| Peak output rate | integer µUSD per output token | ______ |
| `max_input_tokens` / `max_output_tokens` | per-call caps | ______ |
| `max_calls` (N) | calls per order, 1 or 2 | ______ |
| `max_cost` (G) | grant ceiling, µUSD | ______ |
| `U` | operator order limit, µUSD | ______ |
| Maximum distinct engine attempts | | ______ |
| Expiry UTC and certificate/lease validity | | ______ |
| Max paid orders and order/allocation/grant mapping | | ______ |
| Key-store selection | path/name only | ______ |
| Custodian identity, private arm, directory disposition | | ______ |
| Permitted disclosure | | ______ |
| Original task actor | distinct from the actor authenticating A1 | ______ |
| Installation/database identities (`I/D_ID`) | | ______ |
| Source/repository/first snapshot | | ______ |
| Order/lifecycle | | ______ |
| Task/base/pack/image/receipt | | ______ |
| Artifact permission | | ______ |
| Service/claim policy | | ______ |

The full field list is `docs/acceptance/b4/w1-contract.md:82–105`. If a later proposal selects one call, the owner display at `docs/acceptance/b4/w1-contract.md:119` applies in full: “A one-call grant makes a second paid tool-result turn impossible. The first turn can incur a debit even if the exact TASK.md task never completes.”

## D7 — Track Q non-money annex (order settled)

Track L then Track Q is already authorized (A0, `.hermes/plans/b4-execution-plan.md:61`; Discord `1580236605610921985`). What the annex asks for (`w2-track-q-inventory.md:41–47`):

1. Confirmation of the publisher key or fingerprint for the owner's own release.
2. Approval of the verifier acquisition path, or a different verifier the owner names. The frozen procedure (`docs/acceptance/b4/w1-contract.md:115`; `runbook.md:253–259`): `apt-get download minisign` into a private empty `R/verifier/package` directory on the approved acquisition host, package name/version/architecture/size and SHA-256 matched to the Packages entry reached through the independently trusted distribution signature, then `dpkg-deb -x "$VERIFIED_DEB" "$R/verifier/tool"` with `MINISIGN=$R/verifier/tool/usr/bin/minisign`; separate exclusive 0600 byte copies of the authenticated package and verifier are retained in `A_E/DQ05`. No root install.
3. The original download record, if only the owner holds it.

Both rows are `NOT-RUN`. DQ04 compares the retained, staged, installed and image bytes and reports any gap in original acquisition custody separately from byte equality (`docs/acceptance/b4/w1-contract.md:377`; `runbook.md:261`); it depends on item 3 only for the custody edge. DQ05 (signature verification) depends on the publisher fingerprint (item 1) and an authenticated verifier (item 2) (`docs/acceptance/b4/w1-contract.md:381`).

## What the owner does not decide here

Any amount, any spend, any credential. Issuance itself happens only after D2, D3 and D4 are closed and the W3 entry conditions are evidenced. Contract-undefined operands are resolved each at its specified boundary; a missing binding is recorded as the literal `$UNDEFINED_IN_CONTRACT` and stops only the dependent step (`runbook.md:26`). The Q verifier package and signature filenames may stay unresolved and block only their dependent Q comparison (`w2-2b-report.md:61,65`); their availability and owner dependencies are carried in the non-money annex (`docs/acceptance/b4/w1-contract.md:105`).
