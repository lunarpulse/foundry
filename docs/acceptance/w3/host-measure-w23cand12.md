# W23 host re-measurement · bounded provider lengths

Adjudication 11 measured a complete 176-byte legacy reply that retained its 128 reservation when its Content-Length grew from 4,300 to 4,301 digits. Cycle 12 checks decimal length and hexadecimal chunk-size conversion against the entity budget. Each successful legacy turn must settle 3 and preserve every byte. The frozen W32 expectations and Option A decision (1577483349897904139) apply. [Adjudication 11 and eleven prior seals](w23cand-adjudication11.md) · [Frozen oracle](w32-oracle.md)

Run the fenced Bash block under `env -i` on the offline measurement host. Supply the host's build `HOME` and `PATH` and set `W23CAND12_TREE` to the full candidate tree ID printed in the implementation handoff. This external pin covers the runbook itself. The broker and witness source tree is `3de387c2965786dcc7733aa21760be3c63414c1e` on baseline `5174225`. The script checks both trees before building and before sealing. It reuses the seven approved inputs, local Cargo cache, pinned base and sealed image, then records the rebuilt controller digest. Keep the host12 directory and build target. A failed run leaves partial output for inspection and an existing directory stops a rerun.

```bash
(
set -euo pipefail
umask 077
export LC_ALL=C
cd /home/cosmo/worktrees/foundry-w3-integration
test "$(git branch --show-current)" = w3-integration
export FOUNDRY_SOURCE_COMMIT=5174225abc8eb98efbcb7f40fb90fa5528be6eea
test "$(git rev-parse HEAD)" = "$FOUNDRY_SOURCE_COMMIT"
[[ ${W23CAND12_TREE:?export the full candidate tree ID from the implementation handoff} =~ ^[0-9a-f]{40}$ ]]

A="$PWD/docs/acceptance/w3"
W="$A/w23cand"
prior="$A/w23cand-host"
second="$A/w23cand-host2"
third="$A/w23cand-host3"
fourth="$A/w23cand-host4"
fifth="$A/w23cand-host5"
sixth="$A/w23cand-host6"
seventh="$A/w23cand-host7"
eighth="$A/w23cand-host8"
ninth="$A/w23cand-host9"
tenth="$A/w23cand-host10"
eleventh="$A/w23cand-host11"
H="$A/w23cand-host12"
test ! -e "$H" && test ! -L "$H" || exit 1
scratch=$(mktemp -d /tmp/w23-host12.XXXXXXXX)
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
    check_seal "$fifth" b06709eab1485610890ce4f0aed9b174532252d86f78573017de0fb029d49922 522
    check_seal "$sixth" b20a7a2fe68cc8c417104c367a60e389b30b2265e64684e722858b1310f9f459 615
    check_seal "$seventh" 1229bc77a45248866fa765029fdf67e11b6660c63fe4ce84e1823e53d38774e8 801
    check_seal "$eighth" 2d93596917d57132dde4ea0cb29b37c0c861cfcaa5b93f792c364d435cf4446c 956
    check_seal "$ninth" a36beccf05d8d6a957cdd5040924f10e664e657780ce7862ef1bf4243a526f23 1142
    check_seal "$tenth" 75aa9ec58b16db0b573e4ee950ecb22e36cc5042670ac7fe309122892598fb26 1266
    check_seal "$eleventh" 11c2758080145d58375fd250ccec3ca8c697cc610105611a4be5f0c0d3a958b2 1390
}
check_priors > "$scratch/prior-check.log"
mkdir -m 700 "$H"
cp "$scratch/prior-check.log" "$H/"
printf '%s  %s\n' 17ce2586b154693c02002c22313466345a9ed0b05d8fcaabc693bcd8c6cd5a85 "$A/w32-oracle.md" | sha256sum -c - > "$H/freeze-check.log"
sha256sum -c "$A/w32-freeze.sha256" >> "$H/freeze-check.log"

runbook=docs/acceptance/w3/host-measure-w23cand12.md
changed=(deploy/broker.py docs/acceptance/w3/w23cand/{model_counters,proxy_cases,proxy_child,broker_usage_check,components}.py)
history=(docs/acceptance/w3/{host-measure-w23cand4,w23cand-adjudication4,host-measure-w23cand5,w23cand-adjudication5,host-measure-w23cand6,w23cand-adjudication6,host-measure-w23cand7,w23cand-adjudication7,host-measure-w23cand8,w23cand-adjudication8,host-measure-w23cand9,w23cand-adjudication9,host-measure-w23cand10,w23cand-adjudication10,host-measure-w23cand11,w23cand-adjudication11}.md)
operands=("${changed[@]}" "${history[@]}" "$runbook" graphify-out/{graph.json,GRAPH_REPORT.md})
excludes=()
for path in "${operands[@]}"; do excludes+=(":(exclude)$path"); done
mkdir "$scratch/objects"
objects=$(git rev-parse --path-format=absolute --git-path objects)
candidate() (
    test "$(git rev-parse HEAD)" = "$FOUNDRY_SOURCE_COMMIT"
    git diff --quiet "$FOUNDRY_SOURCE_COMMIT" -- . "${excludes[@]}"
    git ls-files --others --exclude-standard -- . "${excludes[@]}" ':(exclude)docs/acceptance/w3/w23cand-host4' ':(exclude)docs/acceptance/w3/w23cand-host5' ':(exclude)docs/acceptance/w3/w23cand-host6' ':(exclude)docs/acceptance/w3/w23cand-host7' ':(exclude)docs/acceptance/w3/w23cand-host8' ':(exclude)docs/acceptance/w3/w23cand-host9' ':(exclude)docs/acceptance/w3/w23cand-host10' ':(exclude)docs/acceptance/w3/w23cand-host11' ':(exclude)docs/acceptance/w3/w23cand-host12' > "$scratch/unexpected"
    test ! -s "$scratch/unexpected"
    test -n "$(git diff --name-only "$FOUNDRY_SOURCE_COMMIT" -- deploy/broker.py)"
    export GIT_INDEX_FILE="$scratch/index" GIT_OBJECT_DIRECTORY="$scratch/objects"
    export GIT_ALTERNATE_OBJECT_DIRECTORIES="$objects"
    git read-tree "$FOUNDRY_SOURCE_COMMIT"
    git add -- "${changed[@]}"
    git write-tree > "$1/source.tree"
    test "$(cat "$1/source.tree")" = 3de387c2965786dcc7733aa21760be3c63414c1e
    git add -- "${operands[@]}"
    git write-tree > "$1/candidate.tree"
    test "$(cat "$1/candidate.tree")" = "$W23CAND12_TREE"
    git diff --cached --no-ext-diff --binary "$FOUNDRY_SOURCE_COMMIT" > "$1/candidate.patch"
)
candidate "$H"
printf 'FOUNDRY_SOURCE_COMMIT=%s\ncandidate_tree=%s\n' "$FOUNDRY_SOURCE_COMMIT" "$(cat "$H/candidate.tree")" > "$H/build-source.log"
# Re-hash the prior measured sources plus this runbook and the existing graph.
cut -c67- "$eleventh/source.sha256" > "$scratch/paths"
printf '%s\n' "${operands[@]}" >> "$scratch/paths"
sort -u "$scratch/paths" | xargs -d '\n' sha256sum > "$H/source.sha256"
awk '$2 != "deploy/broker.py" && $2 !~ /^docs\/acceptance\/w3\/w23cand\/(model_counters|broker_usage_check)\.py$/ && $2 !~ /^graphify-out\//' "$eleventh/source.sha256" |
    sha256sum -c - > "$H/unchanged-source.log"

inputs=/home/cosmo/worktrees/w23-inputs
input_digest=fb61368db3bcf560ee6eda2ba377455f7fbf8ff83d362a877d90e1653d7ed5c9
check_inputs() {
    printf '%s  %s\n' "$input_digest" "$inputs/SHA256SUMS" | sha256sum -c -
    test "$(wc -l < "$inputs/SHA256SUMS")" -eq 7
    for dir in "$prior" "$second" "$third" "$fourth" "$fifth" "$sixth" "$seventh" "$eighth" "$ninth" "$tenth" "$eleventh"; do cmp "$dir/input-manifest.sha256" "$inputs/SHA256SUMS"; done
    (cd "$inputs" && sha256sum -c SHA256SUMS)
}
check_inputs > "$H/input-check.log"
cp "$inputs/SHA256SUMS" "$H/input-manifest.sha256"
cp "$inputs/transport-fixture.json" "$H/"
cmp "$H/transport-fixture.json" "$prior/transport-fixture.json"
cp "$prior"/{image.id,archive.sha256,oci-index.json,docker-save-manifest.json,provenance.json} "$H/"
export FOUNDRY_W3_IMAGE=sha256:a2aa7a524ce8295890acaeaadeb6abc60cee9600cad38d70bac0cc5d7c85a407
for dir in "$prior" "$second" "$third" "$fourth" "$fifth" "$sixth" "$seventh" "$eighth" "$ninth" "$tenth" "$eleventh"; do test "$(cat "$dir/image.id")" = "$FOUNDRY_W3_IMAGE"; done
docker image inspect "$FOUNDRY_W3_IMAGE" > "$H/image.json"
docker image inspect foundry-base@sha256:0e9902aecfe4e59359719fbcb14692b87d4e63e05297d5e7485e54b25e8ca90f > "$H/base.json"
python3 -IB - "$prior" "$second" "$third" "$fourth" "$fifth" "$sixth" "$seventh" "$eighth" "$ninth" "$tenth" "$eleventh" "$H" <<'PY'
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
CARGO_TARGET_DIR=$(mktemp -d "$PWD/target/w31/host12.XXXXXXXX")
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
cmp "$variant/transport-fixture.json" "$eleventh/openai/transport-fixture.json"
refusals=(total-nan prompt-float prompt-bool prompt-string truncated-200 conflicting-302 conflicting-403)
transcripts=("$H/transport-fixture.json" "$variant/transport-fixture.json")
for case in "${refusals[@]}"; do
    mkdir -m 700 "$H/$case"
    cp "$H"/{build.log,image.id,source.sha256} "$H/$case/"
    python3 -IB "$W/model_counters.py" "$case" "$variant/transport-fixture.json" "$H/$case/transport-fixture.json"
    cmp "$H/$case/transport-fixture.json" "$eleventh/$case/transport-fixture.json"
    transcripts+=("$H/$case/transport-fixture.json")
done
chunk_cases=(chunked-plain chunked-ows chunked-no-zero chunked-bad-size chunked-bad-delimiter chunked-short-trailer)
boundary_cases=(interim-103 interim-100 persistent-length no-content-204 not-modified-304)
status_cases=(switch-101 status-four-digits status-leading-zero status-nondigit status-missing-sp reset-content-205)
header_cases=(header-stall-200 header-stall-103-200 header-conflicting-length header-parser-defect)
line_cases=(first-status-stall header-bare-lf status-bare-lf header-bare-cr)
length_cases=(length-pad-16 length-pad-4300 length-pad-4301 length-pad-65519 length-list length-repeated length-split-65530 length-conflict length-over)
for case in "${chunk_cases[@]}" "${boundary_cases[@]}" "${status_cases[@]}" "${header_cases[@]}" "${line_cases[@]}" "${length_cases[@]}"; do
    mkdir -m 700 "$H/$case"
    cp "$H"/{build.log,image.id,source.sha256} "$H/$case/"
    python3 -IB "$W/model_counters.py" "$case" "$H/transport-fixture.json" "$H/$case/transport-fixture.json"
    transcripts+=("$H/$case/transport-fixture.json")
done
for case in "${chunk_cases[@]}" "${boundary_cases[@]}" "${status_cases[@]}" "${header_cases[@]}" "${line_cases[@]}"; do
    cmp "$H/$case/transport-fixture.json" "$eleventh/$case/transport-fixture.json"
done
python3 -IB - "$H" <<'FIXTURES'
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
def load(case):
    return json.loads((root / case / "transport-fixture.json").read_bytes())
plain, padded = load("chunked-plain"), load("chunked-ows")
for original, control, ows in zip(load(".")["turns"], plain["turns"], padded["turns"], strict=True):
    assert original["response"] == control["response"]
    assert control.pop("transfer_encoding") == "chunked" and ows.pop("transfer_encoding") == "chunked \t"
assert plain == padded
for code in (100, 103):
    interim = load(f"interim-{code}")
    for turn in interim["turns"]:
        assert turn.pop("interim_status") == code
    assert interim == load("chunked-plain")
for turn, original in zip(load("persistent-length")["turns"], load(".")["turns"], strict=True):
    assert turn.pop("persistent") is True
    body = json.dumps(original["response"])
    size = len(body.encode())
    assert turn.pop("response_wire") == body and turn.pop("content_length") == f"{size}, {size}"
    assert turn == original
reset, = load("reset-content-205")["turns"]
control, = load("no-content-204")["turns"]
assert reset.pop("status") == 205 and control.pop("status") == 204 and reset == control
switch, = load("switch-101")["turns"]
assert switch["persistent"] and switch["response_wire"] == ""
assert switch["response_head"] == "HTTP/1.1 101 Switching Protocols\r\nConnection: Upgrade\r\nUpgrade: fixture\r\n\r\n"
body = json.dumps(load(".")["turns"][-1]["response"])
for case, status_line in (("status-four-digits", "HTTP/1.1 2000 OK"), ("status-leading-zero", "HTTP/1.1 0200 OK"),
                          ("status-nondigit", "HTTP/1.1 2_00 OK"), ("status-missing-sp", "HTTP/1.1\t200 OK")):
    turn, = load(case)["turns"]
    assert turn["response_wire"] == body
    assert turn["response_head"] == f"{status_line}\r\nContent-Length: {len(body.encode())}\r\n\r\n"
final_line = "HTTP/1.1 200 OK\r\n"
for case, prelude in (("header-stall-200", ""), ("header-stall-103-200", "HTTP/1.1 103 Early Hints\r\n\r\n")):
    turn, = load(case)["turns"]
    assert turn["response_head"] == prelude + final_line and turn["response_wire"] == ""
    assert turn["persistent"] and turn["stall_headers"]
size = len(body.encode())
for case, field in (("header-conflicting-length", f"Content-Length: {size + 1}"), ("header-parser-defect", "Missing colon")):
    turn, = load(case)["turns"]
    assert turn["response_head"] == final_line + f"Content-Length: {size}\r\n{field}\r\n\r\n"
    assert turn["response_wire"] == body
partial, = load("first-status-stall")["turns"]
assert partial["response_head"] == "HTTP/1" and partial["response_wire"] == ""
assert partial["persistent"] and partial["stall_headers"] and partial["status"] is None
for case, status_end, field_end in (("header-bare-lf", "\r\n", "\n"), ("status-bare-lf", "\n", "\r\n"),
                                    ("header-bare-cr", "\r\n", "\r")):
    turn, = load(case)["turns"]
    assert turn["response_head"] == f"HTTP/1.1 200 OK{status_end}Content-Length: {size}\r\nX-Fixture: final{field_end}\r\n"
    assert turn["response_wire"] == body
assert size == 176
for case, width in (("length-pad-16", 16), ("length-pad-4300", 4300), ("length-pad-4301", 4301),
                    ("length-pad-65519", 65519), ("length-list", None), ("length-repeated", None),
                    ("length-split-65530", None)):
    for original, turn in zip(load(".")["turns"], load(case)["turns"], strict=True):
        entity = json.dumps(original["response"])
        length = str(len(entity.encode()))
        if width is not None:
            space = "" if width == 65519 else " "
            field = "Content-Length:" + space + length.zfill(width)
        elif case == "length-list":
            field = f"Content-Length: {length}, 0{length}"
        elif case == "length-repeated":
            field = f"Content-Length: {length}\r\nContent-Length: 0{length}"
        else:
            field = f"Content-Length: {length.zfill(32764)}\r\nContent-Length: {length.zfill(32766)}"
        assert turn.pop("response_head") == final_line + field + "\r\n\r\n"
        assert turn.pop("response_wire") == entity and turn.pop("persistent") is True and turn == original
for case, field in (("length-conflict", "Content-Length: 176\r\nContent-Length: 0177"),
                    ("length-over", "Content-Length: 00065537")):
    turn, = load(case)["turns"]
    assert turn["persistent"] and turn["response_wire"] == body
    assert turn["response_head"] == final_line + field + "\r\n\r\n"
FIXTURES
sha256sum "${transcripts[@]}" > "$H/transcripts.sha256"
python3 -IB "$W/broker_usage_check.py" "$H/transport-fixture.json" > "$H/socket-free.log"
test "$(wc -l < "$H/socket-free.log")" -eq 151
head -n 122 "$H/socket-free.log" | cmp - "$eleventh/socket-free.log"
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

for case in "${refusals[@]}" "${chunk_cases[@]}" "${boundary_cases[@]}" "${status_cases[@]}" "${header_cases[@]}" "${line_cases[@]}" "${length_cases[@]}"; do
    measure "$H/$case" w32-transport
done

python3 -IB - "$H" <<'BOUNDARIES'
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
def evidence(case, file):
    return json.loads((root / case / "w32-transport/I04" / file).read_bytes())
control = evidence("chunked-plain", "test-upstream.jsonl")["after"]["reply"]
length_controls = ("length-pad-16", "length-pad-4300", "length-pad-4301", "length-pad-65519",
                   "length-list", "length-repeated", "length-split-65530")
for case in ("interim-103", "interim-100", "persistent-length", *length_controls):
    sample = evidence(case, "test-upstream.jsonl")["after"]
    assert sample["first_requests"] == sample["broker_requests"] == 2
    assert sample["reply"] == control and control["settlement_writes"] == 2
    assert sample["broker_errors"] == []
    for row, audit in zip(sample["ledger"]["attempts"], sample["broker_audit"], strict=True):
        history = [int(case.split("-")[1]), 200] if case.startswith("interim-") else [200]
        assert json.loads(audit["observed_statuses"]) == history
        assert audit["http_status"] == 200 and row["actual"] == audit["actual_microusd"] == 3
    if case in length_controls:
        result = evidence(case, "results.jsonl")
        last = (root / case / "w32-transport/I05/removal-span.jsonl").read_text().splitlines()[-1]
        finished = json.loads(last)
        assert finished["phase"] == "controller-finished" and finished["join"] == result["join"]
        final = finished["sample"]
        assert final["broker_audit"] == sample["broker_audit"] and final["reply"] == control
        ledger = final["ledger"]
        assert ledger["charged"] == 6 and ledger["delivered"] == 2 and ledger["uncertain_hold"] == 0
        assert result["verified_peer"] and result["complete"] and result["matched"] and result["exit"] == 0
        for rid, row, audit in zip(result["request_ids"], ledger["attempts"], final["broker_audit"], strict=True):
            assert rid == row["request_id"] == audit["request_id"] and audit["attempt"] == row["attempt"]
            assert row["state"] == "settled" and row["delivered"] == audit["contacted"] == 1
            assert row["actual"] == audit["actual_microusd"] == 3
for case, status in (("no-content-204", 204), ("not-modified-304", 304), ("reset-content-205", 205),
                     ("switch-101", 101), ("status-four-digits", "raw:2000"), ("status-leading-zero", "raw:0200"),
                     ("status-nondigit", "raw:2_00"), ("status-missing-sp", "raw:200"),
                     ("header-stall-200", 200), ("header-stall-103-200", 200),
                     ("header-conflicting-length", 200), ("header-parser-defect", 200),
                     ("first-status-stall", None), ("header-bare-lf", 200), ("status-bare-lf", "raw:200"),
                     ("header-bare-cr", 200), ("length-conflict", 200), ("length-over", 200)):
    sample = evidence(case, "test-upstream.jsonl")["after"]
    assert sample["first_requests"] == sample["first"] == sample["broker_requests"] == 1
    audit, = sample["broker_audit"]
    assert audit["contacted"] == audit["possible_dispatch"] == 1 and audit["http_status"] == status
    history = [] if status is None else [status]
    if case == "header-stall-103-200":
        history = [103, 200]
    assert json.loads(audit["observed_statuses"]) == history
    error = "TimeoutError" if case in ("header-stall-200", "header-stall-103-200", "first-status-stall") else "ValueError"
    assert audit["actual_microusd"] is None and sample["broker_errors"] == [error]
    assert sample["reply"]["settlement_writes"] == 0
    last = (root / case / "w32-transport/I05/removal-span.jsonl").read_text().splitlines()[-1]
    finished = json.loads(last)
    result = evidence(case, "results.jsonl")
    assert finished["phase"] == "controller-finished" and finished["join"] == result["join"]
    assert result["request_ids"] == [audit["request_id"]] and result["posts"] == 1
    assert result["exit"] == 1 and not result["forced_stop"] and not result["complete"] and result["bridge_usage"] == []
    final = finished["sample"]
    assert final["first"] == final["first_requests"] == final["broker_accepts"] == final["broker_requests"] == 1
    assert final["broker_audit"] == [audit] and final["reply"]["settlement_writes"] == 0
    ledger = finished["sample"]["ledger"]
    row, = ledger["attempts"]
    assert row["attempt"] == audit["attempt"] and row["request_id"] == audit["request_id"]
    assert row["state"] == "uncertain" and row["actual"] is None
    assert row["reserved"] == ledger["uncertain_hold"] == 128 and ledger["delivered"] == ledger["charged"] == 0
BOUNDARIES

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

Repeat all 45 host11 invocations and compare all 34 reused transcripts byte-for-byte. Nine new stock invocations cover four padded widths, equal lengths on one line and on separate lines, two equal fields containing 65,530 digits in total, a conflict and a length of 65,537. For each success, join both deliveries to the audit and ledger through controller completion and require the same two body digests as the legacy chunked control. Each refusal must retain one uncertain 128 reservation, NULL audit and ledger actuals, zero settlement writes and zero deliveries.

A single 65,530-digit value denotes 176 at the numeric parser. Its shortest complete field is 65,547 bytes. The socket-free witness checks that field's line-length refusal, the maximum legal single-field width of 65,519 digits, and all-zero lengths. An all-zero length frames an empty entity, which reaches JSON decoding and cannot settle. A 65,530-digit hexadecimal chunk size fits its shorter line and returns the original 176 bytes. All amounts are synthetic. Real provider pricing, counter certification, credential custody and grant issuance remain open.
