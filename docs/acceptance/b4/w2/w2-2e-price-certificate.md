# W2-2e price certificate

| Field | Record |
|---|---|
| Certificate ID | b4-w2-2e-price-20261214 |
| Status | **CERTIFIED-WITH-BLOCKERS** — the dated Flash token rates support the integer bounds below. The packet remains unissuable. |
| Author and review | W2 custodian preparation, implementer model `gpt-6.2-astra` via Codex. Parent-reviewed workflow. Parent disposition of this document is pending. |
| Evidence date / preparation date | 2026-12-14 UTC / 2026-12-15 |
| Authority | Documentation only. Owner decision cells are blank. |

## Sources

The parent retrieved the [official pricing page](https://api-docs.deepseek.com/quick_start/pricing/) on 2026-12-14T12:10:20Z, HTTP 200, 29,600 bytes. The archived evidence is `sources/pricing.html`, SHA-256 `16b758afd54ef5975af7f1d4b4b70371a4cbc27ff57182170909b10ea7e46317`. The parent made the tag-stripped reading aid `sources/pricing.txt`, SHA-256 `eb582f56e5a2c8ab6e1bde928b2fc191fea82469cd887d05f69b38429991ac23`. Line citations use the files as stored, including blank lines. All eight entries passed manifest verification before use. See `sources/SOURCES.md:3–12` and `sources/SHA256SUMS:1–8`.

The historical product provider/model is `deepseek/deepseek-flash`. The OpenAI-format model name is `deepseek-flash`. The page binds that name, and the still-accepted legacy names `deepseek-v4-flash` and `deepseek-v4-flash-vision-exp`, to **DeepSeek-V4.1-Flash-1214** at Flash prices. The corresponding legacy models have retired. An effective date for this model tariff and the switch date for the alias are **not established by the captures**. A dated official tariff and version history would establish those dates. See `docs/acceptance/w3/w33-aggregate.md:20–22`, `sources/pricing.txt:4,35–44,52–62,78–81`, `sources/SOURCES.md:10,37–41`.

| Flash model tariff, USD per 1,000,000 tokens | Peak | Off-peak |
|---|---:|---:|
| Input, cache miss | 0.30 | 0.15 |
| Input, cache hit | 0.006 | 0.003 |
| Output | 1.20 | 0.60 |

Peak hours are 01:00–04:00 and 06:00–10:00 UTC, Monday through Friday excluding Chinese public holidays. All other hours, including weekends and those holidays in full, are off-peak. Use peak and assume all input misses for the tariff upper bound. See `sources/pricing.txt:35,52–62`.

## Reasoning

**Billable output on the nominated buffered chat path.** Thinking is enabled by default with effort `high`. The schema defines `max_tokens` as the limit on generated completion tokens and includes `reasoning_tokens` in the completion breakdown. At the applicable output rate, `max_tokens` bounds the output charge only when thinking is disabled or all generated reasoning is counted once within that limit. Transition 1 of the usage certificate gives the evidence required to bind disabled thinking and the serialized limit on both turns before issuance. See `sources/thinking.txt:45–52,74–78`, `sources/chat.txt:185–188,449–455,468–475`, `sources/pricing.txt:35,58–59,79` and [usage certificate](w2-2e-usage-certificate.md#transition-1--stock-request-through-bridge-normalization).

| Possible charge or detail | Coverage and scope of conclusion |
|---|---|
| Function tool calls and tool results | The model generates function arguments and consumes tool results in subsequent input. The card lists no additional function-call fee. Include tool schemas, generated arguments and continuation context in the respective token totals. See `sources/chat.txt:120–125,163–164,233–260,356–372` and `sources/pricing.txt:35,45–46,52–70`. |
| Server-side search/fetch | Chat supports web tools and may return search/fetch counters, omitted when all are zero. Model-triggered search and web fetch have no per-use charge from 2026-11-18 12:00 Beijing time. Returned context is billed as tokens. The separate Search and Fetch APIs each cost USD 0.75 per 1,000 successful requests. Their independent use is outside this packet. See `sources/chat.txt:233–242,261–268,476–487` and `sources/pricing.txt:64–70,78–79`. |
| Safety review | With high safety checking the reported safety tokens are already included in completion tokens. Count once. The broker refuses the top-level safety option. See `sources/chat.txt:293–299,468–475` and `deploy/broker.py:375–384`. |
| File inputs, parsing/OCR | Chat documents file content parts. The card prices the separate file parsing/OCR API at USD 0.225 per 1,000 pages. An automatic per-page fee or a universal free-parsing promise for file-bearing chats is **not established by the captures**. Require the pinned stock task grammar to exclude these inputs and separate services, or obtain explicit provider coverage before including them. The broker's top-level check alone inspects only that messages is a list. See `sources/chat.txt:61–99,123–161`, `sources/pricing.txt:71–79`, `deploy/broker.py:375–384`, `docs/acceptance/b4/w1-contract.md:123`. |

**Speech APIs.** The card bills Text to Speech per 10,000 characters and Speech to Text per hour of audio. Both are separate APIs outside the nominated text/function chat scope. Under the nominated policy the broker admits one model, `deepseek-flash`, and posts to one configured endpoint, `chat/completions`. A separately priced API, unclassified unit or extended grammar needs its own billing evidence. Ignoring an extra usage field in the parser cannot establish financial coverage. See `sources/pricing.txt:74–79`, `sources/chat.txt:35–36`, `deploy/broker.py:369–377,418–423,259–272`, `docs/acceptance/w3/w33-aggregate.md:20–22` and `docs/design/b4-live-release-qualification.md:88–94`.

**Exact integer conversion.** Multiplying USD by 1,000,000 converts to µUSD. The quoted unit contains 1,000,000 tokens. With exact rational ceilings:

| Grant field | Calculation | Certified card-derived value |
|---|---|---:|
| `input_microusd_per_token` | ⌈(30/100) × 1,000,000 / 1,000,000⌉ = ⌈3/10⌉ | 1 |
| `output_microusd_per_token` | ⌈(120/100) × 1,000,000 / 1,000,000⌉ = ⌈6/5⌉ | 2 |

At peak cache-miss prices each input token reserves or settles at 1 versus 0.3 µUSD, a factor of 10/3. Output rounds from 1.2 to 2. For caps I and O, rounding raises H above the all-miss peak tariff calculation by 0.7I + 0.8O µUSD. The same difference applies to the ledger estimate using representative counts, and discounts can widen it. There is no fractional-rate option in the contract. See `docs/design/b4-live-release-qualification.md:82–88`, `scripts/b4/custody.py:293–299` and `deploy/broker.py:446–455`.

**Decision display to complete with the W3 task receipt.** For each expected turn t, bind representative input iₜ (including template, tools and any tool result), cache-hit input hₜ, and output oₜ (including reasoning). Record their source, dated time band, uncertainty and call range 1 through N. A qualified prompt counter and comparable, separately evidenced turn counts are needed to justify the range. No B4 counts have been selected. For the following side-by-side display show whole µUSD and USD (µUSD / 1,000,000). Round a fractional invoice estimate outward when displaying a whole-µUSD range. See `docs/design/b4-live-release-qualification.md:82–88`, `docs/acceptance/b4/w1-contract.md:82–99,121–125`.

| Estimate per order | Worst-case exposure | W3 estimate value | W3 exposure value |
|---|---|---|---|
| Invoice estimate = Σ[(iₜ−hₜ) × miss price + hₜ × hit price + oₜ × output price], using tariff µUSD/token for each turn | H = I × rᵢ + O × rₒ, one outstanding call reservation | | |
| Ledger estimate = Σ[iₜ × rᵢ + oₜ × rₒ] | N × H cumulative across N calls | | |
| Representative counts and turn range from the pinned task receipt and stated assumptions | G = grant ceiling, U = operator order limit, C = min(G,U) | | |
| Dated estimate range in µUSD and USD | M_orders × C = batch maximum for M_orders individually authorized orders at this ceiling | | |

Accept only positive u32 token caps and rates, N in {1,2}, and **N × H < C**. Equality refuses. The implementation also requires C × 1,000 ≤ MAX_I64 for the engine's nano-USD conversion. A full hold or charge can remain without a usable result. Task grammar still requires `max_model_calls=2`. Selecting N=1 makes the second tool-result turn unfundable. See `scripts/b4/custody.py:293–300`, `docs/acceptance/b4/w1-contract.md:121,131–142` and `docs/design/b4-live-release-qualification.md:86–88`.

For heterogeneous individually named allocations the batch display sums their effective ceilings. If N=1 is proposed, W1 supplies the exact owner-facing consequence: “A one-call grant makes a second paid tool-result turn impossible. The first turn can incur a debit even if the exact TASK.md task never completes.” See `docs/acceptance/b4/w1-contract.md:119`.

| Arithmetic check only | Operands and result |
|---|---|
| Invoice versus ledger on the documentation example | The published reply reports 7 input, all misses, and 11 output. At off-peak rates the calculation is 7×0.15+11×0.60=7.65 µUSD. At peak it is 7×0.30+11×1.20=15.30 µUSD. Displayed outward in whole µUSD the range is 7–16 ($0.000007–$0.000016). The same counts settle at 7×1+11×2=29 µUSD ($0.000029). This illustrates the method on one documented reply. W3 needs its own representative per-turn inputs. See `sources/chat.txt:504–513` and `sources/pricing.txt:52–62`. |
| Synthetic caps and ceilings, substituting the certified Flash rates | I=4, O=3, N=2, G=40, U=39. H=4×1+3×2=10 µUSD ($0.000010), N×H=20 µUSD ($0.000020) < C=39 µUSD ($0.000039). Margin 19 µUSD. |
| Same file as actually written | Its rates are 2 and 3. H=4×2+3×3=17, N×H=34 < 39, margin 5 µUSD. This is the accepted synthetic renderer result. See `w2-broker-values.synthetic.json:10–15,23` and `w2-2c-report.md:37–38`. |
| Historical two-turn grant only | H=100,000×1+8,192×2=116,384 µUSD ($0.116384), N×H=232,768 µUSD ($0.232768), G=250,000 µUSD ($0.250000). Historical v4 supplies no v5 U. See `docs/acceptance/w3/w33-aggregate.md:22` and `docs/design/b4-live-release-qualification.md:70–74,86`. |
| Historical two-turn order range, sanity check only | Run.4 settled 2,453+2,523=4,976 µUSD. Run.5 settled 2,483+2,600=5,083 µUSD. The observed ledger range is $0.004976–$0.005083. These receipts give amounts without a per-turn token split or invoice. They cannot price a new template or predict a B4 task. See `docs/acceptance/w3/w33-aggregate.md:24–32,66–75` and `docs/design/b4-live-release-qualification.md:82–86`. |

## Conclusion and recommended expiry

Recommend a validity window starting at retrieval, ending at the **earlier of 2027-01-13T12:10:20Z** (30 days later) **or any change in the archived pricing HTML digest on re-capture**. Recommend requiring a public re-capture no older than seven days at W3 entry. For both freshness rules the W2 preparer supplies the dated captures, digests and proposed coverage through the term. The independent reviewer reconstructs each comparison from its operands, recomputes the results and files a W2 disposition for each evidence row. The parent resolves disputed operands (`docs/acceptance/b4/w1-contract.md:19`, `.hermes/plans/b4-execution-plan.md:20–22`). Contract amendments require dated independent review. The owner alone accepts the actual W3 packet (`docs/acceptance/b4/w1-contract.md:5,82`, `docs/design/b4-live-release-qualification.md:97`). This recommended window applies only to the price certificate. The grant expiry cell remains blank. A changed digest requires review of the new bytes. The provider reserves the right to change prices. A binding forward price guarantee is **not established by the captures**. Require dated coverage for the proposed term, or time-limit or withdraw an uncertifiable packet. See `sources/SOURCES.md:3,7,37–41`, `sources/pricing.txt:78–81` and `docs/design/b4-live-release-qualification.md:88,97` and `docs/acceptance/b4/w1-contract.md:98–105`.

## Why the conclusion follows

The peak card and completion breakdown bound the two dated token rates. Total financial exposure also depends on complete unit coverage, the provider-side input bound, the served model/template, output control on both turns and strict headroom for the actual packet. The accompanying usage certificate identifies the missing model/template inequality. The attestation identifies the missing independent witness. A dated tariff calculation alone cannot clear LV03 or authorize spend. See `docs/acceptance/b4/w1-contract.md:105,121–129,217` and `.hermes/plans/b4-execution-plan.md:48–49`.
