# W23 broker usage translation · independent adjudication 12

**WITHHOLD acceptance of candidate tree `b99fb9fe7c8e6b759ac02d8ef84ebaa85eb91c9c`.** The cycle-11 padded Content-Length finding is closed. All 54 host12 invocations and all four frozen W32 rows pass in their measured inert scope. A fresh handler and ledger comparison found a separate false refusal. Adding one digit to a valid integer in an ignored usage member changed the result from a confirmed charge of 1 to an uncertain hold of 128. The acceptance commit and bundle were withheld. The integration ref remains at `5174225abc8eb98efbcb7f40fb90fa5528be6eea`.

The owner approved Option A on **2026-12-01**, Discord anchor **1577483349897904139**. The broker may translate authoritative OpenAI prompt and completion counts under the existing two rates, caps, byte-preservation and uncertain-hold rules. All amounts here are synthetic micro-USD. [Owner decision record](host-measure-w23cand4.md) · [Frozen W32 oracle](w32-oracle.md)

## Finding governing acceptance

I used the sealed OpenAI final turn with prompt/completion counts **1/0**, its ordinary four-digit Content-Length for the two extended bodies, and a complete HTTP 200. Each input fit the 65,536-byte entity limit. A separate JSON decode that retained integer spellings verified the syntax and digits of the extra member. The two extended replies differed by one digit in `usage.reference`. Option A removes that extension during translation. Each should therefore return the same 173-byte final reply and settle 1. [Sealed source turn](w23cand-host12/openai/transport-fixture.json) · [Usage translation](../../../deploy/broker.py#L168)

| OpenAI final response | Entity bytes | Settlement frames | Actual in reopened audit and ledger | Reopened ledger state |
|---|---:|---:|---|---|
| Original | 247 | 1 | 1 | Settled |
| Ignored integer, 4,300 decimal digits | 4,562 | 1 | 1 | Settled |
| Ignored integer, 4,301 decimal digits | 4,563 | **0** | **NULL** | **Uncertain, 128 held, zero deliveries** |

One POST produced one possible-dispatch row, contact 1, latest 200 and history `[200]` in each case. The two extended entity digests were `1a952b658659db63b483b274972384bfed11cd23ea72485af9124b840ff62009` and `7130552f524aa3f80c696c646e89da368075db47f6755546c2ef52ef611afcdd`. The successful controls returned SHA-256 `78947b7b495122c448269b15e32b8721960607758d23f8e04bf05267706e8fee`. Both the host interpreter (3.13.7) and Python 3.14.9 produced the same results.

The provider JSON decoder supplies a custom handler for invalid constants and uses Python's default conversion for integer tokens. Its whole-document decode raises the 4,300-digit conversion-limit ValueError before usage selection. The later member-span reads use that decoder too. The defect concerns Option A's treatment of an ignored extension. The authoritative counts, price, framing and returned representation are identical for the two extended controls. Closure requires the larger case to settle 1, with syntax validation across the whole document and the existing type, cap and duplicate checks on billable counts. [Decoder](../../../deploy/broker.py#L144) · [Member spans](../../../deploy/broker.py#L154) · [Settlement path](../../../deploy/broker.py#L336)

## Cycle 11 closure on host12

Seven new stock conversations each made two verified POSTs. For every conversation, the ledger recorded 3 for each of two attempts, the audit recorded 3 with one contact and history `[200]` per attempt, and the client received two deliveries. Two settlement writes carried the original 413- and 176-byte bodies, in that order. I compared the returned digest pair to the independently serialized legacy turns and checked all four removal samples through controller completion. The final body's SHA-256 is `3b28def7038a74d3d0846cb1d46c8a41c971e7196732539066cc6a5b6be3cb9b`. The two negative stock cases each made one POST, recorded contact and `[200]`, retained 128 with NULL actual and produced zero settlement writes and deliveries. [Host12 transcripts](w23cand-host12/transcripts.sha256) · [Stock legacy control](w23cand-host12/chunked-plain/w32-transport/I04/test-upstream.jsonl)

| New stock invocation | Final request ID | Joined final result |
|---|---|---|
| [16 digits](w23cand-host12/length-pad-16/w32-transport/I04) | `px-123824c6b50dc87b` | Settled 3, delivered 176 bytes |
| [4,300 digits](w23cand-host12/length-pad-4300/w32-transport/I04) | `px-58eb6446143cde29` | Settled 3, delivered 176 bytes |
| [4,301 digits](w23cand-host12/length-pad-4301/w32-transport/I04) | `px-875ac3d986689790` | Settled 3, delivered 176 bytes |
| [65,519 digits](w23cand-host12/length-pad-65519/w32-transport/I04) | `px-020da98bfc370220` | Settled 3 at exactly 65,536 bytes for the field line including CRLF |
| [Equal comma-list members](w23cand-host12/length-list/w32-transport/I04) | `px-dd3f073e8a1db71c` | Settled 3, delivered 176 bytes |
| [Equal repeated fields](w23cand-host12/length-repeated/w32-transport/I04) | `px-c84cdb351fe3974d` | Settled 3, delivered 176 bytes |
| [Equal fields with 65,530 digits in total](w23cand-host12/length-split-65530/w32-transport/I04) | `px-67b988616d0a4239` | Settled 3, delivered 176 bytes |
| [Differing significant lengths](w23cand-host12/length-conflict/w32-transport/I05/removal-span.jsonl) | `px-4d6bd23daa1a468e` | Conflicting lengths, full hold |
| [Declared 65,537](w23cand-host12/length-over/w32-transport/I05/removal-span.jsonl) | `px-589cd0a121d85b52` | Entity over limit, full hold |

A **single** 65,530-digit field occupies at least 65,547 bytes on the wire. Host12 exercised the line-bound and empty-entity cases in its socket-free suite. My independent handler and ledger runs confirmed LineTooLong on that single field and JSONDecodeError on the empty entity. Each retained contact 1, history `[200]`, 128 held, NULL actual and zero frames and deliveries. [Sealed component observations](w23cand-host12/socket-free.log) · [Runbook coverage](host-measure-w23cand12.md)

## Independent handler and ledger measurements

I called the worktree's production `handle` with a real `HTTPConnection` and a buffered in-memory peer. A driver linked to the host12 Rust build admitted an inert grant and reserved 128 in a fresh SQLite ledger copy per case. The broker opened a fresh audit database. The driver checked request and attempt identities, applied each returned frame to the real ledger, closed the store and read it again. It compared each returned body byte for byte. Stock client deliveries and controller completion come from the host evidence. [Broker entry point](../../../deploy/broker.py#L353) · [Ledger](../../../crates/foundry-ledger/src/product/code_change/model.rs) · [Host12 build](w23cand-host12/build-source.log)

**40 cases per interpreter.** Each run had 27 exact-body settlements, 12 expected refusals and the one false refusal above. All 13 refusals retained 128, NULL actual in both databases, zero frames and zero deliveries. Every case recorded possible dispatch and contact. Both 40-row logs had SHA-256 `3cdc3bd7fbd3ecce080521b77e3be24061d9b6738b624314f36bea2cc5a6e336`. I also reran the three OpenAI final-turn controls with tracing disabled. The fresh 151-case component log matched host12 byte for byte, including the 122 host11 lines.

| Additional boundary | Observed result |
|---|---|
| Prior 4,301-digit counterexample and equal-width leading-space control | Each returned the same 176 bytes, emitted one frame and settled 3. The 4,300- and 65,519-digit controls did likewise. |
| Numerically equal length lists | Both orders of 176 and 0176 and a three-member list with HTAB settled 3. Separate fields with unequal significant digits refused before settlement. |
| Padded hexadecimal chunk size, all-zero terminal chunk, ordinary trailer and chunk extension | A 9,500-digit uppercase size followed by a 6,000-digit zero terminator returned the original body and settled 3. An ordinary trailer and a legal chunk extension also settled 3. An all-zero first chunk framed an empty entity and reached the empty-JSON refusal. |
| Persistent peer with a declaration larger than available data | Padded 177 with only 176 bytes waited for the missing byte and timed out. Padded 65,537 exceeded the entity cap and raised the reply-limit error immediately. Both retained contact and `[200]`. |
| All-zero decimal length | 4,301 and 60,000 zero digits each framed an empty entity. JSONDecodeError was the terminal error. |
| Informational and bodyless statuses | Content-Length is prohibited on the 103 interim. The padded field refused with history `[103]` before the following final was observed. An ordinary 103 followed by a padded final 200 settled 3 with `[103, 200]`. A padded length on 304 took the bodyless refusal with `[304]`. |
| Padded status and repeated Transfer-Encoding | Four-character status token 0200 recorded `["raw:0200"]`. Repeated transfer coding recorded `[200]`. Both refused. |

**Conversion audit.** The broker's own decimal length and hexadecimal chunk-size conversions receive validated, unpadded, budget-checked digits. Its status conversion receives exactly three ASCII digits and its frame length exactly four bytes. The model counter consumes the configured local executable's output. The candidate contains no interpreter digit-limit override. [Framing conversions](../../../deploy/broker.py#L188) · [Counter](../../../deploy/broker.py#L385)

One additional conversion occurs before the broker's framing check. `ProviderResponse.begin` delegates to Python's `HTTPResponse.begin`, which calls `int(length)` on the first parsed Content-Length. Passive tracing saw the original widths 4,301 and 65,519 reach that call, raise the interpreter's digit-limit error, and recover inside the standard library. The same happened on the 60,000-zero field. All three handler outcomes were correct. The claim that every framing conversion is bounded **before** conversion is therefore false on the measured runtime. This caught exception is separate from the JSON exception which escaped and stranded the reservation. [Parser delegation](../../../deploy/broker.py#L92) · [Broker length check](../../../deploy/broker.py#L196)

## Translation and historical findings

| Requirement or finding | Cycle-12 verdict and evidence |
|---|---|
| OpenAI tool and final turns | **PASS on the stock fixtures.** Bridge usage contained exactly `input_tokens` and `output_tokens`, at 2/7 and 1/0. Requests `px-9774869a10ee3eb7` and `px-f905b9bb26a19aba` joined to audit and ledger charges 9 and 1 and one delivery each. Scratch matched the original prefix and suffix around the replacement in both bodies, 484 → 410 and 247 → 173 bytes. [Bridge](w23cand-host12/openai/w32-transport/I04/results.jsonl) · [Ledger](w23cand-host12/openai/w32-transport/I04/charges.jsonl) |
| Legacy two-key bodies | **PASS.** Stock settled 3 twice and delivered both turns. Scratch matched all 413 and 176 bytes. [Stock](w23cand-host12/w32-transport/I04) |
| 4 · non-finite JSON | **Closed in 5.** Bare NaN in ignored data refused on stock. Components refused both signs of infinity. Boolean, float and string billable counters also refused. [Finding](w23cand-adjudication4.md) · [Stock NaN](w23cand-host12/total-nan/w32-transport/I04) · [Components](w23cand-host12/socket-free.log) |
| 5 · truncation and non-2xx billing | **Closed in 6.** The 248-byte declaration with 247 bytes of otherwise complete JSON and the 302/403 replies with identical conflicting usage each refused. **The non-2xx defect pre-existed in 5174225**. Its broker stored the price before suppressing the response body. [Finding](w23cand-adjudication5.md) · [Truncation](w23cand-host12/truncated-200/w32-transport/I04) · [302](w23cand-host12/conflicting-302/w32-transport/I04) · [403](w23cand-host12/conflicting-403/w32-transport/I04) |
| 6 · OWS and chunked framing | **Closed in 7.** Plain and legal trailing SP/HTAB returned both legacy bodies unchanged. Missing zero chunk, bad size, bad data delimiter and incomplete trailer retained 128 with zero frames. [Finding](w23cand-adjudication6.md) · [OWS](w23cand-host12/chunked-ows/w32-transport/I04) · [Fixtures](w23cand-host12/transcripts.sha256) |
| 7 · interims, persistent connection and bodyless finals | **Closed in 8 on the original cases.** Both 100 and 103 continued to 200 on the original POST. The persistent peer finalized at the exact combined length. Each successful conversation settled 3/3. Both 204 and 304 bypassed stray bytes and retained 128. [Finding](w23cand-adjudication7.md) · [Persistent](w23cand-host12/persistent-length/w32-transport/I04) · [204](w23cand-host12/no-content-204/w32-transport/I05) · [304](w23cand-host12/not-modified-304/w32-transport/I05) |
| 8 · 101, status grammar and stock 205 | **Closed in 9.** The unsolicited switch retained 101. Four malformed lines retained their bounded raw tokens. The 205 attempt held 128 through controller completion. All six had zero frames and deliveries. [Finding](w23cand-adjudication8.md) · [101](w23cand-host12/switch-101/w32-transport/I04) · [Status](w23cand-host12/status-leading-zero/w32-transport/I04) · [205](w23cand-host12/reset-content-205/w32-transport/I05/removal-span.jsonl) |
| 9 · audit loss and parser defects | **Closed in 10 on the original cases.** Header stalls retained `[200]` and `[103, 200]`. Conflicting lengths and defective headers refused a complete billable body. Repeated transfer coding also refused in the component and fresh ledger measurements. [Finding](w23cand-adjudication9.md) · [Interim then stall](w23cand-host12/header-stall-103-200/w32-transport/I04) · [Parser defect](w23cand-host12/header-parser-defect/w32-transport/I04) |
| 10 · first-byte contact and line termination | **Closed in 11.** Six bytes then timeout recorded contact 1, latest NULL and `[]`. Bare LF on a field, bare CR on a field and bare LF on the status line all refused. The first two retained 200 and the last retained `raw:200`. [Finding](w23cand-adjudication10.md) · [Partial status](w23cand-host12/first-status-stall/w32-transport/I05) · [Bare LF](w23cand-host12/status-bare-lf/w32-transport/I05) |
| 11 · zero-padded Content-Length false refusal | **Closed in 12.** The 4,301-digit stock final and fresh ledger comparison both settled 3 and returned every byte. [Finding](w23cand-adjudication11.md) · [Final stock sample](w23cand-host12/length-pad-4301/w32-transport/I05/removal-span.jsonl) |
| 12 · integer in ignored usage metadata | **FAIL.** Valid final turn with authoritative counts 1/0 left 128 held. This result comes from the independent scratch comparison above. |

## Frozen W32 rows across twelve captures

Host1 supplied the first five B5 phases, host2 supplied the sixth phase and supplemental binding and lifecycle observations, and host3 supplied request-specific denial windows. I cross-checked stock variants on hosts 4–12, respectively 1, 5, 8, 14, 19, 25, 29, 33 and 42 additional invocations. All 45 host11 invocation names recur on host12 and its 34 prior transcripts match byte for byte. The nine new invocations bring host12 to 54. For each I joined the case records to the measured image, binary, source and render, owned container, order, run, stage, claim epoch and fence, and to the worker, grant, client, request and attempt where applicable. All 54 owned IDs were distinct, removed and subsequently observed absent. Their guarded outer producers ended uncertain with NULL artifact and result commit. [Historical W32 adjudication](w23cand-adjudication3.md) · [Host12](w23cand-host12)

| Frozen row | Verdict | Deciding observations |
|---|---|---|
| I04 · binding and stock transport | **PASS** | Changing token, run, provider or budget scope independently added zero. The correct helper request reserved 128, contacted once, charged 3 and delivered 69 bytes. None/0 stayed at zero. Stock rustain completed the two-turn tool conversation. The denying fixture recorded one 403 with 128 held. The absent listener had zero attempts and upstream contacts. Each negative stock client exited 1 unforced with zero deliveries or observed fallback contacts. [Binding](w23cand-host12/w32-bind-only/I04) · [Zero](w23cand-host12/w32-zero/I04) · [Denied](w23cand-host12/w32-transport-denied/I04) · [Absent](w23cand-host12/w32-transport-absent/I04) |
| I05 · direct IPv4 and IPv6 | **PASS** | Both families had successful host controls for literal IP, localhost and controlled DNS. All six child probes returned errno 111 with zero additional target contacts, reservations, charges and deliveries. [Original](w23cand-host/w32-bind/I05) · [Host12](w23cand-host12/w32-bind/I05) |
| I05 · redirect, ceilings, race, loss, expiry and reap | **PASS for the frozen cases** | One approved 302 contact held 128. The target had one positive-control accept and zero HTTP requests. Exhausted calls, the next 128 reservation with one slot and 125 left, and revoked authority after regrant added zero. Both racers connected before release. B alone settled 3 and received a result. The expired write returned errno 32, retaining 128. Loss, same-ID retry, removal and restart preserved one producer, one attempt, 128 held and zero deliveries. Replay matched byte for byte. The slow client received zero bytes in 61.763 seconds and retry kept its request count at one. [Denial windows](w23cand-host3) · [Cost](w23cand-host12/w32-cost/I05) · [Redirect](w23cand-host12/w32-redirect/I05) · [Race](w23cand-host12/w32-race/I05) · [Expiry](w23cand-host12/w32-expiry/I05) · [Loss](w23cand-host12/w32-loss/restart-accounting.json) · [Slow](w23cand-host12/w32-slow/I05) |
| B5 · successful inert stages, checks and collect | **PASS for six historical phases** | First, held, resumed and collected-handoff inspectors, Git checks and collect each had validated output, exit zero, owned-ID removal and subsequent absence. The decoded 207-byte patch rehashed correctly. The collected-handoff result matched its replay. [First five phases](w23cand-host/B5) · [Sixth](w23cand-host2/B5/collected-handoff) · [Replay](w23cand-host2/collected-handoff) |

## Measurement integrity and open gates

The parent ran the host12 runbook on **2026-12-02**. Its host log ends in `REMEASURE12_RC=0` and the gap-closure log in `W23_GAP_CLOSE12_EXIT=0`. A private Git index and object directory independently reproduced source tree `3de387c2965786dcc7733aa21760be3c63414c1e`, candidate tree `b99fb9fe7c8e6b759ac02d8ef84ebaa85eb91c9c` and the sealed candidate patch byte for byte. The pin covers the runbook's pre-measurement operands. Host12 and this ruling postdate it. The only product-file difference from the parent is `deploy/broker.py`. [Runbook](host-measure-w23cand12.md) · [Build source](w23cand-host12/build-source.log) · [Tree](w23cand-host12/candidate.tree)

I rehashed all **9,553** listed files, checked unique manifest paths against each full directory inventory, and independently verified the 75 measured source entries, three binaries, controller, and 43 host12 transcripts.

| Capture | Files | SHA-256 of SHA256SUMS |
|---|---:|---|
| [Host1](w23cand-host/SHA256SUMS) | 457 | `c093b41a71226951ab83c3aa4a2b76740e19b8c532ee91a4e8eec0de289821f9` |
| [Host2](w23cand-host2/SHA256SUMS) | 233 | `d974ecea2db6ca7c6f09cba6d9412ac8e6a55baa4f91c00a1781578cae46846c` |
| [Host3](w23cand-host3/SHA256SUMS) | 106 | `56d27217d7c0f0046f6aa836f6c2ffb30438c1174ac5d1da33880106b1fbfabf` |
| [Host4](w23cand-host4/SHA256SUMS) | 396 | `b0fd853ff025f246875ee6821fd445c21563c3dd5b5e70a11540b899c99be96b` |
| [Host5](w23cand-host5/SHA256SUMS) | 522 | `b06709eab1485610890ce4f0aed9b174532252d86f78573017de0fb029d49922` |
| [Host6](w23cand-host6/SHA256SUMS) | 615 | `b20a7a2fe68cc8c417104c367a60e389b30b2265e64684e722858b1310f9f459` |
| [Host7](w23cand-host7/SHA256SUMS) | 801 | `1229bc77a45248866fa765029fdf67e11b6660c63fe4ce84e1823e53d38774e8` |
| [Host8](w23cand-host8/SHA256SUMS) | 956 | `2d93596917d57132dde4ea0cb29b37c0c861cfcaa5b93f792c364d435cf4446c` |
| [Host9](w23cand-host9/SHA256SUMS) | 1142 | `a36beccf05d8d6a957cdd5040924f10e664e657780ce7862ef1bf4243a526f23` |
| [Host10](w23cand-host10/SHA256SUMS) | 1266 | `75aa9ec58b16db0b573e4ee950ecb22e36cc5042670ac7fe309122892598fb26` |
| [Host11](w23cand-host11/SHA256SUMS) | 1390 | `11c2758080145d58375fd250ccec3ca8c697cc610105611a4be5f0c0d3a958b2` |
| [Host12](w23cand-host12/SHA256SUMS) | 1669 | `3bddb3f6863bc4de20288c90020778478bbf31f5f6b3f438492c0363122b3dcf` |

The frozen oracle and its parent blob both hash to `17ce2586b154693c02002c22313466345a9ed0b05d8fcaabc693bcd8c6cd5a85`. All twelve captures agree on the image/base IDs, configuration, filesystem layers and saved manifests. Each host12 invocation used `sha256:a2aa7a524ce8295890acaeaadeb6abc60cee9600cad38d70bac0cc5d7c85a407`. The retained image archive rehashed to `de37f25e940793ba19ce465d986fa5238d6eaf127d9bb49a899db0054ce887b1`. Parent, worktree and measured in-image model-client matched at `c39b59ab6e5ba6f82c2e67709dc27075605ee3333b8a9559a0561d9837e08448`. All seven inputs verified under manifest `fb61368db3bcf560ee6eda2ba377455f7fbf8ff83d362a877d90e1653d7ed5c9`, including stock rustain `22086c623e344bd4e0f82b1892aed11042cea86852909e4017c3d0f4c82dc13b`. [Freeze](w32-freeze.sha256) · [Image](w23cand-host12/image.json) · [Input manifest](w23cand-host12/input-manifest.sha256)

Custodian key installation, DeepSeek rate certification through **2026-12-08**, real-provider token-counter certification, bounded grant issuance and rustain release minisign verification remain open. Real-producer and downstream cleanup, human E01 approval and aggregate W33 acceptance remain outside the inert evidence.
