//! Crash reports. The release build has no console: without this, a crash leaves nothing.
//!
//! In `crashs/`, beside the executable:
//! - a panic (wgpu errors are panics too), a lost GPU, a failed start: `crash-DATE.txt`;
//! - a native crash (a driver, a DLL): the same, with a `crash-DATE.dmp` minidump;
//! - a process that ended with no chance to say anything (killed while frozen, out of memory):
//!   the journal of the session, kept on disk as it runs, is found by the next launch and
//!   becomes `crash-DATE-arret-brutal.txt`;
//! - a session that closed as it should: its journal, `derniere-session.txt`, the last one only.
//!
//! Every report holds the exact codes of the system and planet on screen.

use std::collections::VecDeque;
use std::fmt::Write as _;
use std::fs::{File, OpenOptions};
use std::io::{Seek, Write as _};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicBool, AtomicU32, Ordering::SeqCst};
use std::sync::{Mutex, MutexGuard, OnceLock};
use std::time::{Duration, Instant};

/// Events kept in the journal, reports kept on disk, reports written by one run.
const EVENTS: usize = 150;
const KEPT: usize = 20;
const PER_RUN: u32 = 5;

static DIR: OnceLock<PathBuf> = OnceLock::new();
static MAIN: OnceLock<std::thread::ThreadId> = OnceLock::new();
static JOURNAL: Mutex<Option<Journal>> = Mutex::new(None);
/// The report left by a previous session that ended badly, to be told about once.
static PREVIOUS: Mutex<Option<PathBuf>> = Mutex::new(None);
/// Whether the user has been told of a crash. Held while the message is on screen.
static TOLD: Mutex<bool> = Mutex::new(false);
static WINDOWED: AtomicBool = AtomicBool::new(false);
static CLOSING: AtomicBool = AtomicBool::new(false);
static WRITTEN: AtomicU32 = AtomicU32::new(0);

struct Journal {
    started: Instant,
    header: String,
    state: Vec<(&'static str, String)>,
    events: VecDeque<String>,
    /// The last event and how many times in a row it came.
    last: (String, u32),
    session: Option<(File, PathBuf)>,
    flushed: Instant,
}

impl Journal {
    fn push(&mut self, text: &str) {
        let t = self.started.elapsed().as_secs_f32();
        if self.last.0 == text {
            self.last.1 += 1;
            self.events.pop_back();
            self.events.push_back(format!("[{t:9.2} s] {text} (x{})", self.last.1));
            return;
        }
        self.last = (text.to_owned(), 1);
        if self.events.len() == EVENTS {
            self.events.pop_front();
        }
        self.events.push_back(format!("[{t:9.2} s] {text}"));
    }

    fn text(&self) -> String {
        let mut s = format!("{}Durée de la session : {:.0} s\n{}\n\n--- État de l'application ---\n", self.header, self.started.elapsed().as_secs_f32(), sys::memory());
        for (k, v) in &self.state {
            let _ = writeln!(s, "{k} : {v}");
        }
        s.push_str("\n--- Derniers évènements ---\n");
        for e in &self.events {
            s.push_str(e);
            s.push('\n');
        }
        s
    }

    /// The journal onto the disk, over its previous state.
    fn flush(&mut self) {
        self.flushed = Instant::now();
        let text = self.text();
        if let Some((f, _)) = &mut self.session {
            let _ = f.rewind().and_then(|_| f.write_all(text.as_bytes())).and_then(|_| f.set_len(text.len() as u64));
        }
    }
}

fn journal() -> MutexGuard<'static, Option<Journal>> {
    JOURNAL.lock().unwrap_or_else(|e| e.into_inner())
}

/// The journal from a crash: the crashed thread may be the one holding it.
fn journal_in_crash() -> Option<MutexGuard<'static, Option<Journal>>> {
    for _ in 0..20 {
        match JOURNAL.try_lock() {
            Ok(g) => return Some(g),
            Err(std::sync::TryLockError::Poisoned(e)) => return Some(e.into_inner()),
            Err(_) => std::thread::sleep(Duration::from_millis(10)),
        }
    }
    None
}

/// Starts watching. `windowed`: the app proper, which keeps a session journal on disk and
/// tells the user of a crash; otherwise (captures) reports are only written.
pub fn init(windowed: bool) {
    let beside = std::env::current_exe().ok().and_then(|e| e.parent().map(|d| d.join("crashs")));
    let dir = beside.filter(|d| writable(d)).unwrap_or_else(|| std::env::temp_dir().join("planetgen-crashs"));
    let _ = std::fs::create_dir_all(&dir);
    let _ = MAIN.set(std::thread::current().id());
    WINDOWED.store(windowed && std::env::var_os("PG_QUIET").is_none(), SeqCst);

    let stamp = sys::stamp();
    let session = windowed
        .then(|| {
            *PREVIOUS.lock().unwrap_or_else(|e| e.into_inner()) = recover(&dir);
            open_session(&dir.join(format!("session-{stamp}-{}.tmp", std::process::id())))
        })
        .flatten();
    prune(&dir);
    let args: Vec<String> = std::env::args().skip(1).collect();
    *journal() = Some(Journal {
        started: Instant::now(),
        header: format!("planetgen {} ({}, {})\nLancé le : {stamp}\nArguments : {}\n", env!("CARGO_PKG_VERSION"), std::env::consts::OS, std::env::consts::ARCH, args.join(" ")),
        state: Vec::new(),
        events: VecDeque::new(),
        last: (String::new(), 0),
        session,
        flushed: Instant::now(),
    });
    let _ = DIR.set(dir);
    event("Lancement");

    let console = std::panic::take_hook();
    std::panic::set_hook(Box::new(move |info| {
        console(info);
        on_panic(info);
    }));
    if log::set_logger(&Logs).is_ok() {
        log::set_max_level(log::LevelFilter::Warn);
    }
    sys::watch_native();
}

/// Something worth knowing in a report, written to disk right away.
pub fn event(text: &str) {
    if let Some(j) = journal().as_mut() {
        j.push(text);
        j.flush();
    }
}

/// Whether the state of the app is due for a refresh.
pub fn state_due() -> bool {
    journal().as_ref().is_some_and(|j| j.state.is_empty() || j.flushed.elapsed() > Duration::from_secs(1))
}

/// What the app is showing. `now`: onto the disk right away (before heavy work).
pub fn state(fields: Vec<(&'static str, String)>, now: bool) {
    if let Some(j) = journal().as_mut() {
        j.state = fields;
        if now || j.flushed.elapsed() > Duration::from_secs(1) {
            j.flush();
        }
    }
}

/// Names the GPU in the reports, and reports its loss.
pub fn watch_gpu(adapter: &eframe::wgpu::Adapter, device: &eframe::wgpu::Device) {
    let i = adapter.get_info();
    if let Some(j) = journal().as_mut() {
        let _ = writeln!(j.header, "Carte graphique : {} ({:?}, pilote {} {})", i.name, i.backend, i.driver, i.driver_info);
        j.flush();
    }
    device.set_device_lost_callback(|reason, message| {
        if CLOSING.load(SeqCst) || matches!(reason, eframe::wgpu::DeviceLostReason::Destroyed) {
            return;
        }
        let cause = format!("Carte graphique perdue ({reason:?}) : {message}");
        // Elsewhere: the thread calling back may hold wgpu's locks.
        std::thread::spawn(move || {
            if let Some(p) = report(&cause, "") {
                tell(&p);
            }
        });
    });
}

/// An error that ends the app, outside of any panic.
pub fn fatal(cause: &str) {
    if let Some(p) = report(cause, "") {
        end_session();
        tell(&p);
    }
}

/// The window is closing: losing the GPU from here on is expected.
pub fn closing() {
    CLOSING.store(true, SeqCst);
}

/// The app ended as it should: nothing to report.
pub fn end_session() {
    let Some(mut g) = journal_in_crash() else { return };
    if let Some((f, path)) = g.as_mut().and_then(|j| j.session.take()) {
        drop(f);
        // Kept until the next one: an app that closes by itself leaves that, at least.
        let _ = std::fs::rename(&path, path.with_file_name("derniere-session.txt"));
    }
}

/// The report of a previous session that ended badly, if one was just found.
pub fn previous() -> Option<PathBuf> {
    PREVIOUS.lock().unwrap_or_else(|e| e.into_inner()).take()
}

/// Shows a report in the file explorer.
pub fn reveal(path: &Path) {
    sys::reveal(path);
}

fn on_panic(info: &std::panic::PanicHookInfo<'_>) {
    let thread = std::thread::current();
    let main = MAIN.get() == Some(&thread.id());
    let at = info.location().map(|l| l.to_string()).unwrap_or_default();
    let message = info.payload_as_str().unwrap_or("(sans message)").trim().to_owned();
    let cause = format!("Panic : {message}\nÀ : {at}\nFil : {}", thread.name().unwrap_or("(sans nom)"));
    let trace = std::backtrace::Backtrace::force_capture().to_string();
    let path = report(&cause, &trace);
    // Another thread's panic does not end the app: it is reported and goes on.
    if main && WINDOWED.load(SeqCst) {
        end_session();
        if let Some(p) = path {
            tell(&p);
        }
        // Unwinding would drop the app on a GPU that may be gone, and could hang there.
        sys::terminate(101);
    } else if main {
        end_session();
    }
}

/// Writes a report; None when it cannot, or when this run has written enough of them.
fn report(cause: &str, trace: &str) -> Option<PathBuf> {
    let n = WRITTEN.fetch_add(1, SeqCst);
    if n >= PER_RUN {
        return None;
    }
    let path = report_path(n);
    write_report(&path, cause, trace).then_some(path)
}

fn report_path(n: u32) -> PathBuf {
    let dir = DIR.get().cloned().unwrap_or_else(std::env::temp_dir);
    let suffix = if n == 0 { String::new() } else { format!("-{}", n + 1) };
    dir.join(format!("crash-{}-{}{suffix}.txt", sys::stamp(), std::process::id()))
}

fn write_report(path: &Path, cause: &str, trace: &str) -> bool {
    let context = match journal_in_crash() {
        Some(g) => g.as_ref().map(Journal::text).unwrap_or_default(),
        None => format!("planetgen {} (journal inaccessible)\n", env!("CARGO_PKG_VERSION")),
    };
    let mut s = format!("RAPPORT DE CRASH PLANETGEN\n{}\n\n{cause}\n\n--- Contexte ---\n{context}", sys::stamp());
    if !trace.is_empty() {
        let _ = write!(s, "\n--- Pile d'appels ---\n{trace}\n");
    }
    std::fs::write(path, s).is_ok()
}

/// Tells the user, once per run, where the report is. Returns when the message is closed.
fn tell(path: &Path) {
    if !WINDOWED.load(SeqCst) {
        return;
    }
    let path = path.to_owned();
    // On a thread of its own: a message box pumps the messages of the thread it is on, which
    // would call back into the app that has just crashed.
    let _ = std::thread::spawn(move || {
        let mut told = TOLD.lock().unwrap_or_else(|e| e.into_inner());
        if !std::mem::replace(&mut *told, true) {
            let text = format!(
                "planetgen a rencontré une erreur.\n\nUn rapport a été enregistré, avec les codes du système et de la planète en cours :\n{}\n\nOuvrir le dossier ?",
                path.display()
            );
            if sys::ask(&text) {
                sys::reveal(&path);
            }
        }
    })
    .join();
}

fn writable(dir: &Path) -> bool {
    let probe = dir.join(format!("essai-{}.tmp", std::process::id()));
    let ok = std::fs::create_dir_all(dir).is_ok() && File::create(&probe).is_ok();
    let _ = std::fs::remove_file(probe);
    ok
}

/// The session file is open to no other writer while the app lives: a session that can be
/// renamed is a session whose process is gone.
fn open_session(path: &Path) -> Option<(File, PathBuf)> {
    let mut o = OpenOptions::new();
    o.write(true).create(true).truncate(true);
    #[cfg(windows)]
    std::os::windows::fs::OpenOptionsExt::share_mode(&mut o, 1); // FILE_SHARE_READ
    o.open(path).ok().map(|f| (f, path.to_owned()))
}

/// Turns the journals of sessions that never ended into reports; the latest one.
fn recover(dir: &Path) -> Option<PathBuf> {
    // Elsewhere, nothing tells the journal of a running app from a dead one's.
    if !cfg!(windows) {
        return None;
    }
    let mut found = Vec::new();
    for path in files(dir, "session-", &["tmp"]) {
        let stem = path.file_stem()?.to_string_lossy().replacen("session-", "crash-", 1);
        let to = dir.join(format!("{stem}-arret-brutal.txt"));
        if std::fs::rename(&path, &to).is_err() {
            continue; // Still running.
        }
        let journal = std::fs::read_to_string(&to).unwrap_or_default();
        let _ = std::fs::write(
            &to,
            format!(
                "RAPPORT DE CRASH PLANETGEN\n\nArrêt brutal : l'application s'est arrêtée sans passer par sa fermeture normale et sans pouvoir\n\
                 écrire de rapport (gel puis fermeture forcée, mémoire épuisée, arrêt du PC...).\n\
                 Voici son journal, tel qu'il était au dernier enregistrement.\n\n--- Contexte ---\n{journal}"
            ),
        );
        found.push(to);
    }
    found.pop()
}

/// The files of `dir` with that prefix and one of those extensions, oldest first (their
/// names start with their date).
fn files(dir: &Path, prefix: &str, ext: &[&str]) -> Vec<PathBuf> {
    let mut v: Vec<PathBuf> = std::fs::read_dir(dir)
        .map(|it| it.flatten().map(|e| e.path()).collect())
        .unwrap_or_default();
    v.retain(|p| {
        p.file_name().is_some_and(|n| n.to_string_lossy().starts_with(prefix)) && p.extension().is_some_and(|e| ext.iter().any(|x| e == *x))
    });
    v.sort();
    v
}

/// Only the latest reports are kept.
fn prune(dir: &Path) {
    let v = files(dir, "crash-", &["txt"]);
    for p in &v[..v.len().saturating_sub(KEPT)] {
        let _ = std::fs::remove_file(p);
        let _ = std::fs::remove_file(p.with_extension("dmp"));
    }
}

/// Warnings and errors of the libraries (wgpu says there why a GPU was lost).
struct Logs;

impl log::Log for Logs {
    fn enabled(&self, m: &log::Metadata<'_>) -> bool {
        m.level() <= log::Level::Warn
    }

    fn log(&self, r: &log::Record<'_>) {
        if !self.enabled(r.metadata()) {
            return;
        }
        let mut text = format!("{} {} : {}", r.level(), r.target(), r.args());
        if text.len() > 2000 {
            text = text.chars().take(2000).collect();
        }
        if let Some(j) = journal().as_mut() {
            j.push(&text);
            // A library may repeat itself every frame.
            if j.flushed.elapsed() > Duration::from_millis(200) {
                j.flush();
            }
        }
    }

    fn flush(&self) {}
}

/// `--test-crash KIND`: a crash on purpose, before any window, to check the reports.
/// `PG_QUIET=1` leaves out the message.
pub fn test(kind: &str) {
    state(vec![("Essai", kind.to_owned())], true);
    match kind {
        "panic" => panic!("essai de panic"),
        "fil" => {
            let _ = std::thread::Builder::new().name("essai".into()).spawn(|| panic!("essai dans un fil")).map(|t| t.join());
            end_session();
        }
        "gpu" => {
            let gpu = planetgen_core::Gpu::headless().expect("GPU");
            watch_gpu(&gpu.adapter, &gpu.device);
            // More than any GPU allows: a validation error nobody catches.
            let _ = gpu.device.create_buffer(&eframe::wgpu::BufferDescriptor {
                label: Some("essai"),
                size: 1 << 50,
                usage: eframe::wgpu::BufferUsages::STORAGE,
                mapped_at_creation: false,
            });
        }
        "natif" => unsafe { std::ptr::null_mut::<u32>().write_volatile(1) },
        "pile" => {
            #[allow(unconditional_recursion)]
            fn deeper(n: u64) -> u64 {
                std::hint::black_box(deeper(std::hint::black_box(n + 1))) + 1
            }
            println!("{}", deeper(0));
        }
        "brutal" => sys::terminate(1),
        _ => {
            eprintln!("--test-crash panic|fil|gpu|natif|pile|brutal");
            end_session();
        }
    }
}

#[cfg(windows)]
mod sys {
    use super::*;
    use std::os::windows::io::AsRawHandle;
    use std::os::windows::process::CommandExt;
    use std::sync::atomic::AtomicPtr;
    use windows_sys::Win32::Foundation::{EXCEPTION_STACK_OVERFLOW, SYSTEMTIME};
    use windows_sys::Win32::System::Diagnostics::Debug::*;
    use windows_sys::Win32::System::LibraryLoader::*;
    use windows_sys::Win32::System::ProcessStatus::{K32GetProcessMemoryInfo, PROCESS_MEMORY_COUNTERS};
    use windows_sys::Win32::System::SystemInformation::{GetLocalTime, GlobalMemoryStatusEx, MEMORYSTATUSEX};
    use windows_sys::Win32::System::Threading::{GetCurrentProcess, GetCurrentThreadId, TerminateProcess};
    use windows_sys::Win32::UI::WindowsAndMessaging::*;

    /// Local date and time, fit for a file name and for sorting.
    pub fn stamp() -> String {
        let mut t: SYSTEMTIME = unsafe { std::mem::zeroed() };
        unsafe { GetLocalTime(&mut t) };
        format!("{:04}-{:02}-{:02}_{:02}h{:02}m{:02}", t.wYear, t.wMonth, t.wDay, t.wHour, t.wMinute, t.wSecond)
    }

    pub fn memory() -> String {
        let gb = |b: u64| b as f64 / (1u64 << 30) as f64;
        unsafe {
            let mut p: PROCESS_MEMORY_COUNTERS = std::mem::zeroed();
            p.cb = size_of::<PROCESS_MEMORY_COUNTERS>() as u32;
            K32GetProcessMemoryInfo(GetCurrentProcess(), &mut p, p.cb);
            let mut m: MEMORYSTATUSEX = std::mem::zeroed();
            m.dwLength = size_of::<MEMORYSTATUSEX>() as u32;
            GlobalMemoryStatusEx(&mut m);
            format!(
                "Mémoire : planetgen {:.2} Go (réservé {:.2}, pic {:.2}) ; PC {:.1} Go libres sur {:.1}, {:.1} Go encore réservables",
                gb(p.WorkingSetSize as u64),
                gb(p.PagefileUsage as u64),
                gb(p.PeakPagefileUsage as u64),
                gb(m.ullAvailPhys),
                gb(m.ullTotalPhys),
                gb(m.ullAvailPageFile),
            )
        }
    }

    pub fn terminate(code: u32) -> ! {
        unsafe { TerminateProcess(GetCurrentProcess(), code) };
        std::process::abort()
    }

    fn wide(s: &str) -> Vec<u16> {
        s.encode_utf16().chain([0]).collect()
    }

    pub fn ask(text: &str) -> bool {
        let (text, title) = (wide(text), wide("planetgen"));
        unsafe { MessageBoxW(std::ptr::null_mut(), text.as_ptr(), title.as_ptr(), MB_YESNO | MB_ICONERROR | MB_SETFOREGROUND | MB_TOPMOST) == IDYES }
    }

    pub fn reveal(path: &Path) {
        let _ = std::process::Command::new("explorer").raw_arg(format!("/select,\"{}\"", path.display())).spawn();
    }

    // A native crash: the crashed thread may have no stack left and holds who knows what, so
    // a thread started beforehand writes the dump while the other waits.
    static EXCEPTION: AtomicPtr<EXCEPTION_POINTERS> = AtomicPtr::new(std::ptr::null_mut());
    static THREAD: AtomicU32 = AtomicU32::new(0);
    /// 0 watching, 1 crashed, 2 report written, 3 call stack added, 4 user told.
    static STAGE: AtomicU32 = AtomicU32::new(0);
    static WRITER: OnceLock<std::thread::Thread> = OnceLock::new();
    static REPORT: OnceLock<PathBuf> = OnceLock::new();

    pub fn watch_native() {
        let Ok(t) = std::thread::Builder::new().name("rapport de crash".into()).spawn(writer) else { return };
        let _ = WRITER.set(t.thread().clone());
        unsafe { SetUnhandledExceptionFilter(Some(on_exception)) };
    }

    /// Waits for a stage, that long at most.
    fn reached(stage: u32, within: Duration) -> bool {
        let t = Instant::now();
        while STAGE.load(SeqCst) < stage {
            if t.elapsed() > within {
                return false;
            }
            std::thread::sleep(Duration::from_millis(20));
        }
        true
    }

    unsafe extern "system" fn on_exception(e: *const EXCEPTION_POINTERS) -> i32 {
        // Then on to Windows, which notes the crash in its own log.
        const CONTINUE_SEARCH: i32 = 0;
        if STAGE.compare_exchange(0, 1, SeqCst, SeqCst).is_err() {
            // A second crash: in this very function, or in another thread meanwhile, which
            // must not end the process before the first is written.
            if THREAD.load(SeqCst) != unsafe { GetCurrentThreadId() } {
                reached(4, Duration::from_secs(60));
            }
            return CONTINUE_SEARCH;
        }
        THREAD.store(unsafe { GetCurrentThreadId() }, SeqCst);
        EXCEPTION.store(e as *mut _, SeqCst);
        if let Some(w) = WRITER.get() {
            w.unpark();
        }
        if !reached(2, Duration::from_secs(30)) {
            return CONTINUE_SEARCH;
        }
        // The dump is safe: the call stack may now be tried from here.
        if unsafe { (*(*e).ExceptionRecord).ExceptionCode } != EXCEPTION_STACK_OVERFLOW
            && let Some(p) = REPORT.get()
        {
            let trace = std::backtrace::Backtrace::force_capture();
            if let Ok(mut f) = OpenOptions::new().append(true).open(p) {
                let _ = write!(f, "\n--- Pile d'appels ---\n{trace}\n");
            }
        }
        STAGE.store(3, SeqCst);
        reached(4, Duration::MAX);
        CONTINUE_SEARCH
    }

    fn writer() {
        while EXCEPTION.load(SeqCst).is_null() {
            std::thread::park();
        }
        let e = EXCEPTION.load(SeqCst);
        let path = report_path(WRITTEN.fetch_add(1, SeqCst));
        let dump = path.with_extension("dmp");
        let dumped = write_dump(&dump, e);
        let (code, address) = unsafe { ((*(*e).ExceptionRecord).ExceptionCode, (*(*e).ExceptionRecord).ExceptionAddress as usize) };
        let name = match code as u32 {
            0xC000_0005 => "violation d'accès mémoire",
            0xC000_00FD => "débordement de pile",
            0xC000_001D => "instruction illégale",
            0xC000_0094 => "division par zéro",
            0xC000_0374 => "tas corrompu",
            0xE06D_7363 => "exception C++",
            _ => "exception",
        };
        let place = module_of(address).unwrap_or_else(|| "module inconnu".into());
        let note = if dumped { format!("Minidump : {}", dump.display()) } else { "Minidump impossible à écrire".into() };
        write_report(&path, &format!("Crash natif : {name} (0x{:08X})\nÀ : 0x{address:x}, {place}\n{note}", code as u32), "");
        let _ = REPORT.set(path.clone());
        end_session();
        STAGE.store(2, SeqCst);
        reached(3, Duration::from_secs(15));
        tell(&path);
        STAGE.store(4, SeqCst);
    }

    fn write_dump(path: &Path, e: *mut EXCEPTION_POINTERS) -> bool {
        let Ok(f) = File::create(path) else { return false };
        let info = MINIDUMP_EXCEPTION_INFORMATION { ThreadId: THREAD.load(SeqCst), ExceptionPointers: e, ClientPointers: 0 };
        let kind = MiniDumpWithThreadInfo | MiniDumpWithUnloadedModules | MiniDumpWithIndirectlyReferencedMemory;
        unsafe { MiniDumpWriteDump(GetCurrentProcess(), std::process::id(), f.as_raw_handle(), kind, &info, std::ptr::null(), std::ptr::null()) != 0 }
    }

    /// The file an address belongs to, and how far into it.
    fn module_of(address: usize) -> Option<String> {
        let mut m = std::ptr::null_mut();
        let flags = GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT;
        let mut name = [0u16; 1024];
        let n = unsafe {
            if GetModuleHandleExW(flags, address as *const u16, &mut m) == 0 {
                return None;
            }
            GetModuleFileNameW(m, name.as_mut_ptr(), name.len() as u32)
        };
        Some(format!("{} + 0x{:x}", String::from_utf16_lossy(&name[..n as usize]), address - m as usize))
    }
}

#[cfg(not(windows))]
mod sys {
    use std::path::Path;

    pub fn stamp() -> String {
        std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_secs()).unwrap_or(0).to_string()
    }

    pub fn memory() -> String {
        String::new()
    }

    pub fn terminate(code: u32) -> ! {
        std::process::exit(code as i32)
    }

    pub fn ask(text: &str) -> bool {
        eprintln!("{text}");
        false
    }

    pub fn reveal(path: &Path) {
        let _ = std::process::Command::new("xdg-open").arg(path.parent().unwrap_or(path)).spawn();
    }

    pub fn watch_native() {}
}
