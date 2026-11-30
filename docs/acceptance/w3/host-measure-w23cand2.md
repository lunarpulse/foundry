# W23 candidate host re-measurement

Run the blocks in order in one Bash shell on the authorized offline host. Each case uses a fresh private fixture database. The guarded producer stops at the tracked pre-Die refusal. The collected-handoff case uses the deterministic Git inspector on a seeded commit. Preserve a failed capture for adjudication. [Frozen oracle](w32-oracle.md) · [Original findings](w23cand-adjudication.md)

## Bind the revised witness to the sealed image and inputs

```bash
set -euo pipefail
umask 077
cd /home/cosmo/worktrees/foundry-w3-integration
test "$(git branch --show-current)" = w3-integration
export FOUNDRY_SOURCE_COMMIT="$(git rev-parse HEAD)"
test "$FOUNDRY_SOURCE_COMMIT" = 554b8ca78fa65f787a0b136f0b52e5080e5c9cce
W="$PWD/docs/acceptance/w3/w23cand"
prior="$PWD/docs/acceptance/w3/w23cand-host"
H="$PWD/docs/acceptance/w3/w23cand-host2"
mkdir -m 700 "$H"
scratch=$(mktemp -d /tmp/w23-host2.XXXXXXXX)
trap 'rm -rf -- "$scratch"' EXIT
export TMPDIR="$scratch" PYTHONDONTWRITEBYTECODE=1 DOCKER_HOST=unix:///var/run/docker.sock
unset DOCKER_CONTEXT BUILDX_BUILDER
printf '%s  %s\n' c093b41a71226951ab83c3aa4a2b76740e19b8c532ee91a4e8eec0de289821f9 "$prior/SHA256SUMS" | sha256sum -c - > "$H/prior-check.log"
sha256sum --quiet -c "$prior/SHA256SUMS"
sha256sum -c docs/acceptance/w3/w32-freeze.sha256 > "$H/freeze-check.log"
awk '$2 ~ /^deploy\// {print}' "$prior/source.sha256" | sha256sum -c - >> "$H/prior-check.log"
python3 -IB "$W/source.py" "$H" > "$H/source-id.log"
sha256sum graphify-out/graph.json graphify-out/GRAPH_REPORT.md > "$H/graph.sha256"

inputs=/home/cosmo/worktrees/w23-inputs
cmp "$inputs/SHA256SUMS" "$prior/input-manifest.sha256"
(cd "$inputs" && sha256sum --quiet -c SHA256SUMS)
cp "$prior"/{input-manifest.sha256,transport-fixture.json,provenance.json,archive.sha256,oci-index.json,docker-save-manifest.json} "$H/"
cp "$prior/image.id" "$H/"
export FOUNDRY_W3_IMAGE="$(cat "$H/image.id")"
test "$FOUNDRY_W3_IMAGE" = sha256:a2aa7a524ce8295890acaeaadeb6abc60cee9600cad38d70bac0cc5d7c85a407
docker image inspect "$FOUNDRY_W3_IMAGE" > "$H/image.json"
docker image inspect foundry-base@sha256:0e9902aecfe4e59359719fbcb14692b87d4e63e05297d5e7485e54b25e8ca90f > "$H/base.json"
python3 -IB - "$prior" "$H" <<'PY'
import json, sys
from pathlib import Path
old, new = map(Path, sys.argv[1:])
for name in ("image.json", "base.json"):
    a, = json.loads((old/name).read_bytes())
    b, = json.loads((new/name).read_bytes())
    assert all(a[key] == b[key] for key in ("Id", "Config", "RootFS"))
PY
bash "$W/cargo" "$H/build.log" -p foundry --features p2-test-support,product-pack-pins --bin foundry --test w2 --no-run --message-format=json
python3 -IB "$W/binaries.py" "$H" build.log
sha256sum --quiet -c "$H/binaries.sha256"
measure() {
  env -i HOME=/nonexistent PATH=/usr/bin:/bin FOUNDRY_W3_IMAGE="$FOUNDRY_W3_IMAGE" \
    /usr/bin/python3 -IB "$W/host.py" "$H" "$1"
}
```

The archive digest and manifests identify the retained November image archive. The two image inspections and compiled executable hashes are fresh. Each invocation records its actual binaries. Each stage records its render, binding and owned container.

## I04 binding and transport denials

```bash
measure w32-bind-only
measure w32-zero
measure w32-transport-denied
measure w32-transport-absent
```

- **w32-bind-only** changes token, run, provider and budget scope independently with headroom. Each denial adds zero. The next valid call yields one broker accept, one HTTP contact, a 128 reservation, charge 3 and one delivery. The next fresh request records the exhausted-call denial.
- **w32-zero** repeats the valid body under the subject's none/0 binding. An unrelated paid fixture order installs the ledger schema. Both observations query the entire real attempts table. Require zero reservations, charge, uncertain hold, deliveries and broker/upstream increments.
- **w32-transport-denied** requires one stock POST, one broker accept and one approved HTTP 403 with confirmed usage, zero deliveries and zero redirect-target contacts. **w32-transport-absent** starts stock after grant expiry and requires one local POST, zero broker accepts, zero HTTP contacts, zero ledger changes and zero deliveries. Both require unforced stock failure.

Inspect the paired snapshots in each I04/test-upstream.jsonl and I04/charges.jsonl with I04/listener.jsonl and I04/results.jsonl. The broker listener counts every accepted connection before reading its frame. Its snapshots also drain queued accepts.

## I05 monetary race, expiry, removal and replay

```bash
measure w32-race
measure w32-expiry
measure w32-loss
```

- **w32-race** gives two calls a total ceiling of 128. Two distinct child PIDs connect the product exchange helper to the same mounted stage socket. A barrier releases both first frames after both connects. Join the two request IDs to the HTTP fixture's observed contender, broker audit and ledger. Require one 128 reservation, one broker accept, one first-endpoint contact, charge 3, one delivered and consumed result, and an unsuccessful contender with no durable attempt.
- **w32-expiry** holds a completed broker reply from a pre-expiry dispatch through the controller's request deadline and grant expiry. The broker then attempts the late write. Compare the pending, expired and released observations in I05/expiry-span.jsonl. The client receives no matching result. One full uncertain hold remains. A fresh post-expiry request adds zero.
- **w32-loss** drops the approved endpoint response, retries the same body, removes the child and replays the original operation in a second controller. Require the same uncertain attempt, 128 held, unknown actual charge, and zero added broker accepts, HTTP contacts or deliveries. Compare I05/restart-span.jsonl with restart-accounting.json and restart-result.json.

Read I05/cases.jsonl, upstream.jsonl, charges.jsonl and results.jsonl in each case. I05/removal-span.jsonl samples the same observer PID, socket inodes, HTTP endpoints and database while the child is live, twice after exact-ID absence, and after controller completion. Compare those samples with I06/reap.json and the matching runtime-stage.json.

## B5 collected-handoff inspector and evidence seal

```bash
measure collected-handoff
phase="$H/B5/collected-handoff"
for name in runtime.json validated-output.json absence.json join.json render.json binding.json; do
  test -s "$phase/$name"
done
cmp "$H/collected-handoff/observed.json" "$H/collected-handoff/replayed.json"
python3 -IB "$W/source.py" "$scratch" > "$scratch/source-id.log"
cmp "$H/candidate.patch" "$scratch/candidate.patch"
cmp "$H/source.sha256" "$scratch/source.sha256"
sha256sum --quiet -c "$H/source.sha256"
sha256sum --quiet -c "$H/graph.sha256"
sha256sum --quiet -c "$H/binaries.sha256"
sha256sum --quiet -c docs/acceptance/w3/w32-freeze.sha256
find "$H" -type f ! -name SHA256SUMS -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > "$H/SHA256SUMS"
sha256sum --quiet -c "$H/SHA256SUMS"
sha256sum "$H/SHA256SUMS"
```

The inspector must exit zero, return clean findings at the seeded collected commit, and remove its owned ID. Its separate absence.json retains the subsequent inspect argv, exit and daemon diagnostic naming that full ID. The second controller must return the same finalized result. The host capture goes to independent W32 adjudication.
