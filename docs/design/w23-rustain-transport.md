# W23 stock rustain transport decision

**30 November 2026 · Route frozen, host qualification open.** Package the Linux x86_64 rustain 0.6.0 release byte-for-byte at `/opt/foundry/bin/rustain`. The W23 producer runs a private IPv4 loopback HTTP bridge inside the existing product child. The bridge is the model client for that child. Its sole upstream is the mounted `/run/foundry-model.sock`. Every container retains `network=none`, UID:GID 65534:65534, the existing read-only root and single bind. This supersedes the helper-hook proposal in the November 29 design. [Adapter decision](w23-adapter-decision.md) · [Owner decisions](w23-owner-decisions-20261129.md)

## Release identity

The parent measured the downloaded asset, `~/.local/bin/rustain` and the release SHA256SUMS entry as identical. The entry is:

```text
22086c623e344bd4e0f82b1892aed11042cea86852909e4017c3d0f4c82dc13b  rustain-0.6.0-x86_64-unknown-linux-gnu
```

Build metadata reports 2026-11-24T18:41:48Z, commit `512509c`, rustc 1.98.1 and the OpenAI, Anthropic and Ollama protocol features. **Minisign verification is outstanding** because minisign was unavailable on the host. The historical `~/.foundry/bin/rustain` 0.1.2, SHA-256 `6f8059718232653cdd8918bea4c2aa0121ce572263c8db931a893269f15e8b60`, remains in service for its existing callers. Only the stock release bytes enter the new image. [Release asset](https://github.com/lunarpulse/rustain/releases/download/v0.6.0/rustain-0.6.0-x86_64-unknown-linux-gnu) · [Historical provenance](../acceptance/w3/base-image.md)

## Invocation and routing

The measured CLI has no `--model-client`. Use its keyless, custom `openai-compatible` Chat adapter. The bridge verifies the release hash on the read-only image, binds `127.0.0.1:0`, listens, obtains the assigned port P and starts its direct rustain child in the detached checkout. The following shell notation specifies the argv. The implementation passes an argument vector with no shell. MODEL is the grant's exact model string, JSON_MODEL its JSON string literal, and PROMPT is the adapter's fixed instruction followed by the validated canonical task as data.

```bash
/opt/foundry/bin/rustain --new --config-file /work/.w23/provider.toml --model "$MODEL" \
  -c "provider.w3.model_id=$JSON_MODEL" \
  -c "provider.w3.base_url=http://127.0.0.1:$P/v1" \
  ask --profile coding --max-turns 2 --max-duration 130 --final-message-only --yolo -- "$PROMPT"
```

`--yolo` permits noninteractive local tool calls in the isolated checkout. Commit, allowed paths, independent checks and collection are still adjudicated by Foundry. The bridge exclusively creates the following TOML and appends one disabled table of the shown form per bundled provider ID. The complete ID list is anthropic, openai, openai-codex, openrouter, google, google-gemini-cli, deepseek, moonshot, xai, xai-oauth, ollama and github-copilot.

```toml
[provider.w3]
kind = "openai-compatible"
provider_id = "w3"
model_id = "w3"
api_key_env = ""
supports_tools = true
discover_models = false

[provider.anthropic]
provider_id = "anthropic"
model_id = ""
api_key_env = ""
enabled = false
```

The adapter uses a fresh `/work/.w23` as rustain's HOME, with `RUSTAIN_CONFIG_DIR` and `RUSTAIN_DATA_DIR` set to its config and data subdirectories. Stock sessions resolve through `/work/.claude/sessions` into the private sessions directory. Existing .claude, .rustain or .w23 paths in an admitted checkout fail preflight. The worker supplies a clean environment without provider keys, proxy settings or a host credential store. There is one enabled route, an explicit model and no discovery target. The tagged factory selects StaticChatProfile, whose retry and stream-resilience policies both default to None. The router delegates each completion to the active provider. The tier router uses max_retries as a model-escalation threshold. [Release factory](https://github.com/lunarpulse/rustain/blob/v0.6.0/src/infrastructure/provider_factory.rs) · [Request policies](https://github.com/lunarpulse/rustain/blob/v0.6.0/src/adapters/provider/request_profile.rs) · [Router](https://github.com/lunarpulse/rustain/blob/v0.6.0/src/adapters/provider/router.rs)

## Child and broker contract

1. The launcher sends the private job on worker stdin. For the bound paid producer, the worker supplies token, run, provider, model, budget scope, token limits and stage deadline on a private pipe to the trusted Die process that hosts the bridge. The bridge consumes that pipe before running checkout tools. Worker and bridge set Linux PR_SET_DUMPABLE to zero for custody. No FOUNDRY_PROXY_* variables are exported on this path. Rustain starts with closed extra descriptors and stdin on /dev/null. The provider key exists only at the custodian's host broker. The existing standalone model-client stdin/env ABI remains available to the inert component probes. [Worker](../../deploy/worker.py) · [Die](../../deploy/die.py) · [Model client and bridge](../../deploy/model-client.py)
2. A port is visible to other processes in this child's namespace. For each connection the bridge matches its client-side established loopback tuple and socket inode against the actual rustain child's open FDs, and checks the child's environment for the forbidden prefix. A tool opening its own connection fails the peer check. Accept exactly HTTP/1.1 POST /v1/chat/completions, the bound Host, application/json, a single bounded Content-Length and no transfer encoding or authorization. All client headers terminate here. A failed exchange permanently disables forwarding. For up to five seconds the bridge counts and denies any local retry while waiting for exit. One final turn or one tool turn and its matching tool-result continuation are supported. A duplicate, alternate route, additional turn or discovery request cannot consume a new forward.
3. Validate the selected model, messages and optional tools, remove the local streaming fields and set max_tokens to the smaller of the grant output limit and the release's 8192-token request bound. Pass the resulting UTF-8 JSON body (at most 65,536 bytes) to the existing Unix protocol. Its four-byte big-endian length precedes JSON of the form `{"token":TOKEN,"request":{"run":RUN,"provider":PROVIDER,"budget_scope":SCOPE,"body":BODY_STRING}}`. Envelope and complete reply are bounded at 256 KiB. Verify returned run/provider/scope and `px-` plus the first 16 lowercase hex digits of SHA256(UTF8(run + "|" + provider + "|" + body)). Acknowledge that ID on the socket only after validation and writing the complete HTTP reply.
4. The controller checks live authority and reserves the worst-case call and cost before forwarding to the fixed operator socket. The broker uses its independently installed policy, absolute token counter and private audit DB. Only the broker attaches its bearer to its fixed TLS origin/path. It counts the normalized messages, tools and templates, records possible dispatch before HTTP, contact after headers, and settles only from the exact authoritative usage object with nonnegative integer input_tokens and output_tokens within the grant. Its two integer micro-USD/token rates cover every billable unit. Lost or invalid usage after possible dispatch leaves the full hold and unknown actual cost. Redirects, model substitution, automatic re-sends and child-selected upstreams have no forwarding path. The existing data scope covers the entire admitted task, checkout and tool results. [Controller listener](../../crates/foundry/src/isolation/listener.rs) · [Broker](../../deploy/broker.py)
5. The approved messages endpoint must accept that buffered request and return a single buffered Chat choice (assistant text with stop, or named function calls with tool_calls) plus the broker's exact two-key usage object. The bridge converts the validated response to Chat SSE on loopback only, including tool IDs/arguments, finish reason, a usage-only frame mapping the two counters to prompt_tokens/completion_tokens, then [DONE]. No speculative chunks leave the bridge. Client-visible counts never determine settlement. A completed socket write/ACK measures bridge delivery. Successful tool continuation and the exact final answer establish rustain consumption separately.
6. Each exchange has one 65-second wall-clock budget clamped to the remaining monotonic stage window, including the HTTP request, Unix exchange and local reply. The controller/broker retain their 60-second deadline, grant expiry and exact-lease checks. Rustain's 130-second limit applies after preparation. The bridge supervises startup and model work for at most 140 seconds, within the stage deadline. It reaps its exact child and records forced termination separately for the witness. The launcher owns the container and the enclosing phase deadline. No bridge starts in checks, collection or inspection.

## Qualification still required

The parent measured release identity, CLI capability and child loopback availability. A socket-free config show on the hash-matched binary confirmed coding, model inert, w3 as the sole enabled provider, the chosen loopback URL, an empty key source and discovery disabled. The wire conversions were checked with in-memory frames. [Local check](../acceptance/w3/w23cand-stock-local/transport.log) Treat the following as **unverified on the candidate image** until the named host observations exist:

- Release loader/runtime compatibility, stock profile initialization, actual HTTP fields, tool schema and result ordering, complete SSE parsing, successful noninteractive editing and time/resource fit. A real provider's messages/choice format, two-unit accounting, token counter and authorized data scope still require operator certification. Standard OpenAI usage keys alone do not satisfy the broker.
- Same-UID /proc access for positive peer identification, denial of tool-owned connections and access to the private binding, clean rustain/tool environments, closure on error, zero effective fallback/retry and reaping under the frozen Docker profile. Failure to observe the required peer, wire or accounting joins leaves qualification open.
- On the exact image run w32-transport, w32-transport-denied and w32-transport-absent. Use the same bridge and real stock argv with the synthetic approved transcript. Join bridge and rustain PIDs, request and durable attempt IDs, contacts, costs, ACKs and final output. For success require two POSTs and the real fixture tool result. For the broker 403 require one contact, its confirmed synthetic charge and zero deliveries. After listener expiry require one attempted local POST and zero reservations, contacts and deliveries. Both negative runs must fail without a forced kill or a second loopback connection. Helper-only controls remain separate. W32 measures the inert route. A subsequent real Die operation still needs its own populated owner grant. [Host runbook](../acceptance/w3/host-measure-w23cand.md) · [Frozen oracle](../acceptance/w3/w32-oracle.md)
