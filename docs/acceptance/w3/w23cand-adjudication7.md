# W23 broker usage translation · independent adjudication 7

**WITHHOLD acceptance of tree `0b13fd5c44600a8db6957cfb2f89aee869386fe2`.** All 26 host7 invocations met their case expectations. All four frozen W32 rows pass in their inert scope. The 176-byte whitespace control and all four adjudication-6 malformed chunk cases now produce the required accounting. Two independent, socket-free controls nevertheless retained 128 when the complete final reply should have settled for 3. Source inspection also found a path that selects chunk framing for a status that forbids a body. The commit and bundle gate remains closed.

The owner approved Option A on 2026-12-01, Discord anchor **1577483349897904139**. It authorizes translating authoritative OpenAI usage on successful replies under the existing caps, two rates, byte-preservation and uncertain-hold rules. All amounts below are synthetic micro-USD. [Transport contract](../../design/w23-rustain-transport.md) · [Accounting contract](../../design/w23-adapter-decision.md) · [Frozen oracle](w32-oracle.md)

## Findings that determine acceptance

| Case | Expected | Observed | Verdict |
|---|---|---|---|
| Complete final 200 after 103 Early Hints | Read the final chunked reply, return all 176 bytes and settle 3 | One POST. The broker audited contact at **103**, raised `ValueError` and emitted zero frames. The reopened ledger held 128, actual NULL, delivered 0. With interim 100 and the identical final 200, the handler returned the exact bytes and settled 3. | **FAIL · handler and ledger** |
| Identical combined Content-Length values on a persistent HTTP/1.1 connection | Under this broker's accepted identical-length policy, finish at byte 176 and settle 3 | One POST, audited 200. The reader requested more data after the complete body. The idle-peer timeout left actual NULL, zero frames, 128 held and zero deliveries. The same combined field and body settled 3 at EOF. A single length and two separate matching fields both settled 3 on the persistent stream. | **FAIL · handler and ledger** |
| Body framing for HTTP 204 No Content | The response ends at the end of its headers. There is no authoritative usage body to price. | The broker selects its raw chunk reader from the transfer-coding field before considering status. That reader bypasses the HTTP library's zero-length decision. The subsequent generic 2xx check permits pricing. This is a source finding. A 204 ledger release was not measured. | **FAIL · source inspection** |

A 103 is an informational response in the same exchange. The final response in the probe was an ordinary 200 with two complete chunks and an empty trailer section. The production interpreter's `HTTPResponse.begin` advances past 100, then returns the first other status. The broker consumes that one response and applies its terminal non-2xx rule. Correct handling needs to reach the final status on the existing POST. Final 302 and 403 still require unconditional refusal. See RFC 9110 §15.2 and RFC 8297 §2. [Broker exchange](../../../deploy/broker.py#L171)

For combined lengths, the fixture used the single field `Content-Length: 176, 176`. RFC 9112 §6.3 allows identical decimal values to resolve to one length. The broker explicitly accepts that form, validates both numbers and computes 176, but asks `HTTPResponse.read` for 65,537 bytes. On Python 3.13.7 the HTTP library treats the combined value as an unknown length and does not clip that read to 176. The persistent control used a real buffered reader over an in-memory raw stream. It supplied every response byte and signalled a timeout only upon a further underlying read. The failing case made exactly one such read. The single-length and separate-field controls made zero. The probe models an idle open peer without a socket or a wall-clock delay. [Broker length handling](../../../deploy/broker.py#L123) · [Existing identical-length controls](w23cand/broker_usage_check.py)

RFC 9112 §6.3 gives no-body status semantics precedence over framing fields. In particular, a 204 cannot carry a message body or trailer section. The broker's status check needs to establish that a final response can carry authoritative usage before its raw chunk reader supplies bytes to pricing. The listener can apply a matching settlement frame before delivery, which makes this an accounting issue even when delivery fails. [Framing selection](../../../deploy/broker.py#L108) · [Pricing](../../../deploy/broker.py#L181) · [Listener settlement](../../../crates/foundry/src/isolation/listener.rs#L238)

## Independent handler and ledger observations

I reran the **74-case** component suite under the broker's `/usr/bin/python3` (3.13.7). Its output matched the sealed host7 log byte-for-byte. Separately, I drove **33 cases** through the worktree's production `handle` with `http.client.HTTPResponse` and a fresh SQLite audit per case. A scratch driver linked the host7-built Rust ledger, copied an admitted inert grant into a fresh SQLite database, reserved 128 and passed the real attempt and request IDs to the handler. It settled only a matching frame and reopened each database to read the result. **17 settled as expected, 14 correctly retained 128, and two valid controls incorrectly retained 128.** Scratch delivery stayed zero by construction. The stock host captures below establish actual delivery. [Component suite](w23cand/broker_usage_check.py) · [Sealed output](w23cand-host7/socket-free.log) · [Production ledger](../../../crates/foundry-ledger/src/product/code_change/model.rs)

| Independent cases | Count | Outcome |
|---|---:|---|
| Legacy and OpenAI tool and final turns | 4 | Exact byte comparisons passed. Legacy 3/3, OpenAI 9/1. Stock bridge decoder accepted all four returned bodies. |
| Both turns of sealed plain and trailing-SP/HTAB chunked controls | 4 | Each returned the original bytes, emitted one frame and settled 3. |
| Four sealed malformed chunk streams, truncated 200, conflicting 302/403, NaN, Boolean, float and string counts | 11 | One POST and one contacted response per case, audit and ledger actual NULL, zero frames, full 128 held. |
| Leading OWS, uppercase coding, mixed case with repeated OWS, extensions with two trailer fields, padded zero-prefixed decimal length | 5 | Each returned the 176-byte body unchanged and settled 3 on a persistent stream. |
| Space between sign and digits, HTAB between digits, simultaneous transfer coding and length | 3 | Each raised before settlement, with one contact, NULL actual, zero frames and 128 held. |
| Single and separately repeated length on persistent stream, identical combined lengths at EOF, interim 100 before chunked 200 | 4 | Each returned the same body and settled 3. |
| Combined length on persistent stream and interim 103 before chunked 200 | 2 | Both false refusals in the findings table. |

## Host7 translation, framing and refusals

I joined the actual I04 listener, endpoint, ledger and results records to each invocation's render, source manifest, image, owned container, run, order, stage, epoch, fence and applicable grant. I checked distinct attempt and request IDs, stock and bridge PIDs, per-ID counts, before/after accounting, exact-ID removal and the controller-finished sample. All 26 owned container IDs were distinct. All outer guarded producers ended uncertain with NULL result commit and artifact. [Host7 capture](w23cand-host7) · [Host7 runbook](host-measure-w23cand7.md)

| Successful stock case | Provider → returned bytes, tool / final | Durable charge and delivery |
|---|---|---|
| Legacy | 413 → 413 / 176 → 176 | 3 and 3, one delivery each. The independent handler returned both bodies byte-for-byte. [Host I04](w23cand-host7/w32-transport/I04) |
| OpenAI | 484 → 410 / 247 → 173 | 9 and 1, one delivery each, zero residual hold. Two verified-peer POSTs completed the tool continuation and matched the final text. [Host I04](w23cand-host7/openai/w32-transport/I04) |
| Plain chunked | 413 → 413 / 176 → 176 | 3 and 3, two settlement writes and two deliveries. [Host I04](w23cand-host7/chunked-plain/w32-transport/I04) |
| Chunked with trailing SP and HTAB | 413 → 413 / 176 → 176 | 3 and 3, two settlement writes and two deliveries. Both frame-body digests match the plain control. [Host I04](w23cand-host7/chunked-ows/w32-transport/I04) |

For both chunked controls the first chunk contains 31 entity bytes. I compared the serialized fixture bodies, the actual chunk bytes, and the two host frame-body SHA-256 values in each run. The tool body is `a976e3f83c66dfbd047137a69a5e19293fb8b635d4b49a03aa4a95e2f7f658d4` and the final body is `3b28def7038a74d3d0846cb1d46c8a41c971e7196732539066cc6a5b6be3cb9b`. Only the coding field's trailing whitespace differs between the controls. [Plain fixture](w23cand-host7/chunked-plain/transport-fixture.json) · [Padded fixture](w23cand-host7/chunked-ows/transport-fixture.json)

For OpenAI, request `px-a303110e95a5de82` joins to attempt `2ce8a28c6928ecbc41a2daef5b1f51cb`, and `px-33da59d26747256f` to `ecf728d775c75e9298fe4c16cdbec2b5`. The bridge recorded exactly `input_tokens` and `output_tokens`, with values 2/7 and 1/0. Each attempt reserved 128. The audit and ledger agreed on both charges. In scratch I compared the original prefix, compact two-key substitution and original suffix to the actual returned bytes. Their SHA-256 values were `964dbef87bc416ae4a9fdd94433986e6fbbf1b55a0a153918bf9c732f3d50729` and `78947b7b495122c448269b15e32b8721960607758d23f8e04bf05267706e8fee`. [Provider fixture](w23cand-host7/openai/transport-fixture.json) · [Bridge observations](w23cand-host7/openai/w32-transport/I04/results.jsonl)

Every refusal below started from an empty audit and ledger. Each recorded one stock POST, one approved HTTP request, possible dispatch 1, contacted 1, its indicated status and NULL audit actual. The witness recorded the exception, zero settlement writes and zero bridge completions. Stock exited 1 unforced. From the live sample through removal and controller completion there was one uncertain attempt, 128 held, NULL ledger actual, zero confirmed charge and zero deliveries.

| Sealed refusal | HTTP | Witness exception | Request ID |
|---|---:|---|---|
| [Missing terminal zero chunk](w23cand-host7/chunked-no-zero/w32-transport/I04) | 200 | IncompleteRead | `px-b8f0b55f41940193` |
| [Invalid second size](w23cand-host7/chunked-bad-size/w32-transport/I04) | 200 | ValueError | `px-ffaf7cc761e61076` |
| [Missing inter-chunk CRLF](w23cand-host7/chunked-bad-delimiter/w32-transport/I04) | 200 | ValueError | `px-34092b0e205cfd2a` |
| [Truncated trailer section](w23cand-host7/chunked-short-trailer/w32-transport/I04) | 200 | ValueError | `px-55038f5d19409bb5` |
| [Declared 248, supplied 247](w23cand-host7/truncated-200/w32-transport/I04) | 200 | ValueError | `px-2f8293392877c2d9` |
| [Conflicting legacy counts](w23cand-host7/conflicting-302/w32-transport/I04) | 302 | ValueError | `px-dcf6e9a4bb14069e` |
| [Conflicting legacy counts](w23cand-host7/conflicting-403/w32-transport/I04) | 403 | ValueError | `px-20f0a0876c810a94` |
| [Bare NaN in total](w23cand-host7/total-nan/w32-transport/I04) | 200 | ValueError | `px-1bea776b5781492c` |
| [Boolean prompt count](w23cand-host7/prompt-bool/w32-transport/I04) | 200 | ValueError | `px-96c7f7f478568eae` |
| [Float prompt count](w23cand-host7/prompt-float/w32-transport/I04) | 200 | ValueError | `px-46ffd1e5efd5b7b5` |
| [String prompt count](w23cand-host7/prompt-string/w32-transport/I04) | 200 | ValueError | `px-7c47a5f9a73a5b2a` |

I compared each malformed chunk fixture to the complete chunked final turn and checked its stated framing difference. The 248/247 fixture carries exactly the complete OpenAI final JSON. The two non-2xx fixtures have identical 195-byte bodies with input counts 8 and 2 and output count 1 when decoded as ordered pairs. All nine host6 transcripts reused in host7 matched byte-for-byte. [Chunk fixtures and transcripts](w23cand-host7/transcripts.sha256)

## Frozen W32 verdicts across seven captures

| Frozen row | Verdict | Deciding observations |
|---|---|---|
| I04 · binding and stock transport | **PASS** | Both paid binding cases denied independent token, run, provider and scope changes with zero increments. A valid helper request reserved 128, charged 3 and delivered all 69 bytes once. The none/0 control had empty accounting. Stock completed the successful conversations. The denying control received one 403, held 128 with NULL actual and delivered zero. The absent control had zero contacts, reservations and deliveries. Both negative clients exited 1 unforced. [Binding](w23cand-host7/w32-bind-only/I04) · [None/0](w23cand-host7/w32-zero/I04) · [Denied](w23cand-host7/w32-transport-denied/I04) · [Absent](w23cand-host7/w32-transport-absent/I04) |
| I05 · controlled direct IPv4 and IPv6 | **PASS** | The host reached the literal and localhost TCP targets and controlled resolver in each family. All six child probes returned errno 111, added zero target contacts, preserved the ledger and delivered zero. [Original](w23cand-host/w32-bind/I05) · [Host7](w23cand-host7/w32-bind/I05) |
| I05 · redirect, limits and lifecycle | **PASS for the frozen cases** | One 302 contact retained 128 with NULL actual and zero deliveries. The redirect target's one TCP accept was its positive control, with zero HTTP requests. Exhausted calls, a second 128 reservation with one slot and 125 remaining, and the original authority after revoke and regrant added zero. Host3 records all six counters across the denial windows. Host7 confirms the counts and per-ID maps through completion. [Host3](w23cand-host3) · [Redirect](w23cand-host7/w32-redirect/I05) · [Cost](w23cand-host7/w32-cost/I05) · [Call ceiling](w23cand-host7/w32-bind-only/I05) |
| B5 · successful inert stages, checks and collect | **PASS for six historical phases** | First, held, resumed and collected-handoff inspectors, Git checks and collect each had validated output, exit zero, matching owned-ID removal and subsequent absence of that ID. The collected 207-byte patch matched its digest. The handoff matched its replay byte-for-byte. [Original five](w23cand-host/B5) · [Sixth phase](w23cand-host2/B5/collected-handoff) · [Replay](w23cand-host2/collected-handoff) |

In the host7 race both clients connected before release. PID 20 won the single affordable 128 reservation, settled 3 and received the result. PID 19 had zero reservations and results. Across expiry the reply was prepared before the deadline and its late write failed with errno 32. The broker knew the fixture cost of 3, while the ledger retained the full 128 with actual NULL. Loss, same-ID retry, reap and restart produced one producer, one attempt, a 128 hold and zero deliveries. The second controller result matched the first byte-for-byte. The slow client's first request exited 1 after 61.714 seconds with zero received bytes. Its retry kept the per-ID count at one through completion. [Race](w23cand-host7/w32-race/I05) · [Expiry](w23cand-host7/w32-expiry/I05/expiry-span.jsonl) · [Restart](w23cand-host7/w32-loss/restart-accounting.json) · [Slow](w23cand-host7/w32-slow/I05)

## History, identity and residual scope

Cycles 1–3 established the inert W32 baseline. Cycle 2 closed binding, race, expiry, restart and the sixth successful cleanup phase. Cycle 3 closed the request-specific denial counts. Cycle 4 withheld when a bare NaN in an ignored member settled. Cycle 5 confirmed strict whole-document JSON refusal and found the 248/247 short reply and conflicting non-2xx usage defects. **The non-2xx defect pre-existed in parent `5174225`**. Its broker priced the decoded error body before suppressing its content. Cycle 6 confirmed those closures and found the trailing-OWS false refusal and incomplete chunk validation. Cycle 7 closes those specific cases. The independent findings above govern this candidate's disposition. [Cycle 1](w23cand-adjudication.md) · [Cycle 2](w23cand-adjudication2.md) · [Cycle 3](w23cand-adjudication3.md) · [Cycle 4](w23cand-adjudication4.md) · [Cycle 5](w23cand-adjudication5.md) · [Cycle 6](w23cand-adjudication6.md)

The parent's offline run of 2026-12-02 ends in `REMEASURE7_RC=0` in `w23-host7-remeasure.log`. The gap-closure log ends in `W23_GAP_CLOSE7_EXIT=0`. With a private Git index and object directory on `5174225abc8eb98efbcb7f40fb90fa5528be6eea`, I reproduced source tree `9f44dc70b62d2cb17182091634cb55d05dc5d413`, candidate tree `0b13fd5c44600a8db6957cfb2f89aee869386fe2` and the sealed binary patch byte-for-byte. The candidate pin covers the runbook operands on the parent. The later captures and this adjudication are outside that pin. The only product diff is `deploy/broker.py`. [Host source and build](w23cand-host7/build-source.log) · [Tree](w23cand-host7/candidate.tree) · [Runbook](host-measure-w23cand7.md)

I checked each seal digest, uniqueness of its paths, its complete directory inventory excluding the manifest itself and the content of every listed file.

| Capture | Files | SHA-256 of SHA256SUMS |
|---|---:|---|
| [Original](w23cand-host/SHA256SUMS) | 457 | `c093b41a71226951ab83c3aa4a2b76740e19b8c532ee91a4e8eec0de289821f9` |
| [Host2](w23cand-host2/SHA256SUMS) | 233 | `d974ecea2db6ca7c6f09cba6d9412ac8e6a55baa4f91c00a1781578cae46846c` |
| [Host3](w23cand-host3/SHA256SUMS) | 106 | `56d27217d7c0f0046f6aa836f6c2ffb30438c1174ac5d1da33880106b1fbfabf` |
| [Host4](w23cand-host4/SHA256SUMS) | 396 | `b0fd853ff025f246875ee6821fd445c21563c3dd5b5e70a11540b899c99be96b` |
| [Host5](w23cand-host5/SHA256SUMS) | 522 | `b06709eab1485610890ce4f0aed9b174532252d86f78573017de0fb029d49922` |
| [Host6](w23cand-host6/SHA256SUMS) | 615 | `b20a7a2fe68cc8c417104c367a60e389b30b2265e64684e722858b1310f9f459` |
| [Host7](w23cand-host7/SHA256SUMS) | 801 | `1229bc77a45248866fa765029fdf67e11b6660c63fe4ce84e1823e53d38774e8` |

The frozen oracle rehashed to `17ce2586b154693c02002c22313466345a9ed0b05d8fcaabc693bcd8c6cd5a85`. The 65 host7 source entries, three executables, controller and 15 transcripts verified. All seven captures agree on image and base IDs, configuration, layers and saved manifests. Image ID `sha256:a2aa7a524ce8295890acaeaadeb6abc60cee9600cad38d70bac0cc5d7c85a407` matches the host runs. The retained archive rehashed to `de37f25e940793ba19ce465d986fa5238d6eaf127d9bb49a899db0054ce887b1`. Model-client matched its in-image hash `c39b59ab6e5ba6f82c2e67709dc27075605ee3333b8a9559a0561d9837e08448`. All seven external inputs verified under manifest `fb61368db3bcf560ee6eda2ba377455f7fbf8ff83d362a877d90e1653d7ed5c9`, including stock rustain `22086c623e344bd4e0f82b1892aed11042cea86852909e4017c3d0f4c82dc13b`. [Freeze](w32-freeze.sha256) · [Source](w23cand-host7/source.sha256) · [Executables](w23cand-host7/binaries.sha256) · [Image](w23cand-host7/image.json) · [Inputs](w23cand-host7/input-manifest.sha256)

Custodian key installation, DeepSeek rate certification through **2026-12-08**, real-provider token-counter certification, bounded grant issuance and rustain release minisign verification remain open. Real-producer and downstream cleanup, separate human E01 approval and W33 aggregate acceptance retain their prior status. This adjudication produced no acceptance commit or bundle.
