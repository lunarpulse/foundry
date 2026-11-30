#!/usr/bin/python3 -I
"""W3 entry point for a supplied detached checkout."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import runpy
import sys

CARGO = "/opt/foundry/toolchain/bin/cargo"
CLIENT = "/opt/foundry/model-client"


def git(*argv):
    return subprocess.check_output(["/usr/bin/git", "--no-replace-objects", "-c",
                                    "core.hooksPath=/dev/null", *argv], env=clean_env())


def clean_env():
    return {k: v for k, v in os.environ.items() if not k.startswith("FOUNDRY_PROXY_")}


def head():
    return git("rev-parse", "--verify", "HEAD^{commit}").decode().strip()


def producer(task, base, binding):
    if (task["kind"] != "code-change-v2" or task["base_commit"] != base
            or task["max_fix_generations"] != 0 or task["max_model_calls"] != 2
            or task["checks"] != [{"argv": ["git", "diff", "--check"], "timeout_secs": 30}]):
        raise ValueError("producer profile")
    if not Path("Cargo.lock").is_file() or Path("Cargo.lock").is_symlink():
        raise ValueError("missing locked crate")
    scratch = Path("/work/.w23")
    scratch.mkdir(mode=0o700)
    for name in ("cargo", "target", "tmp", "sessions"):
        (scratch / name).mkdir(mode=0o700)
    env = dict(clean_env(), PATH="/opt/foundry/toolchain/bin:/usr/bin:/bin",
               CARGO_HOME=str(scratch / "cargo"), CARGO_TARGET_DIR=str(scratch / "target"),
               TMPDIR=str(scratch / "tmp"), XDG_CACHE_HOME=str(scratch / "sessions"),
               CARGO_NET_OFFLINE="true", CARGO_BUILD_JOBS="1", CARGO_INCREMENTAL="0",
               GIT_AUTHOR_NAME="Foundry Die", GIT_COMMITTER_NAME="Foundry Die",
               GIT_AUTHOR_EMAIL="die@foundry.local", GIT_COMMITTER_EMAIL="die@foundry.local")
    prompt = ("Edit the current checkout to satisfy this canonical task. Change only "
              "allowed paths. Leave changes uncommitted. Task data follows.\n"
              + json.dumps(task, ensure_ascii=False))
    result = runpy.run_path(CLIENT)["ask"](binding, prompt, env, scratch)
    if result["exit"] or not result["complete"]:
        raise ValueError("model exchange failed")
    if head() != base:
        raise ValueError("unexpected agent commit")
    subprocess.run([CARGO, "--config", 'source.crates-io.replace-with="w3-vendor"',
                    "--config", 'source.w3-vendor.directory="/opt/foundry/vendor"',
                    "check", "--locked", "--offline", "-j1"], env=env, check=True, timeout=180)
    git("reset", "-q", base)
    # Stage literal files only. Refuse a directory pathspec widening a grant.
    paths = task["allowed_paths"]
    if any(Path(p).is_dir() for p in paths):
        raise ValueError("directory path")
    for path in paths:
        if os.path.lexists(path) or git("ls-files", "--", path):
            git("--literal-pathspecs", "add", "-A", "--", path)
    if not git("diff", "--cached", "--name-only", "-z"):
        raise ValueError("empty result")
    subprocess.run(["/usr/bin/git", "-c", "core.hooksPath=/dev/null", "commit", "--no-gpg-sign",
                    "-qm", "Apply admitted code change"], env=env, check=True)
    commit = head()
    if git("rev-list", "--parents", "-1", commit).decode().split() != [commit, base]:
        raise ValueError("parent mismatch")
    return {"findings": False, "produced_commit": commit}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--profile", required=True, choices=["coding"])
    parser.add_argument("--task", required=True)
    parser.add_argument("--base", required=True)
    args = parser.parse_args()
    binding = None
    if args.task == "producer:authorized-producer":
        import ctypes
        if ctypes.CDLL(None).prctl(4, 0, 0, 0, 0) != 0:
            raise OSError("bridge custody")
        raw = sys.stdin.buffer.read(65537)
        if len(raw) > 65536:
            raise ValueError("binding limit")
        binding = json.loads(raw)
    sys.stdin.close()
    manifest = json.loads(Path("input-manifest.json").read_bytes())
    stage = json.loads(Path("stage-input.json").read_bytes())
    base = args.base
    detached = subprocess.run(["/usr/bin/git", "symbolic-ref", "-q", "HEAD"], env=clean_env(),
                              stdout=subprocess.DEVNULL).returncode == 1
    if (not detached or git("rev-parse", "--show-toplevel").strip() != b"/work" or Path.cwd() != Path("/work") or not re.fullmatch("[0-9a-f]{40}", base)
            or base != head() or base != manifest["base"] or base != stage["artifact_commit"]
            or args.profile != manifest["profile"] or manifest["fix_context"]
            or args.task != manifest["task"] or args.task != stage["role"] + ":" + stage["stage_id"]):
        raise ValueError("stage binding")
    if args.task == "producer:authorized-producer":
        output = producer(json.loads(Path("code-change-task.json").read_bytes()), base, binding)
    elif stage["role"] in ("verify", "lens"):
        # The selected pack explicitly names the only supported deterministic
        # inspection. Unknown lenses cannot acquire a passing verdict.
        if bytes(stage["lens_bytes"]) != b"git diff --check HEAD^ HEAD\n\n":
            raise ValueError("unsupported inspection lens")
        git("diff", "--no-ext-diff", "--no-textconv", "--check", base + "^", base, "--")
        output = {"findings": False, "inspected_commit": head(), "verdict_categories": []}
    else:
        raise ValueError("unsupported stage")
    with open("die-output.json", "x") as dest:
        json.dump(output, dest)


if __name__ == "__main__":
    main()
