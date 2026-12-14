# B4 W2-3 · public source material (parent fetch, no provider API call)

Purpose: official public documentation for the price, usage-schema and model certificates that `.hermes/plans/b4-execution-plan.md:48-49` requires before any W3 request. These are raw captures, not certificates. No request below used a credential, an API key or a model endpoint; the four URLs are documentation pages only. Prices and model versions on these pages are valid only as of the retrieval time below and must be captured again when the proposal is dated.

| Name | URL | Retrieved (UTC) | HTTP | Bytes | SHA-256 of the `.html` capture |
|---|---|---|---|---|---|
| pricing | https://api-docs.deepseek.com/quick_start/pricing/ | 2026-12-14T12:10:20Z | 200 | 29600 | see `SHA256SUMS` |
| chat | https://api-docs.deepseek.com/api/create-chat-completion/ | 2026-12-14T12:10:21Z | 200 | 143174 | see `SHA256SUMS` |
| thinking | https://api-docs.deepseek.com/guides/thinking_mode/ | 2026-12-14T12:10:23Z | 200 | 120810 | see `SHA256SUMS` |
| news | https://api-docs.deepseek.com/news | 2026-12-14T12:10:23Z | 404 | 13533 | not usable |

`*.txt` are tag-stripped renderings of the `.html` captures made by the parent with a stdlib parser (`b4-html2text.py`, kept in the Hermes scratch directory, not reproduced here). They are reading aids; the `.html` bytes are the evidence. Line numbers below refer to the `.txt` files after dropping empty lines.

## Facts read on 2026-12-14 (parent reading; to be re-derived by the certificate task from the captures)

Models and prices (`pricing.txt`):
- Model name `deepseek-flash` is served by **DeepSeek-V4.1-Flash-1214**; "the legacy names deepseek-v4-flash and deepseek-v4-flash-vision-exp are still accepted". The second model is `deepseek-v4-pro` (DeepSeek-V4-Pro-0813).
- Base URL (OpenAI format) `https://api.deepseek.com`. Context length 1M. Max output 384K.
- Prices per 1M tokens, `deepseek-flash`: input cache hit peak $0.006, off-peak $0.003; input cache miss peak **$0.3**, off-peak $0.15; output peak **$1.2**, off-peak $0.6. In µUSD per token: 0.3 input (cache miss, peak) and 1.2 output (peak).
- Peak hours: 01:00-04:00 and 06:00-10:00 UTC, Monday to Friday, excluding Chinese public holidays. All other hours are off-peak.
- Concurrency limit 2500 for `deepseek-flash`.
- Server-side search and fetch tool calls are no longer billed from 2026-11-18 12:00 Beijing time.

Request control (`chat.txt:180-192`, `thinking.txt:40-70`):
- `max_tokens`: 1 to 393216 (384K). "When not set, the default is 8K in non-thinking mode, 64K in thinking mode (128K with reasoning_effort set to max)."
- Thinking mode is **enabled by default**, default effort high. Toggle in the OpenAI format: `{"thinking": {"type": "enabled"}}` or `{"type": "disabled"}`; `reasoning_effort` accepts none, low, high, max (none disables thinking).
- `response_format: {"type": "json_object"}` enables JSON Output; the model must also be instructed by a system or user message.
- With `tools` present, `reasoning_content` of all previous turns must be passed back or the API returns 400; without `tools` it is ignored and not concatenated into the context.

Usage object of the response (`chat.txt:449-476`):
- `completion_tokens` (required): tokens in the generated completion.
- `prompt_tokens` (required) equals `prompt_cache_hit_tokens + prompt_cache_miss_tokens`; `prompt_tokens_details.cached_tokens` equals `prompt_cache_hit_tokens`.
- `total_tokens` (required): prompt plus completion.
- `completion_tokens_details.reasoning_tokens`: tokens generated for reasoning. `completion_tokens_details.safety_tokens`: safety-review tokens, "already included in completion_tokens", present only when `safety_check` is high.
- `server_tool_use` object present in the schema.

## What these captures do not establish

- The price actually charged on a future date, the served version at call time, the provider's own template or system overhead, or the tokenizer's count for any request body. The counter inequality the contract requires (`w1-contract.md:125`) is not proven by a page.
- Any compatibility of the sealed product binary or broker with the current service. No compatibility call was made.
- Whether the historical B3 run's served model version differs from the current one; the page says the name is now served by V4.1-Flash-1214 and does not state the earlier version.
