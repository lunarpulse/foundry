# W2-2e usage and counter certificate

**b4-w2-2e-usage-20261214 · BLOCKS-ISSUANCE · prepared 2026-12-15.** The detailed offline vector establishes broker parsing and pricing only for the supplied bytes. Issuance requires version-bound evidence that the endpoint accepts both actual normalized requests with thinking disabled and enforces their output limits, covering the body, mode and limit as the broker serializes each turn. The conservative provider input count for every admitted request through expiry also remains unproved. Owner values remain blank. See `w2-2c-report.md:105`, `scripts/b4/custody.py:1926–1927,1987–1996`, `docs/design/b4-live-release-qualification.md:90–95` and `docs/acceptance/b4/w1-contract.md:123–129`.

## Sources and identity

The parent captured the official chat schema (HTTP 200, 2026-12-14T12:10:21Z) and thinking guide (HTTP 200, 12:10:23Z). Raw evidence SHA-256 is `eb36116c72ee9732abce4b20017ed4dbd7bf82fcde8086bc2fc51010e5ae1c81` for `chat.html` and `b9c0a092c23dc730f11dad4945538f4ecd20034aa47e9972f21d6543edc9d3e6` for `thinking.html`. The parent’s tag-stripped readings supply the line numbers. See `sources/SOURCES.md:5–12`, `sources/SHA256SUMS:2–3,7–8` and `sources/chat.txt:31–42`.

Recomputed SHA-256 of `deploy/broker.py` is **c89b1ae4825ab64e6ae8b4668fecf23334d5ae1c6719b4d7aff1353924630402**. W33 records that exact deployed source and identifies the custodian’s host broker separately from the image's stock client, model-client bridge, Die and worker. B3 W5 used the host parser in a child with a controlled peer. W1 starts the issued host broker from a pinned tree and requires source comparison at DQ06. Track Q records sealed image identities and the scope of historical COPY comparisons. It supplies no evidence of these broker bytes *inside* the image or running in a new B4 deployment. W3 must bind the actual host broker source and interpreter separately from the image. See `docs/acceptance/w3/w33-aggregate.md:15–20,36–40`, `docs/acceptance/b3/w5-implementation-report.md:31,51,152`, `w2-track-q-inventory.md:18–23,39`, `docs/acceptance/b4/w1-contract.md:15–18,33,385` and `w2-2c-report.md:41,165–171`.

## Transition 1 · Stock request through bridge normalization

On the stock side W1 requires streaming and usage, the approved model, nonempty messages, optional tools and matching pending tool-result IDs. The image bridge buffers the exchange, removes streaming controls and sets the output limit. On the broker side the following comparison is for **top-level JSON body members**. The broker first requires matched whole policy and request provider and an unexpired grant. It rejects duplicate decoded member names recursively. See `docs/acceptance/b4/w1-contract.md:17,123` and `deploy/broker.py:169–179,369–390`.

| Body member or group | Official request | Broker ingress and upstream result |
|---|---|---|
| `model` | Required. Flash and Pro are listed. `sources/chat.txt:172–174` | Required, exact policy model. This certificate covers Flash. |
| `messages` | Required, at least one. System, user, assistant, tool and latest-reminder roles, optional names and role-specific content. User/tool can carry structured image or file parts. Tool response carries `tool_call_id`. `sources/chat.txt:42–105,106–170` | Required list. Broker checks the list type. The narrower role/content/tool-result linkage belongs to the stock/bridge grammar. |
| `tools` | Optional functions or built-in web tools. `sources/chat.txt:233–268` | Optional admitted member. Broker does not recursively enforce an allowlist of these variants. The detailed vector omits this member. |
| `tool_choice` | Optional string or named function. Thinking mode restricts required/named choices. `sources/chat.txt:270–292` | Optional admitted member. No value validation at this broker check. |
| `max_tokens` | Optional integer or null. Range 1–393216, input plus generation subject to context length. Omitted default 8K non-thinking, 64K thinking, 128K at max effort. `sources/chat.txt:185–188` | Required positive integer, excluding bool, ≤ policy output cap. Bridge supplies min(8192, approved output cap) on both turns. |
| `stream`, `stream_options` (contains `include_usage`) | Optional streaming, default false. Options require streaming. Last content chunk carries usage, even when the option is false. `sources/chat.txt:211–221` | Both top-level names refused at broker ingress. Stock-side true and nested true are consumed by the bridge. A bare top-level `include_usage` is also refused and is outside the captured schema. |
| `thinking`, `reasoning_effort` | Optional mode and effort. The official default is thinking enabled, high effort. `sources/chat.txt:175–184`, `sources/thinking.txt:47–67` | Both refused from caller. Only the boolean config switch `disable_thinking=true` inserts `thinking.type=disabled` after key validation and before serialization/count. If false or absent the broker omits the override. A nonboolean config refuses. |
| `response_format`, `stop` | Optional output type (JSON mode also needs a prompt instruction) and stop sequences. `sources/chat.txt:189–210` | Each refused as unknown. |
| `temperature`, `top_p` | Optional sampling parameters. `sources/chat.txt:222–232` | Each refused as unknown. |
| `safety_check`, `title` | Optional safety level and title generation. `sources/chat.txt:293–305` | Each refused as unknown. |
| `logprobs`, `top_logprobs`, `user_id` | Optional log probabilities, count and user ID. `sources/chat.txt:306–318` | Each refused as unknown. |
| `frequency_penalty`, `presence_penalty` | Both deprecated with no effect. `sources/chat.txt:319–322` | Each refused as unknown. |

The complete ingress allowlist is `model, messages, max_tokens, tools, tool_choice`. All three required **body** members appear on the official page. Only `max_tokens` changes from optional to mandatory. Control-frame members consumed by the broker (`policy, request, deadline_ms, attempt, request_id`, including request provider/body/run) are internal transport metadata outside the provider body. See `deploy/broker.py:369–390,394–406,453–473` and `docs/acceptance/b4/w1-contract.md:17,123`.

The detailed continuation vector matches the tool result to the assistant call ID. Its assistant message contains `role` and `tool_calls` but omits `content`, which the captured schema requires to be present and permits to be null. The request body declares no `tools`. The memory peer checks only the POST method and path. These checks establish broker parsing and pricing for the supplied bytes only (2 input tokens, 1 output token, 7 µUSD at fixture rates). The guide illustrates matching tool-result IDs. Nested members such as message `name`, `prefix`, `reasoning_content`, `server_tool_calls` and function `strict` are documented within objects. The broker checks unknown keys at the top level, so rejection of those nested fields is not established. See `scripts/b4/custody.py:1987–1991,1926–1927`, `sources/chat.txt:59–60,104–119,163–164,233–260`, `sources/thinking.txt:186–205`, `deploy/broker.py:375–384` and `w2-2c-report.md:105`.

The guide requires previous reasoning content when tools are present in thinking mode and documents HTTP 400 for omission. The frozen bridge cannot round-trip that content. W33 records historical delivered replies with thinking disabled. Two-turn endpoint acceptance, the disabled-thinking binding and output control for this packet are **issuance prerequisites**. They are not established by the captures. Require version-bound evidence covering the actual normalized body, mode and `max_tokens` limit as the broker serializes each turn. See `sources/thinking.txt:74–76,136–138`, `sources/chat.txt:185–188`, `deploy/broker.py:375–388` and `docs/acceptance/w3/w33-aggregate.md:20,26–32,62–66`.

## Transition 2 · Counter execution and provider bound

The broker compact-serializes the normalized body, including the injected thinking option, encodes it and sends those bytes to one absolute executable on stdin. It supplies only PATH=/usr/bin:/bin, timeout four seconds, checked exit, integer stdout and requires 0 < n ≤ max_input before journal or connection. The broker uses `int(stdout)`. See `deploy/broker.py:382–394,485–493`.

`qualify_counter` takes an executable path, a cap and a probe. It runs the same executable twice on the supplied probe bytes. It does not build or normalize a request. To exercise the real representation, supply the exact compact post-normalization bytes. It checks absolute literal path, regular single-link file, effective UID, mode 0500 or 0700, and path/inode/ctime stability. It computes the executable SHA-256 and returns it in the receipt. It takes no expected digest, so matching a previously approved digest requires a separate comparison. With the same sanitized PATH, checked exit and four-second timeout it requires a canonical decimal stdout (at most ten digits, optional LF), 0 < n ≤ the supplied cap, and equal results. Different valid results give `counter_nondeterministic`. Both cap and probe size are limited to 1–65,536 here. The receipt pins executable metadata, probe digest, result and timing for that sample. Two matching runs establish sample repeatability. See `scripts/b4/custody.py:106–139,1667–1689,1690–1718,1719–1723` and `w2-2d-report.md:33–42`.

**Required inequality, for every admitted request q on either turn through expiry:**

`provider_billable_input(model version, tokenizer revision, template revision, q) ≤ n(compact(normalize(q))) ≤ max_input_tokens`, with n positive. See `docs/acceptance/b4/w1-contract.md:125` and `docs/design/b4-live-release-qualification.md:93`.

| Part of the bound | Proof obligation and evidence |
|---|---|
| Content tokens | A byte-count argument would require that each charged content token consumes at least one distinct byte of a representation whose total length is bounded by the counted bytes, for every admitted Unicode string, escape and provider normalization. JSON wire bytes and provider-tokenized text are different representations. No pinned tokenizer or such relationship is supplied. This bound is **not established by the captures**. |
| Template overhead | Even given a content bound, the proof must cover inserted system/special tokens, role delimiters, hidden prefixes, serialization of tools and their schemas, tool outputs and second-turn context. A byte counter would need a proved allowance or a proof that its spare bytes always cover all of this. A published context maximum, a model alias, a historical byte-length executable and one 17-byte fixture do not supply that proof. This bound is **not established by the captures**. |

Sources for the distinction are `sources/pricing.txt:35–44,61`, `sources/chat.txt:42–53,163–188,233–260,452–465`, `sources/thinking.txt:74–76`, `sources/SOURCES.md:37–41`, `w2-2d-report.md:35–42,61` and `docs/design/b4-live-release-qualification.md:93`.

**BLOCKS-ISSUANCE.** First seek a documented inequality covering every admitted input, bound to the exact model/tokenizer/template and term. The second permitted remedy is an independently qualified conservative custodian counter outside the sealed broker with the same coverage. Require proof, version and executable pins and boundary/refusal cases for both turns with either remedy. Preserve the existing broker. Until one remedy is demonstrated, keep LV03 and the W3 request to issue closed.

## Transition 3 · Journal, framing, parsed units and audit

The handler exact-reads a big-endian u32 length and at most 256 KiB of frame. After policy, count and deadline checks it commits one unique `possible_dispatch=1` attempt in a FULL-synchronous transaction before the one POST. The first received reply byte records contact. Status updates retain the observed history, including bounded interim responses. Require valid status/header framing, a body-bearing 2xx, complete bounded content-length, complete chunk/trailer framing or bounded EOF body (65,536 bytes maximum), UTF-8, one complete JSON value and unique decoded object keys throughout. Non-2xx, bodyless statuses, ambiguous framing, truncation and invalid JSON cannot yield a settlement reply. See `deploy/broker.py:50–61,79–146,149–190,288–359,394–448,460–473` and `docs/acceptance/b4/w1-contract.md:127,134–137`.

**Exact raw usage predicate.** Either the key set is exactly {input_tokens, output_tokens}, or it contains both {prompt_tokens, completion_tokens} and contains neither legacy name. The OpenAI branch allows *any other unique members* and discards them when mapping to the exact legacy pair. Selected counts must be JSON integers (no bool, string or float), each in [0, corresponding cap]. Metadata is parsed for JSON validity but its type, totals, consistency and billing semantics are not checked by this function. See `deploy/broker.py:149–183,252–285`.

| Official usage member | Official meaning | OpenAI branch disposition |
|---|---|---|
| `prompt_tokens` | Required, sum of hit and miss. `sources/chat.txt:454–455` | Required, bounded and priced as input. |
| `completion_tokens` | Required generated completion. `sources/chat.txt:452–453` | Required, bounded and priced as output. |
| `prompt_cache_hit_tokens` | Required cache hits. `sources/chat.txt:462–463` | Admitted, optional to parser, ignored. |
| `prompt_cache_miss_tokens` | Required cache misses. `sources/chat.txt:464–465` | Admitted, optional to parser, ignored. |
| `prompt_tokens_details.cached_tokens` | Required details object, cached count equals hit count. `sources/chat.txt:456–461` | Object and member admitted, neither required by parser. |
| `completion_tokens_details.reasoning_tokens` | Breakdown of generated tokens. `sources/chat.txt:468–472` | Object and member admitted and ignored. Counted via completion total. |
| `completion_tokens_details.safety_tokens` | Safety review included in completion total when safety level high. `sources/chat.txt:473–475` | Admitted and ignored, no second charge. |
| `total_tokens` | Required prompt plus completion. `sources/chat.txt:466–467` | Admitted, optional to parser, ignored. |
| `server_tool_use` | Web-tool counts for search, fetch and image search, omitted when all zero. `sources/chat.txt:476–487` | Object and subcounts admitted and ignored. Cost coverage comes from tariff and admitted tool scope. |

Thus none of the listed official usage details is refused merely by name in the OpenAI branch. A legacy member alongside the OpenAI pair, an extra member alongside a legacy-only pair, a duplicate at any depth, a missing required count or an invalid selected value refuses. After possible dispatch this leaves audit actual NULL, product hold H, no valid settlement frame and no second call/retry on the ambiguous attempt. An unforeseen billable detail on a valid OpenAI pair could instead pass silently and be undercounted. Certify its inclusion or withdraw the packet. See `deploy/broker.py:252–272,432–455,471–473` and `docs/acceptance/b4/w1-contract.md:125–142`.

On success the broker removes supported tool-call index members, normalizes usage and computes x = input × rᵢ + output × rₒ. It commits x to the audit before writing the length-framed {attempt, request_id, actual_microusd, reply:{status,body}}. The captured non-streaming example has input 7, completion 11 and total 18 with cache metadata. Its usage shape satisfies the predicate by inspection. No call or parser run was made for this certificate. See `deploy/broker.py:229–285,446–455,460–473` and `sources/chat.txt:488–515`.

**Retained nonbillable vector evidence.** The initial import gate stopped execution. The report subsequently records the observed rows below and the corrected final verification passing 13/13. The fixture used an in-memory peer, substitute count, temporary audit and synthetic rates 2 and 3. The three preparation-path checks exercise wrapper decisions. See `w2-2c-report.md:41–57,99–115,165–171` and `scripts/b4/custody.py:1938–1999,2015–2047`.

| Vector | Observation and scope | Report line |
|---|---|---|
| legacy | Exact input/output pair 2/1, audit and framed amount 7. | `w2-2c-report.md:103` |
| openai_minimal | Required prompt/completion pair alone maps to 2/1, amount 7. | `w2-2c-report.md:104` |
| openai_details | Cache and reasoning details with a tool-result request still give 2/1 and 7. | `w2-2c-report.md:105` |
| duplicate | Repeated decoded key refused, audit NULL. | `w2-2c-report.md:106` |
| mixed | Mixed legacy/OpenAI unit names refused, audit NULL. | `w2-2c-report.md:107` |
| noninteger | String count refused, audit NULL. | `w2-2c-report.md:108` |
| negative | Negative count refused, audit NULL. | `w2-2c-report.md:109` |
| over_cap | Output above cap refused, audit NULL. | `w2-2c-report.md:110` |
| config_type | Nonboolean thinking configuration refused, zero audit rows. | `w2-2c-report.md:111` |
| endpoint | Changed approved path refused before handle, zero rows. | `w2-2c-report.md:112` |
| relative_counter | Relative executable path refused before handle, zero rows. | `w2-2c-report.md:113` |
| missing_counter | Missing executable refused before handle, zero rows. | `w2-2c-report.md:114` |
| malformed_frame | Incomplete length prefix refused, zero rows. | `w2-2c-report.md:115` |

## Transition 4 · Controller settlement and delivery

PX checks the typed envelope, matched request and attempt IDs, i64 amount, 2xx status and body size. The controller settles the broker amount using a four-key compare-and-set on (grant_id, run, request_id, attempt), with 0 ≤ actual ≤ reserved. Equal replay debits once. Conflicting settlement retains the first debit and records settlement_conflict. After claim, expiry and deadline rechecks, the bridge validates the bound response, exact legacy usage and one index-0 assistant choice with stop or tool_calls. It emits Chat SSE to the stock peer and ACKs only after a complete write. The controller marks delivered only after matching the ACK. Lost ACK or conversion failure can leave a settled, undelivered row. B3 exercised wrong-key, idempotence, conflict and undelivered cases. W2-2e adds no measurement. See `docs/acceptance/b4/w1-contract.md:127–142,179,211–213`, `docs/design/b4-live-release-qualification.md:95` and `docs/acceptance/b3/w5-implementation-report.md:31–49,125–128`.

## Conclusion and basis

| Transition | Status | Reason |
|---|---|---|
| 1 · Stock → bridge → buffered request | BLOCKS-ISSUANCE | The vector establishes broker parsing and pricing for the supplied bytes only. Two-turn endpoint acceptance, disabled thinking and output control require version-bound evidence for each actual normalized body, mode and limit as serialized by the broker. |
| 2 · Counter | BLOCKS-ISSUANCE | The qualifier pins and repeats an execution. The version-bound provider inequality is missing. |
| 3 · Journal → usage → broker reply | CERTIFIED-OFFLINE-WITH-RESIDUAL-RISK | The recorded vectors and source establish deterministic parser rules for the documented pair. Future extras pass without an independent billing check. |
| 4 · Settlement → ACK → delivery bit | CERTIFIED-OFFLINE | Frozen controller/bridge contract and retained B3 evidence distinguish debit, complete client write, matched ACK and durable delivery. |

Code and controlled inputs establish how the components behave on the specified bytes. They supply neither the provider's tokenizer/template nor an independent live chronology. The 2026-12-14 snapshot and proposed price-window rule in the companion price certificate cannot extend an unproved input bound to any expiry. See `sources/SOURCES.md:37–41`, `docs/acceptance/b4/w1-contract.md:125,186,217` and `.hermes/plans/b4-execution-plan.md:48–49`.
