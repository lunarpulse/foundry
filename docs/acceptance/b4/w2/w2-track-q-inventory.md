# B4 W2 · Track Q non-money inventory

**Status.** Owner-free preparation for the non-money annex. Nothing here is a DQ result: no signature verification, image or OCI comparison, extraction, build, pull, acquisition or artifact execution was performed. All DQ rows keep `NOT-RUN` and this inventory earns zero DQ credit. Track L stays held and the L→Q order is intact. [C:105–115,347–393; plan:110–111]

**Authorship.** Measured and written by the parent on 2026-12-13 under owner continuation `1581637348616048862` within scope `1580236605610921985`. It is parent evidence until the W2 boundary adjudication reviews it. The rustain v0.6.0 release is the owner's own publication, so publisher trust is an owner dependency rather than a third-party one. [plan:110]

## 1 · Sources

| Item | Location | Parent measurement | Local file metadata |
|---|---|---|---|
| Stock Linux x86_64 binary | `/home/cosmo/foundry/.hermes/evidence/w23-real.uThb2Mew/rustain` | SHA-256 `22086c623e344bd4e0f82b1892aed11042cea86852909e4017c3d0f4c82dc13b` | 40,195,280 B, mode 0555, owner cosmo, mtime 2026-11-30T14:28:44Z |
| Same binary | `/home/cosmo/worktrees/w23-inputs/rustain` | same SHA-256 | 40,195,280 B, mode 0555, mtime 2026-11-30T14:27:52Z |
| Same binary | `/home/cosmo/.local/bin/rustain` | same SHA-256 | 40,195,280 B, mode 0755, mtime 2026-11-30T10:03:46Z |
| Release checksum list | `/home/cosmo/foundry/.hermes/evidence/plan-review-20261129/rustain-0.6.0-SHA256SUMS` | SHA-256 `0a19ce9e78320a0f7b7862c3cccbcb15790164868e237f79faa490f1f584142d`. Line 3 is the only line matching the full release filename `rustain-0.6.0-x86_64-unknown-linux-gnu`, and its digest equals the three binaries. | 383 B, mode 0644, mtime 2026-11-30T14:18:48Z |
| Staged input manifest | `/home/cosmo/worktrees/w23-inputs/SHA256SUMS` | SHA-256 `fb61368db3bcf560ee6eda2ba377455f7fbf8ff83d362a877d90e1653d7ed5c9`. Seven entries. Line 1 lists the same digest under the local name `rustain`, not the release filename. | 574 B, mode 0600, mtime 2026-11-30T14:28:02Z |
| Provenance record | `/home/cosmo/worktrees/w23-inputs/provenance.json` | Release URL `https://github.com/lunarpulse/rustain/releases/download/v0.6.0/rustain-0.6.0-x86_64-unknown-linux-gnu`, version 0.6.0, build commit `512509c`, built 2026-11-24T18:41:48Z, rustc 1.98.1. Its `sha256` and `sha256sums_entry` equal the values above. It records `minisign` as “not verified (minisign unavailable on measured host)”. It has no acquisition-time field. | 1,438 B, mode 0600, mtime 2026-11-30T14:27:55Z |
| Local check records | `…/w23-real.uThb2Mew/rustain.sha256`, `…/inputs.check` | First holds one line with the digest of the retained copy. Second reports the seven staged inputs `OK`. Neither names the list it was compared against. | mtime 2026-12-01T11:44:42Z and 2026-12-01T11:44:41Z |
| Sealed image records | `…/w23-real.uThb2Mew/image.json`, `…/base.json` | SHA-256 `504e9016eceb7f8779831de14a82b5bd80910c0c886949af423b72e5dde5c10f` and `f45ab03d128f674e5c132e4f785727547f243f31f1669c4086809a62b7f7d802`. Hashing these two small records does not re-verify the image. | mtime 2026-12-01T11:44Z |

A file mtime is local metadata of a copy. It is not an authenticated download or transfer record.

Historical comparisons, not repeated here: `docs/acceptance/b4/w1/source-review.md:22–36` records image `sha256:0e9902aecfe4e59359719fbcb14692b87d4e63e05297d5e7485e54b25e8ca90f`, 17 ordered diff IDs, four archived COPY members and an archived `/opt/foundry/bin/rustain` of 40,195,280 B with the same digest.
Correction (2026-12-14): `sha256:0e9902aecfe4e59359719fbcb14692b87d4e63e05297d5e7485e54b25e8ca90f` is the local base image. For LV02, inspect the sealed product image by its full OCI index descriptor ID `sha256:a2aa7a524ce8295890acaeaadeb6abc60cee9600cad38d70bac0cc5d7c85a407` and compare its 17 ordered diff IDs, including the ten-layer prefix from the local base. [docs/acceptance/b4/w1/source-review.md:20-23; docs/acceptance/b4/w1-contract.md:152]

## 2 · Measurement method

`sha256sum` on each listed file; an anchored full-line match of the release filename in the release list; `stat` in UTC for size, mode, owner and mtime; complete directory listings of `/home/cosmo/worktrees/w23-inputs` (8 entries) and `/home/cosmo/foundry/.hermes/evidence/w23-real.uThb2Mew` (8 entries). Objects absent by name were searched with the globs `*rustain*` (3 files, those above), `*SHA256SUMS*` (2 files, the release list and an unrelated base-image list) and `*.sig`, `*.minisig`, `*minisign*` (none) under `/home/cosmo/foundry/.hermes/evidence`. `command -v minisign` found nothing on the current `PATH`. Only file names and metadata were used for that search. No other file in those directories was opened.

## 3 · Classification rule

An item is **present** only when the parent read or hashed the named object in this inventory. It is **historical** when it rests on an earlier record that was not repeated. It is **not located** when the named search found nothing, which is a statement about those locations and names only. It is **not established** when a trust, provenance or verification fact is missing, whatever the byte equality.

## 4 · Not established, and why it blocks

- **Signed object and signature filename.** No detached signature or signed object is located in the searched places. Byte equality of three copies cannot show which object the publisher signed. DQ05 needs the signature over the exact original binary or the exact original release list with one full-name Linux match.
- **Publisher fingerprint and key ID.** No independently authenticated publisher fingerprint is recorded. The owner published the release, so the owner confirms the key. Without it a verifier success has no trusted signer.
- **Original download and transfer record.** No acquisition receipt or time is recorded. DQ04 separates stock byte equality, which the three copies support, from original acquisition custody, which remains open.
- **Verifier.** No authenticated minisign package, signed distribution index or verified dependency is recorded, and no verification or altered-object control ran. The proposed acquisition path is `apt-get download minisign`, a digest comparison against the authenticated distribution index and `dpkg-deb -x` into the private evidence directory, subject to owner approval. [plan:111]
- **Current image comparison and witnessed extraction.** DQ01 and DQ02 still need the current full image or OCI comparison and an independently witnessed created-only extraction. None was run.

## 5 · Owner dependencies to carry in the W3 non-money annex

1. Confirmation of the publisher key or fingerprint for the owner's own release.
2. Approval of the verifier acquisition path, or a different verifier the owner names.
3. The original download record, if only the owner holds it.

Each remains a disclosed Track Q dependency. None is filled by this inventory, and none changes a register row, a blank owner cell or the L→Q order.
