# B4 W3 entry evidence · 2026-12-14 UTC

Source for A–D below: parent host measurement, `E/b4-w3-entry/host.log` (its own sections are A directory and socket chain :9–16, B preflight :17–19, C disposable target and receipt :20–25, D executable receipt :26–28, E target identity :29–32, F post-checks :33–39). The parent measured at 2026-12-14T23:03:51Z as uid 1000 (`cosmo`), kernel 6.17.0-41-generic, /usr/bin/python3 3.13.7, branch w3-integration at e6636815493bf4e4d021d6338b923b55067d7e61. Only the parent observed the private operands. Report labels in this packet are basename-only identifiers by digest: `task-receipt.out`, `exe-receipt.out`, `preflight-real-socket.out`, all under the private entry directory.

## Tool and input identities

| Operand | Parent-supplied pin | Comparison |
|---|---|---|
| scripts/b4/lane.py | `53bb71ab92eab42b028f858c39a5b5c50d0b55211dfe0d4f21a1ea913a6333da` | Repository SHA-256 matches W2 completion, line 12. |
| scripts/b4/custody.py | `a196adb85dab20feb1031a562a1f2be8f92c7ef0df3ea419f2514b0b43027278` | Repository SHA-256 matches W2 completion, line 15. |
| scripts/b4/observe.py | `bca91d5183b79e8ce8680cbcb28a01da64f07906910cfd72bf1dd0ff5d6a04b6` | Full 64-hex value. The parent's task text carried a 63-character transcription of it; the measurement log and the repository file both give the full digest, confirmed by the parent on 2026-12-15, matching w2-1c-a-report.md:48. |
| docs/acceptance/w3/w23cand-host/qualification.pack | `dd09185a7490df97d08982cc60faa8a02ae47d8d45ab1b4a7f44d4df15204837` | 588 bytes, repository SHA-256 matches. |
| expect-real.json | `8bd4bf303822db464d3012acedb3e89e4341b80e6d44e00bdc23e3c783b600c1` | Parent's 2a host run 4 expectation. |

## A · Real host pathname and offline custody preflight

| No-follow component | Type | Device | Inode | UID | GID | Mode |
|---|---|---:|---:|---:|---:|---|
| / | directory | 2049 | 2 | 0 | 0 | 0755 |
| /run | directory | 28 | 1 | 0 | 0 | 0755 |
| /run/foundry | directory | 28 | 1584121 | 1000 | 1000 | 0755 |
| /run/foundry/providers | directory | 28 | 1584122 | 1000 | 1000 | 0755 |
| /run/foundry/providers/broker.sock | absent | — | — | — | — | — |

The independent Unix listener count at that real path was 0. Conditional root action on the measured host: **none**. Custodian must still supply the trusted provisioning record for `$FOUNDRY_PARENT_OWNER` and `$FOUNDRY_PARENT_MODE`. Both are `$UNDEFINED_IN_CONTRACT` (C:33). Compare to observed metadata at A1. Path availability is evidenced. Listener-start ability remains **NOT MET** because custody service requires an independently bound reader (runbook.md:47–51, w2-2e-attestation.md:41).

Custody preflight used the real socket pathname, a new disposable audit leaf and a **SYNTHETIC** counter. Exit 0, status `ok`. Audit ancestor uid 1000, mode 448 (0700), new-audit.sqlite absent. Socket ancestor uid 1000, mode 493 (0755), socket absent. Counter regular, uid 1000, mode 448 (0700), size 17 bytes, SHA-256 `716269d16f6dab02eee206f253f49afa8ee4f36efcd38ef9f65310edd5a1c61f`. The shell fixture prints 1. Clock difference 198,481,750 ns, within 5 s. Preflight report SHA-256 `3acf303b51977d3694aac4e75eee4fad140052ccf2c17d8e2b8975c60947c5a9`. Counter certification and a real campaign audit remain open.

## B · Disposable target and task-repository receipt

The target is a fresh disposable identity under `E/b4-w3-entry/target/`. The campaign's indexed `$R` and its receipt are NOT MET here: C:38,54 pin the concrete indexed root in `R/manifest.json` before LV01, LV02 uses that root and seals the original receipt before A1 (runbook.md:24,139–147), and A1 then accepts the already-pinned mapping through the proposal digest. This receipt covers the disposable checkout only (host.log:20–25,29–32). Parent ran lane.py verify-task-repo with the pinned qualification.pack and expect-real.json. Exit 0, 26/26 checks true, 0 false. Receipt 8,134 bytes, SHA-256 `3be2bf15fcbfc96385588ba91708781b080d3a12682fac87e9c92c0eb9577443`. Keys: checks, expect, inputs, measured, reasons, result, steps.

| Directory | Device | Inode | UID | GID | Mode | Entries observed |
|---|---:|---:|---:|---:|---|---|
| Disposable target parent | 2049 | 2406371 | 1000 | 1000 | 0700 | — |
| Installed repo | 2049 | 2406374 | 1000 | 1000 | 0700 | .git, Cargo.lock, Cargo.toml, src |

The campaign needs a separate working root, checked preparation manifest and a destination absent at LV02's before-observation. The reader must witness creation, admission and the original actor-bound task receipt before A1 binds the selected index. The disposable repository cannot be reused for admission (runbook.md:24,84–86,139–147). The campaign evidence destination is `A_E = E/allocations/<index>` even for a single named order. Reserving it confers no allocation (w1-contract.md:70).

## C · Executable receipt

Parent ran lane.py describe-executable on the proposed F with source commit b284442d52fa68d12ec6a4a5f3cfe7144480deba and expected SHA-256 `5a1be053ea310339ec6728ab65295567e477e393331ece145e77cd13e7497ddb`. Exit 0, matches true. Size 185,599,400 bytes, st_dev 2049, st_ino 2403883, st_mode 33088 (0100500), uid 1000. Report SHA-256 `862b71bd84172d79aec8dd493f624633c471e3704f32e20a867fdcd1afddfe25`. This measures the opened executable. Independent build provenance, later reopen and executed-process binding are separate comparisons (runbook.md:98–106, w1-contract.md:153).

## D · Post-checks

Parent observed 0 lines of worktree status, 0 bytecode files under scripts/b4 and broker.sock still absent. No listener birth or joined campaign rehearsal was measured.

## Recheck before A1

- Parent and custodian repeat the no-follow directory walk, trusted-parent comparison, absent socket leaf and independent listener count before A1, after reboot and immediately before owned listener start. Stop on a missing binding or changed identity. Recheck the full host observer pin (runbook.md:47–51).
- Compare the archived pricing HTML SHA-256 `16b758afd54ef5975af7f1d4b4b70371a4cbc27ff57182170909b10ea7e46317` against an entry capture at most seven days old. The 2026-12-14T12:10:20Z capture needs renewal for entry after 2026-12-21T12:10:20Z. The recommended window ends at the earlier of a digest change and 2027-01-13T12:10:20Z. Re-certify any change and establish coverage through the effective expiry, including lease and reader margins (w2-2e-price-certificate.md:13,70).
