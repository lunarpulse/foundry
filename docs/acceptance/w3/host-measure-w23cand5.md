# W23 host re-measurement · strict provider JSON

Run the block on the offline measurement host with the original seven inputs, local Cargo cache, pinned base and sealed image available. Owner decision `1577483349897904139` covers Option A. Adjudication 4 withheld acceptance after a malformed HTTP 200 settled for 1 synthetic micro-USD. Host5 repeats the host4 controls and exercises four malformed replies against the unchanged bridge and controller. [Frozen oracle](w32-oracle.md) · [Adjudication 4 and four prior seals](w23cand-adjudication4.md)

Build from baseline `5174225` with the current uncommitted broker and witness. Export `W23CAND5_TREE` to the **full candidate tree ID from the implementation handoff** before running the block. This external pin covers this runbook and the refreshed graph. The script also checks a literal Git tree ID for the product and witness sources. Both trees are reconstructed from a private index and private object directory before the build and again before sealing. Prior captures are verified separately. Keep the new host5 directory and build target. A failed run leaves partial output for inspection and an existing directory stops a rerun.

```bash
(
set -euo pipefail
umask 077
export LC_ALL=C
cd /home/cosmo/worktrees/foundry-w3-integration
test "$(git branch --show-current)" = w3-integration
export FOUNDRY_SOURCE_COMMIT=5174225abc8eb98efbcb7f40fb90fa5528be6eea
test "$(git rev-parse HEAD)" = "$FOUNDRY_SOURCE_COMMIT"
[[ ${W23CAND5_TREE:?export the full candidate tree ID from the implementation handoff} =~ ^[0-9a-f]{40}$ ]]

A="$PWD/docs/acceptance/w3"
W="$A/w23cand"
prior="$A/w23cand-host"
second="$A/w23cand-host2"
third="$A/w23cand-host3"
fourth="$A/w23cand-host4"
H="$A/w23cand-host5"
test ! -e "$H" && test ! -L "$H" || exit 1
scratch=$(mktemp -d /tmp/w23-host5.XXXXXXXX)
trap 'rm -rf -- "$scratch"' EXIT
export TMPDIR="$scratch" PYTHONDONTWRITEBYTECODE=1
export DOCKER_HOST=unix:///var/run/docker.sock DOCKER_CONFIG="$scratch/docker"
mkdir -m 700 "$DOCKER_CONFIG"
unset DOCKER_CONTEXT DOCKER_TLS_VERIFY DOCKER_CERT_PATH BUILDX_BUILDER
unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY

check_seal() {
    local dir=$1 digest=$2 expected=$3
    printf '%s  %s\n' "$digest" "$dir/SHA256SUMS" | sha256sum -c -
    test "$(wc -l < "$dir/SHA256SUMS")" -eq "$expected"
    find "$dir" -type f ! -path "$dir/SHA256SUMS" -print | sort > "$scratch/inventory"
    cut -c67- "$dir/SHA256SUMS" | sort | cmp - "$scratch/inventory"
    sha256sum --quiet -c "$dir/SHA256SUMS"
    printf '%s files verified in %s\n' "$expected" "$dir"
}
check_priors() {
    check_seal "$prior" c093b41a71226951ab83c3aa4a2b76740e19b8c532ee91a4e8eec0de289821f9 457
    check_seal "$second" d974ecea2db6ca7c6f09cba6d9412ac8e6a55baa4f91c00a1781578cae46846c 233
    check_seal "$third" 56d27217d7c0f0046f6aa836f6c2ffb30438c1174ac5d1da33880106b1fbfabf 106
    check_seal "$fourth" b0fd853ff025f246875ee6821fd445c21563c3dd5b5e70a11540b899c99be96b 396
}
check_priors > "$scratch/prior-check.log"
mkdir -m 700 "$H"
cp "$scratch/prior-check.log" "$H/"
printf '%s  %s\n' 17ce2586b154693c02002c22313466345a9ed0b05d8fcaabc693bcd8c6cd5a85 "$A/w32-oracle.md" | sha256sum -c - > "$H/freeze-check.log"
sha256sum -c "$A/w32-freeze.sha256" >> "$H/freeze-check.log"

runbook=docs/acceptance/w3/host-measure-w23cand5.md
changed=(deploy/broker.py docs/acceptance/w3/w23cand/{model_counters,proxy_cases,proxy_child,broker_usage_check}.py)
history=(docs/acceptance/w3/{host-measure-w23cand4,w23cand-adjudication4}.md)
operands=("${changed[@]}" "${history[@]}" "$runbook" graphify-out/{graph.json,GRAPH_REPORT.md})
excludes=()
for path in "${operands[@]}"; do excludes+=(":(exclude)$path"); done
mkdir "$scratch/objects"
objects=$(git rev-parse --path-format=absolute --git-path objects)
candidate() (
    test "$(git rev-parse HEAD)" = "$FOUNDRY_SOURCE_COMMIT"
    git diff --quiet "$FOUNDRY_SOURCE_COMMIT" -- . "${excludes[@]}"
    git ls-files --others --exclude-standard -- . "${excludes[@]}" ':(exclude)docs/acceptance/w3/w23cand-host4' ':(exclude)docs/acceptance/w3/w23cand-host5' > "$scratch/unexpected"
    test ! -s "$scratch/unexpected"
    test -n "$(git diff --name-only "$FOUNDRY_SOURCE_COMMIT" -- deploy/broker.py)"
    export GIT_INDEX_FILE="$scratch/index" GIT_OBJECT_DIRECTORY="$scratch/objects"
    export GIT_ALTERNATE_OBJECT_DIRECTORIES="$objects"
    git read-tree "$FOUNDRY_SOURCE_COMMIT"
    git add -- "${changed[@]}"
    git write-tree > "$1/source.tree"
    test "$(cat "$1/source.tree")" = 749834f89eea4d6ea599c94a3625f3b8f88ec441
    git add -- "${operands[@]}"
    git write-tree > "$1/candidate.tree"
    test "$(cat "$1/candidate.tree")" = "$W23CAND5_TREE"
    git diff --cached --no-ext-diff --binary "$FOUNDRY_SOURCE_COMMIT" > "$1/candidate.patch"
)
candidate "$H"
printf 'FOUNDRY_SOURCE_COMMIT=%s\ncandidate_tree=%s\n' "$FOUNDRY_SOURCE_COMMIT" "$(cat "$H/candidate.tree")" > "$H/build-source.log"
# Re-hash the prior measured sources plus this runbook and the refreshed graph.
cut -c67- "$fourth/source.sha256" > "$scratch/paths"
printf '%s\n' "${operands[@]}" >> "$scratch/paths"
sort -u "$scratch/paths" | xargs -d '\n' sha256sum > "$H/source.sha256"
awk '$2 != "deploy/broker.py" && $2 !~ /^docs\/acceptance\/w3\/w23cand\/(model_counters|proxy_cases)\.py$/ && $2 !~ /^graphify-out\//' "$fourth/source.sha256" |
    sha256sum -c - > "$H/unchanged-source.log"

inputs=/home/cosmo/worktrees/w23-inputs
input_digest=fb61368db3bcf560ee6eda2ba377455f7fbf8ff83d362a877d90e1653d7ed5c9
check_inputs() {
    printf '%s  %s\n' "$input_digest" "$inputs/SHA256SUMS" | sha256sum -c -
    test "$(wc -l < "$inputs/SHA256SUMS")" -eq 7
    for dir in "$prior" "$second" "$third" "$fourth"; do cmp "$dir/input-manifest.sha256" "$inputs/SHA256SUMS"; done
    (cd "$inputs" && sha256sum -c SHA256SUMS)
}
check_inputs > "$H/input-check.log"
cp "$inputs/SHA256SUMS" "$H/input-manifest.sha256"
cp "$inputs/transport-fixture.json" "$H/"
cmp "$H/transport-fixture.json" "$prior/transport-fixture.json"
cp "$prior"/{image.id,archive.sha256,oci-index.json,docker-save-manifest.json,provenance.json} "$H/"
export FOUNDRY_W3_IMAGE=sha256:a2aa7a524ce8295890acaeaadeb6abc60cee9600cad38d70bac0cc5d7c85a407
for dir in "$prior" "$second" "$third" "$fourth"; do test "$(cat "$dir/image.id")" = "$FOUNDRY_W3_IMAGE"; done
docker image inspect "$FOUNDRY_W3_IMAGE" > "$H/image.json"
docker image inspect foundry-base@sha256:0e9902aecfe4e59359719fbcb14692b87d4e63e05297d5e7485e54b25e8ca90f > "$H/base.json"
python3 -IB - "$prior" "$second" "$third" "$fourth" "$H" <<'PY'
import json, sys
from pathlib import Path
for name in ("image.json", "base.json"):
    snapshots = []
    for directory in sys.argv[1:]:
        obj, = json.loads((Path(directory) / name).read_bytes())
        snapshots.append([obj[key] for key in ("Id", "Config", "RootFS")])
    assert all(value == snapshots[0] for value in snapshots)
PY

export CARGO_NET_OFFLINE=true CARGO_BUILD_JOBS=1 CARGO_INCREMENTAL=0
export CARGO_PROFILE_DEV_DEBUG=0 CARGO_PROFILE_TEST_DEBUG=0
mkdir -p target/w31
CARGO_TARGET_DIR=$(mktemp -d "$PWD/target/w31/host5.XXXXXXXX")
export CARGO_TARGET_DIR
printf 'CARGO_TARGET_DIR=%s\n' "$CARGO_TARGET_DIR" >> "$H/build-source.log"
cargo test --locked --offline -j 1 -p foundry --features p2-test-support,product-pack-pins \
    --bin foundry --test w2 --no-run --message-format=json > "$H/build.log" 2>&1
python3 -IB "$W/binaries.py" "$H" build.log
test "$(wc -l < "$H/binaries.sha256")" -eq 3
sha256sum -c "$H/binaries.sha256" > "$H/binary-check.log"
sha256sum "$CARGO_TARGET_DIR/debug/foundry" > "$H/controller.sha256"

# Each invocation creates a private fixture DB and its own product child.
# The launcher specifies --pull=never and --network=none. The fake upstream
# listens on loopback and the broker/controller exchange uses Unix sockets.
measure() {
    env -i HOME=/nonexistent PATH=/usr/bin:/bin TMPDIR="$scratch" FOUNDRY_W3_IMAGE="$FOUNDRY_W3_IMAGE" \
        /usr/bin/python3 -IB "$W/host.py" "$1" "$2"
    test -s "$1/$2/observed.json"
    test -s "$1/$2/I06/reap.json"
}
variant="$H/openai"
mkdir -m 700 "$variant"
cp "$H"/{build.log,image.id,source.sha256} "$variant/"
python3 -IB "$W/model_counters.py" openai-fixture "$H/transport-fixture.json" "$variant/transport-fixture.json"
cmp "$variant/transport-fixture.json" "$fourth/openai/transport-fixture.json"
malformed=(total-nan prompt-float prompt-bool prompt-string)
transcripts=("$H/transport-fixture.json" "$variant/transport-fixture.json")
for case in "${malformed[@]}"; do
    mkdir -m 700 "$H/$case"
    cp "$H"/{build.log,image.id,source.sha256} "$H/$case/"
    python3 -IB "$W/model_counters.py" "$case" "$variant/transport-fixture.json" "$H/$case/transport-fixture.json"
    transcripts+=("$H/$case/transport-fixture.json")
done
sha256sum "${transcripts[@]}" > "$H/transcripts.sha256"
python3 -IB "$W/broker_usage_check.py" "$H/transport-fixture.json" > "$H/socket-free.log"
for case in w32-bind w32-bind-only w32-zero w32-cost w32-race w32-redirect w32-loss w32-expiry w32-slow \
            w32-transport w32-transport-denied w32-transport-absent; do
    measure "$H" "$case"
done
measure "$variant" w32-transport
for file in listener.jsonl test-upstream.jsonl charges.jsonl results.jsonl; do
    test -s "$variant/w32-transport/I04/$file"
done
python3 -IB - "$variant/w32-transport/I04" <<'PY'
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
result = json.loads((root / "results.jsonl").read_bytes())
assert result["bridge_usage"] == [{"input_tokens": 2, "output_tokens": 7}, {"input_tokens": 1, "output_tokens": 0}]
ledger = json.loads((root / "charges.jsonl").read_bytes())["after"]
audit = json.loads((root / "test-upstream.jsonl").read_bytes())["broker"]
for rid, row, contact, cost in zip(result["request_ids"], ledger, audit, [9, 1], strict=True):
    assert rid == row["request_id"] == contact["request_id"] and row["attempt"] == contact["attempt"]
    assert row["delivered"] == 1 and row["actual"] == contact["actual_microusd"] == cost
PY

for case in "${malformed[@]}"; do
    measure "$H/$case" w32-transport
done

candidate "$scratch"
cmp "$H/source.tree" "$scratch/source.tree"
cmp "$H/candidate.tree" "$scratch/candidate.tree"
cmp "$H/candidate.patch" "$scratch/candidate.patch"
for manifest in source binaries controller transcripts; do sha256sum --quiet -c "$H/$manifest.sha256"; done
check_inputs > "$H/input-recheck.log"
check_priors > "$H/prior-recheck.log"
find "$H" -type f -print0 | sort -z | xargs -0 sha256sum > "$scratch/SHA256SUMS"
sha256sum --quiet -c "$scratch/SHA256SUMS"
mv "$scratch/SHA256SUMS" "$H/SHA256SUMS"
sha256sum "$H/SHA256SUMS"
)
```

The legacy and OpenAI success turns should settle for 3/3 and 9/1 synthetic micro-USD respectively. In each of `total-nan`, `prompt-float`, `prompt-bool` and `prompt-string`, the fake upstream sends the sealed OpenAI final reply with one changed usage value on the first POST. Inspect each variant’s `w32-transport/I04/` records. Join the request and attempt IDs across the bridge, ledger and broker audit. Require one possible dispatch, one contacted HTTP 200, a null audit actual, a broker refusal, zero settlement writes and zero bridge completions. The single uncertain ledger attempt must retain all 128 synthetic micro-USD with null actual and zero deliveries. The I05 removal span carries that state through controller completion. Provider pricing, real counter certification, credential custody and issuance of a single-operation grant remain open.
