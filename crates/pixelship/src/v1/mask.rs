//! Sets of pixels. x = 0 is the axis of the ship, y grows from the nose to the stern.

pub type Pt = (f32, f32);

#[derive(Clone)]
pub struct Mask {
    pub x0: i32,
    pub y0: i32,
    pub w: i32,
    pub h: i32,
    bits: Vec<bool>,
}

impl Mask {
    pub fn new(x0: i32, y0: i32, w: i32, h: i32) -> Self {
        let (w, h) = (w.max(1), h.max(1));
        Mask { x0, y0, w, h, bits: vec![false; (w * h) as usize] }
    }

    pub fn from_fn(x0: i32, y0: i32, x1: i32, y1: i32, f: impl Fn(i32, i32) -> bool) -> Self {
        let mut m = Mask::new(x0, y0, x1 - x0 + 1, y1 - y0 + 1);
        for y in y0..=y1 {
            for x in x0..=x1 {
                if f(x, y) {
                    m.set(x, y, true);
                }
            }
        }
        m
    }

    #[inline]
    pub fn get(&self, x: i32, y: i32) -> bool {
        let (i, j) = (x - self.x0, y - self.y0);
        i >= 0 && j >= 0 && i < self.w && j < self.h && self.bits[(j * self.w + i) as usize]
    }

    pub fn set(&mut self, x: i32, y: i32, v: bool) {
        let (i, j) = (x - self.x0, y - self.y0);
        if i >= 0 && j >= 0 && i < self.w && j < self.h {
            self.bits[(j * self.w + i) as usize] = v;
        }
    }

    pub fn poly(p: &[Pt]) -> Self {
        let (mut a, mut b) = ((f32::MAX, f32::MAX), (f32::MIN, f32::MIN));
        for q in p {
            a = (a.0.min(q.0), a.1.min(q.1));
            b = (b.0.max(q.0), b.1.max(q.1));
        }
        let mut m = Mask::new(a.0.floor() as i32, a.1.floor() as i32, (b.0.ceil() - a.0.floor()) as i32 + 1, (b.1.ceil() - a.1.floor()) as i32 + 1);
        for y in m.y0..m.y0 + m.h {
            let fy = y as f32 + 0.013;
            let mut xs: Vec<f32> = Vec::new();
            for i in 0..p.len() {
                let (q, r) = (p[i], p[(i + 1) % p.len()]);
                if (q.1 <= fy) != (r.1 <= fy) {
                    xs.push(q.0 + (fy - q.1) / (r.1 - q.1) * (r.0 - q.0));
                }
            }
            xs.sort_by(f32::total_cmp);
            for s in xs.chunks_exact(2) {
                for x in (s[0] - 0.5).ceil() as i32..=(s[1] + 0.5).floor() as i32 {
                    if x as f32 >= s[0] - 0.45 && x as f32 <= s[1] + 0.45 {
                        m.set(x, y, true);
                    }
                }
            }
        }
        m
    }

    /// Closed outline of a body on the axis, from its right side.
    pub fn sym(right: &[Pt]) -> Self {
        let mut p: Vec<Pt> = right.to_vec();
        p.extend(right.iter().rev().map(|q| (-q.0, q.1)));
        Mask::poly(&p)
    }

    pub fn disc(x: f32, y: f32, rx: f32, ry: f32) -> Self {
        Mask::from_fn((x - rx) as i32 - 1, (y - ry) as i32 - 1, (x + rx) as i32 + 1, (y + ry) as i32 + 1, |i, j| {
            let (a, b) = ((i as f32 - x) / (rx + 0.3), (j as f32 - y) / (ry + 0.3));
            a * a + b * b <= 1.0
        })
    }

    pub fn rect(x0: i32, y0: i32, x1: i32, y1: i32) -> Self {
        Mask::from_fn(x0.min(x1), y0.min(y1), x0.max(x1), y0.max(y1), |_, _| true)
    }

    /// Rectangle with cut corners.
    pub fn chamfer(x0: f32, y0: f32, x1: f32, y1: f32, c: f32) -> Self {
        let c = c.min((x1 - x0) * 0.5).min((y1 - y0) * 0.5);
        Mask::poly(&[(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)])
    }

    pub fn area(&self) -> usize {
        self.bits.iter().filter(|b| **b).count()
    }

    pub fn row(&self, y: i32) -> Option<(i32, i32)> {
        let a = (self.x0..self.x0 + self.w).find(|x| self.get(*x, y))?;
        let b = (self.x0..self.x0 + self.w).rev().find(|x| self.get(*x, y))?;
        Some((a, b))
    }

    pub fn each(&self, mut f: impl FnMut(i32, i32)) {
        for y in self.y0..self.y0 + self.h {
            for x in self.x0..self.x0 + self.w {
                if self.get(x, y) {
                    f(x, y);
                }
            }
        }
    }

    /// Steps to the nearest pixel outside, 1 along the edge.
    pub fn depth(&self) -> Depth {
        let (w, h) = (self.w + 2, self.h + 2);
        let mut d = vec![0i32; (w * h) as usize];
        for y in 0..h {
            for x in 0..w {
                if self.get(self.x0 + x - 1, self.y0 + y - 1) {
                    d[(y * w + x) as usize] = 9999;
                }
            }
        }
        relax(&mut d, w, h);
        Depth { x0: self.x0 - 1, y0: self.y0 - 1, w, h, d }
    }
}

/// Octagonal distance, in thirds of a pixel while it spreads.
pub fn relax(d: &mut [i32], w: i32, h: i32) {
    for v in d.iter_mut() {
        *v *= 3;
    }
    let at = |x: i32, y: i32| (y * w + x) as usize;
    for y in 0..h {
        for x in 0..w {
            let mut v = d[at(x, y)];
            for (i, j, c) in [(-1, 0, 3), (0, -1, 3), (-1, -1, 4), (1, -1, 4)] {
                if x + i >= 0 && x + i < w && y + j >= 0 {
                    v = v.min(d[at(x + i, y + j)] + c);
                }
            }
            d[at(x, y)] = v;
        }
    }
    for y in (0..h).rev() {
        for x in (0..w).rev() {
            let mut v = d[at(x, y)];
            for (i, j, c) in [(1, 0, 3), (0, 1, 3), (1, 1, 4), (-1, 1, 4)] {
                if x + i >= 0 && x + i < w && y + j < h {
                    v = v.min(d[at(x + i, y + j)] + c);
                }
            }
            d[at(x, y)] = v;
        }
    }
    for v in d.iter_mut() {
        *v = (*v + 1) / 3;
    }
}

pub struct Depth {
    x0: i32,
    y0: i32,
    w: i32,
    h: i32,
    d: Vec<i32>,
}

impl Depth {
    pub fn get(&self, x: i32, y: i32) -> i32 {
        let (i, j) = (x - self.x0, y - self.y0);
        if i >= 0 && j >= 0 && i < self.w && j < self.h { self.d[(j * self.w + i) as usize] } else { 0 }
    }
}

/// A smooth line through the points, for the yards that draw curves.
pub fn smooth(p: &[Pt]) -> Vec<Pt> {
    let mut out = vec![p[0]];
    for i in 0..p.len() - 1 {
        let (a, b, c, d) = (p[i.saturating_sub(1)], p[i], p[i + 1], p[(i + 2).min(p.len() - 1)]);
        for k in 1..=8 {
            let t = k as f32 / 8.0;
            let f = |a: f32, b: f32, c: f32, d: f32| 0.5 * (2.0 * b + (c - a) * t + (2.0 * a - 5.0 * b + 4.0 * c - d) * t * t + (3.0 * b - a - 3.0 * c + d) * t * t * t);
            out.push((f(a.0, b.0, c.0, d.0), f(a.1, b.1, c.1, d.1)));
        }
    }
    out
}
