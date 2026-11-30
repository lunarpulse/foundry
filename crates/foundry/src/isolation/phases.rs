//! Controller-only phase entry checks. The control socket is never mounted.
use super::listener::Budget;
use std::{
    io::{Read, Write},
    os::unix::net::UnixListener,
    path::{Path, PathBuf},
    sync::{
        Arc,
        atomic::{AtomicBool, Ordering},
    },
    thread,
    time::{Duration, Instant},
};

pub(super) struct Phases {
    pub path: PathBuf,
    stop: Arc<AtomicBool>,
    thread: Option<thread::JoinHandle<()>>,
}
impl Phases {
    pub fn start(
        dir: &Path,
        budget: Budget,
        run: String,
        deadline: Instant,
    ) -> std::io::Result<Self> {
        let path = dir.join("controller.sock");
        let listener = UnixListener::bind(&path)?;
        listener.set_nonblocking(true)?;
        let stop = Arc::new(AtomicBool::new(false));
        let stopping = stop.clone();
        let handle = thread::spawn(move || {
            let mut next = 0;
            let phases = [b'S', b'K', b'C'];
            while next < phases.len()
                && !stopping.load(Ordering::Acquire)
                && Instant::now() < deadline
            {
                match listener.accept() {
                    Ok((mut stream, _)) => {
                        let mut phase = [0; 1];
                        if stream
                            .set_read_timeout(Some(Duration::from_secs(1)))
                            .is_err()
                            || stream.read_exact(&mut phase).is_err()
                            || phase[0] != phases[next]
                        {
                            continue;
                        }
                        if next > 0 {
                            budget.active.store(false, Ordering::Release)
                        }
                        if chrono::Utc::now() >= budget.grant.expires_at
                            || budget
                                .db
                                .open()
                                .and_then(|s| {
                                    s.reserved_code_change_task(
                                        &budget.service,
                                        &budget.claim,
                                        &run,
                                    )
                                    .map_err(|_| ())
                                })
                                .is_err()
                        {
                            break;
                        }
                        if stream.write_all(b"Y").is_err() {
                            break;
                        }
                        next += 1;
                    }
                    Err(e) if e.kind() == std::io::ErrorKind::WouldBlock => {
                        thread::sleep(Duration::from_millis(5))
                    }
                    Err(_) => break,
                }
            }
        });
        Ok(Self {
            path,
            stop,
            thread: Some(handle),
        })
    }
}
impl Drop for Phases {
    fn drop(&mut self) {
        self.stop.store(true, Ordering::Release);
        if let Some(thread) = self.thread.take() {
            let _ = thread.join();
        }
        let _ = std::fs::remove_file(&self.path);
    }
}
