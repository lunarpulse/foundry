# W23 candidate host measurements

Run these Bash blocks in order on the authorized offline Docker host. The candidate has no image ID yet. W30b and W31 retain their original verdicts and image. Use a fresh evidence directory for this run. A failed assertion leaves the raw output for adjudication. The commands use private synthetic orders, a local test upstream, and the product launcher. Provider keys, production stores, registry access and publication have no role in this procedure. [Frozen assertions](w32-oracle.md) · [Owner decisions](../../design/w23-owner-decisions-20261129.md)

## 1. Identify source and approved inputs

The pinned rustain input is the unmodified v0.6.0 x86_64 Linux release, installed at `~/.local/bin/rustain`. The parent matched asset, installed file and release SHA256SUMS. Its entry is `22086c623e344bd4e0f82b1892aed11042cea86852909e4017c3d0f4c82dc13b  rustain-0.6.0-x86_64-unknown-linux-gnu`. Minisign was unavailable, so the release signature was **not verified**. Keep the historical 0.1.2 installation for its existing callers. [Release asset](https://github.com/lunarpulse/rustain/releases/download/v0.6.0/rustain-0.6.0-x86_64-unknown-linux-gnu) · [Frozen transport and wire contract](../../design/w23-rustain-transport.md)

### Assemble the seven offline inputs

Run this preparation block once if the input set has not already been assembled. Start on the authorized Linux x86_64 host with the locally retained release SHA256SUMS, an approved **relocatable** toolchain tree (including the linker, target sysroot, libraries and compiler runtime), and the approved qualification repository and full commit. Supply their absolute paths as W23_RELEASE_SUMS, W23_TOOLCHAIN_ROOT and W23_QUAL_REPO. Set W23_TOOLCHAIN_ID to the toolchain's reviewed source/version identity and W23_QUAL_COMMIT to the approved full Git OID. W23_INPUTS names a fresh absolute output directory. This packages existing tools and vendors the locked crate from a populated offline Cargo cache. The host Rust toolchain is an input for checking that crate. The rustc version printed by the rustain release describes a different build.

```bash
set -euo pipefail
umask 077
: "${W23_RELEASE_SUMS:?}" "${W23_TOOLCHAIN_ROOT:?}" "${W23_TOOLCHAIN_ID:?}"
: "${W23_QUAL_REPO:?}" "${W23_QUAL_COMMIT:?}" "${W23_INPUTS:?}"
[[ "$W23_INPUTS" = /* && "$W23_QUAL_COMMIT" =~ ^[0-9a-f]{40}$ ]]
mkdir -m 700 -- "$W23_INPUTS"
(
  stage=$(mktemp -d /tmp/w23-inputs.XXXXXXXX)
  trap 'rm -rf -- "$stage"' EXIT
  export TMPDIR="$stage" GIT_ALLOW_PROTOCOL="" GIT_NO_LAZY_FETCH=1 GIT_NO_REPLACE_OBJECTS=1
  export CARGO_NET_OFFLINE=true CARGO_BUILD_JOBS=1 CARGO_INCREMENTAL=0
  cd "$W23_INPUTS"
  asset=rustain-0.6.0-x86_64-unknown-linux-gnu
  digest=22086c623e344bd4e0f82b1892aed11042cea86852909e4017c3d0f4c82dc13b
  awk -v n="$asset" -v h="$digest" '$2==n {c++; ok=($1==h)} END {exit !(c==1 && ok)}' "$W23_RELEASE_SUMS"
  install -m 0555 -- "$HOME/.local/bin/rustain" rustain
  printf '%s  rustain\n' "$digest" | sha256sum -c -

  for tool in cargo rustc cc; do test -x "$W23_TOOLCHAIN_ROOT/bin/$tool"; done
  taropts=(--sort=name --format=gnu --mtime=@0 --owner=0 --group=0 --numeric-owner)
  # Files must already be readable/executable by UID 65534 in the packaged tree.
  tar "${taropts[@]}" -C "$W23_TOOLCHAIN_ROOT" -cf toolchain.tar .

  test "$(git -C "$W23_QUAL_REPO" rev-parse --verify "$W23_QUAL_COMMIT^{commit}")" = "$W23_QUAL_COMMIT"
  printf '%s\n' "$W23_QUAL_COMMIT" > qualification.commit
  git -C "$W23_QUAL_REPO" pack-objects --stdout --revs < qualification.commit > qualification.pack
  test -s qualification.pack
  test "$(stat -c %s qualification.pack)" -le 16777216
  git init -q --template= "$stage/crate"
  git -C "$stage/crate" index-pack --strict --stdin < qualification.pack
  git -C "$stage/crate" -c core.hooksPath=/dev/null checkout -q --detach "$W23_QUAL_COMMIT"
  test -f "$stage/crate/Cargo.lock"
  test ! -L "$stage/crate/Cargo.lock"
  mkdir -m 755 "$stage/vendor"
  (cd "$stage/crate" && PATH="$W23_TOOLCHAIN_ROOT/bin:/usr/bin:/bin" \
    "$W23_TOOLCHAIN_ROOT/bin/cargo" vendor --locked --offline --versioned-dirs "$stage/vendor")
  # The Die argv replaces crates-io. Select a crate supported by that exact source configuration.
  chmod -R a+rX "$stage/vendor"
  tar "${taropts[@]}" -C "$stage/vendor" -cf vendor.tar .

  python3 -IB - "$stage/crate" "$W23_TOOLCHAIN_ROOT" "$W23_TOOLCHAIN_ID" <<'PY'
import hashlib, json, subprocess, sys
from pathlib import Path
crate, tools = map(Path, sys.argv[1:3])
def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()
def write(name, data):
    Path(name).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
asset = "rustain-0.6.0-x86_64-unknown-linux-gnu"
release = {"version": "0.6.0", "url": "https://github.com/lunarpulse/rustain/releases/download/v0.6.0/" + asset,
           "sha256": sha("rustain"), "sha256sums_entry": sha("rustain") + "  " + asset,
           "minisign": "not verified (minisign unavailable on measured host)",
           "built_utc": "2026-11-24T18:41:48Z", "commit": "512509c", "rustc": "1.98.1",
           "protocol_features_observed": ["openai", "anthropic", "ollama"]}
write("provenance.json", {"rustain": release, "toolchain_source": sys.argv[3],
      "versions": {n: subprocess.check_output([tools/"bin"/n, "--version"], text=True).splitlines()[0]
                   for n in ("cargo", "rustc", "cc")}, "toolchain_tar_sha256": sha("toolchain.tar"),
      "vendor_tar_sha256": sha("vendor.tar"), "lock_sha256": sha(crate/"Cargo.lock"),
      "qualification_commit": Path("qualification.commit").read_text().strip(),
      "qualification_pack_sha256": sha("qualification.pack")})
# The tool subprocess emits the file only after checking its actual environment.
command = """/usr/bin/python3 -I -c 'import os,sys; sys.exit(any(k.startswith("FOUNDRY_PROXY_") for k in os.environ))' && cat fixture.txt"""
call = {"id":"w32_read_1","type":"function",
        "function":{"name":"Bash","arguments":json.dumps({"command":command})}}
def response(message, finish):
    return {"choices":[{"index":0,"message":dict(role="assistant", **message),"finish_reason":finish}],
            "usage":{"input_tokens":2,"output_tokens":1}}
prompt = "Read fixture.txt with the supplied tool call, then return the fixture answer."
final = "fixture exchange complete"
write("transport-fixture.json", {"prompt":prompt, "expected_final":final, "turns":[
      {"request_contains":prompt,"response":response({"content":None,"tool_calls":[call]}, "tool_calls")},
      {"request_contains":"synthetic-tool-result","response":response({"content":final}, "stop")}]})
PY
  sha256sum rustain toolchain.tar vendor.tar qualification.commit qualification.pack \
    transport-fixture.json provenance.json > SHA256SUMS
  sha256sum --quiet -c SHA256SUMS
  sha256sum SHA256SUMS
)
```

Record the resulting manifest digest for independent approval. For already assembled inputs, verify the seven names and the same release entry and provenance. The host execution block below requires the independently approved W23_INPUT_MANIFEST_SHA256. Archive identity alone cannot establish that the tooling runs as 65534, all locked dependencies are present, or the stock conversation fits the resource limits. Those measurements belong to W32.

### Verify the approved manifest and freeze the candidate

```bash
set -euo pipefail
umask 077
cd /home/cosmo/worktrees/foundry-w3-integration
test "$(git branch --show-current)" = w3-integration
test "$(git rev-parse HEAD)" = 554b8ca78fa65f787a0b136f0b52e5080e5c9cce
: "${W23_INPUTS:?approved offline inputs required}" "${W23_INPUT_MANIFEST_SHA256:?approved SHA256SUMS identity required}"
H="$PWD/docs/acceptance/w3/w23cand-host"
W="$PWD/docs/acceptance/w3/w23cand"
L="$PWD/docs/acceptance/w3/w23cand-stock-local"
mkdir -m 700 "$H"
scratch=$(mktemp -d /tmp/w23-host.XXXXXXXX)
trap 'rm -rf -- "$scratch"' EXIT
mkdir -m 700 "$scratch/context"
export TMPDIR="$scratch" PYTHONDONTWRITEBYTECODE=1
export DOCKER_HOST=unix:///var/run/docker.sock
unset DOCKER_CONTEXT BUILDX_BUILDER COMPOSE_FILE
sha256sum -c docs/acceptance/w3/w32-freeze.sha256 "$L/source.sha256" > "$H/source-check.log"
python3 -IB "$W/source.py" "$H" > "$H/source-id.log"
cmp "$H/source.sha256" "$L/source.sha256"
cmp "$H/candidate.patch" "$L/candidate.patch"
sha256sum -c "$L/graph.sha256" > "$H/graph-check.log"
sha256sum graphify-out/graph.json graphify-out/GRAPH_REPORT.md > "$H/graph.sha256"
python3 -IB "$W/build_context.py" "$W23_INPUTS" "$scratch/context" "$H" "$W23_INPUT_MANIFEST_SHA256"
python3 -IB "$W/transport_check.py" "$HOME/.local/bin/rustain" > "$H/stock-config.log"
docker version --format '{{.Server.Version}}' > "$H/docker-version.txt"
docker compose version > "$H/compose-version.txt"
```

## 2. Build from the preloaded local base

Use the local BuildKit docker driver and a daemon with registry egress disabled. Build network mode controls build steps. The resolver must also be offline. The approved base is the locally loaded foundry-base digest from base-image.md. If restoration is necessary the recorded local archive is /home/cosmo/foundry/.hermes/evidence/w30b-base-image-20261126/base-oci.tar. The only restoration command is `docker load -i /home/cosmo/foundry/.hermes/evidence/w30b-base-image-20261126/base-oci.tar`. Stop if the local reference cannot resolve. The Dockerfile overlays the pinned rustain, adapter, worker, helper, toolchain and vendor tree.

```bash
B=0e9902aecfe4e59359719fbcb14692b87d4e63e05297d5e7485e54b25e8ca90f
docker image inspect "foundry-base@sha256:$B" > "$H/base.json"
test "$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))[0]["Id"])' "$H/base.json")" = "sha256:$B"
DOCKER_BUILDKIT=1 docker build --pull=false --network=none --progress=plain \
  --build-arg BASE_REPO=foundry-base --build-arg BASE_SHA256="$B" \
  --iidfile "$H/image.id" -f "$scratch/context/Dockerfile" "$scratch/context" > "$H/image-build.log" 2>&1
export FOUNDRY_W3_IMAGE="$(cat "$H/image.id")"
docker image inspect "$FOUNDRY_W3_IMAGE" > "$H/image.json"
docker image save -o "$scratch/product.tar" "$FOUNDRY_W3_IMAGE"
python3 -IB - "$H" "$scratch/product.tar" <<'PY'
import hashlib,json,os,sys,tarfile
from pathlib import Path
h=Path(sys.argv[1])
info,=json.loads((h/"image.json").read_bytes())
cfg=info["Config"]
assert info["Id"]==os.environ["FOUNDRY_W3_IMAGE"]
assert cfg["User"]=="65534:65534" and cfg["WorkingDir"]=="/work"
assert cfg["Entrypoint"]==["/usr/bin/python3","-I","/opt/foundry/worker.py"] and cfg.get("Cmd") is None
with tarfile.open(sys.argv[2]) as tar:
    (h/"docker-save-manifest.json").write_bytes(tar.extractfile("manifest.json").read())
    if "index.json" in tar.getnames():
        (h/"oci-index.json").write_bytes(tar.extractfile("index.json").read())
with open(sys.argv[2],"rb") as f:
    (h/"archive.sha256").write_text(hashlib.file_digest(f,"sha256").hexdigest()+"\n")
PY
```

The expected image ID differs from the historical sha256:949511f8… candidate. Inspect the actual digest, rootfs layers, image config and available manifest descriptors. Keep OCI manifest, config ID and exported archive checksum distinct.

## 3. Compile the controller and reacquire W30b components

Each invocation runs rustfmt and git diff checks before locked, offline single-job Cargo with private TMPDIR and incremental builds disabled. The W2 cases use disposable Git objects, a private v4 database and synthetic human and service identities. The named wire case uses a local Unix socket and explicitly labeled fake upstream. Components writes I01/render-static.json and I01/overrides.jsonl. Expect 16 pre-command refusals, stage/check/collect routing, parent/path/patch controls and exact-ownership cleanup controls. Production rustain and Docker play no part in those component assertions.

```bash
export FOUNDRY_SOURCE_COMMIT="$(git rev-parse HEAD)"
bash "$W/cargo" "$H/rows.log" -p foundry --features p2-test-support,product-pack-pins --test w2 -- --test-threads=1 --nocapture
bash "$W/cargo" "$H/selected.log" -p foundry --features p2-test-support,product-pack-pins --test selected_review_cli --test selected_review_races
bash "$W/cargo" "$H/unit.log" -p foundry --features product-pack-pins --bin foundry isolation:: -- --skip authenticated_listener_uses_bound_test_upstream
bash "$W/cargo" "$H/default.log" -p foundry --no-default-features --bin foundry isolation::listener::tests::binding_and_budget_precede_transport -- --exact
bash "$W/cargo" "$H/wire.log" -p foundry --features product-pack-pins --bin foundry isolation::listener::tests::authenticated_listener_uses_bound_test_upstream -- --exact
bash "$W/cargo" "$H/proxy-policy.log" -p foundry-watch --lib model_proxy::tests:: -- --test-threads=1
bash "$W/cargo" "$H/result-v3.log" -p foundry-ledger --no-default-features --test b1_product_results -- --test-threads=1
bash "$W/cargo" "$H/review-host.log" -p foundry-line --features p2-test-support,product-pack-pins --lib review_host:: -- --test-threads=1
bash "$W/cargo" "$H/build.log" -p foundry --features p2-test-support,product-pack-pins --bin foundry --test w2 --no-run --message-format=json
python3 -IB "$W/binaries.py" "$H" build.log rows.log selected.log unit.log default.log wire.log proxy-policy.log result-v3.log review-host.log
sha256sum -c "$H/binaries.sha256" > "$H/binary-check.log"
BIN="$PWD/target/w31/debug/foundry"
sha256sum "$BIN" > "$H/controller.sha256"
python3 -IB "$W/components.py" "$H/I01" "$BIN" > "$H/components.log" 2>&1
```

## 4. Reacquire W31 and compare Compose

```bash
for case in default timeout; do
  env -i HOME=/nonexistent PATH=/usr/bin:/bin FOUNDRY_W3_IMAGE="$FOUNDRY_W3_IMAGE" \
    /usr/bin/python3 -IB "$W/host.py" "$H" "$case"
  export FOUNDRY_W3_SOCKET="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["socket"])' "$H/$case/pre-observation.json")"
  docker compose -f deploy/compose.yaml config --no-normalize --format json > "$H/$case/compose.json"
  python3 -IB - "$H/$case" <<'PY'
from pathlib import Path
import json,sys
c=Path(sys.argv[1])
expected=json.loads((c/"render.json").read_bytes())
got=json.loads((c/"compose.json").read_bytes())["services"]["cast"]
# Some Compose versions serialize the memory limit as decimal bytes.
if got.get("mem_limit") in (536870912, "536870912"):
    got["mem_limit"]="512m"
assert got==expected,(got,expected)
PY
done
env -i HOME=/nonexistent PATH=/usr/bin:/bin FOUNDRY_W3_IMAGE="$FOUNDRY_W3_IMAGE" \
  /usr/bin/python3 -IB "$W/host.py" "$H" verify > "$H/w31-verification.log" 2>&1
```

Each host command records the exact compiled fixture and controller argv, binary hashes and environment in invocation.json. It runs w31_private_fixture, then isolation::dispatch::w31::owned_producer. The handler authenticates the owner and service and reserves exactly one producer. The test build paces the actual stage stdin. Before observation the witness records the exact image/render, runtime settings, phase deadlines, claim epoch, fence and journal run in pre-observation.json. Before start the launcher compares inspect and the three embedded file hashes. The child has the normal entrypoint and one model bind. Default is the 480-second ceiling clamped by the W2 control task's 120-second lease. The other setting is 20 seconds. Both guarded tasks must return uncertain with null artifact/head. Preserve I01/overrides.jsonl, I02/child-open.jsonl and controller snapshots, I03/workspaces.jsonl, serve-audit.jsonl and canaries, and I06/proc-self.json, runtime.json, reap.json and output-hashes.jsonl. The custody specimen is an inert private broker file. Current holder/process permissions for a real key require separate operator evidence. The timeout writer must be active near deadline and stable at two distinct post-removal observations. The inherited W31 reader checks the same ID joins. [Internal Docker argv and W31 observation scope](host-measure-w31.md)

## 5. Exercise W32 on the actual stage socket

```bash
for case in w32-zero w32-bind w32-cost w32-redirect w32-loss w32-slow w32-expiry w32-transport w32-transport-denied w32-transport-absent w32-toolchain w32-objects collected-handoff; do
  env -i HOME=/nonexistent PATH=/usr/bin:/bin FOUNDRY_W3_IMAGE="$FOUNDRY_W3_IMAGE" \
    /usr/bin/python3 -IB "$W/host.py" "$H" "$case"
done
```

The test-built controller selects only its private broker socket. The fixture exercises the production broker framing, response/usage parser and redirect behavior with an injected local HTTP connection and synthetic input counter. No production provider or TLS service is contacted. The witness runs the image helper or the stock rustain and its loopback bridge through docker exec in the verified stage ID while PID 1 waits for its guarded input. Secrets travel via private stdin. Before sending a model probe, fixture-endpoints.json records its broker, local upstream and redirect target. Per-case pre-observation.json, test.log, controller-result.json, render/binding/runtime and I04 or I05 JSONL files identify the evidence. Each forwarded attempt records the durable ID, request ID and charge. Denied attempts have independent observation IDs and zero deltas. The synthetic rate is one micro-USD per token, 64 input plus 64 output per hold. Simple accepted responses confirm three synthetic micro-USD. Actual transport replay uses its pinned transcript's usage.

| Cases | Expected outcome |
|---|---|
| zero, bind | None/0 denies. Four wrong bindings with quota available add zero contacts/charges/results. The one correct exchange succeeds once, then a valid new request exhausts the one-call grant. Supported AF_INET and AF_INET6 probes use controlled localhost names and loopback literals. Also issue a fixed UDP A/AAAA query for w32.invalid to a controlled resolver in each supported family. Compare with the exact host answer and resolver contact count. Record libc name resolution and actual errno. External recursive DNS infrastructure is unexercised. |
| cost, redirect | C=128 leaves one call slot after a confirmed cost of 3 and denies the second 128 hold. A 302 contacts the first fixture endpoint once, settles its authoritative synthetic usage, makes zero contacts with the redirect target and returns zero successes. A second fixture owner then revokes and regrants authorize_task through product-scope. Under each scope revision a valid request on the original grant adds zero attempts, contacts and deliveries while budget remains. Preserve I05/authority.jsonl. |
| loss, slow, expiry | After contact the upstream drops the connection or trickles across the absolute 60-second deadline. The call and 128 remain held, actual is null, delivered is zero and same-body retry adds zero. For loss a second controller process replays the original owner request and compares durable producer/attempt counts in restart-accounting.json and restart-result.json. After grant expiry a correct caller adds zero. The sandbox race test runs independent ledger handles against the last available monetary reservation. |
| transport, transport-denied, transport-absent | In the guarded product child the witness launches the installed stock binary through the production bridge on child loopback. Join the measured release hash, direct rustain PID and bridge PID, verified socket ownership, per-POST request IDs, durable attempts, reservations, usage and deliveries. The success case requires two POSTs, two confirmed deliveries, the clean tool subprocess reading fixture.txt, and the exact final text. The 403 case requires one POST/contact/settlement, and zero deliveries. The expired-listener case requires one POST and zero attempts, contacts, charges and deliveries. Both controls require unforced nonzero rustain exit, no additional loopback connection and zero redirect-target contacts. A CLI rejection before the first POST fails the control. |
| toolchain, objects | locked-crate.json records the approved harmless checkout, embedded toolchain/vendor/rustain identities, offline Cargo argv, exit, wall time, sampled tmpfs usage and available cgroup peaks. Missing metrics remain open. git-phases contains separate fresh checks/collection children using the embedded launcher and fixture Git bytes. Compare the full binary patch, wrong parent and wrong paths, worker exit, owner-matched removal and exact-ID absence. These commits came from the fixture. The guarded producer must still end uncertain. |

The collected-handoff case seeds one inert v2 commit through the ledger seal and collect operations. A fresh authenticated handler must recover its selected inspector and finalize the result. A second controller must return the identical result with one producer, one inspection, one result and zero model attempts. Preserve collected-handoff.json, inspector-preflight.json, observed.json, replayed.json and runtime-stage.json.

## 6. Observe successful inspection and seal evidence

```bash
env -i PATH=/usr/bin:/bin HOME="$scratch" TMPDIR="$scratch" FOUNDRY_W3_IMAGE="$FOUNDRY_W3_IMAGE" \
  /usr/bin/python3 -IB crates/foundry/tests/fixtures/selected-review-cli.py "$BIN" \
  --w23-inspections "$H/B5" > "$H/B5.log" 2>&1
for phase in checks collect; do
  src="$H/w32-objects/git-phases/$phase"
  mkdir "$H/B5/$phase"
  cp "$src/runtime-$phase.json" "$H/B5/$phase/runtime.json"
  cp "$src/validated-output.json" "$src/absence.json" "$src/render.json" "$H/B5/$phase/"
done
sha256sum --quiet -c "$H/source.sha256"
sha256sum -c docs/acceptance/w3/w32-freeze.sha256 > "$H/freeze-check.log"
find "$H" -type f ! -name SHA256SUMS -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > "$H/SHA256SUMS"
sha256sum --quiet -c "$H/SHA256SUMS"
```

The normal selected-pack CLI runs the exact image's deterministic Git inspector for passing, held and resumed inspection. B5/{first,held,resumed} each requires validated-output.json with unchanged inspected HEAD, runtime.json with exit zero and matching removal, and absence.json for the exact child. A failure preserves partial evidence and leaves that observation open. Successful inspection and the supplemental Git cases have different provenance from a successful real producer. W33 must reconcile the actual W23 stage/check/collection children. Stop at inert qualification. A real W23 task and a human E01 approval require their separate decisions.
