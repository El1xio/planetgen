//! Loops over the cells of a cube shared out between the processor's threads. Each result
//! depends on its own index alone, so it is the same however the work is split.

use std::sync::Mutex;

pub(crate) fn threads() -> usize {
    std::thread::available_parallelism().map_or(4, |n| n.get()).min(16)
}

/// Runs `f` on each stretch of `size` values of `out`, given the number of the stretch.
pub(crate) fn chunks<T: Send>(out: &mut [T], size: usize, f: impl Fn(usize, &mut [T]) + Sync) {
    let workers = threads().min(out.len().div_ceil(size));
    if workers < 2 {
        out.chunks_mut(size).enumerate().for_each(|(k, c)| f(k, c));
        return;
    }
    let left = Mutex::new(out.chunks_mut(size).enumerate());
    let work = || {
        loop {
            // (Its own statement: the lock is let go before the work.)
            let next = left.lock().unwrap_or_else(|e| e.into_inner()).next();
            let Some((k, c)) = next else { break };
            f(k, c);
        }
    };
    std::thread::scope(|s| {
        for _ in 1..workers {
            s.spawn(work);
        }
        work();
    });
}

/// The values of `f` at 0..n.
pub(crate) fn make<T: Copy + Default + Send>(n: usize, f: impl Fn(usize) -> T + Sync) -> Vec<T> {
    const SIZE: usize = 4096;
    let mut out = vec![T::default(); n];
    chunks(&mut out, SIZE, |k, c| {
        for (i, x) in c.iter_mut().enumerate() {
            *x = f(k * SIZE + i);
        }
    });
    out
}
