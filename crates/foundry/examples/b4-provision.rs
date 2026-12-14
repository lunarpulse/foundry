//! Linux custody child. All authority is resolved before the single B3 call.
use chrono::Utc;
use foundry_ledger::product::b3::OperatorRecord;
use foundry_ledger::product::code_change::{ModelGrant, TaskReceipt};
use foundry_ledger::{ProductConfig, ProductStore};
use rand_core::{OsRng, RngCore};
use serde::{Deserialize, Serialize, de::DeserializeOwned};
use sha2::{Digest, Sha256};
use std::collections::{BTreeSet, HashSet};
use std::ffi::{CString, OsString};
use std::fs::{File, Metadata};
use std::io::{self, Write};
use std::mem::{self, size_of};
use std::os::fd::{AsRawFd, FromRawFd, RawFd};
use std::os::unix::fs::{FileExt, MetadataExt};
use std::path::Path;

// Custody ABI v1. One compact serde JSON object per AF_UNIX SOCK_SEQPACKET
// message, in Frame declaration order, no whitespace, delimiter or trailing LF.
// Frozen exec descriptor table. custody.py must mirror all three slots.
const TICKET_FD: RawFd = 3;
const ACK_FD: RawFd = 4;
const BODY_FD: RawFd = 5;
const BODY_LIMIT: usize = 8192;
const BODY_SEALS: i32 =
    libc::F_SEAL_SEAL | libc::F_SEAL_WRITE | libc::F_SEAL_GROW | libc::F_SEAL_SHRINK;
const AUTHORITY_BYTE: i64 = 0;
const PID_BYTE: i64 = 1;
const CAMPAIGN_BYTE: i64 = 0; // POSIX write lock, identifies winner PID on registry
const FRAME_LIMIT: usize = 4096;
const OFFER: &str = "offer";
const RESPONSE: &str = "response";
const RELEASE: &str = "release";
const JOURNAL_LIMIT: usize = 16 * 1024 * 1024;
const DOCUMENT_LIMIT: usize = 1024 * 1024;
const MAX_ACK_MS: i32 = 2000;
// Nonce and challenge are 32 random bytes in lowercase hex. RELEASE echoes
// RESPONSE with its kind changed and the independent proof record's SHA-256.
// Start identities are /proc stat field 22 ticks, deadline is CLOCK_MONOTONIC ns.
#[derive(Clone, Deserialize, Serialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
struct Frame {
    version: u8,
    kind: String,
    campaign: String,
    index: u32,
    winner_pid: i32,
    winner_start: u64,
    boot: String,
    child_pid: i32,
    child_start: u64,
    winner_fd: i32,
    ticket_fd: i32,
    ticket_dev: u64,
    ticket_ino: u64,
    registry_chain: String,
    registry_prefix: String,
    ticket_prefix: String,
    nonce: String,
    challenge: String,
    proof: String,
    deadline_ns: u64,
}

const PIN: &str = match option_env!("B4_REGISTRY_PATH") {
    Some(path) if literal_path(path) => path,
    Some(_) => panic!("B4_REGISTRY_PATH must be a canonical absolute file path"),
    None => panic!("B4_REGISTRY_PATH required at compile time"),
};

const fn literal_path(s: &str) -> bool {
    let b = s.as_bytes();
    if b.len() < 2 || b[0] != b'/' {
        return false;
    }
    let mut start = 1;
    let mut i = 1;
    while i <= b.len() {
        if i == b.len() || b[i] == b'/' {
            let len = i - start;
            if len == 0 || (b[start] == b'.' && (len == 1 || (len == 2 && b[start + 1] == b'.'))) {
                return false;
            }
            start = i + 1;
        } else if b[i] == 0 {
            return false;
        }
        i += 1;
    }
    true
}

type R<T> = Result<T, &'static str>;
fn check(ok: bool, why: &'static str) -> R<()> {
    if ok { Ok(()) } else { Err(why) }
}
fn sha(bytes: &[u8]) -> String {
    hex::encode(Sha256::digest(bytes))
}
fn hash_ok(s: &str) -> bool {
    s.len() == 64
        && s.bytes()
            .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
}
fn uid() -> u32 {
    unsafe { libc::geteuid() }
}
// SAFETY: at exec these slots are transferred exclusively to main. No Rust
// owner exists. Check validity before adopting each descriptor.
unsafe fn take_inherited(fd: RawFd) -> R<File> {
    check(
        unsafe { libc::fcntl(fd, libc::F_GETFD) } >= 0,
        "missing_descriptor",
    )?;
    Ok(unsafe { File::from_raw_fd(fd) })
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Args {
    root: String,
    db: String,
    session_file: String,
    record: String,
}
fn arguments(
    args: impl IntoIterator<Item = OsString>,
    env: impl IntoIterator<Item = OsString>,
) -> R<Args> {
    for key in env {
        let name = key.as_encoded_bytes();
        check(
            !matches!(
                name,
                b"TICKET_FD"
                    | b"ACK_FD"
                    | b"TICKET_PATH"
                    | b"REGISTRY_PATH"
                    | b"MAX_ATTEMPTS"
                    | b"OPERATOR_CEILING_MICROUSD"
                    | b"PROFILE"
            ),
            "environment_override",
        )?;
        check(
            ![b"B4_".as_slice(), b"FOUNDRY_", b"W32_", b"B3_"]
                .iter()
                .any(|prefix| name.starts_with(prefix)),
            "environment_override",
        )?;
    }
    let mut map = serde_json::Map::new();
    let mut iter = args.into_iter();
    while let Some(key) = iter.next() {
        let name = match key.to_str() {
            Some("--root") => "root",
            Some("--db") => "db",
            Some("--session-file") => "session_file",
            Some("--record") => "record",
            _ => return Err("argument"),
        };
        let val = iter
            .next()
            .and_then(|x| x.into_string().ok())
            .ok_or("argument")?;
        check(
            literal_path(&val) && map.insert(name.into(), val.into()).is_none(),
            "argument",
        )?;
    }
    serde_json::from_value(map.into()).map_err(|_| "argument")
}
fn bearer(bytes: &[u8]) -> R<String> {
    check(bytes.len() <= 1024, "bearer")?;
    let end = bytes
        .iter()
        .rposition(|c| !matches!(c, b'\r' | b'\n'))
        .map_or(0, |i| i + 1);
    let raw = &bytes[..end];
    check(
        raw.len() == 64 && raw.iter().all(u8::is_ascii_hexdigit),
        "bearer",
    )?;
    Ok(sha(raw))
}
fn json<T: DeserializeOwned>(bytes: &[u8]) -> R<T> {
    serde_json::from_slice(bytes).map_err(|_| "record_schema")
}
fn encode<T: Serialize>(v: &T) -> R<Vec<u8>> {
    serde_json::to_vec(v).map_err(|_| "encode")
}

#[derive(Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Identity {
    dev: u64,
    ino: u64,
    uid: u32,
    gid: u32,
    mode: u32,
}
impl From<Metadata> for Identity {
    fn from(m: Metadata) -> Self {
        Self {
            dev: m.dev(),
            ino: m.ino(),
            uid: m.uid(),
            gid: m.gid(),
            mode: m.mode(),
        }
    }
}
// Chain hashes the compact JSON array of Identity from / through the leaf.
// Each next openat is anchored in the descriptor just checked.
#[derive(Clone, PartialEq, Eq, Deserialize)]
#[serde(deny_unknown_fields)]
struct Pin {
    path: String,
    chain: String,
}
struct Opened {
    file: File,
    chain: String,
    parent: File,
    name: CString,
}
fn walk(path: &str, directory: bool, metadata_only: bool) -> R<Opened> {
    check(literal_path(path), "noncanonical_path")?;
    let mut file = File::open("/").map_err(|_| "root_open")?;
    let mut ids = vec![Identity::from(file.metadata().map_err(|_| "stat")?)];
    let mut parts = path[1..].split('/').peekable();
    while let Some(part) = parts.next() {
        let dir = parts.peek().is_some() || directory;
        let name = CString::new(part).map_err(|_| "path")?;
        let flags = libc::O_CLOEXEC
            | libc::O_NOFOLLOW
            | libc::O_NONBLOCK
            | if dir {
                libc::O_DIRECTORY
            } else if metadata_only {
                libc::O_PATH
            } else {
                libc::O_RDONLY
            };
        let fd = unsafe { libc::openat(file.as_raw_fd(), name.as_ptr(), flags) };
        check(fd >= 0, "nofollow_open")?;
        let next = unsafe { File::from_raw_fd(fd) };
        let m = next.metadata().map_err(|_| "stat")?;
        if dir {
            check(
                m.is_dir() && (m.uid() == ids[0].uid || m.uid() == uid()) && m.mode() & 0o022 == 0,
                "directory_identity",
            )?;
            if parts.peek().is_none() {
                check(m.uid() == uid() && m.mode() & 0o7777 == 0o700, "root_mode")?;
            }
        } else {
            check(
                m.is_file()
                    && m.nlink() == 1
                    && m.uid() == uid()
                    && matches!(m.mode() & 0o7777, 0o400 | 0o600),
                "file_identity",
            )?;
        }
        ids.push(m.into());
        if parts.peek().is_none() {
            return Ok(Opened {
                file: next,
                chain: sha(&encode(&ids)?),
                parent: file,
                name,
            });
        }
        file = next;
    }
    Err("noncanonical_path")
}
impl Pin {
    fn checked(&self, directory: bool, metadata_only: bool) -> R<Opened> {
        let opened = walk(&self.path, directory, metadata_only)?;
        check(self.chain == opened.chain, "path_identity")?;
        Ok(opened)
    }
    fn open(&self, directory: bool) -> R<File> {
        Ok(self.checked(directory, false)?.file)
    }
    fn metadata_file(&self) -> R<File> {
        Ok(self.checked(false, true)?.file)
    }
    fn session_view(&self, source: &File) -> R<File> {
        let pinned = self.checked(false, true)?;
        let m = pinned.file.metadata().map_err(|_| "stat")?;
        let src = source.metadata().map_err(|_| "stat")?;
        check(
            (m.dev(), m.ino()) != (src.dev(), src.ino()),
            "session_view_alias",
        )?;
        let flags = libc::O_RDONLY | libc::O_NOFOLLOW | libc::O_NONBLOCK | libc::O_CLOEXEC;
        let fd = unsafe { libc::openat(pinned.parent.as_raw_fd(), pinned.name.as_ptr(), flags) };
        check(fd >= 0, "nofollow_open")?;
        let view = unsafe { File::from_raw_fd(fd) };
        check(
            Identity::from(view.metadata().map_err(|_| "stat")?) == Identity::from(m),
            "view_identity",
        )?;
        sealed_view(&pinned.parent, &pinned.name, &view)?;
        Ok(view)
    }
}
fn content(file: &File, limit: usize) -> R<Vec<u8>> {
    let len = file.metadata().map_err(|_| "stat")?.len();
    check(len <= limit as u64, "length")?;
    let mut bytes = vec![0; len as usize];
    file.read_exact_at(&mut bytes, 0).map_err(|_| "read")?;
    check(
        file.read_at(&mut [0], len).map_err(|_| "read")? == 0,
        "changed_length",
    )?;
    Ok(bytes)
}

#[derive(Clone, PartialEq, Eq, Deserialize)]
#[serde(deny_unknown_fields)]
struct Blob {
    pin: Pin,
    sha256: String,
}
impl Blob {
    fn bytes(&self, limit: usize) -> R<Vec<u8>> {
        let bytes = content(&self.pin.open(false)?, limit)?;
        check(sha(&bytes) == self.sha256, "file_digest")?;
        Ok(bytes)
    }
}
#[derive(Clone, PartialEq, Eq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Entry {
    index: u32,
    eligible: bool,
    terms: OperatorRecord,
    grant: ModelGrant,
    request_key: String,
    root: String,
    db: String,
    session_file: String,
    terms_file: String,
    terms_sha256: String,
    post_sha256: String,
    receipt_sha256: String,
}
#[derive(Clone, PartialEq, Eq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Mapping {
    predecessor: String,
    pm: String,
    max_orders: u32,
    entries: Vec<Entry>,
    resolves: Vec<String>,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Acceptance {
    schema_version: u8,
    campaign: String,
    mapping: Mapping,
    proposal: Blob,
    actor: String,
    owner_account: String,
    channel: String,
    message_id: String,
    utc: chrono::DateTime<Utc>,
    registry_chain: String,
}
// The complete human-readable exhibit travels inside PD. Custody checks its
// certificates and owner-channel publication before admitting the child.
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Proposal {
    schema_version: u8,
    campaign: String,
    mapping: Mapping,
    actor: String,
    owner_account: String,
    lv02_seal_sha256: String,
    certificate_sha256: Vec<String>,
    owner_terms_and_annex: String,
}
#[derive(Clone, Debug, Deserialize, Serialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
struct BodyDescription {
    dev: u64,
    ino: u64,
    len: u64,
    seals: i32,
}
#[derive(Clone, Deserialize)]
#[serde(deny_unknown_fields)]
struct Operands {
    index: u32,
    acceptance: String,
    root: Pin,
    db: Pin,
    terms: Blob,
    post: Blob,
    body_description: BodyDescription,
    receipt: Blob,
    manifest: Blob,
    session_source: Pin,
    session_view: Pin,
    ticket_dir: Pin,
    profile: String,
}
#[derive(Clone, Deserialize)]
#[serde(deny_unknown_fields)]
struct Winner {
    pid: i32,
    start: u64,
    boot: String,
    fd: i32,
}
#[derive(Deserialize)]
#[serde(tag = "kind", deny_unknown_fields)]
enum Registry {
    #[serde(rename = "publish")]
    Publish { records: Vec<Blob> },
    #[serde(rename = "operands")]
    Operands { pins: Operands },
    #[serde(rename = "claim")]
    Claim {
        index: u32,
        acceptance: String,
        operands_prefix: String,
        winner: Winner,
    },
    #[serde(rename = "handoff")]
    Handoff {
        index: u32,
        claim_prefix: String,
        ticket: Pin,
        ticket_prefix: String,
        child_pid: i32,
        child_start: u64,
        nonce: String,
    },
    #[serde(rename = "checkpoint")]
    Checkpoint {
        index: u32,
        claim_prefix: String,
        ticket_prefix: String,
        totals: Blob,
        closed: bool,
    },
}

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Row<T> {
    schema_version: u8,
    seq: u64,
    previous: String,
    prefix_len: u64,
    campaign: String,
    data: T,
}
#[derive(Clone)]
struct Prefix {
    count: u64,
    len: u64,
    hash: String,
}
fn journal<T: DeserializeOwned>(
    bytes: &[u8],
    campaign: &str,
    mut visit: impl FnMut(T, &Prefix) -> R<()>,
) -> R<Prefix> {
    let mut digest = Sha256::new();
    let mut tip = Prefix {
        count: 0,
        len: 0,
        hash: sha(b""),
    };
    for line in bytes.split_inclusive(|b| *b == b'\n') {
        check(
            line.last() == Some(&b'\n') && !line[..line.len() - 1].contains(&b'\r'),
            "torn_journal",
        )?;
        let r: Row<T> = json(line)?;
        check(
            r.schema_version == 1
                && r.seq == tip.count + 1
                && r.previous == tip.hash
                && r.prefix_len == tip.len
                && r.campaign == campaign,
            "journal_link",
        )?;
        digest.update(line);
        tip = Prefix {
            count: r.seq,
            len: tip.len + line.len() as u64,
            hash: hex::encode(digest.clone().finalize()),
        };
        visit(r.data, &tip)?;
    }
    check(tip.count > 0, "empty_journal")?;
    Ok(tip)
}

fn terms_ok(t: &OperatorRecord) -> bool {
    !t.installation_id.is_empty()
        && !t.database_id.is_empty()
        && !t.order_id.is_empty()
        && t.order_id.len() <= 128
        && t.order_id
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b"._-".contains(&b))
        && t.lifecycle > 0
        && t.operator_ceiling_microusd > 0
        && t.max_attempts == 1
}
fn terms(bytes: &[u8], accepted: &OperatorRecord) -> R<OperatorRecord> {
    let t: OperatorRecord = json(bytes)?;
    check(terms_ok(&t) && &t == accepted, "operator_terms")?;
    Ok(t)
}
struct Head {
    digest: String,
    pd: String,
    mapping: Mapping,
    actor: String,
}
#[derive(Default)]
struct History {
    head: Option<Head>,
    known: HashSet<String>,
    pending: BTreeSet<String>,
    used: HashSet<u32>,
    orders: HashSet<String>,
    grants: HashSet<String>,
    requests: HashSet<String>,
    roots: HashSet<String>,
    installations: HashSet<String>,
    databases: HashSet<String>,
}
impl History {
    fn publish(&mut self, batch: Vec<Head>) -> R<()> {
        check(!batch.is_empty(), "empty_publication")?;
        let first = self.known.is_empty();
        let single = batch.len() == 1;
        let current = self.head.as_ref().map_or("GENESIS", |h| h.digest.as_str());
        let mut candidates = Vec::new();
        for h in batch {
            let m = &h.mapping;
            check(
                hash_ok(&h.digest) && self.known.insert(h.digest.clone()),
                "duplicate_acceptance",
            )?;
            check(
                (m.predecessor == "GENESIS" && first && single && current == "GENESIS")
                    || (m.predecessor != h.digest && self.known.contains(&m.predecessor)),
                "predecessor",
            )?;
            let indices: BTreeSet<_> = m.entries.iter().map(|e| e.index).collect();
            check(
                !indices.is_empty()
                    && indices.len() == m.entries.len()
                    && m.max_orders > 0
                    && hash_ok(&m.pm)
                    && m.entries.iter().all(|e| {
                        terms_ok(&e.terms)
                            && hash_ok(&e.terms_sha256)
                            && hash_ok(&e.post_sha256)
                            && hash_ok(&e.receipt_sha256)
                    }),
                "mapping",
            )?;
            if m.predecessor == current {
                if let Some(old) = &self.head {
                    check(
                        m.pm == old.mapping.pm
                            && old
                                .mapping
                                .entries
                                .iter()
                                .all(|e| indices.contains(&e.index)),
                        "incomplete_mapping",
                    )?;
                }
                candidates.push(h);
            }
        }
        if candidates.len() == 1 {
            let h = candidates.pop().ok_or("candidate")?;
            let resolutions: BTreeSet<_> = h.mapping.resolves.iter().cloned().collect();
            if resolutions == self.pending && resolutions.len() == h.mapping.resolves.len() {
                self.pending.clear();
                self.head = Some(h);
                return Ok(());
            }
            check(resolutions.is_empty(), "resolution")?;
            candidates.push(h);
        }
        self.pending
            .extend(candidates.into_iter().map(|h| h.digest));
        Ok(())
    }
    fn eligible(&self, index: u32, acceptance: &str) -> R<(&Head, &Entry)> {
        let h = self.head.as_ref().ok_or("no_head")?;
        check(
            self.pending.is_empty() && h.digest == acceptance,
            "stale_acceptance",
        )?;
        let e = h
            .mapping
            .entries
            .iter()
            .find(|e| e.index == index && e.eligible)
            .ok_or("withdrawn")?;
        Ok((h, e))
    }
    fn claim(&mut self, index: u32, acceptance: &str) -> R<()> {
        let (h, e) = self.eligible(index, acceptance)?;
        check(
            self.used.len() < h.mapping.max_orders as usize,
            "batch_limit",
        )?;
        let e = e.clone();
        check(
            self.used.insert(index)
                && self.orders.insert(e.terms.order_id)
                && self.grants.insert(e.grant.grant_id)
                && self.requests.insert(e.request_key)
                && self.roots.insert(e.root)
                && self.installations.insert(e.terms.installation_id)
                && self.databases.insert(e.terms.database_id),
            "consumed",
        )?;
        Ok(())
    }
}

fn checked_head(w3: &Path, blob: Blob, frame: &Frame) -> R<Head> {
    let path = Path::new(&blob.pin.path);
    let directory = path.parent().ok_or("acceptance_path")?;
    check(
        path.file_name().is_some_and(|n| n == "acceptance.json")
            && (directory == w3 || directory.parent() == Some(w3.join("revisions").as_path())),
        "acceptance_path",
    )?;
    let a: Acceptance = json(&blob.bytes(DOCUMENT_LIMIT)?)?;
    check(
        (a.mapping.predecessor == "GENESIS") == (directory == w3)
            && Path::new(&a.proposal.pin.path) == directory.join("proposal.json"),
        "proposal_path",
    )?;
    let p: Proposal = json(&a.proposal.bytes(DOCUMENT_LIMIT)?)?;
    check(
        a.schema_version == 1
            && p.schema_version == 1
            && a.campaign == frame.campaign
            && p.campaign == a.campaign
            && a.registry_chain == frame.registry_chain
            && a.actor == p.actor
            && a.owner_account == p.owner_account
            && a.mapping == p.mapping
            && !a.actor.is_empty()
            && !a.owner_account.is_empty()
            && !a.channel.is_empty()
            && !a.message_id.is_empty()
            && a.utc <= Utc::now(),
        "owner_anchor",
    )?;
    check(
        hash_ok(&p.lv02_seal_sha256)
            && !p.certificate_sha256.is_empty()
            && p.certificate_sha256.iter().all(|s| hash_ok(s))
            && !p.owner_terms_and_annex.trim().is_empty(),
        "proposal_exhibit",
    )?;
    Ok(Head {
        digest: blob.sha256,
        pd: a.proposal.sha256,
        mapping: a.mapping,
        actor: a.actor,
    })
}

#[derive(Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Binding {
    index: u32,
    claim_prefix: String,
    acceptance: String,
    pd: String,
    pm: String,
    terms_sha256: String,
    post_sha256: String,
    body_description: BodyDescription,
}
struct Active {
    pins: Operands,
    winner: Winner,
    binding: Binding,
    ticket: Option<(Pin, String)>,
    handed_off: bool,
}
struct Admission {
    active: Active,
    entry: Entry,
    actor: String,
}
fn resolve(w3: &Path, bytes: &[u8], f: &Frame) -> R<Admission> {
    check(sha(bytes) == f.registry_prefix, "registry_checkpoint")?;
    let mut h = History::default();
    let mut prepared = None;
    let mut active: Option<Active> = None;
    journal(bytes, &f.campaign, |row, tip| {
        match row {
            Registry::Publish { records } => {
                h.publish(
                    records
                        .into_iter()
                        .map(|r| checked_head(w3, r, f))
                        .collect::<R<_>>()?,
                )?;
            }
            Registry::Operands { pins } => {
                let (head, e) = h.eligible(pins.index, &pins.acceptance)?;
                check(
                    pins.profile == "b3"
                        && pins.root.path == e.root
                        && pins.db.path == e.db
                        && Path::new(&e.root).join("product.sqlite").as_os_str() == e.db.as_str()
                        && pins.terms.pin.path == e.terms_file
                        && pins.session_view.path == e.session_file
                        && pins.terms.sha256 == e.terms_sha256
                        && pins.post.sha256 == e.post_sha256
                        && pins.body_description.len <= BODY_LIMIT as u64
                        && pins.body_description.seals >= 0
                        && pins.body_description.seals & BODY_SEALS == BODY_SEALS
                        && pins.receipt.sha256 == e.receipt_sha256
                        && pins.manifest.sha256 == head.mapping.pm
                        && Path::new(&e.root).join("produce.json").as_os_str()
                            == pins.post.pin.path.as_str()
                        && w3.join("tickets").as_os_str() == pins.ticket_dir.path.as_str(),
                    "operand_binding",
                )?;
                prepared = Some((tip.hash.clone(), pins));
            }
            Registry::Claim {
                index,
                acceptance,
                operands_prefix,
                winner,
            } => {
                check(active.is_none(), "unclosed_allocation")?;
                let (prefix, pins) = prepared.take().ok_or("missing_operands")?;
                check(
                    prefix == operands_prefix
                        && pins.index == index
                        && pins.acceptance == acceptance,
                    "claim_operands",
                )?;
                h.claim(index, &acceptance)?;
                let (head, e) = h.eligible(index, &acceptance)?;
                let binding = Binding {
                    index,
                    claim_prefix: tip.hash.clone(),
                    acceptance,
                    pd: head.pd.clone(),
                    pm: head.mapping.pm.clone(),
                    terms_sha256: e.terms_sha256.clone(),
                    post_sha256: e.post_sha256.clone(),
                    body_description: pins.body_description.clone(),
                };
                active = Some(Active {
                    pins,
                    winner,
                    binding,
                    ticket: None,
                    handed_off: false,
                });
            }
            Registry::Handoff {
                index,
                claim_prefix,
                ticket,
                ticket_prefix,
                child_pid,
                child_start,
                nonce,
            } => {
                let a = active.as_mut().ok_or("orphan_ticket")?;
                check(
                    a.binding.index == index
                        && a.binding.claim_prefix == claim_prefix
                        && !a.handed_off
                        && hash_ok(&ticket_prefix)
                        && Path::new(&a.pins.ticket_dir.path)
                            .join(format!("{index}.json"))
                            .as_os_str()
                            == ticket.path.as_str(),
                    "ticket_binding",
                )?;
                if index == f.index {
                    check(
                        child_pid == f.child_pid
                            && child_start == f.child_start
                            && nonce == f.nonce,
                        "child_designation",
                    )?;
                }
                a.handed_off = true;
                a.ticket = Some((ticket, ticket_prefix));
            }
            Registry::Checkpoint {
                index,
                claim_prefix,
                ticket_prefix,
                totals,
                closed,
            } => {
                let a = active.as_ref().ok_or("orphan_checkpoint")?;
                check(
                    a.binding.index == index
                        && a.binding.claim_prefix == claim_prefix
                        && hash_ok(&ticket_prefix),
                    "checkpoint",
                )?;
                totals.bytes(DOCUMENT_LIMIT)?;
                // Any post-handoff checkpoint ends G1 eligibility for this claim.
                if closed {
                    active = None;
                } else {
                    active.as_mut().ok_or("orphan_checkpoint")?.ticket = None;
                }
            }
        }
        Ok(())
    })?;
    let a = active.ok_or("no_allocation")?;
    let (head, entry) = h.eligible(f.index, &a.binding.acceptance)?;
    check(
        a.binding.index == f.index
            && a.winner.pid == f.winner_pid
            && a.winner.start == f.winner_start
            && a.winner.boot == f.boot
            && a.winner.fd == f.winner_fd
            && a.ticket
                .as_ref()
                .is_some_and(|(_, p)| p == &f.ticket_prefix),
        "winner_binding",
    )?;
    Ok(Admission {
        active: a,
        entry: entry.clone(),
        actor: head.actor.clone(),
    })
}
#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Transition {
    binding: Binding,
    state: String,
}
fn provisioning(bytes: &[u8], f: &Frame, b: &Binding) -> R<Prefix> {
    check(sha(bytes) == f.ticket_prefix, "ticket_checkpoint")?;
    let tip = journal(bytes, &f.campaign, |r: Transition, p| {
        check(
            &r.binding == b
                && matches!(
                    (p.count, r.state.as_str()),
                    (1, "allocated") | (2, "provisioning")
                ),
            "ticket_state",
        )
    })?;
    check(tip.count == 2, "ticket_state")?;
    Ok(tip)
}
fn lock(fd: RawFd, cmd: i32, start: i64) -> R<libc::flock> {
    let mut l: libc::flock = unsafe { mem::zeroed() };
    l.l_type = libc::F_WRLCK as _;
    l.l_whence = libc::SEEK_SET as _;
    l.l_start = start;
    l.l_len = 1;
    check(unsafe { libc::fcntl(fd, cmd, &mut l) } == 0, "lock_query")?;
    Ok(l)
}
fn writer(fd: RawFd, start: i64, pid: i32) -> R<()> {
    let l = lock(fd, libc::F_GETLK, start)?;
    check(
        i32::from(l.l_type) == libc::F_WRLCK
            && l.l_pid == pid
            && l.l_start == start
            && l.l_len == 1,
        "lock_owner",
    )
}
fn inherited(ticket: &File, separate: &File) -> R<()> {
    let m = ticket.metadata().map_err(|_| "ticket_stat")?;
    let n = separate.metadata().map_err(|_| "ticket_stat")?;
    check(
        m.is_file()
            && m.nlink() == 1
            && m.mode() & 0o7777 == 0o600
            && Identity::from(m) == Identity::from(n),
        "ticket_identity",
    )?;
    let fd = ticket.as_raw_fd();
    let flags = unsafe { libc::fcntl(fd, libc::F_GETFL) };
    check(
        flags >= 0 && flags & libc::O_ACCMODE == libc::O_RDWR && flags & libc::O_APPEND != 0,
        "ticket_flags",
    )?;
    writer(separate.as_raw_fd(), AUTHORITY_BYTE, -1)?;
    check(
        i32::from(lock(fd, libc::F_OFD_GETLK, AUTHORITY_BYTE)?.l_type) == libc::F_UNLCK,
        "unrelated_description",
    )?;
    lock(fd, libc::F_SETLK, PID_BYTE)?;
    Ok(())
}
fn monotonic() -> R<u64> {
    let mut t: libc::timespec = unsafe { mem::zeroed() };
    check(
        unsafe { libc::clock_gettime(libc::CLOCK_MONOTONIC, &mut t) } == 0,
        "clock",
    )?;
    Ok(t.tv_sec as u64 * 1_000_000_000 + t.tv_nsec as u64)
}
fn alive(fd: RawFd) -> R<()> {
    let mut p = libc::pollfd {
        fd,
        events: libc::POLLIN | libc::POLLRDHUP,
        revents: 0,
    };
    check(unsafe { libc::poll(&mut p, 1, 0) } == 0, "endpoint_lost")
}
fn option(fd: RawFd, key: i32) -> R<i32> {
    let mut v = 0i32;
    let mut n = size_of::<i32>() as libc::socklen_t;
    check(
        unsafe {
            libc::getsockopt(
                fd,
                libc::SOL_SOCKET,
                key,
                (&mut v as *mut i32).cast(),
                &mut n,
            )
        } == 0
            && n as usize == size_of::<i32>(),
        "channel_option",
    )?;
    Ok(v)
}
fn receive(fd: RawFd, parent: i32, deadline: u64) -> R<Frame> {
    let remaining = deadline.checked_sub(monotonic()?).ok_or("deadline")?;
    let mut p = libc::pollfd {
        fd,
        events: libc::POLLIN | libc::POLLRDHUP,
        revents: 0,
    };
    check(
        unsafe {
            libc::poll(
                &mut p,
                1,
                (remaining / 1_000_000).min(MAX_ACK_MS as _) as i32,
            )
        } == 1
            && p.revents == libc::POLLIN,
        "ack_unavailable",
    )?;
    let mut bytes = [0u8; FRAME_LIMIT];
    let mut iov = libc::iovec {
        iov_base: bytes.as_mut_ptr().cast(),
        iov_len: bytes.len(),
    };
    // usize alignment is required by cmsghdr on the pinned x86_64 Linux build.
    let mut control = [0usize; 16];
    let mut msg: libc::msghdr = unsafe { mem::zeroed() };
    msg.msg_iov = &mut iov;
    msg.msg_iovlen = 1;
    msg.msg_control = control.as_mut_ptr().cast();
    msg.msg_controllen = size_of_val(&control);
    let n = unsafe { libc::recvmsg(fd, &mut msg, libc::MSG_CMSG_CLOEXEC | libc::MSG_DONTWAIT) };
    check(
        n > 0 && msg.msg_flags & (libc::MSG_TRUNC | libc::MSG_CTRUNC) == 0,
        "ack_truncated",
    )?;
    unsafe {
        let c = libc::CMSG_FIRSTHDR(&msg);
        check(
            !c.is_null()
                && (*c).cmsg_level == libc::SOL_SOCKET
                && (*c).cmsg_type == libc::SCM_CREDENTIALS
                && (*c).cmsg_len == libc::CMSG_LEN(size_of::<libc::ucred>() as _) as usize
                && libc::CMSG_NXTHDR(&msg, c).is_null(),
            "ack_credentials",
        )?;
        let cred = libc::CMSG_DATA(c).cast::<libc::ucred>().read_unaligned();
        check(
            cred.pid == parent && cred.uid == uid() && cred.gid == libc::getegid(),
            "ack_sender",
        )?;
    }
    let f: Frame = json(&bytes[..n as usize])?;
    check(
        encode(&f)? == bytes[..n as usize] && monotonic()? < deadline,
        "ack_encoding_or_time",
    )?;
    Ok(f)
}
fn start_ticks(pid: i32) -> R<u64> {
    let stat = std::fs::read_to_string(format!("/proc/{pid}/stat")).map_err(|_| "birth")?;
    stat.rsplit_once(')')
        .and_then(|(_, rest)| rest.split_whitespace().nth(19))
        .and_then(|s| s.parse().ok())
        .ok_or("birth")
}
fn offer(fd: RawFd) -> R<Frame> {
    check(
        option(fd, libc::SO_DOMAIN)? == libc::AF_UNIX
            && option(fd, libc::SO_TYPE)? == libc::SOCK_SEQPACKET
            && option(fd, libc::SO_PASSCRED)? == 1,
        "channel_type",
    )?;
    let parent = unsafe { libc::getppid() };
    check(
        parent > 1
            && unsafe { libc::prctl(libc::PR_SET_PDEATHSIG, libc::SIGKILL) } == 0
            && unsafe { libc::getppid() } == parent,
        "winner_lost",
    )?;
    let now = monotonic()?;
    let deadline = now + MAX_ACK_MS as u64 * 1_000_000;
    let f = receive(fd, parent, deadline)?;
    check(
        f.version == 1
            && f.kind == OFFER
            && f.winner_pid == parent
            && f.winner_fd >= 0
            && f.winner_start > 0
            && f.child_pid == std::process::id() as i32
            && f.ticket_fd == TICKET_FD
            && hash_ok(&f.nonce)
            && hash_ok(&f.registry_prefix)
            && hash_ok(&f.registry_chain)
            && hash_ok(&f.ticket_prefix)
            && !f.campaign.is_empty()
            && f.challenge.is_empty()
            && f.proof.is_empty()
            && monotonic()? < f.deadline_ns
            && f.deadline_ns <= deadline,
        "offer_binding",
    )?;
    let boot = std::fs::read_to_string("/proc/sys/kernel/random/boot_id").map_err(|_| "boot")?;
    check(
        boot.trim_end() == f.boot
            && start_ticks(parent)? == f.winner_start
            && start_ticks(f.child_pid)? == f.child_start,
        "birth",
    )?;
    Ok(f)
}
fn send_response(fd: RawFd, bytes: &[u8]) -> R<()> {
    check(bytes.len() <= FRAME_LIMIT, "frame_length")?;
    let mut iov = libc::iovec {
        iov_base: bytes.as_ptr().cast_mut().cast(),
        iov_len: bytes.len(),
    };
    let mut control = [0usize; 16];
    let mut msg: libc::msghdr = unsafe { mem::zeroed() };
    msg.msg_iov = &mut iov;
    msg.msg_iovlen = 1;
    msg.msg_control = control.as_mut_ptr().cast();
    unsafe {
        msg.msg_controllen = libc::CMSG_SPACE(size_of::<libc::ucred>() as _) as usize;
        check(
            msg.msg_controllen <= size_of_val(&control),
            "credential_size",
        )?;
        let c = libc::CMSG_FIRSTHDR(&msg);
        (*c).cmsg_type = libc::SCM_CREDENTIALS;
        (*c).cmsg_level = libc::SOL_SOCKET;
        (*c).cmsg_len = libc::CMSG_LEN(size_of::<libc::ucred>() as _) as usize;
        libc::CMSG_DATA(c)
            .cast::<libc::ucred>()
            .write_unaligned(libc::ucred {
                pid: libc::getpid(),
                uid: libc::geteuid(),
                gid: libc::getegid(),
            });
        check(
            libc::sendmsg(fd, &msg, libc::MSG_DONTWAIT | libc::MSG_NOSIGNAL)
                == bytes.len() as isize,
            "ack_send",
        )
    }
}
fn release(fd: RawFd, f: &Frame) -> R<()> {
    let cmp = unsafe {
        libc::syscall(
            libc::SYS_kcmp,
            f.child_pid,
            f.winner_pid,
            0,
            TICKET_FD,
            f.winner_fd,
        )
    };
    if cmp != 0 {
        // Reader must perform successful stable KCMP_FILE even when Yama
        // prevents the child from comparing its own fd to its parent's.
        check(
            cmp == -1
                && matches!(
                    io::Error::last_os_error().raw_os_error(),
                    Some(libc::EPERM | libc::EACCES)
                ),
            "kcmp_file",
        )?;
    }
    let mut challenge = [0u8; 32];
    OsRng
        .try_fill_bytes(&mut challenge)
        .map_err(|_| "entropy")?;
    let mut response = f.clone();
    response.kind = RESPONSE.into();
    response.challenge = hex::encode(challenge);
    let bytes = encode(&response)?;
    send_response(fd, &bytes)?;
    let reply = receive(fd, f.winner_pid, f.deadline_ns)?;
    response.kind = RELEASE.into();
    check(
        hash_ok(&reply.proof) && reply.proof != "0".repeat(64),
        "missing_reader_proof",
    )?;
    response.proof.clone_from(&reply.proof);
    check(reply == response, "ack_binding")?;
    alive(fd)
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Body {
    order: String,
    lifecycle: i64,
    admission_hash: String,
    request_key: String,
    connector: String,
    repository_id: String,
    api_origin: String,
    operation: Produce,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Produce {
    action: String,
    task_sha256: String,
    image: String,
    grant: ModelGrant,
}
fn checked_body(bytes: &[u8], e: &Entry, r: &TaskReceipt) -> R<String> {
    let b: Body = json(bytes)?;
    let op = b.operation;
    let g = op.grant;
    let token = |s: &str| {
        !s.is_empty()
            && s.len() <= 128
            && s.bytes()
                .all(|b| b.is_ascii_alphanumeric() || b"._-".contains(&b))
    };
    let charge = u64::from(g.max_input_tokens) * u64::from(g.input_microusd_per_token);
    let output = u64::from(g.max_output_tokens) * u64::from(g.output_microusd_per_token);
    let total = charge
        .checked_add(output)
        .and_then(|h| h.checked_mul(u64::from(g.max_calls)))
        .and_then(|n| i64::try_from(n).ok());
    check(
        b.order == r.order_id
            && b.lifecycle == r.lifecycle
            && b.admission_hash == r.admission_hash
            && b.request_key == e.request_key
            && b.connector == r.connector
            && b.repository_id == r.repository
            && !b.api_origin.is_empty()
            && op.action == "produce"
            && op.task_sha256 == r.task_sha256
            && op.image.strip_prefix("sha256:").is_some_and(hash_ok)
            && g == e.grant
            && token(&g.grant_id)
            && token(&g.provider)
            && token(&g.model)
            && g.provider != "none"
            && g.origin.strip_prefix("https://").is_some_and(|host| {
                token(host)
                    && host.split('.').all(|label| {
                        !label.is_empty()
                            && label.len() <= 63
                            && label.as_bytes()[0].is_ascii_alphanumeric()
                            && label.as_bytes()[label.len() - 1].is_ascii_alphanumeric()
                            && label
                                .bytes()
                                .all(|b| b.is_ascii_alphanumeric() || b == b'-')
                    })
            })
            && g.disclosure == "admitted-task-checkout-and-tool-results"
            && g.expires_at > Utc::now()
            && (1..=2).contains(&g.max_calls)
            && charge > 0
            && output > 0
            && total
                .is_some_and(|v| v < g.max_cost_microusd.min(e.terms.operator_ceiling_microusd)),
        "produce_operands",
    )?;
    Ok(b.api_origin)
}
fn tmpfs(f: &File) -> bool {
    let mut fs: libc::statfs = unsafe { mem::zeroed() };
    unsafe { libc::fstatfs(f.as_raw_fd(), &mut fs) == 0 && fs.f_type == libc::TMPFS_MAGIC }
}

fn body_bytes(body: &File, pin: &BodyDescription, digest: &str) -> R<Vec<u8>> {
    let fd = body.as_raw_fd();
    let seals = unsafe { libc::fcntl(fd, libc::F_GET_SEALS) };
    check(seals >= 0 && seals & BODY_SEALS == BODY_SEALS, "body_seals")?;
    let m = body.metadata().map_err(|_| "stat")?;
    let flags = unsafe { libc::fcntl(fd, libc::F_GETFL) };
    check(
        flags >= 0
            && flags & (libc::O_ACCMODE | libc::O_PATH) == libc::O_RDONLY
            && m.is_file()
            && m.nlink() == 0
            && m.uid() == uid()
            && m.mode() & 0o7777 == 0o600
            && tmpfs(body),
        "body_backing",
    )?;
    check(
        (m.dev(), m.ino(), m.len(), seals) == (pin.dev, pin.ino, pin.len, pin.seals),
        "body_identity",
    )?;
    let bytes = content(body, BODY_LIMIT)?;
    check(sha(&bytes) == digest, "post_digest")?;
    Ok(bytes)
}

// The read fd and the write refusal use the same pinned parent and leaf name.
// The final no-follow stat detects a replaced leaf across the refused open.
fn sealed_view(parent: &File, name: &std::ffi::CStr, view: &File) -> R<()> {
    let m = view.metadata().map_err(|_| "stat")?;
    check(tmpfs(view), "view_backing")?;
    check(
        m.is_file() && m.nlink() == 1 && m.uid() == uid(),
        "file_identity",
    )?;
    let flags = libc::O_WRONLY | libc::O_NOFOLLOW | libc::O_NONBLOCK | libc::O_CLOEXEC;
    let fd = unsafe { libc::openat(parent.as_raw_fd(), name.as_ptr(), flags) };
    if fd >= 0 {
        drop(unsafe { File::from_raw_fd(fd) });
        return Err("writable_view");
    }
    check(
        matches!(
            io::Error::last_os_error().raw_os_error(),
            Some(libc::EACCES | libc::EAGAIN)
        ),
        "view_write_errno",
    )?;
    check(m.mode() & 0o7777 == 0o400, "view_mode")?;
    let mut after: libc::stat = unsafe { mem::zeroed() };
    check(
        unsafe {
            libc::fstatat(
                parent.as_raw_fd(),
                name.as_ptr(),
                &mut after,
                libc::AT_SYMLINK_NOFOLLOW,
            )
        } == 0
            && (
                after.st_dev,
                after.st_ino,
                after.st_mode,
                after.st_uid,
                after.st_nlink,
            ) == (m.dev(), m.ino(), m.mode(), m.uid(), m.nlink()),
        "view_identity",
    )
}
fn receipt_digest(t: &OperatorRecord) -> R<String> {
    let bytes = encode(t)?;
    let mut hash = Sha256::new();
    for field in [b"b3-operator-record-v1".as_slice(), bytes.as_slice()] {
        hash.update((field.len() as u64).to_be_bytes());
        hash.update(field);
    }
    Ok(hex::encode(hash.finalize()))
}
#[derive(Serialize)]
struct Outcome {
    state: &'static str,
    receipt_digest: Option<String>,
    method_calls: u8,
    method_transactions: Option<u8>,
    refusal_reason: Option<&'static str>,
}
impl Outcome {
    fn refused(reason: &'static str) -> Self {
        Self {
            state: "refused",
            receipt_digest: None,
            method_calls: 0,
            method_transactions: Some(0),
            refusal_reason: Some(reason),
        }
    }
}
fn provision(a: &Admission, args: &Args, body: &File, gate: impl FnOnce() -> R<()>) -> R<Outcome> {
    let p = &a.active.pins;
    let e = &a.entry;
    check(
        args.root == e.root
            && args.db == e.db
            && args.record == p.terms.pin.path
            && args.session_file == p.session_view.path,
        "argument_binding",
    )?;
    let _root = p.root.open(true)?;
    let db = p.db.open(false)?;
    check(
        db.metadata().map_err(|_| "stat")?.mode() & 0o7777 == 0o600,
        "db_mode",
    )?;
    p.manifest.bytes(DOCUMENT_LIMIT)?;
    let terms = terms(&p.terms.bytes(DOCUMENT_LIMIT)?, &e.terms)?;
    let r: TaskReceipt = json(&p.receipt.bytes(DOCUMENT_LIMIT)?)?;
    check(
        r.installation == terms.installation_id
            && r.database == terms.database_id
            && r.actor == a.actor
            && r.order_id == terms.order_id
            && r.lifecycle == terms.lifecycle,
        "original_receipt",
    )?;
    let _body_source = p.post.pin.metadata_file()?;
    let bytes = body_bytes(body, &p.body_description, &e.post_sha256)?;
    let origin = checked_body(&bytes, e, &r)?;
    let source = p.session_source.metadata_file()?;
    check(
        p.session_source.path != p.session_view.path,
        "session_source",
    )?;
    let mut store = ProductStore::open_b3(
        Path::new(&args.root),
        Path::new(&args.db),
        ProductConfig {
            installation_id: terms.installation_id.clone(),
            database_id: terms.database_id.clone(),
        },
    )
    .map_err(|_| "existing_b3_store")?;
    check(
        store.is_b3() && store.scope_policy_enforced().map_err(|_| "scope_policy")?,
        "scope_policy",
    )?;
    let session = p.session_view.session_view(&source)?;
    let digest = bearer(&content(&session, 1024)?)?;
    let owner = store
        .resolve_session(&digest, Utc::now())
        .map_err(|_| "session")?;
    let view = store
        .read_scoped_order(&digest, &r.order_id, Utc::now())
        .map_err(|_| "order_scope")?;
    check(
        owner.role == "owner"
            && owner.actor_id == a.actor
            && owner.actor_id == r.actor
            && owner.authority_revision == r.authority_revision
            && view.order_id == r.order_id
            && view.lifecycle == r.lifecycle
            && view.source_revision == r.instance_revision
            && view.scope_revision == r.scope_revision
            && view.source_instance_id == r.source
            && view.admission_sequence == r.admission_sequence,
        "actor_or_scope",
    )?;
    let grants = store
        .list_product_scope_grants(&digest, &r.actor, &r.source, Utc::now())
        .map_err(|_| "task_grant")?;
    check(
        grants.iter().any(|g| {
            g.enabled
                && g.capability.as_str() == "authorize_task"
                && g.grant_revision == r.grant_revision
                && g.scope_revision == r.scope_revision
        }),
        "task_grant",
    )?;
    let sources = store
        .list_scoped_sources(&digest, Utc::now())
        .map_err(|_| "task_source")?;
    check(
        sources.iter().any(|s| {
            s.current
                && s.source.enabled
                && s.source.source_instance_id == r.source
                && s.source.generation == r.generation
                && s.source_instance_revision == r.instance_revision
                && s.connector_revision == r.source_revision
                && s.source.connector_id == r.connector
                && s.source.identity.key() == view.repository_key
                && s.source.identity.stable_repository_id == r.repository
                && s.source.identity.api_origin == origin
        }),
        "task_source",
    )?;
    let receipt = receipt_digest(&terms)?;
    gate()?;
    match store.provision_b3_order(&digest, &terms) {
        Ok(()) => Ok(Outcome {
            state: "provisioned",
            receipt_digest: Some(receipt),
            method_calls: 1,
            method_transactions: Some(1),
            refusal_reason: None,
        }),
        Err(_) => Ok(Outcome {
            state: "unknown",
            receipt_digest: None,
            method_calls: 1,
            method_transactions: None,
            refusal_reason: Some("method_error"),
        }),
    }
}
fn run() -> R<Outcome> {
    let args = arguments(
        std::env::args_os().skip(1),
        std::env::vars_os().map(|(k, _)| k),
    )?;
    let mut ticket = unsafe { take_inherited(TICKET_FD) }?;
    let channel = unsafe { take_inherited(ACK_FD) }?;
    let body = unsafe { take_inherited(BODY_FD) }?;
    let fd = channel.as_raw_fd();
    let f = offer(fd)?;
    let registry = Pin {
        path: PIN.into(),
        chain: f.registry_chain.clone(),
    }
    .open(false)?;
    check(
        registry.metadata().map_err(|_| "stat")?.mode() & 0o7777 == 0o600
            && std::fs::canonicalize(PIN)
                .map_err(|_| "registry_path")?
                .as_os_str()
                == PIN,
        "registry_path",
    )?;
    writer(registry.as_raw_fd(), CAMPAIGN_BYTE, f.winner_pid)?;
    let w3 = Path::new(PIN).parent().ok_or("registry_path")?;
    let a = resolve(w3, &content(&registry, JOURNAL_LIMIT)?, &f)?;
    let (pin, _) = a.active.ticket.as_ref().ok_or("no_ticket")?;
    let dir = a.active.pins.ticket_dir.open(true)?;
    let separate = pin.open(false)?;
    let m = separate.metadata().map_err(|_| "ticket_stat")?;
    check(
        m.dev() == f.ticket_dev && m.ino() == f.ticket_ino,
        "ticket_identity",
    )?;
    inherited(&ticket, &separate)?;
    let b = &a.active.binding;
    let tip = provisioning(&content(&ticket, JOURNAL_LIMIT)?, &f, b)?;
    release(fd, &f)?;
    // RELEASE grants the child's serialized append slot until exit. The parent
    // holds the publication lock and excludes close, publication and fd changes.
    let gate = || {
        alive(fd)?;
        writer(registry.as_raw_fd(), CAMPAIGN_BYTE, f.winner_pid)?;
        check(
            sha(&content(&registry, JOURNAL_LIMIT)?) == f.registry_prefix
                && sha(&content(&ticket, JOURNAL_LIMIT)?) == tip.hash,
            "superseded",
        )?;
        check(
            monotonic()? < f.deadline_ns && a.entry.grant.expires_at > Utc::now(),
            "deadline",
        )?;
        alive(fd)
    };
    let mut out = provision(&a, &args, &body, gate).unwrap_or_else(Outcome::refused);
    #[derive(Serialize)]
    struct End<'a> {
        binding: &'a Binding,
        #[serde(flatten)]
        outcome: &'a Outcome,
    }
    let append = || -> R<()> {
        alive(fd)?;
        writer(registry.as_raw_fd(), CAMPAIGN_BYTE, f.winner_pid)?;
        check(
            sha(&content(&ticket, JOURNAL_LIMIT)?) == tip.hash
                && sha(&content(&registry, JOURNAL_LIMIT)?) == f.registry_prefix,
            "late_outcome",
        )?;
        let mut bytes = encode(&Row {
            schema_version: 1,
            seq: tip.count + 1,
            previous: tip.hash,
            prefix_len: tip.len,
            campaign: f.campaign,
            data: End {
                binding: b,
                outcome: &out,
            },
        })?;
        bytes.push(b'\n');
        ticket
            .write_all(&bytes)
            .and_then(|()| ticket.sync_all())
            .and_then(|()| dir.sync_all())
            .map_err(|_| "ticket_sync")
    };
    if let Err(reason) = append() {
        out.state = "unknown";
        out.refusal_reason = Some(reason);
    }
    Ok(out)
}
fn main() {
    let outcome = run().unwrap_or_else(Outcome::refused);
    let mut stdout = io::stdout().lock();
    let written = serde_json::to_writer(&mut stdout, &outcome).is_ok()
        && stdout.write_all(b"\n").is_ok()
        && stdout.flush().is_ok();
    std::process::exit(if written && outcome.state == "provisioned" {
        0
    } else {
        1
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::ffi::CStr;
    use std::fs::{self, OpenOptions};
    use std::os::unix::fs::OpenOptionsExt;
    use std::path::PathBuf;

    fn args(extra: &[&str], env: &[&str]) -> R<Args> {
        let base = [
            "--root",
            "/r",
            "--db",
            "/r/product.sqlite",
            "--session-file",
            "/private/view",
            "--record",
            "/private/terms",
        ];
        arguments(
            base.iter().chain(extra).map(OsString::from),
            env.iter().map(OsString::from),
        )
    }
    #[test]
    fn four_arguments_only() {
        assert!(args(&[], &[]).is_ok());
        for extra in [
            vec!["/fifth"],
            vec!["--root", "/r"],
            vec!["--ticket", "/ticket"],
            vec!["--fd", "3"],
            vec!["--max-attempts", "2"],
        ] {
            assert!(args(&extra, &[]).is_err());
        }
    }
    #[test]
    fn environment_overrides() {
        for key in [
            "B4_REGISTRY_PATH",
            "FOUNDRY_PRODUCT_PROFILE",
            "FOUNDRY_INSTALLATION_ID",
            "B4_FD",
            "TICKET_FD",
            "MAX_ATTEMPTS",
        ] {
            assert!(args(&[], &[key]).is_err());
        }
    }
    #[test]
    fn lexical_pin() {
        for p in ["", "/", "r", "//r", "/r//x", "/r/./x", "/r/../x", "/r/"] {
            assert!(!literal_path(p));
        }
        assert!(literal_path("/r/.../.valid"));
    }
    #[test]
    fn bearer_bounds_and_bytes() {
        for b in [
            vec![b'a'; 63],
            vec![b'0'; 65],
            vec![b'x'; 64],
            [vec![b'a'; 63], vec![0]].concat(),
            [vec![b'a'; 64], vec![b'\n'; 961]].concat(),
        ] {
            assert!(bearer(&b).is_err());
        }
        for suffix in [b"".as_slice(), b"\r", b"\n", b"\r\n"] {
            assert_eq!(
                bearer(&[vec![b'A'; 64], suffix.to_vec()].concat()).unwrap(),
                sha(&[b'A'; 64])
            );
        }
        assert_ne!(bearer(&[b'A'; 64]), bearer(&[b'a'; 64]));
    }
    fn record() -> OperatorRecord {
        OperatorRecord {
            installation_id: "I".into(),
            database_id: "D".into(),
            order_id: "O".into(),
            lifecycle: 1,
            operator_ceiling_microusd: 100,
            max_attempts: 1,
        }
    }
    #[test]
    fn six_exact_terms() {
        let r = record();
        let b = encode(&r).unwrap();
        assert!(terms(&b, &r).is_ok());
        let mut value = serde_json::to_value(&r).unwrap();
        for (k, v) in value.as_object().unwrap().clone() {
            value.as_object_mut().unwrap().remove(&k);
            assert!(terms(&encode(&value).unwrap(), &r).is_err());
            value[k] = v;
        }
        for (key, val) in [
            ("max_attempts", 2.into()),
            ("max_attempts", true.into()),
            ("operator_ceiling_microusd", 99.into()),
            ("extra", 1.into()),
            ("order_id", "foreign".into()),
        ] {
            let mut bad = value.clone();
            bad[key] = val;
            assert!(terms(&encode(&bad).unwrap(), &r).is_err());
        }
        let raw = String::from_utf8(b)
            .unwrap()
            .replacen('{', "{\"order_id\":\"O\",", 1);
        assert!(terms(raw.as_bytes(), &r).is_err());
        let mut bad = r.clone();
        bad.max_attempts = 2;
        assert!(terms(&encode(&bad).unwrap(), &bad).is_err());
    }
    fn line<T: Serialize>(prev: &[u8], seq: u64, data: T) -> Vec<u8> {
        let mut bytes = encode(&Row {
            schema_version: 1,
            seq,
            previous: sha(prev),
            prefix_len: prev.len() as u64,
            campaign: "fixture".into(),
            data,
        })
        .unwrap();
        bytes.push(b'\n');
        bytes
    }
    #[test]
    fn journal_prefix_and_predecessor() {
        let first = line(b"", 1, 11);
        let second = line(&first, 2, 22);
        let full = [first.clone(), second.clone()].concat();
        let read = |b: &[u8]| journal::<u32>(b, "fixture", |_, _| Ok(())).map(|p| p.hash);
        assert_eq!(read(&full).unwrap(), sha(&full));
        let changed = line(b"", 1, 12);
        assert!(read(&[changed, second].concat()).is_err());
        assert!(read(&[first.clone(), line(&first, 3, 22)].concat()).is_err());
        assert!(read(&full[..full.len() - 1]).is_err());
    }
    fn head(key: &str, parent: &str, eligible: bool) -> Head {
        let entry = Entry {
            index: 0,
            eligible,
            terms: record(),
            grant: ModelGrant {
                grant_id: "G".into(),
                provider: "local".into(),
                model: "fixture".into(),
                origin: "https://fixture.invalid".into(),
                disclosure: "admitted-task-checkout-and-tool-results".into(),
                expires_at: "2099-01-01T00:00:00Z".parse().unwrap(),
                max_calls: 1,
                max_cost_microusd: 25,
                max_input_tokens: 1,
                max_output_tokens: 1,
                input_microusd_per_token: 1,
                output_microusd_per_token: 1,
            },
            request_key: "K".into(),
            root: "/r".into(),
            db: "/r/product.sqlite".into(),
            session_file: "/v".into(),
            terms_file: "/t".into(),
            terms_sha256: sha(b"terms"),
            post_sha256: sha(b"post"),
            receipt_sha256: sha(b"receipt"),
        };
        Head {
            digest: sha(key.as_bytes()),
            pd: sha(b"pd"),
            actor: "owner".into(),
            mapping: Mapping {
                predecessor: parent.into(),
                pm: sha(b"pm"),
                max_orders: 2,
                entries: vec![entry],
                resolves: vec![],
            },
        }
    }
    #[test]
    fn produce_rejects_injected_limits_and_service() {
        use serde_json::json;
        let g = head("A", "GENESIS", true).mapping.entries.remove(0).grant;
        let v = json!({"order":"O","lifecycle":1,"admission_hash":sha(b"admission"),"request_key":"K","connector":"gh",
            "repository_id":"42","api_origin":"https://fixture.invalid","operation":{"action":"produce","grant":g,
            "task_sha256":sha(b"task"),"image":format!("sha256:{}",sha(b"image"))}});
        assert!(json::<Body>(&encode(&v).unwrap()).is_ok());
        for key in ["max_attempts", "operator_ceiling_microusd", "service_file"] {
            let mut top = v.clone();
            top[key] = 1.into();
            assert!(json::<Body>(&encode(&top).unwrap()).is_err());
            let mut nested = v.clone();
            nested["operation"][key] = 1.into();
            assert!(json::<Body>(&encode(&nested).unwrap()).is_err());
            let mut grant = v.clone();
            grant["operation"]["grant"][key] = 1.into();
            assert!(json::<Body>(&encode(&grant).unwrap()).is_err());
        }
    }
    #[test]
    fn stale_digest_and_delayed_off_branch() {
        let mut h = History::default();
        let a = sha(b"A");
        let w = sha(b"W");
        h.publish(vec![head("A", "GENESIS", true)]).unwrap();
        h.publish(vec![head("W", &a, false)]).unwrap();
        h.publish(vec![head("B", &a, true)]).unwrap();
        h.publish(vec![head("C", &sha(b"B"), true)]).unwrap();
        for d in [&a, &w, &sha(b"B"), &sha(b"C")] {
            assert!(h.claim(0, d).is_err());
        }
        assert_eq!(h.head.as_ref().unwrap().digest, w);
        h.publish(vec![head("R", &w, true)]).unwrap();
        h.claim(0, &sha(b"R")).unwrap();
    }
    #[test]
    fn competing_successors_require_resolution() {
        let mut h = History::default();
        let a = sha(b"A");
        h.publish(vec![head("A", "GENESIS", true)]).unwrap();
        h.publish(vec![head("B", &a, true), head("C", &a, true)])
            .unwrap();
        assert!(h.claim(0, &a).is_err());
        let mut r = head("R", &a, true);
        r.mapping.resolves = vec![sha(b"B"), sha(b"C")];
        h.publish(vec![r]).unwrap();
        h.claim(0, &sha(b"R")).unwrap();
    }
    #[test]
    fn consumed_index_survives_successor() {
        let mut h = History::default();
        let a = sha(b"A");
        h.publish(vec![head("A", "GENESIS", true)]).unwrap();
        h.claim(0, &a).unwrap();
        assert!(h.claim(0, &a).is_err());
        h.publish(vec![head("B", &a, true)]).unwrap();
        assert!(h.claim(0, &sha(b"B")).is_err());
    }
    fn frame() -> Frame {
        Frame {
            version: 1,
            kind: OFFER.into(),
            campaign: "fixture".into(),
            index: 0,
            winner_pid: 1,
            winner_start: 1,
            boot: "boot".into(),
            child_pid: 2,
            child_start: 1,
            winner_fd: 8,
            ticket_fd: TICKET_FD,
            ticket_dev: 1,
            ticket_ino: 2,
            registry_chain: sha(b"ids"),
            registry_prefix: sha(b"registry"),
            ticket_prefix: String::new(),
            nonce: sha(b"nonce"),
            challenge: String::new(),
            proof: String::new(),
            deadline_ns: 1,
        }
    }
    #[test]
    fn torn_or_replayed_ticket() {
        let b = Binding {
            index: 0,
            claim_prefix: sha(b"claim"),
            acceptance: sha(b"A"),
            pd: sha(b"P"),
            pm: sha(b"M"),
            terms_sha256: sha(b"T"),
            post_sha256: sha(b"B"),
            body_description: BodyDescription {
                dev: 1,
                ino: 2,
                len: 1,
                seals: BODY_SEALS,
            },
        };
        let transition = |s: &str| Transition {
            binding: b.clone(),
            state: s.into(),
        };
        let mut bytes = line(b"", 1, transition("allocated"));
        bytes.extend(line(&bytes, 2, transition("provisioning")));
        let mut f = frame();
        f.ticket_prefix = sha(&bytes);
        assert!(provisioning(&bytes, &f, &b).is_ok());
        let mut different = b.clone();
        different.body_description.ino ^= 1;
        assert_eq!(
            provisioning(&bytes, &f, &different).err(),
            Some("ticket_state")
        );
        bytes.pop();
        f.ticket_prefix = sha(&bytes);
        assert!(provisioning(&bytes, &f, &b).is_err());
        bytes.push(b'\n');
        bytes.extend(line(&bytes, 3, transition("provisioning")));
        f.ticket_prefix = sha(&bytes);
        assert!(provisioning(&bytes, &f, &b).is_err());
    }
    // Each test owns its fixture files. No compiled campaign pin is opened.
    struct Scratch(PathBuf);
    impl Scratch {
        fn new() -> Self {
            let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../target/b4-selftest");
            fs::create_dir_all(&root).unwrap();
            let dir = root.join(format!("locks-{}", OsRng.next_u64()));
            fs::create_dir(&dir).unwrap();
            Self(dir)
        }
        fn file(&self, name: &str) -> File {
            OpenOptions::new()
                .read(true)
                .append(true)
                .create_new(true)
                .mode(0o600)
                .open(self.0.join(name))
                .unwrap()
        }
    }
    impl Drop for Scratch {
        fn drop(&mut self) {
            fs::remove_dir_all(&self.0).unwrap();
        }
    }
    #[test]
    fn complete_registry_handoff_and_changed_anchor() {
        use serde_json::{Value, json};
        let scratch = Scratch::new();
        let w3 = scratch.0.canonicalize().unwrap();
        let mut f = frame();
        let mapping = head("A", "GENESIS", true).mapping;
        let store = |name: &str, object: Value| {
            let path = w3.join(name);
            let data = encode(&object).unwrap();
            scratch.file(name).write_all(&data).unwrap();
            let chain = walk(path.to_str().unwrap(), false, false).unwrap().chain;
            json!({"pin":{"path":path,"chain":chain},"sha256":sha(&data)})
        };
        let proposal = store(
            "proposal.json",
            json!({"schema_version":1,"campaign":"fixture","mapping":mapping,
            "actor":"owner","owner_account":"account","lv02_seal_sha256":sha(b"seal"),
            "certificate_sha256":[sha(b"cert")],"owner_terms_and_annex":"synthetic exhibit"}),
        );
        let acceptance = store(
            "acceptance.json",
            json!({"schema_version":1,"campaign":"fixture","mapping":mapping,
            "proposal":proposal,"actor":"owner","owner_account":"account","channel":"fixture","message_id":"1",
            "utc":"2000-01-01T00:00:00Z","registry_chain":f.registry_chain}),
        );
        let mut bytes = line(b"", 1, json!({"kind":"publish","records":[acceptance]}));
        let pin = |path: &str| json!({"path":path,"chain":sha(b"metadata")});
        let blob = |path: &str, data: &[u8]| json!({"pin":pin(path),"sha256":sha(data)});
        let dir = w3.join("tickets");
        let pins = json!({"index":0,"acceptance":acceptance["sha256"],"root":pin("/r"),"db":pin("/r/product.sqlite"),
            "terms":blob("/t",b"terms"),"post":blob("/r/produce.json",b"post"),
            "body_description":{"dev":1,"ino":2,"len":4,"seals":BODY_SEALS},"receipt":blob("/receipt",b"receipt"),
            "manifest":blob("/manifest",b"pm"),"session_source":pin("/s"),"session_view":pin("/v"),
            "ticket_dir":pin(dir.to_str().unwrap()),"profile":"b3"});
        bytes.extend(line(&bytes, 2, json!({"kind":"operands","pins":pins})));
        bytes.extend(line(&bytes,3,json!({"kind":"claim","index":0,"acceptance":acceptance["sha256"],
            "operands_prefix":sha(&bytes),"winner":{"pid":f.winner_pid,"start":f.winner_start,"boot":f.boot,"fd":f.winner_fd}})));
        f.ticket_prefix = sha(b"ticket");
        bytes.extend(line(
            &bytes,
            4,
            json!({"kind":"handoff","index":0,"claim_prefix":sha(&bytes),
            "ticket":pin(dir.join("0.json").to_str().unwrap()),"ticket_prefix":f.ticket_prefix,
            "child_pid":f.child_pid,"child_start":f.child_start,"nonce":f.nonce}),
        ));
        f.registry_prefix = sha(&bytes);
        assert!(resolve(&w3, &bytes, &f).is_ok());
        f.child_start += 1;
        assert_eq!(resolve(&w3, &bytes, &f).err(), Some("child_designation"));
        f.child_start -= 1;
        fs::write(w3.join("proposal.json"), b"{}").unwrap();
        assert_eq!(resolve(&w3, &bytes, &f).err(), Some("file_digest"));
    }
    // Unlike ordinary worktree scratch, the view fixture keeps both directories open.
    struct ViewScratch {
        parent: File,
        name: CString,
        dir: File,
        identity: (u64, u64),
    }

    const DIR_FLAGS: i32 = libc::O_RDONLY | libc::O_DIRECTORY;

    fn fixture_openat(at: RawFd, name: &CStr, flags: i32, mode: u32) -> io::Result<File> {
        let mut how: libc::open_how = unsafe { mem::zeroed() };
        how.flags = (flags | libc::O_NOFOLLOW | libc::O_CLOEXEC) as u64;
        how.mode = mode.into();
        how.resolve = libc::RESOLVE_NO_SYMLINKS;
        if at != libc::AT_FDCWD {
            how.resolve |= libc::RESOLVE_NO_XDEV;
        }
        let fd = unsafe {
            libc::syscall(
                libc::SYS_openat2,
                at,
                name.as_ptr(),
                &how,
                size_of::<libc::open_how>(),
            )
        };
        if fd < 0 {
            Err(io::Error::last_os_error())
        } else {
            Ok(unsafe { File::from_raw_fd(fd as RawFd) })
        }
    }

    struct FixtureMount<'a> {
        id: u64,
        parent_id: u64,
        device: (u32, u32),
        root: &'a Path,
        point: &'a Path,
        fs_type: &'a str,
    }

    fn fixture_mounts(info: &str) -> Option<Vec<FixtureMount<'_>>> {
        info.lines()
            .map(|line| {
                let (mount, filesystem) = line.split_once(" - ")?;
                let mut fields = mount.split(' ');
                let id = fields.next()?.parse().ok()?;
                let parent_id = fields.next()?.parse().ok()?;
                let (major, minor) = fields.next()?.split_once(':')?;
                Some(FixtureMount {
                    id,
                    parent_id,
                    device: (major.parse().ok()?, minor.parse().ok()?),
                    root: Path::new(fields.next()?),
                    point: Path::new(fields.next()?),
                    fs_type: filesystem.split_ascii_whitespace().next()?,
                })
            })
            .collect()
    }

    #[test]
    fn fixture_mounts_preserves_carriage_return_in_root() {
        let info = "42 1 0:7 /one\rtwo /mounted rw - tmpfs tmpfs rw\n";
        let mounts = fixture_mounts(info).unwrap();
        assert_eq!(mounts[0].root, Path::new("/one\rtwo"));
        assert_eq!(mounts[0].point, Path::new("/mounted"));
    }

    impl FixtureMount<'_> {
        fn permits(&self, base: &Path, mounts: &[FixtureMount<'_>]) -> bool {
            let root = Path::new("/");
            if self.point != base || self.root != root || self.fs_type != "tmpfs" {
                return false;
            }
            // A stacked candidate is ambiguous. Another whole-root presentation is an alias.
            if mounts.iter().any(|other| {
                other.id != self.id
                    && (other.point == base || (other.device == self.device && other.root == root))
            }) {
                return false;
            }

            // Every covering mount must lie on the candidate's route to the namespace root.
            let mut ancestors = HashSet::new();
            let mut current = self;
            while let Some(parent) = mounts.iter().find(|m| m.id == current.parent_id) {
                if parent.id == current.id {
                    break;
                }
                if !ancestors.insert(parent.id) {
                    return false;
                }
                current = parent;
            }
            current.point == root
                && mounts.iter().all(|other| {
                    other.id == self.id
                        || !base.starts_with(other.point)
                        || ancestors.contains(&other.id)
                })
        }
    }

    fn fixture_statx(dir: &File) -> Option<libc::statx> {
        let mut stat = unsafe { mem::zeroed() };
        let rc = unsafe {
            libc::statx(
                dir.as_raw_fd(),
                c"".as_ptr(),
                libc::AT_EMPTY_PATH,
                libc::STATX_BASIC_STATS | libc::STATX_MNT_ID,
                &mut stat,
            )
        };
        (rc == 0 && stat.stx_mask & libc::STATX_MNT_ID != 0).then_some(stat)
    }

    fn fixture_parent(base: &Path, shared: bool) -> Option<File> {
        let info = fs::read_to_string("/proc/self/mountinfo").ok()?;
        let mounts = fixture_mounts(&info)?;
        let mount = mounts.iter().find(|m| m.permits(base, &mounts))?;
        let path = CString::new(mount.point.as_os_str().as_encoded_bytes()).ok()?;
        let flags = libc::O_PATH | libc::O_DIRECTORY;
        let parent = fixture_openat(libc::AT_FDCWD, &path, flags, 0).ok()?;
        let stat = fixture_statx(&parent)?;
        let attr = libc::STATX_ATTR_MOUNT_ROOT as u64;
        let m = parent.metadata().ok()?;
        let permitted = if shared {
            m.uid() == 0 && m.mode() & libc::S_ISVTX != 0
        } else {
            m.uid() == uid() && m.mode() & 0o077 == 0
        };
        if stat.stx_attributes_mask & stat.stx_attributes & attr == 0
            || stat.stx_mnt_id != mount.id
            || (stat.stx_dev_major, stat.stx_dev_minor) != mount.device
            || !tmpfs(&parent)
            || !permitted
        {
            return None;
        }
        // Recheck presentations by the retained descriptor's mount ID before mkdirat.
        let info = fs::read_to_string("/proc/self/mountinfo").ok()?;
        let mounts = fixture_mounts(&info)?;
        let current = mounts.iter().find(|m| m.id == stat.stx_mnt_id)?;
        (current.device == (stat.stx_dev_major, stat.stx_dev_minor)
            && current.permits(base, &mounts))
        .then_some(parent)
    }

    impl Scratch {
        fn view_tmpfs() -> ViewScratch {
            let runtime = PathBuf::from(format!("/run/user/{}", uid()));
            for (base, shared) in [(runtime.as_path(), false), (Path::new("/dev/shm"), true)] {
                let Some(parent) = fixture_parent(base, shared) else {
                    continue;
                };
                let name = CString::new(format!("b4-view-{:016x}", OsRng.next_u64())).unwrap();
                if unsafe { libc::mkdirat(parent.as_raw_fd(), name.as_ptr(), 0o700) } != 0 {
                    continue;
                }
                let dir = fixture_openat(parent.as_raw_fd(), &name, DIR_FLAGS, 0).unwrap();
                let m = dir.metadata().unwrap();
                assert_eq!((m.uid(), m.mode() & 0o7777), (uid(), 0o700));
                return ViewScratch {
                    parent,
                    name,
                    dir,
                    identity: (m.dev(), m.ino()),
                };
            }
            panic!(
                "session-view tests require a permitted writable tmpfs at /run/user/<euid> or /dev/shm"
            );
        }
    }

    impl ViewScratch {
        fn create_file(&self, name: &CStr) -> File {
            fixture_openat(
                self.dir.as_raw_fd(),
                name,
                libc::O_RDWR | libc::O_APPEND | libc::O_CREAT | libc::O_EXCL,
                0o600,
            )
            .unwrap()
        }

        fn read_file(&self, name: &CStr) -> File {
            fixture_openat(self.dir.as_raw_fd(), name, libc::O_RDONLY, 0).unwrap()
        }

        fn check_identity(&self, name: &CStr) {
            let current = fixture_openat(self.parent.as_raw_fd(), name, DIR_FLAGS, 0).unwrap();
            let m = current.metadata().unwrap();
            assert_eq!((m.dev(), m.ino()), self.identity, "view fixture replaced");
        }
    }

    impl Drop for ViewScratch {
        fn drop(&mut self) {
            let parent = self.parent.as_raw_fd();
            self.check_identity(&self.name);
            for leaf in [c"view", c"other"] {
                if unsafe { libc::unlinkat(self.dir.as_raw_fd(), leaf.as_ptr(), 0) } != 0 {
                    assert_eq!(
                        io::Error::last_os_error().raw_os_error(),
                        Some(libc::ENOENT)
                    );
                }
            }
            self.check_identity(&self.name);
            assert_eq!(
                unsafe { libc::unlinkat(parent, self.name.as_ptr(), libc::AT_REMOVEDIR) },
                0
            );
        }
    }
    fn memfd(bytes: &[u8], seals: i32) -> (File, BodyDescription) {
        let fd = unsafe {
            libc::memfd_create(
                c"b4-body-test".as_ptr(),
                libc::MFD_ALLOW_SEALING | libc::MFD_CLOEXEC,
            )
        };
        assert!(fd >= 0);
        let mut writer = unsafe { File::from_raw_fd(fd) };
        writer.write_all(bytes).unwrap();
        assert_eq!(unsafe { libc::fchmod(fd, 0o600) }, 0);
        assert_eq!(unsafe { libc::fcntl(fd, libc::F_ADD_SEALS, seals) }, 0);
        let body = File::open(format!("/proc/self/fd/{fd}")).unwrap();
        let m = body.metadata().unwrap();
        (
            body,
            BodyDescription {
                dev: m.dev(),
                ino: m.ino(),
                len: m.len(),
                seals,
            },
        )
    }
    #[test]
    fn inherited_body_requires_all_seals_and_pinned_bytes() {
        let bytes = b"authorized body";
        let digest = sha(bytes);
        let (body, pin) = memfd(bytes, BODY_SEALS);
        assert_eq!(body_bytes(&body, &pin, &digest).unwrap(), bytes);
        for omitted in [
            BODY_SEALS,
            libc::F_SEAL_SEAL,
            libc::F_SEAL_SHRINK,
            libc::F_SEAL_GROW,
            libc::F_SEAL_WRITE,
        ] {
            let (unsealed, pin) = memfd(bytes, BODY_SEALS & !omitted);
            assert_eq!(body_bytes(&unsealed, &pin, &digest), Err("body_seals"));
        }
        let (tampered, pin) = memfd(b"unauthorized pre-seal bytes", BODY_SEALS);
        assert_eq!(body_bytes(&tampered, &pin, &digest), Err("post_digest"));
    }
    #[test]
    fn body_description_identity_length_and_bound() {
        let (body, pin) = memfd(b"post", BODY_SEALS);
        for different in [
            BodyDescription {
                dev: pin.dev ^ 1,
                ..pin.clone()
            },
            BodyDescription {
                ino: pin.ino ^ 1,
                ..pin.clone()
            },
            BodyDescription {
                len: pin.len + 1,
                ..pin.clone()
            },
            BodyDescription {
                seals: pin.seals ^ 16,
                ..pin.clone()
            },
        ] {
            assert_eq!(
                body_bytes(&body, &different, &sha(b"post")),
                Err("body_identity")
            );
        }
        for len in [BODY_LIMIT, BODY_LIMIT + 1] {
            let data = vec![0; len];
            let (body, pin) = memfd(&data, BODY_SEALS);
            assert_eq!(
                body_bytes(&body, &pin, &sha(&data)),
                if len == BODY_LIMIT {
                    Ok(data)
                } else {
                    Err("length")
                }
            );
        }
    }
    #[test]
    fn closed_body_description_schema() {
        for invalid in [
            r#"{"dev":1,"ino":2,"seals":15}"#,
            r#"{"dev":1,"ino":2,"len":4,"seals":15,"path":"/other"}"#,
            r#"{"dev":1,"ino":2,"len":4,"seals":15,"ino":2}"#,
        ] {
            assert!(json::<BodyDescription>(invalid.as_bytes()).is_err());
        }
    }
    #[test]
    fn closed_or_swapped_body_slot() {
        // Keep the test harness's descriptors intact. Only the fork child remaps
        // the two slots and runs the same fd checks as G1.
        let dir = Scratch::new();
        let ticket = dir.file("ticket");
        let (body, _) = memfd(b"post", BODY_SEALS);
        let dup_high = |f: &File| {
            let fd = unsafe { libc::fcntl(f.as_raw_fd(), libc::F_DUPFD_CLOEXEC, 10) };
            assert!(fd >= 0);
            unsafe { File::from_raw_fd(fd) }
        };
        let ticket = dup_high(&ticket);
        let body = dup_high(&body);
        let pid = unsafe { libc::fork() };
        assert!(pid >= 0);
        if pid == 0 {
            let refused = unsafe {
                libc::close(BODY_FD);
                take_inherited(BODY_FD).err() == Some("missing_descriptor")
                    && libc::dup2(body.as_raw_fd(), TICKET_FD) == TICKET_FD
                    && libc::dup2(ticket.as_raw_fd(), BODY_FD) == BODY_FD
                    && inherited(&take_inherited(TICKET_FD).unwrap(), &ticket)
                        == Err("ticket_identity")
                    && body_bytes(
                        &take_inherited(BODY_FD).unwrap(),
                        &BodyDescription {
                            dev: 0,
                            ino: 0,
                            len: 4,
                            seals: BODY_SEALS,
                        },
                        "",
                    )
                    .err()
                        == Some("body_seals")
            };
            unsafe { libc::_exit(if refused { 0 } else { 1 }) }
        }
        let mut status = 0;
        assert_eq!(unsafe { libc::waitpid(pid, &mut status, 0) }, pid);
        assert!(libc::WIFEXITED(status));
        assert_eq!(libc::WEXITSTATUS(status), 0);
    }
    #[test]
    fn private_sources_are_metadata_only_and_cannot_supply_the_view() {
        let scratch = Scratch::new();
        drop(scratch.file("source"));
        let path = scratch
            .0
            .canonicalize()
            .unwrap()
            .join("source")
            .into_os_string()
            .into_string()
            .unwrap();
        let pin = Pin {
            chain: walk(&path, false, true).unwrap().chain,
            path,
        };
        let source = pin.metadata_file().unwrap();
        assert_ne!(
            unsafe { libc::fcntl(source.as_raw_fd(), libc::F_GETFL) } & libc::O_PATH,
            0
        );
        assert_eq!(pin.session_view(&source).err(), Some("session_view_alias"));
        fs::rename(&pin.path, scratch.0.join("original")).unwrap();
        drop(scratch.file("source"));
        assert_eq!(pin.metadata_file().err(), Some("path_identity"));
        fs::remove_file(&pin.path).unwrap();
        std::os::unix::fs::symlink("original", &pin.path).unwrap();
        assert_eq!(pin.metadata_file().err(), Some("file_identity"));
    }
    #[test]
    fn session_view_kernel_refusal() {
        use std::os::unix::fs::PermissionsExt;
        let dir = Scratch::view_tmpfs();
        let parent = &dir.dir;
        let file = dir.create_file(c"view");
        assert_eq!(sealed_view(parent, c"view", &file), Err("writable_view"));
        file.set_permissions(fs::Permissions::from_mode(0o400))
            .unwrap();
        drop(file);
        let view = dir.read_file(c"view");
        sealed_view(parent, c"view", &view).unwrap();
        assert_eq!(
            sealed_view(parent, c"absent", &view),
            Err("view_write_errno")
        );
        // A second mode-0400 inode must not supply the refusal for this one.
        let other = dir.create_file(c"other");
        other
            .set_permissions(fs::Permissions::from_mode(0o400))
            .unwrap();
        assert_eq!(sealed_view(parent, c"other", &view), Err("view_identity"));
    }
    #[test]
    fn session_view_lease_requires_private_read_mode() {
        use std::os::unix::fs::PermissionsExt;
        let dir = Scratch::view_tmpfs();
        let parent = &dir.dir;
        drop(dir.create_file(c"view"));
        let view = dir.read_file(c"view");
        // Lease-break notification is process-directed. Restore only after
        // dropping the lease. No test runs a live custody holder.
        let previous = unsafe { libc::signal(libc::SIGIO, libc::SIG_IGN) };
        assert_ne!(previous, libc::SIG_ERR);
        assert_eq!(
            unsafe { libc::fcntl(view.as_raw_fd(), libc::F_SETLEASE, libc::F_RDLCK) },
            0
        );
        assert_eq!(
            unsafe { libc::fcntl(view.as_raw_fd(), libc::F_GETLEASE) },
            libc::F_RDLCK
        );
        // EAGAIN under the lease is insufficient on a mode-0600 view.
        assert_eq!(sealed_view(parent, c"view", &view), Err("view_mode"));
        view.set_permissions(fs::Permissions::from_mode(0o400))
            .unwrap();
        sealed_view(parent, c"view", &view).unwrap();
        drop(view);
        unsafe { libc::signal(libc::SIGIO, previous) };
    }
    #[test]
    fn fixture_registry_lock_conflict() {
        let s = Scratch::new();
        let owner = s.file("registry.json");
        lock(owner.as_raw_fd(), libc::F_SETLK, CAMPAIGN_BYTE).unwrap();
        let other = OpenOptions::new()
            .read(true)
            .write(true)
            .open(s.0.join("registry.json"))
            .unwrap();
        let parent = std::process::id() as i32;
        // After fork the child only uses fcntl and _exit. POSIX record locks
        // belong to the parent PID even when the descriptor was inherited.
        let pid = unsafe { libc::fork() };
        assert!(pid >= 0);
        if pid == 0 {
            let held = writer(other.as_raw_fd(), CAMPAIGN_BYTE, parent).is_ok()
                && lock(other.as_raw_fd(), libc::F_SETLK, CAMPAIGN_BYTE).is_err();
            unsafe { libc::_exit(if held { 0 } else { 1 }) }
        }
        let mut status = 0;
        assert_eq!(unsafe { libc::waitpid(pid, &mut status, 0) }, pid);
        assert!(libc::WIFEXITED(status));
        assert_eq!(libc::WEXITSTATUS(status), 0);
    }
    #[test]
    fn missing_inherited_descriptor() {
        assert!(unsafe { take_inherited(-1) }.is_err());
    }
    #[test]
    fn different_ticket_inode() {
        let s = Scratch::new();
        let one = s.file("one");
        let two = s.file("two");
        lock(one.as_raw_fd(), libc::F_OFD_SETLK, AUTHORITY_BYTE).unwrap();
        assert_eq!(inherited(&one, &two), Err("ticket_identity"));
    }
    #[test]
    fn unlocked_and_reopened_ticket() {
        let s = Scratch::new();
        let holder = s.file("ticket");
        let separate = OpenOptions::new()
            .read(true)
            .append(true)
            .open(s.0.join("ticket"))
            .unwrap();
        assert_eq!(inherited(&holder, &separate), Err("lock_owner"));
        lock(holder.as_raw_fd(), libc::F_OFD_SETLK, AUTHORITY_BYTE).unwrap();
        assert_eq!(
            inherited(&separate, &holder.try_clone().unwrap()),
            Err("unrelated_description")
        );
        let reader = File::open(s.0.join("ticket")).unwrap();
        assert_eq!(inherited(&separate, &reader), Err("unrelated_description"));
        inherited(&holder.try_clone().unwrap(), &reader).unwrap();
    }
}
