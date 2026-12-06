use std::{
    fs,
    os::unix::fs::DirBuilderExt,
    path::{Path, PathBuf},
    process::Command,
};

pub fn root() -> PathBuf {
    let base = PathBuf::from(std::env::var_os("TMPDIR").expect("private scratch"));
    let path = base.join(format!(
        "b3-{}-{}",
        std::process::id(),
        chrono::Utc::now().timestamp_nanos_opt().unwrap()
    ));
    fs::DirBuilder::new().mode(0o700).create(&path).unwrap();
    path
}

pub fn cut_library(root: &Path) -> PathBuf {
    let library = root.join("commit-cut.so");
    assert!(
        Command::new("cc")
            .args(["-Wall", "-Werror", "-shared", "-fPIC", "-o"])
            .arg(&library)
            .arg(Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/support/b3/commit_cut.c"))
            .arg("-ldl")
            .status()
            .unwrap()
            .success()
    );
    library
}

pub fn cut(command: &mut Command, library: &Path, path: &Path, phase: &str) {
    command
        .env("LD_PRELOAD", library)
        .env("B3_CUT_DB", path)
        .env("B3_CUT_PHASE", phase);
}
