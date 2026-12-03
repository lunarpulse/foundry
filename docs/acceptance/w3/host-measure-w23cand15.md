# W23 host re-measurement · conflicting JSON members

At a cap of 84, reversing two `disable_thinking` members in the custodian’s file changed a settlement of 13 into a refusal before dispatch. Cycle 15 requires each object member name to be unique after JSON escape decoding. This applies to the file read at startup, the controller frame, the embedded request and the provider reply. Earlier cycles already refused duplicate usage, billable counts and tool-call translation fields. A cycle-14 HTTP 200 with duplicate names inside unrelated metadata still settled at 3. The new check extends refusal to that case. The frozen W32 oracle and Option A decision (1577483349897904139) apply. [Adjudication 14 and fourteen prior seals](w23cand-adjudication14.md) · [Frozen oracle](w32-oracle.md)

Run the fenced Bash block under `env -i` on the offline measurement host. Supply the host’s build `HOME` and `PATH` and set `W23CAND15_TREE` to the full worktree ID in the implementation handoff. This external pin covers both uncommitted runbooks, adjudication 14, the sealed host14 capture and the cycle-13 ledger receipt. The broker and witness source tree is `daa1d0f891f6e474af63dd14f1950913f32a3c1a` on baseline `04010e4b`. The script checks both trees before building and sealing, reuses the seven approved inputs and sealed image, and records the rebuilt controller digest. Keep the host15 directory and build target. A failed run leaves partial output for inspection and an existing directory stops a rerun.

```bash
(
set -euo pipefail
umask 077
export LC_ALL=C
cd /home/cosmo/worktrees/foundry-w3-integration
test "$(git branch --show-current)" = w3-integration
export FOUNDRY_SOURCE_COMMIT=04010e4ba88a93acc5b97f2ca3aef1803d92c3a3
test "$(git rev-parse HEAD)" = "$FOUNDRY_SOURCE_COMMIT"
[[ ${W23CAND15_TREE:?export the full candidate tree ID from the implementation handoff} =~ ^[0-9a-f]{40}$ ]]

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
twelfth="$A/w23cand-host12"
thirteenth="$A/w23cand-host13"
fourteenth="$A/w23cand-host14"
H="$A/w23cand-host15"
test ! -e "$H" && test ! -L "$H" || exit 1
scratch=$(mktemp -d /tmp/w23-host15.XXXXXXXX)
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
    check_seal "$twelfth" 3bddb3f6863bc4de20288c90020778478bbf31f5f6b3f438492c0363122b3dcf 1669
    check_seal "$thirteenth" 3d1b5b8e644fb0140eff10034d729e3dfb547fb8c1e2c99de156ab2cee8ec517 1886
    check_seal "$fourteenth" 20c04497ec85ce23c193dd3f26edd25d69de84daf6f00c7c92b81a38493d1a29 1948
}
check_priors > "$scratch/prior-check.log"
mkdir -m 700 "$H"
cp "$scratch/prior-check.log" "$H/"
printf '%s  %s\n' 17ce2586b154693c02002c22313466345a9ed0b05d8fcaabc693bcd8c6cd5a85 "$A/w32-oracle.md" | sha256sum -c - > "$H/freeze-check.log"
sha256sum -c "$A/w32-freeze.sha256" >> "$H/freeze-check.log"

runbook=docs/acceptance/w3/host-measure-w23cand15.md
changed=(deploy/broker.py docs/acceptance/w3/w23cand/{broker_usage_check,model_counters,proxy_cases}.py)
# HEAD predates the host14 run. Pin its runbook, adjudication and complete
# capture along with the pre-existing cycle-13 receipt.
capture14=docs/acceptance/w3/w23cand-host14
receipt=.hermes/evidence/2026-12-02-w23-translate/ledger-probes.log
printf '%s  %s\n' f1a0cab07421a3d5905d6374c98075f1deb55889387a7c312bf97a9c1fb723ef "$receipt" | sha256sum -c -
operands=("${changed[@]}" "$runbook" "$receipt" docs/acceptance/w3/{host-measure-w23cand14,w23cand-adjudication14}.md)
excludes=()
for path in "${operands[@]}" "$capture14"; do excludes+=(":(exclude)$path"); done
mkdir "$scratch/objects"
objects=$(git rev-parse --path-format=absolute --git-path objects)
candidate() (
    test "$(git rev-parse HEAD)" = "$FOUNDRY_SOURCE_COMMIT"
    export GIT_INDEX_FILE="$scratch/index" GIT_OBJECT_DIRECTORY="$scratch/objects"
    export GIT_ALTERNATE_OBJECT_DIRECTORIES="$objects"
    git read-tree "$FOUNDRY_SOURCE_COMMIT"
    git diff --quiet "$FOUNDRY_SOURCE_COMMIT" -- . "${excludes[@]}"
    git ls-files --others --exclude-standard -- . "${excludes[@]}" ':(exclude)docs/acceptance/w3/w23cand-host15' > "$scratch/unexpected"
    test ! -s "$scratch/unexpected"
    git add -- "${changed[@]}"
    git write-tree > "$1/source.tree"
    test "$(cat "$1/source.tree")" = daa1d0f891f6e474af63dd14f1950913f32a3c1a
    git add -- "${operands[@]}" "$capture14"
    git write-tree > "$1/candidate.tree"
    test "$(cat "$1/candidate.tree")" = "$W23CAND15_TREE"
    git diff --cached --no-ext-diff --binary "$FOUNDRY_SOURCE_COMMIT" > "$1/candidate.patch"
)
candidate "$H"
printf 'FOUNDRY_SOURCE_COMMIT=%s\ncandidate_tree=%s\n' "$FOUNDRY_SOURCE_COMMIT" "$(cat "$H/candidate.tree")" > "$H/build-source.log"
# Re-hash the prior measured sources plus this runbook and the existing graph.
cut -c67- "$fourteenth/source.sha256" > "$scratch/paths"
printf '%s\n' "${operands[@]}" "$capture14/SHA256SUMS" >> "$scratch/paths"
sort -u "$scratch/paths" | xargs -d '\n' sha256sum > "$H/source.sha256"
awk '$2 != "deploy/broker.py" && $2 != "docs/acceptance/w3/w23cand/broker_usage_check.py"' "$fourteenth/source.sha256" |
    sha256sum -c - > "$H/unchanged-source.log"

inputs=/home/cosmo/worktrees/w23-inputs
input_digest=fb61368db3bcf560ee6eda2ba377455f7fbf8ff83d362a877d90e1653d7ed5c9
check_inputs() {
    printf '%s  %s\n' "$input_digest" "$inputs/SHA256SUMS" | sha256sum -c -
    test "$(wc -l < "$inputs/SHA256SUMS")" -eq 7
    for dir in "$prior" "$second" "$third" "$fourth" "$fifth" "$sixth" "$seventh" "$eighth" "$ninth" "$tenth" "$eleventh" "$twelfth" "$thirteenth" "$fourteenth"; do cmp "$dir/input-manifest.sha256" "$inputs/SHA256SUMS"; done
    (cd "$inputs" && sha256sum -c SHA256SUMS)
}
check_inputs > "$H/input-check.log"
cp "$inputs/SHA256SUMS" "$H/input-manifest.sha256"
cp "$inputs/transport-fixture.json" "$H/"
cmp "$H/transport-fixture.json" "$prior/transport-fixture.json"
cmp "$H/transport-fixture.json" "$fourteenth/transport-fixture.json"
cp "$prior"/{image.id,archive.sha256,oci-index.json,docker-save-manifest.json,provenance.json} "$H/"
export FOUNDRY_W3_IMAGE=sha256:a2aa7a524ce8295890acaeaadeb6abc60cee9600cad38d70bac0cc5d7c85a407
for dir in "$prior" "$second" "$third" "$fourth" "$fifth" "$sixth" "$seventh" "$eighth" "$ninth" "$tenth" "$eleventh" "$twelfth" "$thirteenth" "$fourteenth"; do test "$(cat "$dir/image.id")" = "$FOUNDRY_W3_IMAGE"; done
docker image inspect "$FOUNDRY_W3_IMAGE" > "$H/image.json"
docker image inspect foundry-base@sha256:0e9902aecfe4e59359719fbcb14692b87d4e63e05297d5e7485e54b25e8ca90f > "$H/base.json"
python3 -IB - "$prior" "$second" "$third" "$fourth" "$fifth" "$sixth" "$seventh" "$eighth" "$ninth" "$tenth" "$eleventh" "$twelfth" "$thirteenth" "$fourteenth" "$H" <<'PY'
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
CARGO_TARGET_DIR=$(mktemp -d "$PWD/target/w31/host15.XXXXXXXX")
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
cmp "$variant/transport-fixture.json" "$fourteenth/openai/transport-fixture.json"
refusals=(total-nan prompt-float prompt-bool prompt-string truncated-200 conflicting-302 conflicting-403)
transcripts=("$H/transport-fixture.json" "$variant/transport-fixture.json")
for case in "${refusals[@]}"; do
    mkdir -m 700 "$H/$case"
    cp "$H"/{build.log,image.id,source.sha256} "$H/$case/"
    python3 -IB "$W/model_counters.py" "$case" "$variant/transport-fixture.json" "$H/$case/transport-fixture.json"
    cmp "$H/$case/transport-fixture.json" "$fourteenth/$case/transport-fixture.json"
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
for case in "${chunk_cases[@]}" "${boundary_cases[@]}" "${status_cases[@]}" "${header_cases[@]}" "${line_cases[@]}" "${length_cases[@]}"; do
    cmp "$H/$case/transport-fixture.json" "$fourteenth/$case/transport-fixture.json"
done
integer_cases=(integer-ignored-4300 integer-ignored-4301 integer-ignored-10000 integer-ignored-65000 integer-nested integer-padded integer-billable)
for case in "${integer_cases[@]}"; do
    mkdir -m 700 "$H/$case"
    cp "$H"/{build.log,image.id,source.sha256} "$H/$case/"
    python3 -IB "$W/model_counters.py" "$case" "$variant/transport-fixture.json" "$H/$case/transport-fixture.json"
    transcripts+=("$H/$case/transport-fixture.json")
done
for case in "${integer_cases[@]}"; do
    cmp "$H/$case/transport-fixture.json" "$fourteenth/$case/transport-fixture.json"
done
bridge_cases=(indexed-thinking-disabled thinking-turn2-400)
for case in "${bridge_cases[@]}"; do
    mkdir -m 700 "$H/$case"
    cp "$H"/{build.log,image.id,source.sha256} "$H/$case/"
    python3 -IB "$W/model_counters.py" "$case" "$variant/transport-fixture.json" "$H/$case/transport-fixture.json"
    cmp "$H/$case/transport-fixture.json" "$fourteenth/$case/transport-fixture.json"
    transcripts+=("$H/$case/transport-fixture.json")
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
first, final = load("openai")["turns"]
for case in ("integer-ignored-4300", "integer-ignored-4301", "integer-ignored-10000",
             "integer-ignored-65000", "integer-nested", "integer-padded", "integer-billable"):
    turns = load(case)["turns"]
    entity = turns[-1].pop("response_wire")
    assert len(entity.encode()) <= 65536
    decoded = json.loads(entity, parse_int=str)
    counts = decoded["usage"]
    if case == "integer-billable":
        assert turns == [{"request_contains": first["request_contains"]}]
        assert counts["prompt_tokens"] == "7" * 5000
        counts["prompt_tokens"] = "1"
    else:
        assert turns[0].pop("response_wire") == json.dumps(first["response"])
        assert turns == [first, final]
        if case == "integer-padded":
            assert " " * 5000 + "1," in entity
        elif case == "integer-nested":
            assert counts.pop("reference") == [{"values": ["-" + "7" * 5000]}]
        else:
            assert counts.pop("reference") == "7" * int(case.rsplit("-", 1)[1])
    assert decoded == json.loads(json.dumps(final["response"]), parse_int=str)
for case in ("indexed-thinking-disabled", "thinking-turn2-400"):
    fixture = load(case)
    disabled = case == "indexed-thinking-disabled"
    assert (fixture.pop("disable_thinking", None) is True) == disabled
    first, final = fixture["turns"]
    assert first.pop("expect_disabled") is final.pop("expect_disabled") is disabled
    wire = json.loads(first.pop("response_wire"))
    call, = wire["choices"][0]["message"]["tool_calls"]
    assert call.pop("index") == 47 and wire == first["response"]
    if disabled:
        assert final.pop("response_wire") == json.dumps(final["response"]) and fixture == load("openai")
    else:
        assert wire["choices"][0]["message"].pop("reasoning_content") == "fixture reasoning"
        assert wire == load("openai")["turns"][0]["response"]
        assert final["status"] == 400 and "reasoning_content" in json.loads(final["response_wire"])["error"]["message"]

FIXTURES
test "${#transcripts[@]}" -eq 52
sha256sum "${transcripts[@]}" > "$H/transcripts.sha256"
python3 -IB "$W/broker_usage_check.py" "$H/transport-fixture.json" > "$H/socket-free.log"
test "$(wc -l < "$H/socket-free.log")" -eq 203
head -n 189 "$H/socket-free.log" | cmp - "$fourteenth/socket-free.log"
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

for case in "${refusals[@]}" "${chunk_cases[@]}" "${boundary_cases[@]}" "${status_cases[@]}" "${header_cases[@]}" "${line_cases[@]}" "${length_cases[@]}" "${integer_cases[@]}" "${bridge_cases[@]}"; do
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
                     ("header-bare-cr", 200), ("length-conflict", 200), ("length-over", 200),
                     ("integer-billable", 200)):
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
# Derive both returned digests independently from the sealed OpenAI control.
import hashlib
turns = json.loads((root / "openai/transport-fixture.json").read_bytes())["turns"]
bridge = [{"input_tokens": 2, "output_tokens": 7}, {"input_tokens": 1, "output_tokens": 0}]
digests = []
for turn, mapped in zip(turns, bridge, strict=True):
    original = json.dumps(turn["response"])
    usage = json.dumps(turn["response"]["usage"])
    assert original.count(usage) == 1
    body = original.replace(usage, json.dumps(mapped, separators=(",", ":"))).encode()
    digests.append(hashlib.sha256(body).hexdigest())
assert digests[-1] == "78947b7b495122c448269b15e32b8721960607758d23f8e04bf05267706e8fee"
for case in ("integer-ignored-4300", "integer-ignored-4301", "integer-ignored-10000",
             "integer-ignored-65000", "integer-nested", "integer-padded"):
    result = evidence(case, "results.jsonl")
    assert result["verified_peer"] and result["complete"] and result["matched"] and result["exit"] == 0
    assert result["posts"] == 2 and result["bridge_usage"] == bridge
    sample = evidence(case, "test-upstream.jsonl")["after"]
    last = (root / case / "w32-transport/I05/removal-span.jsonl").read_text().splitlines()[-1]
    finished = json.loads(last)
    assert finished["phase"] == "controller-finished" and finished["join"] == result["join"]
    final = finished["sample"]
    assert final["first_requests"] == final["broker_requests"] == 2 and final["broker_errors"] == []
    assert final["reply"] == sample["reply"] == {"settlement_writes": 2, "body_sha256": digests}
    ledger = final["ledger"]
    assert ledger["charged"] == 10 and ledger["delivered"] == 2 and ledger["uncertain_hold"] == 0
    assert final["broker_audit"] == sample["broker_audit"]
    for rid, row, audit, cost in zip(result["request_ids"], ledger["attempts"], final["broker_audit"], (9, 1), strict=True):
        assert rid == row["request_id"] == audit["request_id"] and row["attempt"] == audit["attempt"]
        assert audit["http_status"] == 200 and json.loads(audit["observed_statuses"]) == [200]
        assert row["state"] == "settled" and row["delivered"] == audit["contacted"] == audit["possible_dispatch"] == 1
        assert row["actual"] == audit["actual_microusd"] == cost
for case in ("indexed-thinking-disabled", "thinking-turn2-400"):
    disabled = case == "indexed-thinking-disabled"
    statuses = [200, 200 if disabled else 400]
    costs = [9, 1 if disabled else None]
    result = evidence(case, "results.jsonl")
    assert result["verified_peer"] and result["posts"] == 2 and not result["forced_stop"]
    assert result["complete"] == result["matched"] == disabled and result["exit"] == int(not disabled)
    deliveries = 2 if disabled else 1
    assert result["bridge_usage"] == bridge[:deliveries]
    last = (root / case / "w32-transport/I05/removal-span.jsonl").read_text().splitlines()[-1]
    finished = json.loads(last)
    assert finished["phase"] == "controller-finished" and finished["join"] == result["join"]
    sample = finished["sample"]
    assert sample["first"] == sample["first_requests"] == sample["broker_requests"] == 2
    assert sample["broker_errors"] == ([] if disabled else ["ValueError"])
    ledger = sample["ledger"]
    assert ledger["charged"] == (10 if disabled else 9) and ledger["delivered"] == deliveries
    assert ledger["uncertain_hold"] == (0 if disabled else 128)
    turns = json.loads((root / case / "transport-fixture.json").read_bytes())["turns"]
    expected = []
    for turn, counts in zip(turns[:deliveries], bridge[:deliveries], strict=True):
        control = turn["response"]
        original = json.dumps(control)
        usage = json.dumps(control["usage"])
        assert original.count(usage) == 1
        exact = original.replace(usage, json.dumps(counts, separators=(",", ":"))).encode()
        expected.append(hashlib.sha256(exact).hexdigest())
    assert sample["reply"] == {"settlement_writes": deliveries, "body_sha256": expected}
    for rid, row, audit, status, cost in zip(result["request_ids"], ledger["attempts"],
                                             sample["broker_audit"], statuses, costs, strict=True):
        assert rid == row["request_id"] == audit["request_id"] and row["attempt"] == audit["attempt"]
        assert row["reserved"] == 128 and audit["possible_dispatch"] == audit["contacted"] == 1
        assert audit["http_status"] == status and json.loads(audit["observed_statuses"]) == [status]
        assert row["state"] == ("settled" if status == 200 else "uncertain")
        assert row["actual"] == audit["actual_microusd"] == cost and row["delivered"] == int(status == 200)

BOUNDARIES

# Every measured child from host14 must have a fresh counterpart.
find "$fourteenth" -name observed.json -printf '%P\n' | sort > "$scratch/prior-invocations"
find "$H" -name observed.json -printf '%P\n' | sort > "$scratch/invocations"
test "$(wc -l < "$scratch/invocations")" -eq 63
cmp "$scratch/prior-invocations" "$scratch/invocations"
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
check_seal "$H" "$(sha256sum "$H/SHA256SUMS" | cut -d' ' -f1)" "$(wc -l < "$H/SHA256SUMS")"
sha256sum "$H/SHA256SUMS"
)
```

Repeat all 63 host14 invocations, compare all 52 reused transcripts byte for byte and run all 203 socket-free checks. The first 189 observations must match host14. Preserve the two stock indexed tool-call conversations, including the turn-two HTTP 400, full 128 uncertain hold and zero deliveries on that attempt.

Six on-disk startup cases cover both Boolean orders, an identical repeated path, a repeated policy origin and two escaped spellings of the setting. Require a nonzero process exit with a duplicate-key diagnostic before any socket operation, counter input or audit creation. Unique absent and false settings bind the in-memory listener, count and forward the original 84 bytes and settle at 13. A unique true setting counts 115 bytes, forwards exactly those bytes at cap 115 and refuses before dispatch at cap 84.

The two ambiguous controller inputs refuse before counting. The two ambiguous HTTP 200 replies record one contact, status history `[200]`, NULL audit actual and zero settlement frames. All amounts use synthetic fixture rates. Host15 measurement and the resulting seal are inputs to independent adjudication.
