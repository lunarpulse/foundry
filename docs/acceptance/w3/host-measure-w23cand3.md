# W23 candidate host re-measurement · three I05 denials

Run the Bash block verbatim from the authorized offline Docker host. It measures the sequential cost denial, the original grant after revoke and regrant, and the same-body retry after a slow partial response. Each invocation uses its own guarded product child, stage socket, fixture grant, database and continuously accepting broker. The tracked pre-Die refusal is part of the fixture. [Frozen oracle](w32-oracle.md) · [Open finding](w23cand-adjudication2.md) · [Earlier re-measurement](host-measure-w23cand2.md)

The script creates a fresh sibling capture and a fresh local Cargo target. Keep both for adjudication. An existing capture directory stops the run. A failed case leaves its partial evidence in place and stops before sealing.

```bash
(
set -euo pipefail
umask 077
export LC_ALL=C
cd /home/cosmo/worktrees/foundry-w3-integration
test "$(git branch --show-current)" = w3-integration
export FOUNDRY_SOURCE_COMMIT="$(git rev-parse HEAD)"
test "$FOUNDRY_SOURCE_COMMIT" = 554b8ca78fa65f787a0b136f0b52e5080e5c9cce

A="$PWD/docs/acceptance/w3"
W="$A/w23cand"
prior="$A/w23cand-host"
second="$A/w23cand-host2"
H="$A/w23cand-host3"
scratch=$(mktemp -d /home/cosmo/.hermes/cache/scratch/w23-host3.XXXXXXXX)
trap 'rm -rf -- "$scratch"' EXIT
export TMPDIR="$scratch" PYTHONDONTWRITEBYTECODE=1
export DOCKER_HOST=unix:///var/run/docker.sock
unset DOCKER_CONTEXT BUILDX_BUILDER

check_seal() {
    local dir=$1 digest=$2 expected=$3
    printf '%s  %s\n' "$digest" "$dir/SHA256SUMS" | sha256sum -c -
    test "$(wc -l < "$dir/SHA256SUMS")" -eq "$expected"
    sha256sum --quiet -c "$dir/SHA256SUMS"
    find "$dir" -type f ! -path "$dir/SHA256SUMS" -print | sort > "$scratch/inventory"
    cut -c67- "$dir/SHA256SUMS" | sort | cmp - "$scratch/inventory"
    printf '%s files verified in %s\n' "$expected" "$dir"
}
check_priors() {
    check_seal "$prior" c093b41a71226951ab83c3aa4a2b76740e19b8c532ee91a4e8eec0de289821f9 457
    check_seal "$second" d974ecea2db6ca7c6f09cba6d9412ac8e6a55baa4f91c00a1781578cae46846c 233
}
check_priors > "$scratch/prior-check.log"
mkdir -m 700 "$H"
cp "$scratch/prior-check.log" "$H/"
printf 'FOUNDRY_SOURCE_COMMIT=%s\n' "$FOUNDRY_SOURCE_COMMIT" > "$H/build-source.log"
printf '%s  %s\n' 17ce2586b154693c02002c22313466345a9ed0b05d8fcaabc693bcd8c6cd5a85 "$A/w32-oracle.md" | sha256sum -c - > "$H/freeze-check.log"
sha256sum -c "$A/w32-freeze.sha256" >> "$H/freeze-check.log"
python3 -IB "$W/source.py" "$H" > "$H/source-id.log"
product_inputs() { awk '$2 ~ /^(crates\/|deploy\/|Cargo\.lock$)/' "$1"; }
product_inputs "$second/source.sha256" > "$scratch/previous-product"
product_inputs "$H/source.sha256" | cmp - "$scratch/previous-product"
sha256sum graphify-out/graph.json graphify-out/GRAPH_REPORT.md > "$H/graph.sha256"

inputs=/home/cosmo/worktrees/w23-inputs
printf '%s  %s\n' fb61368db3bcf560ee6eda2ba377455f7fbf8ff83d362a877d90e1653d7ed5c9 "$inputs/SHA256SUMS" | sha256sum -c - > "$H/input-check.log"
cmp "$inputs/SHA256SUMS" "$prior/input-manifest.sha256"
cmp "$inputs/SHA256SUMS" "$second/input-manifest.sha256"
test "$(wc -l < "$inputs/SHA256SUMS")" -eq 7
(cd "$inputs" && sha256sum -c SHA256SUMS) >> "$H/input-check.log"
cp "$inputs/SHA256SUMS" "$H/input-manifest.sha256"
cp "$prior"/{image.id,archive.sha256,oci-index.json,docker-save-manifest.json,provenance.json} "$H/"
export FOUNDRY_W3_IMAGE="$(cat "$H/image.id")"
test "$FOUNDRY_W3_IMAGE" = sha256:a2aa7a524ce8295890acaeaadeb6abc60cee9600cad38d70bac0cc5d7c85a407
cmp "$H/image.id" "$second/image.id"
docker image inspect "$FOUNDRY_W3_IMAGE" > "$H/image.json"
docker image inspect foundry-base@sha256:0e9902aecfe4e59359719fbcb14692b87d4e63e05297d5e7485e54b25e8ca90f > "$H/base.json"
python3 -IB - "$prior" "$second" "$H" <<'PY'
import json, sys
from pathlib import Path
for filename in ("image.json", "base.json"):
    inspections = []
    for directory in sys.argv[1:]:
        obj, = json.loads((Path(directory) / filename).read_bytes())
        inspections.append(tuple(obj[k] for k in ("Id", "Config", "RootFS")))
    assert inspections[0] == inspections[1] == inspections[2]
PY

export CARGO_NET_OFFLINE=true CARGO_BUILD_JOBS=1 CARGO_INCREMENTAL=0
export CARGO_PROFILE_DEV_DEBUG=0 CARGO_PROFILE_TEST_DEBUG=0
mkdir -p target/w31
CARGO_TARGET_DIR=$(mktemp -d "$PWD/target/w31/host3.XXXXXXXX")
export CARGO_TARGET_DIR
printf 'CARGO_TARGET_DIR=%s\n' "$CARGO_TARGET_DIR" >> "$H/build-source.log"
cargo test --locked --offline -j 1 -p foundry --features p2-test-support,product-pack-pins \
    --bin foundry --test w2 --no-run --message-format=json > "$H/build.log" 2>&1
python3 -IB "$W/binaries.py" "$H" build.log
sha256sum -c "$H/binaries.sha256" > "$H/binary-check.log"
test "$(wc -l < "$H/binaries.sha256")" -eq 3
test -x "$CARGO_TARGET_DIR/debug/foundry"

for case in w32-cost w32-redirect w32-slow; do
    env -i HOME=/nonexistent PATH=/usr/bin:/bin FOUNDRY_W3_IMAGE="$FOUNDRY_W3_IMAGE" \
        /usr/bin/python3 -IB "$W/host.py" "$H" "$case"
    for file in cases.jsonl upstream.jsonl charges.jsonl results.jsonl removal-span.jsonl denial-span.json; do
        test -s "$H/$case/I05/$file"
    done
done
test -s "$H/w32-redirect/I05/authority.jsonl"

python3 -IB "$W/source.py" "$scratch" > "$scratch/source-id.log"
cmp "$H/candidate.patch" "$scratch/candidate.patch"
cmp "$H/source.sha256" "$scratch/source.sha256"
sha256sum --quiet -c "$H/source.sha256"
sha256sum --quiet -c "$H/graph.sha256"
sha256sum --quiet -c "$H/binaries.sha256"
sha256sum --quiet -c "$A/w32-freeze.sha256"
check_priors > "$H/prior-recheck.log"
find "$H" -type f -print0 | sort -z | xargs -0 sha256sum > "$scratch/SHA256SUMS"
mv "$scratch/SHA256SUMS" "$H/SHA256SUMS"
sha256sum --quiet -c "$H/SHA256SUMS"
sha256sum "$H/SHA256SUMS"
)
```

## Reading the three windows

In each I05/upstream.jsonl row, `before` and `after` identify the same observer PID, listening sockets and database. Each listener drains queued accepts under its counter lock. The row records six listener deltas. `broker_accepts` counts Unix accepts before parsing and `broker_requests` counts decoded frames before broker policy validation. `first` and `redirect_target` count TCP accepts, while `first_requests` and `redirect_requests` count parsed HTTP requests at the respective endpoints. The broker also tallies frames by request ID. Each row’s `broker_requests_for_id` is the change for that ID, including a repeated ID in the slow retry. Each row joins to the client PID, request ID and the paired charges and results by observation ID.

| Case | First request | Subsequent windows |
|---|---|---|
| w32-cost | One broker accept and frame, one approved HTTP 200, reservation 128, confirmed charge 3 and one matching delivery. | A fresh request needs 128 with one slot and 125 units left. All six contact increments, new reservations, charges and deliveries must be zero. |
| w32-redirect | The host opens one target TCP connection as a reachability control. The approved POST then returns 302 with one reservation of 128, charge 3, zero added target contacts and zero deliveries. | The second owner revokes and regrants authority. Each request under the original grant adds zero across all six counters and leaves accounting unchanged. Join both requests to the ordered scope receipts. |
| w32-slow | A partial HTTP 200 trickles past the client deadline. One broker accept and frame, one approved HTTP request, one slot consumed, unknown actual charge, full uncertain hold of 128 and zero delivered bytes. | The same-body retry has the first request ID. It adds zero across all six counters, reservations and deliveries. The uncertain hold persists. |

I05/denial-span.json compares the first billable request's closing snapshot with the final snapshot after controller completion and the billable broker handler’s return. The handler’s monotonic finish time is recorded alongside that snapshot. The three reports link all four denials to their individual before/after pairs. Compare I05/removal-span.jsonl and I06/reap.json for the live and post-removal samples on the same owned child. The retained archive files identify the previously sealed image archive. Image inspections, executable hashes and case counters are fresh observations. A passing script supplies evidence for independent adjudication.
