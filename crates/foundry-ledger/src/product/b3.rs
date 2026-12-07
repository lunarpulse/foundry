//! Explicit, existing-only B3 handles. The private identity file binds restarts
//! to the directory and database allocated at exclusive creation.
pub(super) mod evaluation;
mod retrospective;

use super::*;
use rusqlite::{OpenFlags, Transaction};
use serde::{Deserialize, Serialize};
use std::fs::{self, File, OpenOptions};
use std::io::{Read, Write};
use std::os::unix::fs::{MetadataExt, OpenOptionsExt};
use std::time::{Duration, Instant};

const SCHEMA: &str = include_str!("b3/schema.sql");
const SIDES: [&str; 3] = ["-journal", "-wal", "-shm"];

type Catalog = Vec<(String, String, String, Option<String>)>;

pub(super) fn private_artifact_root(
    path: &Path,
    owner: u32,
    create: bool,
) -> Result<(), ProductError> {
    use std::os::unix::fs::DirBuilderExt;
    if !path.is_absolute() {
        return Err(ProductError::InvalidConfig);
    }
    let parent = path.parent().ok_or(ProductError::InvalidConfig)?;
    if fs::canonicalize(parent).map_err(invalid)?.as_os_str() != parent.as_os_str() {
        return Err(ProductError::InvalidConfig);
    }
    if create && !path.try_exists().map_err(invalid)? {
        let dir = fs::symlink_metadata(parent).map_err(invalid)?;
        if !dir.is_dir() || dir.uid() != owner || dir.mode() & 0o7777 != 0o700 {
            return Err(ProductError::InvalidConfig);
        }
        fs::DirBuilder::new()
            .mode(0o700)
            .create(path)
            .map_err(invalid)?;
    }
    let m = fs::symlink_metadata(path).map_err(invalid)?;
    if !m.is_dir()
        || m.uid() != owner
        || m.mode() & 0o7777 != 0o700
        || fs::canonicalize(path).map_err(invalid)?.as_os_str() != path.as_os_str()
    {
        return Err(ProductError::InvalidConfig);
    }
    Ok(())
}

pub(super) fn version_five(conn: &Connection) -> Result<bool, ProductError> {
    Ok(conn.query_row(
        "SELECT schema_version=5 FROM product_meta_v1 WHERE singleton=1",
        [],
        |r| r.get(0),
    )?)
}

fn catalog(conn: &Connection) -> Result<Catalog, ProductError> {
    let mut q =
        conn.prepare("SELECT type,name,tbl_name,sql FROM sqlite_schema ORDER BY type,name")?;
    Ok(
        q.query_map([], |r| Ok((r.get(0)?, r.get(1)?, r.get(2)?, r.get(3)?)))?
            .collect::<rusqlite::Result<_>>()?,
    )
}

fn install(tx: &Transaction<'_>, config: &ProductConfig) -> Result<(), ProductError> {
    initialize_product_schema_in(tx, config, StoreOpenMode::Normal)?;
    tx.execute_batch(code_change::FIRST_OBSERVATION_SCHEMA)?;
    tx.execute_batch(code_change::SCHEMA)?;
    tx.execute_batch(code_change::model::MODEL_SCHEMA)?;
    // The owner decision adds a provisioning receipt before the four frozen
    // tables have a legal parent row. The disjoint key domain belongs solely
    // to that authenticated writer, even across owners and OR REPLACE.
    tx.execute_batch("CREATE UNIQUE INDEX product_b3_operator_order ON product_scope_operations_v1(request_key)
        WHERE substr(CAST(request_key AS BLOB),1,12)=CAST('b3-operator'||char(0) AS BLOB);
        CREATE TRIGGER product_b3_operator_authority BEFORE INSERT ON product_scope_operations_v1
        WHEN substr(CAST(NEW.request_key AS BLOB),1,12)=CAST('b3-operator'||char(0) AS BLOB)
        AND (b3_provisioning() IS NOT 1 OR EXISTS(SELECT 1 FROM product_scope_operations_v1 WHERE request_key=NEW.request_key))
        BEGIN SELECT RAISE(ABORT,'unauthorized or duplicate operator receipt'); END;")?;
    tx.execute_batch(SCHEMA)?;
    if tx.execute(
        "UPDATE product_meta_v1 SET schema_version=5 WHERE singleton=1 AND schema_version=4",
        [],
    )? != 1
    {
        return Err(ProductError::ContractMismatch);
    }
    Ok(())
}

fn expected_catalog() -> Result<&'static Catalog, ProductError> {
    static EXPECTED: std::sync::OnceLock<Catalog> = std::sync::OnceLock::new();
    if let Some(v) = EXPECTED.get() {
        return Ok(v);
    }
    let mut conn = Connection::open_in_memory()?;
    let tx = conn.transaction()?;
    install(
        &tx,
        &ProductConfig {
            installation_id: "schema".into(),
            database_id: "schema".into(),
        },
    )?;
    let v = catalog(&tx)?;
    Ok(EXPECTED.get_or_init(|| v))
}

fn validate(
    tx: &Transaction<'_>,
    config: &ProductConfig,
    writer: bool,
) -> Result<(), ProductError> {
    if &catalog(tx)? != expected_catalog()? {
        return Err(ProductError::ContractMismatch);
    }
    let valid: bool = tx.query_row(
        "SELECT EXISTS(SELECT 1 FROM foundry_contract c JOIN product_meta_v1 p USING(singleton)
         JOIN product_review_meta_v1 r USING(singleton) JOIN product_result_meta_v1 v USING(singleton)
         WHERE c.singleton=1 AND c.contract='ProductAtomicV1' AND p.schema_version=5 AND r.schema_version=1
         AND v.result_contract_version=1 AND v.legacy_approval_cutoff_seq=0
         AND p.installation_id=?1 AND r.installation_id=?1 AND v.installation_id=?1
         AND p.database_id=?2 AND r.database_id=?2 AND v.database_id=?2)",
        params![config.installation_id, config.database_id], |r| r.get(0))?;
    if !valid {
        return Err(ProductError::ContractMismatch);
    }
    if writer {
        validate_product_pin_rows_in(tx)?;
        let inconsistent: bool = tx.query_row(
            "SELECT EXISTS(SELECT 1 FROM pragma_foreign_key_check)
             OR EXISTS(SELECT 1 FROM product_run_evaluations_v1 e WHERE NOT EXISTS
                (SELECT 1 FROM product_exec_budget_v1 b JOIN product_exec_runs_v1 r USING(order_id)
                 WHERE b.operation_key=e.operation_key AND b.order_id=e.order_id AND b.lifecycle=e.lifecycle
                 AND r.attempt=e.attempt AND r.run_id=e.run_id))
             OR EXISTS(SELECT 1 FROM product_result_legacy_hosts_v1)
             OR EXISTS(SELECT 1 FROM product_result_legacy_tuples_v1)
             OR EXISTS(SELECT 1 FROM product_w1_grant_sidecar_v1 s WHERE NOT EXISTS
                (SELECT 1 FROM product_w1_operations_v1 o WHERE o.operation='select' AND o.order_id=s.order_id
                 AND o.lifecycle=s.lifecycle AND o.selection_result_revision=s.selection_revision AND o.actor_id=s.selector_subject_id))
             OR EXISTS(SELECT 1 FROM product_w1_operations_v1 o WHERE o.operation='select' AND NOT EXISTS
                (SELECT 1 FROM product_w1_grant_sidecar_v1 s WHERE o.order_id=s.order_id AND o.lifecycle=s.lifecycle
                 AND o.selection_result_revision=s.selection_revision AND o.actor_id=s.selector_subject_id))",
            [], |r| r.get(0))?;
        if inconsistent {
            return Err(ProductError::ContractMismatch);
        }
    }
    Ok(())
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Identity {
    root: PathBuf,
    path: PathBuf,
    root_dev: u64,
    root_ino: u64,
    db_dev: u64,
    db_ino: u64,
    installation_id: String,
    database_id: String,
}

/// The database identity verified by the initial product open. Secondary
/// controllers must retain this value across requests and reopens.
#[derive(Clone)]
pub struct ProductDatabase {
    path: PathBuf,
    config: ProductConfig,
    identity: Option<Identity>,
}

impl ProductDatabase {
    pub fn open(&self) -> Result<ProductStore, ProductError> {
        if let Some(pin) = &self.identity {
            let custody = Custody::existing(&pin.root, &self.path, &self.config)?;
            if custody.identity != *pin {
                return Err(ProductError::ContractMismatch);
            }
            ProductStore::reopen_b3(custody, self.config.clone())
        } else {
            if !self.path.is_file() {
                return Err(ProductError::InvalidConfig);
            }
            ProductStore::create_product_pin_store(&self.path, &self.config)
        }
    }
}

pub(super) struct Custody {
    identity: Identity,
    // Held shared for the life of the connection. Recovery needs exclusive custody.
    lock: File,
    provisioning: std::sync::Arc<std::sync::atomic::AtomicBool>,
}

fn invalid(_: std::io::Error) -> ProductError {
    ProductError::InvalidConfig
}

fn suffix(path: &Path, suffix: &str) -> PathBuf {
    let mut name = path.as_os_str().to_os_string();
    name.push(suffix);
    name.into()
}

fn root_metadata(
    root: &Path,
    path: &Path,
    config: &ProductConfig,
) -> Result<fs::Metadata, ProductError> {
    let m = fs::symlink_metadata(root).map_err(invalid)?;
    if !m.is_dir()
        || m.mode() & 0o7777 != 0o700
        || fs::canonicalize(root).map_err(invalid)?.as_os_str() != root.as_os_str()
        || !path
            .file_name()
            .is_some_and(|name| root.join(name).as_os_str() == path.as_os_str())
        || config.installation_id.trim().is_empty()
        || config.database_id.trim().is_empty()
    {
        return Err(ProductError::InvalidConfig);
    }
    Ok(m)
}

fn private_file(m: &fs::Metadata, root: &fs::Metadata) -> Result<(), ProductError> {
    if !m.is_file() || m.uid() != root.uid() || m.nlink() != 1 || m.mode() & 0o7777 != 0o600 {
        return Err(ProductError::InvalidConfig);
    }
    Ok(())
}

fn identify(root: &Path, path: &Path, config: &ProductConfig) -> Result<Identity, ProductError> {
    let dir = root_metadata(root, path, config)?;
    let m = fs::symlink_metadata(path).map_err(invalid)?;
    private_file(&m, &dir)?;
    for ext in SIDES {
        match fs::symlink_metadata(suffix(path, ext)) {
            Ok(side) if ext == "-journal" => private_file(&side, &dir)?,
            Ok(_) => return Err(ProductError::ContractMismatch),
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => (),
            Err(e) => return Err(invalid(e)),
        }
    }
    Ok(Identity {
        root: root.into(),
        path: path.into(),
        root_dev: dir.dev(),
        root_ino: dir.ino(),
        db_dev: m.dev(),
        db_ino: m.ino(),
        installation_id: config.installation_id.clone(),
        database_id: config.database_id.clone(),
    })
}

fn exclusive(path: &Path) -> Result<File, ProductError> {
    OpenOptions::new()
        .read(true)
        .write(true)
        .create_new(true)
        .mode(0o600)
        .open(path)
        .map_err(invalid)
}

fn require_absent(path: &Path) -> Result<(), ProductError> {
    match fs::symlink_metadata(path) {
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok(()),
        _ => Err(ProductError::InvalidConfig),
    }
}

impl Custody {
    pub(super) fn root(&self) -> &Path {
        &self.identity.root
    }

    pub(super) fn check_artifacts(&self, path: &Path, create: bool) -> Result<(), ProductError> {
        private_artifact_root(
            path,
            fs::metadata(&self.identity.root).map_err(invalid)?.uid(),
            create,
        )
    }

    fn validate_artifact_binding(&self, tx: &Transaction<'_>) -> Result<(), ProductError> {
        let row:Option<(String,Option<u64>,Option<u64>)>=tx.query_row(
            "SELECT root_path,device,inode FROM product_artifact_root_v1 LEFT JOIN product_artifact_root_identity_v1 USING(singleton) WHERE singleton=1",
            [],|r|Ok((r.get(0)?,r.get(1)?,r.get(2)?))).optional()?;
        if let Some((path, dev, ino)) = row {
            let path = Path::new(&path);
            self.check_artifacts(path, false)?;
            let m = fs::metadata(path).map_err(invalid)?;
            if Some(m.dev()) != dev || Some(m.ino()) != ino {
                return Err(ProductError::ContractMismatch);
            }
        }
        Ok(())
    }
    fn create(root: &Path, path: &Path, config: &ProductConfig) -> Result<Self, ProductError> {
        root_metadata(root, path, config)?;
        for ext in SIDES {
            require_absent(&suffix(path, ext))?;
        }
        require_absent(path)?;
        let mut lock = exclusive(&suffix(path, ".b3-identity"))?;
        lock.try_lock().map_err(|_| ProductError::InvalidConfig)?;
        let _db = exclusive(path)?;
        let identity = identify(root, path, config)?;
        serde_json::to_writer(&mut lock, &identity).map_err(|_| ProductError::InvalidConfig)?;
        lock.sync_all().map_err(invalid)?;
        File::open(root)
            .and_then(|dir| dir.sync_all())
            .map_err(invalid)?;
        Ok(Self {
            identity,
            lock,
            provisioning: Default::default(),
        })
    }

    fn existing(root: &Path, path: &Path, config: &ProductConfig) -> Result<Self, ProductError> {
        let dir = root_metadata(root, path, config)?;
        let record = suffix(path, ".b3-identity");
        let m = fs::symlink_metadata(&record).map_err(invalid)?;
        private_file(&m, &dir)?;
        let lock = File::open(record).map_err(invalid)?;
        lock.try_lock_shared()
            .map_err(|_| ProductError::InvalidConfig)?;
        let stored: Identity = serde_json::from_reader((&lock).take(16384))
            .map_err(|_| ProductError::InvalidConfig)?;
        let identity = identify(root, path, config)?;
        if stored != identity {
            return Err(ProductError::ContractMismatch);
        }
        Ok(Self {
            identity,
            lock,
            provisioning: Default::default(),
        })
    }

    fn check(&self, config: &ProductConfig) -> Result<(), ProductError> {
        if self.identity != identify(&self.identity.root, &self.identity.path, config)? {
            return Err(ProductError::ContractMismatch);
        }
        Ok(())
    }
}

// Use SQLite's own open descriptor. Closing another descriptor for this
// inode would release POSIX record locks held by other connections.
fn check_file(conn: &Connection, check_header: bool) -> Result<(), ProductError> {
    use rusqlite::ffi;
    let mut moved: i32 = 0;
    // The connection is exclusively borrowed by this thread. Both outputs
    // have the type specified by the corresponding file-control operation.
    unsafe {
        if ffi::sqlite3_file_control(
            conn.handle(),
            c"main".as_ptr(),
            ffi::SQLITE_FCNTL_HAS_MOVED,
            (&mut moved as *mut i32).cast(),
        ) != ffi::SQLITE_OK
            || moved != 0
        {
            return Err(ProductError::ContractMismatch);
        }
        if check_header {
            let mut file: *mut ffi::sqlite3_file = std::ptr::null_mut();
            let rc = ffi::sqlite3_file_control(
                conn.handle(),
                c"main".as_ptr(),
                ffi::SQLITE_FCNTL_FILE_POINTER,
                (&mut file as *mut *mut ffi::sqlite3_file).cast(),
            );
            if rc != ffi::SQLITE_OK || file.is_null() || (*file).pMethods.is_null() {
                return Err(ProductError::ContractMismatch);
            }
            let read = (*(*file).pMethods)
                .xRead
                .ok_or(ProductError::ContractMismatch)?;
            let mut header = [0u8; 20];
            if read(file, header.as_mut_ptr().cast(), 20, 0) != ffi::SQLITE_OK
                || header[18..] != [1, 1]
            {
                return Err(ProductError::ContractMismatch);
            }
        }
    }
    Ok(())
}

fn readonly(path: &Path) -> Result<Connection, ProductError> {
    let conn = Connection::open_with_flags(path, OpenFlags::SQLITE_OPEN_READ_ONLY)?;
    check_file(&conn, true)?;
    conn.pragma_update(None, "query_only", true)?;
    Ok(conn)
}

fn inspect(custody: &Custody, config: &ProductConfig) -> Result<(), ProductError> {
    let mut conn = readonly(&custody.identity.path)?;
    let tx = conn.transaction()?;
    validate(&tx, config, true)?;
    custody.validate_artifact_binding(&tx)?;
    custody.check(config)?;
    tx.commit()?;
    Ok(())
}

fn hashes(path: &Path) -> Result<std::collections::BTreeMap<String, Option<String>>, ProductError> {
    use sha2::{Digest, Sha256};
    let mut hashes = std::collections::BTreeMap::new();
    for ext in ["", "-journal", "-wal", "-shm"] {
        let value = match File::open(suffix(path, ext)) {
            Ok(mut file) => {
                let mut hash = Sha256::new();
                std::io::copy(&mut file, &mut hash).map_err(invalid)?;
                Some(hex::encode(hash.finalize()))
            }
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => None,
            Err(e) => return Err(invalid(e)),
        };
        hashes.insert(ext.to_owned(), value);
    }
    Ok(hashes)
}

fn recover(custody: &Custody, config: &ProductConfig) -> Result<(), ProductError> {
    use rusqlite::ffi;
    use std::os::unix::ffi::OsStrExt;
    use std::ptr::{null, null_mut};
    custody
        .lock
        .try_lock()
        .map_err(|_| ProductError::InvalidConfig)?;
    custody.check(config)?;
    let path = &custody.identity.path;
    let cpath = std::ffi::CString::new(path.as_os_str().as_bytes())
        .map_err(|_| ProductError::InvalidConfig)?;
    let before = hashes(path)?;
    let validated = suffix(path, ".b3-validated");
    private_file(
        &fs::symlink_metadata(&validated).map_err(invalid)?,
        &fs::metadata(&custody.identity.root).map_err(invalid)?,
    )?;
    let marker: Identity = serde_json::from_reader(File::open(validated).map_err(invalid)?)
        .map_err(|_| ProductError::InvalidConfig)?;
    if marker != custody.identity {
        return Err(ProductError::ContractMismatch);
    }
    let mut evidence = exclusive(&suffix(
        path,
        &format!(
            ".b3-recovery-{}-{}.json",
            std::process::id(),
            Utc::now()
                .timestamp_nanos_opt()
                .ok_or(ProductError::InvalidConfig)?
        ),
    ))?;
    let start = Instant::now();
    let mut db = null_mut();
    // Fresh C handle has no busy handler. The one metadata probe requests no outputs.
    let (open, probe, close) = unsafe {
        let open =
            ffi::sqlite3_open_v2(cpath.as_ptr(), &mut db, ffi::SQLITE_OPEN_READWRITE, null());
        let probe = (open == ffi::SQLITE_OK).then(|| {
            ffi::sqlite3_table_column_metadata(
                db,
                c"main".as_ptr(),
                c"sqlite_schema".as_ptr(),
                null(),
                null_mut(),
                null_mut(),
                null_mut(),
                null_mut(),
                null_mut(),
            )
        });
        let close = (!db.is_null()).then(|| ffi::sqlite3_close(db));
        (open, probe, close)
    };
    let elapsed = start.elapsed().as_micros();
    let after = hashes(path)?;
    let record = serde_json::json!({"trigger": "SQLITE_READONLY_ROLLBACK", "writer": std::env::current_exe().map_err(invalid)?,
        "pid": std::process::id(), "identity": custody.identity, "before": before, "after": after,
        "open": open, "probe": probe, "close": close, "elapsed_us": u64::try_from(elapsed).map_err(|_|ProductError::InvalidConfig)?});
    serde_json::to_writer(&mut evidence, &record).map_err(|_| ProductError::InvalidConfig)?;
    evidence
        .flush()
        .and_then(|_| evidence.sync_all())
        .map_err(invalid)?;
    if open != ffi::SQLITE_OK || probe != Some(ffi::SQLITE_OK) || close != Some(ffi::SQLITE_OK) {
        return Err(ProductError::ContractMismatch);
    }
    inspect(custody, config)
}

impl ProductStore {
    pub fn product_database(&self) -> ProductDatabase {
        ProductDatabase {
            path: self.path.clone(),
            config: ProductConfig {
                installation_id: self.installation_id.clone(),
                database_id: self.database_id.clone(),
            },
            identity: self
                .b3_custody
                .as_ref()
                .map(|custody| custody.identity.clone()),
        }
    }

    pub fn validate_b3_read_only(
        root: &Path,
        path: &Path,
        config: &ProductConfig,
    ) -> Result<(), ProductError> {
        read(root, path, config, |_| Ok(()))
    }

    pub fn is_b3(&self) -> bool {
        self.b3_custody.is_some()
    }

    pub fn create_b3(
        root: &Path,
        path: &Path,
        config: ProductConfig,
    ) -> Result<Self, ProductError> {
        let custody = Custody::create(root, path, &config)?;
        Self::b3_writer(custody, config, true)
    }

    pub fn open_b3(root: &Path, path: &Path, config: ProductConfig) -> Result<Self, ProductError> {
        let custody = Custody::existing(root, path, &config)?;
        Self::reopen_b3(custody, config)
    }

    /// Reopen through the normal custody and schema checks before applying the
    /// fixture clock to subsequent lease and policy decisions.
    #[cfg(feature = "p2-test-support")]
    pub fn open_b3_with_clock(
        root: &Path,
        path: &Path,
        config: ProductConfig,
        clock: std::sync::Arc<dyn ProductClock>,
    ) -> Result<Self, ProductError> {
        let mut store = Self::open_b3(root, path, config)?;
        store.clock = clock;
        Ok(store)
    }

    fn reopen_b3(custody: Custody, config: ProductConfig) -> Result<Self, ProductError> {
        match inspect(&custody, &config) {
            Err(ProductError::Database(rusqlite::Error::SqliteFailure(e, _)))
                if e.extended_code == rusqlite::ffi::SQLITE_READONLY_ROLLBACK =>
            {
                recover(&custody, &config)?
            }
            other => other?,
        }
        Self::b3_writer(custody, config, false)
    }

    fn b3_writer(
        custody: Custody,
        config: ProductConfig,
        fresh: bool,
    ) -> Result<Self, ProductError> {
        let path = custody.identity.path.clone();
        custody.check(&config)?;
        let mut conn = Connection::open_with_flags(&path, OpenFlags::SQLITE_OPEN_READ_WRITE)?;
        conn.busy_timeout(Duration::from_secs(5))?;
        conn.pragma_update(None, "foreign_keys", true)?;
        conn.pragma_update(None, "recursive_triggers", true)?;
        let provisioning = custody.provisioning.clone();
        conn.create_scalar_function(
            "b3_provisioning",
            0,
            rusqlite::functions::FunctionFlags::SQLITE_UTF8,
            move |_| Ok(provisioning.load(std::sync::atomic::Ordering::Relaxed)),
        )?;
        let tx = conn.transaction_with_behavior(TransactionBehavior::Immediate)?;
        custody.check(&config)?;
        check_file(&tx, !fresh)?;
        if fresh {
            install(&tx, &config)?;
        }
        validate(&tx, &config, true)?;
        custody.validate_artifact_binding(&tx)?;
        if fresh {
            let mut mark = exclusive(&suffix(&path, ".b3-validated"))?;
            serde_json::to_writer(&mut mark, &custody.identity)
                .map_err(|_| ProductError::InvalidConfig)?;
            mark.sync_all().map_err(invalid)?;
            File::open(&custody.identity.root)
                .and_then(|dir| dir.sync_all())
                .map_err(invalid)?;
        }
        tx.commit()?;
        custody
            .lock
            .try_lock_shared()
            .map_err(|_| ProductError::InvalidConfig)?;
        let mut store = Self::from_connection(
            conn,
            path,
            config,
            std::sync::Arc::new(SystemProductClock),
            StoreOpenMode::Normal,
        );
        store.b3_custody = Some(custody);
        Ok(store)
    }
}

/// Executes scoped reads against a single validated snapshot. Only typed
/// read projections in the product module may use the transaction.
pub(super) fn read<T>(
    root: &Path,
    path: &Path,
    config: &ProductConfig,
    query: impl FnOnce(&Transaction<'_>) -> Result<T, ProductError>,
) -> Result<T, ProductError> {
    let custody = Custody::existing(root, path, config)?;
    let mut conn = readonly(path)?;
    let tx = conn.transaction()?;
    validate(&tx, config, false)?;
    custody.check(config)?;
    let result = query(&tx)?;
    tx.commit()?;
    Ok(result)
}

/// Owner-provisioned terms use the inherited immutable operation-receipt
/// storage, with a B3-specific key and digest domain. They precede the
/// producer operation and therefore cannot be its budget row.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct OperatorRecord {
    pub installation_id: String,
    pub database_id: String,
    pub order_id: String,
    pub lifecycle: i64,
    pub operator_ceiling_microusd: i64,
    pub max_attempts: u32,
}

fn operator_key(order: &str, lifecycle: i64) -> String {
    format!(
        "b3-operator\0{}",
        crate::product_scope::framed_hash("b3-operator-order-v1", &[order, &lifecycle.to_string()])
    )
}

fn operator_in(
    tx: &Transaction<'_>,
    order: &str,
    lifecycle: i64,
) -> Result<Option<OperatorRecord>, ProductError> {
    let mut q = tx.prepare(
        "SELECT request_digest,receipt_json FROM product_scope_operations_v1 WHERE request_key=?1",
    )?;
    let mut rows = q.query([operator_key(order, lifecycle)])?;
    let Some(row) = rows.next()? else {
        return Ok(None);
    };
    let hash: String = row.get(0)?;
    let json: String = row.get(1)?;
    let record: OperatorRecord =
        serde_json::from_str(&json).map_err(|_| ProductError::ContractMismatch)?;
    if hash != crate::product_scope::framed_hash("b3-operator-record-v1", &[&json])
        || record.order_id != order
        || record.lifecycle != lifecycle
        || record.operator_ceiling_microusd < 0
        || record.max_attempts != 1
        || rows.next()?.is_some()
    {
        return Err(ProductError::ContractMismatch);
    }
    let matched:bool = tx.query_row("SELECT EXISTS(SELECT 1 FROM product_meta_v1 WHERE singleton=1 AND installation_id=?1 AND database_id=?2 AND schema_version=5)",
        params![record.installation_id, record.database_id], |r|r.get(0))?;
    if !matched {
        return Err(ProductError::ContractMismatch);
    }
    Ok(Some(record))
}

impl ProductStore {
    pub fn provision_b3_order(
        &mut self,
        owner_session: &str,
        record: &OperatorRecord,
    ) -> Result<(), ProductError> {
        if self.b3_custody.is_none()
            || record.installation_id != self.installation_id
            || record.database_id != self.database_id
            || record.order_id.is_empty()
            || record.lifecycle <= 0
            || record.operator_ceiling_microusd < 0
            || record.max_attempts != 1
        {
            return Err(ProductError::InvalidConfig);
        }
        let tx = self
            .conn
            .transaction_with_behavior(TransactionBehavior::Immediate)?;
        let owner = resolve_session_in(&tx, owner_session, self.clock.now())?;
        if owner.role != "owner" {
            return Err(ProductError::InvalidConfig);
        }
        let view = require_order_capability_in(
            &tx,
            &owner,
            &record.order_id,
            ProductCapability::AuthorizeTask,
            true,
        )?;
        if view.lifecycle != record.lifecycle {
            return Err(ProductError::InvalidConfig);
        }
        let existing = operator_in(&tx, &record.order_id, record.lifecycle)?;
        let pinned: Option<(i64,u32)> = tx.query_row("SELECT operator_ceiling_microusd,max_attempts FROM product_exec_budget_v1 WHERE order_id=?1",
            [&record.order_id], |r| Ok((r.get(0)?,r.get(1)?))).optional()?;
        if pinned
            .is_some_and(|limits| limits != (record.operator_ceiling_microusd, record.max_attempts))
        {
            return Err(ProductError::Invariant(
                "operator terms differ from admission",
            ));
        }
        if let Some(existing) = existing {
            if existing != *record {
                return Err(ProductError::Invariant(
                    "operator terms already provisioned",
                ));
            }
        } else {
            if pinned.is_some() {
                return Err(ProductError::ContractMismatch);
            }
            let json = serde_json::to_string(record).map_err(|_| ProductError::InvalidConfig)?;
            let hash = crate::product_scope::framed_hash("b3-operator-record-v1", &[&json]);
            let gate = &self
                .b3_custody
                .as_ref()
                .ok_or(ProductError::InvalidConfig)?
                .provisioning;
            gate.store(true, std::sync::atomic::Ordering::Relaxed);
            let inserted = tx.execute("INSERT INTO product_scope_operations_v1(actor_id,request_key,request_digest,receipt_json) VALUES(?1,?2,?3,?4)",
                params![owner.actor_id, operator_key(&record.order_id,record.lifecycle),hash,json]);
            gate.store(false, std::sync::atomic::Ordering::Relaxed);
            inserted?;
        }
        tx.commit()?;
        Ok(())
    }
}

pub(super) fn budget_terms(
    tx: &Transaction<'_>,
    receipt: &code_change::TaskReceipt,
    grant: Option<&code_change::ModelGrant>,
) -> Result<(i64, i64, u32), ProductError> {
    let record = operator_in(tx, &receipt.order_id, receipt.lifecycle)?;
    let (raw, max) = match (record, grant) {
        (Some(r), _) => (r.operator_ceiling_microusd, r.max_attempts),
        (None, _) => return Err(ProductError::Invariant("operator terms missing")),
    };
    let effective = grant.map_or(0, |g| raw.min(g.max_cost_microusd));
    Ok((raw, effective, max))
}

pub(super) fn verify_pinned(
    tx: &Transaction<'_>,
    receipt: &code_change::TaskReceipt,
    key: &str,
    paid: bool,
) -> Result<(), ProductError> {
    let grant: Option<String> = tx
        .query_row(
            "SELECT policy FROM product_model_grants_v2 WHERE order_id=?1 AND operation_key=?2",
            params![receipt.order_id, key],
            |r| r.get(0),
        )
        .optional()?;
    let grant: Option<code_change::ModelGrant> = grant
        .map(|v| serde_json::from_str(&v))
        .transpose()
        .map_err(|_| ProductError::ContractMismatch)?;
    if paid != grant.is_some() {
        return Err(ProductError::ContractMismatch);
    }
    let (raw, effective, max) = budget_terms(tx, receipt, grant.as_ref())?;
    let ok:bool = tx.query_row("SELECT EXISTS(SELECT 1 FROM product_exec_budget_v1 WHERE order_id=?1 AND lifecycle=?2 AND operation_key=?3 AND grant_id IS ?4 AND operator_ceiling_microusd=?5 AND ceiling_microusd=?6 AND max_attempts=?7)",
        params![receipt.order_id,receipt.lifecycle,key,grant.as_ref().map(|g| &g.grant_id),raw,effective,max],|r|r.get(0))?;
    if !ok {
        return Err(ProductError::ContractMismatch);
    }
    Ok(())
}

pub(super) fn stop<T>(
    tx: Transaction<'_>,
    order: &str,
    reason: &'static str,
    request: Option<&str>,
) -> Result<T, ProductError> {
    tx.execute("INSERT INTO product_exec_stops_v1(order_id,reason,request_id) SELECT ?1,?2,?3 WHERE NOT EXISTS(SELECT 1 FROM product_exec_stops_v1 WHERE order_id=?1)",
        params![order,reason,request])?;
    let denied = check_stop(&tx, order)
        .err()
        .ok_or(ProductError::ContractMismatch)?;
    tx.commit()?;
    Err(denied)
}

pub(super) fn check_stop(tx: &Transaction<'_>, order: &str) -> Result<(), ProductError> {
    let reason: Option<String> = tx
        .query_row(
            "SELECT reason FROM product_exec_stops_v1 WHERE order_id=?1",
            [order],
            |r| r.get(0),
        )
        .optional()?;
    match reason.as_deref() {
        None => Ok(()),
        Some("run_limit") => Err(ProductError::Invariant("run_limit")),
        Some("call_limit") => Err(ProductError::Invariant("call_limit")),
        Some("money_limit") => Err(ProductError::Invariant("money_limit")),
        Some("settlement_conflict") => Err(ProductError::Invariant("settlement_conflict")),
        _ => Err(ProductError::Invariant("invalid_accounting")),
    }
}
