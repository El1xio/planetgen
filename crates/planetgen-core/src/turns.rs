//! Whose turn it is to submit work to the GPU. While a window (re)configures its surface, on its
//! own thread and whenever it is resized, wgpu waits for the queue to be empty, and fails for good
//! if another thread submits meanwhile. The thread of the window lets the others through only
//! while it draws its interface, when no surface is touched. Without a window, nobody ever waits.

use std::sync::{Condvar, Mutex, MutexGuard};
use std::thread::ThreadId;

/// The thread of the window, while the others must hold their submissions.
static HELD_BY: Mutex<Option<ThreadId>> = Mutex::new(None);
static OPENED: Condvar = Condvar::new();

fn held() -> MutexGuard<'static, Option<ThreadId>> {
    HELD_BY.lock().unwrap_or_else(|e| e.into_inner())
}

/// From now on, only this thread submits. Returns once any submission under way is made.
pub fn hold() {
    *held() = Some(std::thread::current().id());
}

/// Lets the other threads submit until the value returned is dropped.
#[must_use]
pub fn open() -> Open {
    *held() = None;
    OPENED.notify_all();
    Open(())
}

pub struct Open(());

impl Drop for Open {
    fn drop(&mut self) {
        hold();
    }
}

/// Submits, for code that may run on another thread than the window's: waits for its turn.
pub fn submit(queue: &wgpu::Queue, commands: wgpu::CommandBuffer) {
    in_turn(|| queue.submit([commands]));
}

fn in_turn<T>(work: impl FnOnce() -> T) -> T {
    let me = std::thread::current().id();
    let turn = OPENED.wait_while(held(), |by| by.is_some_and(|t| t != me)).unwrap_or_else(|e| e.into_inner());
    let made = work();
    drop(turn);
    made
}

#[cfg(test)]
mod tests {
    use std::sync::mpsc::channel;
    use std::time::Duration;

    #[test]
    fn others_wait_for_their_turn() {
        super::hold();
        // The thread that holds is never stopped itself.
        super::in_turn(|| ());
        let (tell, heard) = channel();
        let other = std::thread::spawn(move || super::in_turn(|| tell.send(()).unwrap()));
        assert!(heard.recv_timeout(Duration::from_millis(100)).is_err());
        let open = super::open();
        heard.recv_timeout(Duration::from_secs(5)).unwrap();
        other.join().unwrap();
        drop(open);
        assert!(super::held().is_some());
        *super::held() = None;
    }
}
