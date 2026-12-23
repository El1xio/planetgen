//! Fighters and bombers, airframe by airframe. Outlines are given for the right side in
//! shares of the length, nose at 0.

use crate::Class;
use crate::jets::{Body, FIN, PLAIN, TUBE, Wing};
use crate::mask::{Mask, Pt};
use crate::paint::{Mat, Rgb};
use crate::yards::Ship;

const GREEN: Rgb = [96, 255, 120];

impl Ship {
    fn heavy(&self) -> bool {
        self.class == Class::Bombardier
    }

    /// Bombers carry the same lines on a wider body.
    fn stout(&self, p: &[Pt]) -> Vec<Pt> {
        let k = if self.heavy() { 1.3 } else { 1.0 };
        p.iter().map(|q| (q.0 * k, q.1)).collect()
    }

    /// `side` 1 for the right (its twin comes with the mirror), -1 to paint the left itself.
    fn foil(&mut self, side: f32, p: &[Pt], z: f32, w: &Wing) -> Mask {
        let o: Vec<Pt> = self.p.outline(p).into_iter().map(|q| (q.0 * side, q.1)).collect();
        let m = Mask::poly(&o);
        self.p.airfoil(&m, z, w);
        m
    }

    fn hullform(&mut self, p: &[Pt], z: f32, b: &Body) -> Mask {
        let p = self.stout(p);
        let o = self.p.outline(&p);
        let m = Mask::sym(&o);
        self.p.fuselage(&m, z, b);
        m
    }

    fn nacelle(&mut self, side: f32, p: &[Pt], z: f32, b: &Body) -> Mask {
        let o: Vec<Pt> = self.p.outline(p).into_iter().map(|q| (q.0 * side, q.1)).collect();
        let m = Mask::poly(&o);
        self.p.fuselage(&m, z, b);
        m
    }

    /// Missiles under a wing, their heads out ahead of it.
    fn under(&mut self, m: &Mask, z: f32, spots: &[f32], len: f32) {
        let l = self.p.len;
        for u in spots {
            let x = if m.x0 >= 0 { m.x0 as f32 + m.w as f32 * u } else { (m.x0 + m.w) as f32 - m.w as f32 * u }.round();
            if let Some(y) = (m.y0..m.y0 + m.h).find(|y| m.get(x as i32, *y)) {
                self.p.missile(x, y as f32 + l * len * 0.18, l * len, z - 0.9);
            }
        }
    }

    /// What every small ship ends with: jets, antenna, numbers.
    fn finish_small(&mut self, number: (f32, f32)) {
        let l = self.p.len;
        self.number_at = Some((l * number.0, l * number.1));
        if self.heavy() {
            // Dorsal turret and the doors of the bomb bay.
            let y = self.p.v(0.56, 0.6);
            self.p.turret(0.0, (l * y).round(), l * 0.028, 0.0, 2);
            let (a, b) = (l * 0.034, l * 0.075);
            let y = l * (y + 0.12);
            // No room for them on a short pod.
            if self.p.height(0, (y + b + 3.0) as i32) < 2.5 {
                return;
            }
            let doors = Mask::chamfer(-a, y - b, a, y + b, 3.0);
            self.p.block(&doors, self.p.height(0, y as i32) + 0.3, Mat::Second, -0.4);
            for s in [-1.0, 1.0] {
                for k in 0..3 {
                    self.p.missiles_at(s * a * 0.5, y - b * 0.62 + k as f32 * b * 0.62);
                }
            }
        }
    }

    // ---------------------------------------------------------------- Cinabre

    pub(crate) fn cinabre_small(&mut self) {
        let l = self.p.len;
        let r = self.p.v(0.0, 0.04);
        let wing = Wing { edge: Mat::Mark, slat: 2, ribs: &[0.22, 0.5, 0.74], stripe: Some((0.56, 0.68, Mat::Mark)), ..PLAIN };
        match self.layout {
            // A needle: canards, wings swept far back, nacelles standing apart.
            0 => {
                self.foil(1.0, &[(0.12, 0.78), (0.16, 0.8), (0.245, 0.93), (0.215, 0.975), (0.13, 0.92)], 1.6, &FIN);
                let w = self.foil(1.0, &[(0.05, 0.5), (0.14, 0.61), (0.15, 0.585), (0.27 + r, 0.79), (0.37 + r, 0.955), (0.3, 0.905), (0.215, 0.845), (0.17, 0.865), (0.05, 0.86)], 2.0, &wing);
                self.under(&w, 2.0, &[0.42, 0.62], 0.2);
                self.foil(1.0, &[(0.04, 0.37), (0.13 + r * 0.5, 0.49), (0.108, 0.53), (0.045, 0.47)], 2.2, &Wing { edge: Mat::Mark, slat: 2, ..FIN });
                self.hullform(&[(0.006, 0.0), (0.017, 0.12), (0.031, 0.24), (0.047, 0.35), (0.051, 0.44), (0.088, 0.52), (0.108, 0.57), (0.1, 0.68), (0.052, 0.77), (0.035, 0.84), (0.012, 0.91)], 3.0, &Body { nose: (0.13, Mat::Second), joints: &[0.24, 0.5, 0.62, 0.8], chine: 0.42, ..TUBE });
                self.nacelle(1.0, &[(0.078, 0.665), (0.1, 0.645), (0.122, 0.675), (0.146, 0.76), (0.143, 0.9), (0.126, 0.95), (0.084, 0.95), (0.068, 0.88), (0.064, 0.75)], 3.4, &Body { joints: &[0.3, 0.72], ..TUBE });
                self.hullform(&[(0.014, 0.655), (0.032, 0.75), (0.03, 0.83), (0.008, 0.905)], 3.8, &Body { mat: Mat::Second, joints: &[0.5], ..TUBE });
                self.p.grille(l * 0.07, l * 0.585, l * 0.042, l * 0.085, 3.3);
                self.p.lightbar(l * 0.036, l * 0.5, l * 0.54, 1, self.p.pal.strip);
                self.p.lightbar(l * 0.132, l * 0.86, l * 0.9, 2, self.p.pal.strip);
                self.p.cockpit(l * 0.21, l * 0.45, l * 0.066, 4.6, 2);
                self.p.roundel(l * 0.232, l * 0.8, l * 0.018);
                self.p.engine(l * 0.105, l * 1.0, l * 0.064, 2.6);
                self.finish_small((0.17, 0.7));
            }
            // Wings swept forward.
            1 => {
                self.foil(1.0, &[(0.08, 0.79), (0.13, 0.82), (0.22, 0.93), (0.2, 0.985), (0.1, 0.94)], 1.6, &Wing { edge: Mat::Mark, slat: 2, ..FIN });
                let w = self.foil(1.0, &[(0.08, 0.53), (0.2, 0.46), (0.33 + r, 0.35), (0.365 + r, 0.345), (0.36 + r, 0.42), (0.22, 0.61), (0.15, 0.72), (0.08, 0.8)], 2.0, &wing);
                self.under(&w, 2.0, &[0.35, 0.6], 0.2);
                self.p.missile((l * (0.368 + r)).round(), l * 0.38, l * 0.17, 2.6);
                self.foil(1.0, &[(0.045, 0.265), (0.15, 0.345), (0.152, 0.38), (0.13, 0.395), (0.05, 0.375)], 2.1, &Wing { edge: Mat::Mark, slat: 2, ..FIN });
                self.hullform(&[(0.01, 0.0), (0.028, 0.09), (0.046, 0.21), (0.054, 0.35), (0.066, 0.41), (0.115, 0.44), (0.124, 0.6), (0.116, 0.8), (0.07, 0.91), (0.02, 0.93)], 3.0, &Body { nose: (0.12, Mat::Second), joints: &[0.24, 0.47, 0.6, 0.78, 0.9], chine: 0.46, ..TUBE });
                self.p.mouth(l * 0.092, l * 0.425, l * 0.05, l * 0.045, l * 0.02, 3.4);
                self.hullform(&[(0.012, 0.4), (0.03, 0.46), (0.034, 0.7), (0.02, 0.86), (0.006, 0.95)], 3.7, &Body { mat: Mat::Second, joints: &[0.3, 0.55, 0.8], ..TUBE });
                self.foil(1.0, &[(0.095, 0.66), (0.108, 0.66), (0.15, 0.84), (0.148, 0.89), (0.118, 0.82)], 3.8, &Wing { stripe: Some((0.55, 0.8, Mat::Mark)), ..FIN });
                self.p.grille(l * 0.066, l * 0.56, l * 0.036, l * 0.07, 3.3);
                self.p.lightbar(l * 0.088, l * 0.72, l * 0.76, 2, self.p.pal.strip);
                self.p.cockpit(l * 0.15, l * 0.385, l * 0.07, 4.6, 1);
                self.p.vector(l * 0.06, l * 0.985, l * 0.08, 2.4);
                self.finish_small((0.2, 0.52));
            }
            // A cranked arrow with long guns in its wings.
            _ => {
                let w = self.foil(1.0, &[(0.04, 0.26), (0.08, 0.36), (0.13, 0.5), (0.2, 0.62), (0.35 + r, 0.8), (0.375 + r, 0.9), (0.29, 0.885), (0.21, 0.93), (0.13, 0.89), (0.05, 0.91)], 2.0, &Wing { ribs: &[0.2, 0.45, 0.7], flaps: &[(0.12, 0.33), (0.46, 0.62), (0.68, 0.9)], ..wing });
                self.under(&w, 2.0, &[0.72], 0.17);
                self.foil(1.0, &[(0.345 + r, 0.72), (0.362 + r, 0.72), (0.4 + r, 0.93), (0.385 + r, 0.97), (0.362 + r, 0.9)], 2.7, &Wing { edge: Mat::Mark, ..FIN });
                self.p.gunpod((l * 0.185).round(), l * 0.26, l * 0.84, l * 0.034, 2.9);
                self.hullform(&[(0.008, 0.0), (0.024, 0.11), (0.046, 0.25), (0.062, 0.42), (0.084, 0.52), (0.09, 0.7), (0.07, 0.88), (0.03, 0.94)], 3.0, &Body { nose: (0.14, Mat::Second), joints: &[0.27, 0.45, 0.63, 0.82], chine: 0.48, ..TUBE });
                self.p.mouth(l * 0.088, l * 0.47, l * 0.04, l * 0.05, l * 0.016, 3.5);
                self.foil(1.0, &[(0.02, 0.62), (0.03, 0.62), (0.075, 0.86), (0.072, 0.93), (0.045, 0.86)], 3.8, &Wing { stripe: Some((0.5, 0.75, Mat::Mark)), ..FIN });
                self.p.grille(0.0, l * 0.6, l * 0.034, l * 0.1, 3.4);
                self.p.lightbar(l * 0.06, l * 0.58, l * 0.63, 1, self.p.pal.strip);
                self.p.cockpit(l * 0.17, l * 0.42, l * 0.07, 4.6, 1);
                self.p.roundel(l * 0.255, l * 0.77, l * 0.018);
                self.p.engine(l * 0.045, l * 0.99, l * 0.07, 2.4);
                self.finish_small((0.12, 0.7));
            }
        }
    }

    // ---------------------------------------------------------------- Égide

    pub(crate) fn egide_small(&mut self) {
        let l = self.p.len;
        let r = self.p.v(0.0, 0.04);
        let wing = Wing { edge: Mat::Accent, slat: 2, ribs: &[0.3, 0.56, 0.8], ..PLAIN };
        match self.layout {
            // Air superiority: trapeze wings, canted fins, flat nozzles.
            0 => {
                self.foil(1.0, &[(0.1, 0.78), (0.16, 0.8), (0.275, 0.9), (0.27, 0.965), (0.15, 0.94), (0.1, 0.9)], 1.6, &Wing { edge: Mat::Accent, ..FIN });
                let w = self.foil(1.0, &[(0.12, 0.42), (0.17, 0.47), (0.39 + r, 0.685), (0.4 + r, 0.75), (0.29, 0.79), (0.2, 0.775), (0.12, 0.8)], 2.0, &wing);
                self.under(&w, 2.0, &[0.35, 0.58], 0.2);
                self.p.missile((l * (0.402 + r)).round(), l * 0.7, l * 0.17, 2.6);
                self.hullform(&[(0.012, 0.0), (0.036, 0.08), (0.06, 0.18), (0.074, 0.29), (0.1, 0.36), (0.132, 0.41), (0.138, 0.56), (0.13, 0.8), (0.1, 0.89), (0.03, 0.9)], 3.0, &Body { nose: (0.13, Mat::Second), joints: &[0.27, 0.44, 0.58, 0.74, 0.9], chine: 0.52, ..TUBE });
                self.p.mouth(l * 0.104, l * 0.355, l * 0.054, l * 0.05, l * 0.034, 3.4);
                self.hullform(&[(0.016, 0.38), (0.036, 0.44), (0.04, 0.66), (0.024, 0.84), (0.01, 0.92)], 3.6, &Body { mat: Mat::Second, joints: &[0.22, 0.5, 0.78], ..TUBE });
                self.foil(1.0, &[(0.105, 0.64), (0.122, 0.635), (0.185, 0.82), (0.182, 0.88), (0.14, 0.8)], 3.9, &Wing { edge: Mat::Accent, stripe: Some((0.6, 0.8, Mat::Accent)), ..FIN });
                self.p.grille(l * 0.083, l * 0.6, l * 0.036, l * 0.07, 3.3);
                self.p.cockpit(l * 0.13, l * 0.37, l * 0.078, 4.6, 1);
                self.p.vector(l * 0.056, l * 0.975, l * 0.088, 2.4);
                self.p.roundel(l * 0.26, l * 0.68, l * 0.017);
                self.finish_small((0.17, 0.6));
            }
            // A mantis: prongs of pale metal, round wings full of engine.
            1 => {
                let round = Wing { edge: Mat::Metal, slat: 2, ribs: &[0.3, 0.6, 0.82], spars: &[0.25, 0.5, 0.75], flaps: &[(0.36, 0.66)], ..PLAIN };
                self.foil(1.0, &[(0.09, 0.46), (0.28, 0.45), (0.33 + r, 0.47), (0.385 + r, 0.53), (0.41 + r, 0.62), (0.4 + r, 0.71), (0.355 + r, 0.8), (0.29, 0.87), (0.21, 0.91), (0.09, 0.91)], 2.0, &round);
                let bone = Body { mat: Mat::Mark, joints: &[0.34, 0.62, 0.86], chine: 0.3, nose: (0.0, Mat::Mark) };
                self.nacelle(1.0, &[(0.222, 0.0), (0.234, 0.0), (0.262, 0.16), (0.35 + r, 0.43), (0.372 + r, 0.51), (0.3, 0.53), (0.262, 0.42), (0.235, 0.24)], 2.6, &bone);
                self.nacelle(1.0, &[(0.215, 0.04), (0.226, 0.06), (0.24, 0.26), (0.27, 0.46), (0.24, 0.52), (0.215, 0.4)], 2.4, &Body { mat: Mat::Second, ..bone });
                self.nacelle(1.0, &[(0.074, 0.19), (0.092, 0.16), (0.104, 0.2), (0.108, 0.4), (0.142, 0.52), (0.15, 0.6), (0.11, 0.62), (0.078, 0.46)], 3.4, &bone);
                self.p.lightbar(l * 0.09, l * 0.17, l * 0.215, 2, GREEN);
                self.p.lightbar(l * 0.227, l * 0.0, l * 0.02, 1, GREEN);
                self.hullform(&[(0.018, 0.24), (0.044, 0.28), (0.06, 0.38), (0.076, 0.5), (0.104, 0.58), (0.108, 0.78), (0.07, 0.88), (0.02, 0.9)], 3.0, &Body { joints: &[0.46, 0.6, 0.78], ..TUBE });
                self.nacelle(1.0, &[(0.128, 0.6), (0.2, 0.59), (0.222, 0.64), (0.222, 0.84), (0.205, 0.91), (0.132, 0.91), (0.122, 0.84)], 3.2, &Body { mat: Mat::Second, joints: &[0.3, 0.55, 0.8], chine: 0.7, ..TUBE });
                let plate = self.nacelle(1.0, &[(0.13, 0.555), (0.198, 0.535), (0.212, 0.6), (0.195, 0.655), (0.145, 0.65)], 3.8, &Body { mat: Mat::Mark, joints: &[], chine: 0.72, nose: (0.0, Mat::Mark) });
                let _ = plate;
                for k in 0..4 {
                    let y = l * (0.7 + 0.04 * k as f32);
                    self.p.grille(l * 0.172, y, l * 0.056, l * 0.026, 3.5);
                }
                self.hullform(&[(0.03, 0.6), (0.05, 0.64), (0.05, 0.8), (0.03, 0.86)], 3.7, &Body { mat: Mat::Second, joints: &[0.4, 0.7], ..TUBE });
                self.nacelle(1.0, &[(0.03, 0.8), (0.046, 0.79), (0.056, 0.9), (0.05, 1.0), (0.038, 1.0), (0.032, 0.9)], 4.0, &Body { joints: &[0.5], ..TUBE });
                self.p.cannon(0.0, l * 0.2, l * 0.28, l * 0.018, 2.8, Mat::Metal);
                self.p.lightbar(l * 0.028, l * 0.27, l * 0.285, 2, GREEN);
                self.p.cockpit(l * 0.31, l * 0.56, l * 0.084, 4.6, 1);
                self.p.vector(l * 0.17, l * 0.97, l * 0.084, 2.4);
                self.finish_small((0.29, 0.66));
            }
            // A flying wing with a toothed trailing edge.
            _ => {
                let w = self.foil(1.0, &[(0.0, 0.05), (0.05, 0.15), (0.27, 0.5), (0.42 + r, 0.745), (0.43 + r, 0.81), (0.33, 0.77), (0.245, 0.9), (0.15, 0.785), (0.07, 0.92), (0.0, 0.85)], 2.0, &Wing { slat: 3, edge: Mat::Second, ribs: &[0.24, 0.42, 0.64, 0.84], spars: &[0.3, 0.62], flaps: &[(0.44, 0.6), (0.64, 0.86)], stripe: Some((0.7, 0.73, Mat::Accent)), ..PLAIN });
                self.under(&w, 2.0, &[0.5], 0.16);
                self.nacelle(1.0, &[(0.075, 0.42), (0.13, 0.46), (0.14, 0.6), (0.125, 0.78), (0.08, 0.82), (0.066, 0.7)], 2.6, &Body { joints: &[0.3, 0.6], ..TUBE });
                self.p.mouth(l * 0.1, l * 0.41, l * 0.056, l * 0.045, l * 0.035, 2.9);
                self.hullform(&[(0.008, 0.07), (0.04, 0.17), (0.062, 0.3), (0.074, 0.45), (0.072, 0.65), (0.045, 0.8), (0.012, 0.86)], 3.2, &Body { nose: (0.12, Mat::Second), joints: &[0.3, 0.55, 0.75], chine: 0.5, ..TUBE });
                self.p.grille(0.0, l * 0.58, l * 0.05, l * 0.09, 3.6);
                self.p.lightbar(l * 0.05, l * 0.5, l * 0.55, 1, self.p.pal.light);
                self.p.cockpit(l * 0.17, l * 0.4, l * 0.084, 4.6, 1);
                self.p.vector(l * 0.104, l * 0.885, l * 0.074, 2.3);
                self.p.roundel(l * 0.24, l * 0.62, l * 0.017);
                self.finish_small((0.17, 0.52));
            }
        }
    }

    // ---------------------------------------------------------------- Orfroi

    pub(crate) fn orfroi_small(&mut self) {
        let l = self.p.len;
        let r = self.p.v(0.0, 0.04);
        let wing = Wing { edge: Mat::Accent, slat: 2, ribs: &[0.3, 0.55, 0.78], flaps: &[(0.2, 0.5), (0.56, 0.8)], tip: Some((0.86, Mat::Second)), ..PLAIN };
        match self.layout {
            // An arrow: long strakes, narrow wings far aft, winglets.
            0 => {
                let w = self.foil(1.0, &[(0.05, 0.5), (0.12, 0.6), (0.3 + r, 0.84), (0.345 + r, 0.975), (0.315 + r, 0.965), (0.24, 0.87), (0.14, 0.83), (0.05, 0.85)], 2.0, &wing);
                self.under(&w, 2.0, &[0.3, 0.52], 0.2);
                self.foil(1.0, &[(0.02, 0.2), (0.055, 0.32), (0.105, 0.5), (0.1, 0.58), (0.04, 0.58)], 2.4, &Wing { mat: Mat::Second, edge: Mat::Accent, slat: 2, ribs: &[], spars: &[0.5], flaps: &[], ..PLAIN });
                self.foil(1.0, &[(0.325 + r, 0.82), (0.338 + r, 0.82), (0.37 + r, 1.0), (0.355 + r, 1.03), (0.34 + r, 0.96)], 2.8, &Wing { edge: Mat::Accent, ..FIN });
                self.p.gunpod((l * 0.105).round(), l * 0.24, l * 0.66, l * 0.026, 2.8);
                self.hullform(&[(0.005, 0.0), (0.014, 0.13), (0.03, 0.27), (0.046, 0.4), (0.06, 0.54), (0.068, 0.72), (0.05, 0.88), (0.02, 0.94)], 3.0, &Body { nose: (0.16, Mat::Second), joints: &[0.3, 0.48, 0.6, 0.72, 0.86], chine: 0.44, ..TUBE });
                self.foil(1.0, &[(0.005, 0.6), (0.012, 0.6), (0.026, 0.86), (0.02, 0.97), (0.006, 0.92)], 4.0, &Wing { edge: Mat::Accent, ..FIN });
                self.p.lightbar(l * 0.034, l * 0.52, l * 0.7, 1, self.p.pal.accent);
                self.p.cockpit(l * 0.21, l * 0.43, l * 0.058, 4.6, 1);
                self.p.mouth(l * 0.07, l * 0.55, l * 0.03, l * 0.05, l * 0.02, 3.4);
                self.p.engine(l * 0.036, l * 0.99, l * 0.06, 2.4);
                self.finish_small((0.12, 0.72));
            }
            // A dragonfly: two pairs of wings, a long tail.
            1 => {
                let thin = Wing { ribs: &[0.35, 0.65], spars: &[0.5], flaps: &[(0.3, 0.6)], ..wing };
                self.foil(1.0, &[(0.05, 0.6), (0.11, 0.61), (0.3 + r, 0.83), (0.325 + r, 0.92), (0.27, 0.9), (0.14, 0.77), (0.05, 0.77)], 1.8, &thin);
                let w = self.foil(1.0, &[(0.05, 0.42), (0.15, 0.36), (0.34 + r, 0.22), (0.385 + r, 0.21), (0.375 + r, 0.27), (0.2, 0.45), (0.12, 0.53), (0.05, 0.56)], 2.2, &thin);
                self.under(&w, 2.2, &[0.4, 0.66], 0.18);
                self.p.cannon((l * (0.382 + r)).round(), l * 0.1, l * 0.27, l * 0.018, 2.9, Mat::Second);
                self.nacelle(1.0, &[(0.052, 0.5), (0.085, 0.5), (0.1, 0.56), (0.098, 0.76), (0.08, 0.84), (0.05, 0.84)], 2.7, &Body { mat: Mat::Second, joints: &[0.35, 0.7], ..TUBE });
                self.p.mouth(l * 0.074, l * 0.49, l * 0.04, l * 0.04, l * 0.01, 3.2);
                self.hullform(&[(0.016, 0.06), (0.036, 0.1), (0.05, 0.2), (0.046, 0.3), (0.062, 0.4), (0.056, 0.54), (0.044, 0.6), (0.04, 0.72), (0.026, 0.78), (0.022, 0.9), (0.008, 1.02)], 3.2, &Body { nose: (0.07, Mat::Accent), joints: &[0.2, 0.36, 0.5, 0.58, 0.66, 0.74, 0.82], chine: 0.5, ..TUBE });
                self.p.grille(0.0, l * 0.5, l * 0.05, l * 0.07, 3.6);
                self.p.lightbar(l * 0.0, l * 0.62, l * 0.76, 1, self.p.pal.accent);
                self.p.cockpit(l * 0.13, l * 0.36, l * 0.076, 4.6, 1);
                self.foil(1.0, &[(0.012, 0.88), (0.07, 0.95), (0.075, 1.0), (0.015, 0.97)], 2.0, &Wing { edge: Mat::Accent, ribs: &[], ..FIN });
                self.p.engine(l * 0.075, l * 0.895, l * 0.05, 2.4);
                self.finish_small((0.16, 0.44));
            }
            // A manta with forked wings.
            _ => {
                let w = self.foil(1.0, &[(0.03, 0.2), (0.1, 0.36), (0.2, 0.52), (0.31 + r, 0.6), (0.36 + r, 0.55), (0.4 + r, 0.62), (0.385 + r, 0.84), (0.355 + r, 1.0), (0.325 + r, 0.86), (0.24, 0.81), (0.16, 0.87), (0.05, 0.88)], 2.0, &Wing { ribs: &[0.22, 0.44, 0.68], ..wing });
                self.under(&w, 2.0, &[0.42, 0.58], 0.18);
                self.foil(1.0, &[(0.11, 0.56), (0.16, 0.58), (0.23, 0.74), (0.2, 0.8), (0.12, 0.8)], 2.6, &Wing { mat: Mat::Second, edge: Mat::Accent, ..FIN });
                self.hullform(&[(0.006, 0.02), (0.022, 0.12), (0.046, 0.26), (0.07, 0.4), (0.096, 0.5), (0.1, 0.68), (0.07, 0.84), (0.02, 0.92)], 3.0, &Body { nose: (0.12, Mat::Second), joints: &[0.28, 0.46, 0.6, 0.74], chine: 0.45, ..TUBE });
                self.p.mouth(l * 0.09, l * 0.45, l * 0.04, l * 0.05, l * 0.025, 3.4);
                self.hullform(&[(0.01, 0.46), (0.026, 0.5), (0.022, 0.7), (0.006, 0.86)], 3.7, &Body { mat: Mat::Second, joints: &[0.3, 0.6], ..TUBE });
                self.p.lightbar(l * 0.058, l * 0.54, l * 0.68, 1, self.p.pal.accent);
                self.p.grille(l * 0.148, l * 0.67, l * 0.036, l * 0.07, 3.0);
                self.p.cockpit(l * 0.18, l * 0.41, l * 0.07, 4.6, 1);
                self.p.vector(l * 0.05, l * 0.97, l * 0.074, 2.4);
                self.p.roundel(l * 0.3, l * 0.7, l * 0.017);
                self.finish_small((0.26, 0.64));
            }
        }
    }

    // ---------------------------------------------------------------- Halden

    pub(crate) fn halden_small(&mut self) {
        let l = self.p.len;
        let r = self.p.v(0.0, 0.03);
        let wing = Wing { edge: Mat::Metal, slat: 3, ribs: &[0.2, 0.42, 0.64, 0.84], spars: &[0.3, 0.6], flaps: &[(0.08, 0.4), (0.44, 0.8)], stripe: Some((0.68, 0.76, Mat::Accent)), ..PLAIN };
        match self.layout {
            // Ground attack: a gun with straight wings, engines on its back.
            0 => {
                self.p.cannon(0.0, -l * 0.05, l * 0.12, l * 0.034, 2.6, Mat::Metal);
                let w = self.foil(1.0, &[(0.05, 0.36), (0.2, 0.385), (0.38 + r, 0.42), (0.42 + r, 0.45), (0.425 + r, 0.53), (0.38 + r, 0.55), (0.2, 0.575), (0.05, 0.6)], 2.0, &wing);
                self.under(&w, 2.0, &[0.24, 0.38, 0.52, 0.66], 0.17);
                self.foil(1.0, &[(0.03, 0.8), (0.12, 0.8), (0.225, 0.815), (0.225, 0.885), (0.12, 0.895), (0.03, 0.9)], 2.0, &Wing { stripe: Some((0.8, 1.0, Mat::Accent)), flaps: &[(0.1, 0.8)], ..PLAIN });
                self.foil(1.0, &[(0.215, 0.77), (0.232, 0.77), (0.246, 0.89), (0.24, 0.93), (0.218, 0.92)], 2.8, &FIN);
                self.hullform(&[(0.03, 0.02), (0.052, 0.05), (0.064, 0.14), (0.07, 0.3), (0.074, 0.5), (0.066, 0.7), (0.046, 0.88), (0.02, 0.97)], 3.0, &Body { joints: &[0.12, 0.34, 0.46, 0.6, 0.74, 0.88], chine: 0.58, ..TUBE });
                let pod = self.nacelle(1.0, &[(0.092, 0.55), (0.168, 0.55), (0.182, 0.6), (0.178, 0.8), (0.158, 0.88), (0.1, 0.88), (0.082, 0.8), (0.08, 0.6)], 3.8, &Body { joints: &[0.2, 0.55, 0.8], chine: 0.56, ..TUBE });
                let _ = pod;
                self.p.fan(l * 0.13, l * 0.578, l * 0.034, 4.2);
                self.p.engine(l * 0.13, l * 0.935, l * 0.068, 3.0);
                self.p.grille(0.0, l * 0.5, l * 0.05, l * 0.1, 3.5);
                self.p.cockpit(l * 0.12, l * 0.32, l * 0.092, 4.6, 1);
                self.p.engine(0.0, l * 1.0, l * 0.05, 2.4);
                self.p.roundel(l * 0.28, l * 0.48, l * 0.018);
                self.finish_small((0.18, 0.46));
            }
            // A patrol gunship: dark back, pale flanks, great wings hanging aft.
            1 => {
                let w = self.foil(1.0, &[(0.09, 0.5), (0.18, 0.55), (0.3, 0.72), (0.41 + r, 0.9), (0.425 + r, 0.985), (0.385 + r, 0.975), (0.26, 0.85), (0.17, 0.79), (0.09, 0.8)], 2.0, &Wing { mat: Mat::Second, edge: Mat::Metal, stripe: Some((0.46, 0.56, Mat::Accent)), tip: Some((0.92, Mat::Mark)), ..wing });
                self.under(&w, 2.0, &[0.34], 0.18);
                self.foil(1.0, &[(0.09, 0.62), (0.13, 0.64), (0.225, 0.9), (0.2, 0.94), (0.1, 0.84)], 1.7, &Wing { mat: Mat::Mark, ..FIN });
                self.nacelle(1.0, &[(0.07, 0.16), (0.1, 0.18), (0.13, 0.28), (0.168, 0.38), (0.172, 0.5), (0.155, 0.66), (0.09, 0.72)], 2.6, &Body { mat: Mat::Mark, joints: &[0.24, 0.42, 0.64, 0.82], chine: 0.55, nose: (0.0, Mat::Mark) });
                self.p.mouth(l * 0.14, l * 0.42, l * 0.046, l * 0.06, l * 0.02, 3.2);
                for s in [0.03, 0.055] {
                    self.p.cannon((l * s).round(), -l * 0.035, l * 0.09, l * 0.018, 2.4, Mat::Metal);
                }
                self.hullform(&[(0.05, 0.0), (0.072, 0.03), (0.082, 0.16), (0.092, 0.27), (0.092, 0.5), (0.082, 0.72), (0.06, 0.86), (0.03, 0.9)], 3.4, &Body { mat: Mat::Second, joints: &[0.1, 0.26, 0.44, 0.58, 0.72, 0.86], chine: 0.64, nose: (0.05, Mat::Mark) });
                self.p.bands(&Mask::rect(-(l * 0.1) as i32, 0, (l * 0.1) as i32, l as i32), 3.4, l * 0.735, l * 0.014, 2, 0.0, Mat::Accent);
                self.hullform(&[(0.03, 0.4), (0.044, 0.43), (0.044, 0.62), (0.025, 0.7)], 4.0, &Body { mat: Mat::Second, joints: &[0.3, 0.6], chine: 0.7, ..TUBE });
                self.p.turret(0.0, (l * 0.47).round(), l * 0.024, 0.0, 2);
                self.foil(1.0, &[(0.045, 0.64), (0.06, 0.64), (0.13, 0.86), (0.125, 0.92), (0.085, 0.84)], 4.0, &Wing { mat: Mat::Second, stripe: Some((0.5, 0.68, Mat::Accent)), ..FIN });
                self.p.grille(l * 0.12, l * 0.6, l * 0.034, l * 0.07, 3.0);
                self.p.lightbar(l * 0.04, l * 0.035, l * 0.05, 3, [255, 244, 210]);
                self.p.cockpit(l * 0.13, l * 0.33, l * 0.1, 4.8, 1);
                self.p.engine(l * 0.055, l * 0.98, l * 0.084, 2.4);
                self.finish_small((0.106, 0.3));
            }
            // Four ducted fans around a gunship.
            _ => {
                let arm = Wing { ribs: &[0.25], spars: &[], flaps: &[], stripe: None, ..wing };
                self.foil(1.0, &[(0.05, 0.27), (0.17, 0.24), (0.25 + r, 0.235), (0.32 + r, 0.29), (0.325 + r, 0.39), (0.26 + r, 0.445), (0.17, 0.44), (0.05, 0.45)], 2.0, &arm);
                self.foil(1.0, &[(0.05, 0.58), (0.18, 0.56), (0.3 + r, 0.56), (0.385 + r, 0.63), (0.39 + r, 0.75), (0.31 + r, 0.815), (0.2, 0.81), (0.05, 0.8)], 2.0, &arm);
                self.p.fan(l * (0.235 + r), l * 0.34, l * 0.078, 2.6);
                self.p.fan(l * (0.285 + r), l * 0.688, l * 0.094, 2.6);
                self.p.missiles((l * 0.12).round(), l * 0.52, 2, 7);
                self.p.missile((l * (0.33 + r)).round(), l * 0.3, l * 0.16, 2.7);
                self.p.gunpod((l * 0.115).round(), l * 0.1, l * 0.44, l * 0.034, 3.0);
                self.hullform(&[(0.035, 0.0), (0.06, 0.04), (0.074, 0.14), (0.08, 0.34), (0.088, 0.46), (0.086, 0.72), (0.05, 0.88), (0.03, 0.94)], 3.2, &Body { joints: &[0.1, 0.32, 0.5, 0.62, 0.78], chine: 0.58, ..TUBE });
                self.p.bands(&Mask::rect(-(l * 0.1) as i32, 0, (l * 0.1) as i32, l as i32), 3.2, l * 0.79, l * 0.014, 2, 0.5, Mat::Accent);
                self.hullform(&[(0.03, 0.4), (0.046, 0.44), (0.042, 0.66), (0.02, 0.78)], 3.8, &Body { mat: Mat::Second, joints: &[0.3, 0.6], ..TUBE });
                self.p.grille(0.0, l * 0.58, l * 0.046, l * 0.09, 4.1);
                self.p.lightbar(l * 0.05, l * 0.05, l * 0.066, 2, [255, 244, 210]);
                self.p.cockpit(l * 0.1, l * 0.34, l * 0.1, 4.8, 2);
                self.foil(1.0, &[(0.03, 0.84), (0.12, 0.92), (0.125, 0.98), (0.04, 0.96)], 2.6, &Wing { stripe: Some((0.6, 0.9, Mat::Accent)), ..FIN });
                self.p.engine(0.0, l * 1.0, l * 0.07, 2.4);
                self.finish_small((0.12, 0.7));
            }
        }
    }

    // ---------------------------------------------------------------- Ferraille

    pub(crate) fn ferraille_small(&mut self, s: f32) {
        let l = self.p.len;
        let r = self.p.v(0.0, 0.04);
        let one = Wing { edge: Mat::Metal, slat: 2, ribs: &[0.25, 0.5, 0.75], ..PLAIN };
        let two = Wing { mat: Mat::Second, edge: Mat::Metal, slat: 3, ribs: &[0.3, 0.7], stripe: Some((0.8, 0.88, Mat::Accent)), ..PLAIN };
        match self.layout {
            // A swept wing on one side, a straight one on the other.
            0 => {
                let a = self.foil(s, &[(0.05, 0.4), (0.14, 0.48), (0.35 + r, 0.76), (0.36 + r, 0.85), (0.22, 0.78), (0.05, 0.78)], 2.0, &one);
                let b = self.foil(-s, &[(0.05, 0.42), (0.2, 0.44), (0.33, 0.47), (0.335, 0.58), (0.2, 0.62), (0.05, 0.66)], 2.0, &two);
                self.under(&a, 2.0, &[0.35, 0.55], 0.19);
                self.p.pontoon((-s * l * 0.335).round(), l * 0.34, l * 0.72, l * 0.05, 2.6, Mat::Accent);
                self.p.cannon((-s * l * 0.17).round(), l * 0.22, l * 0.56, l * 0.032, 2.8, Mat::Metal);
                self.patches(&a, 2.0, 2);
                self.patches(&b, 2.0, 1);
                let m = self.hullform(&[(0.034, 0.0), (0.05, 0.02), (0.06, 0.14), (0.074, 0.34), (0.08, 0.6), (0.072, 0.82), (0.05, 0.92)], 3.0, &Body { nose: (0.05, Mat::Metal), joints: &[0.16, 0.38, 0.54, 0.7, 0.84], chine: 0.55, ..TUBE });
                self.p.mouth(0.001, l * 0.0, l * 0.06, l * 0.035, 0.0, 3.4);
                self.patches(&m, 3.0, 3);
                self.nacelle(s, &[(0.074, 0.5), (0.125, 0.52), (0.135, 0.6), (0.13, 0.84), (0.08, 0.86)], 2.8, &Body { mat: Mat::Second, joints: &[0.3, 0.6], ..TUBE });
                self.p.mouth(s * l * 0.1, l * 0.5, l * 0.05, l * 0.04, 0.0, 3.2);
                self.foil(s, &[(0.02, 0.66), (0.03, 0.66), (0.08, 0.88), (0.075, 0.95), (0.03, 0.9)], 4.0, &two);
                self.foil(-s, &[(0.05, 0.8), (0.18, 0.86), (0.18, 0.93), (0.05, 0.93)], 1.8, &one);
                self.p.cockpit(l * 0.13, l * 0.36, l * 0.084, 4.6, 1);
                self.p.engine(0.0, l * 0.99, l * 0.088, 2.4);
                self.p.engine((s * l * 0.105).round(), l * 0.92, l * 0.058, 2.2);
            }
            // Two booms from two different aircraft, a pod between them.
            1 => {
                let c = self.foil(s, &[(0.0, 0.42), (0.2, 0.44), (0.38 + r, 0.52), (0.39 + r, 0.59), (0.2, 0.62), (0.0, 0.62)], 2.0, &one);
                let d = self.foil(-s, &[(0.0, 0.42), (0.2, 0.43), (0.34, 0.4), (0.36, 0.46), (0.2, 0.63), (0.0, 0.62)], 2.0, &two);
                self.under(&c, 2.0, &[0.68, 0.82], 0.17);
                self.p.missiles((-s * l * 0.27).round(), l * 0.49, 2, 5);
                self.nacelle(s, &[(0.12, 0.26), (0.15, 0.18), (0.18, 0.24), (0.195, 0.4), (0.185, 0.7), (0.17, 0.96), (0.135, 0.96), (0.12, 0.7)], 3.0, &Body { mat: Mat::Second, nose: (0.08, Mat::Metal), joints: &[0.25, 0.45, 0.65], ..TUBE });
                self.nacelle(-s, &[(0.115, 0.32), (0.145, 0.28), (0.18, 0.3), (0.19, 0.5), (0.175, 0.74), (0.16, 0.92), (0.13, 0.92), (0.11, 0.7)], 3.0, &Body { joints: &[0.3, 0.55, 0.8], ..TUBE });
                self.p.cannon((s * l * 0.152).round(), l * 0.08, l * 0.22, l * 0.024, 2.8, Mat::Metal);
                self.p.mouth(-s * l * 0.148, l * 0.285, l * 0.05, l * 0.04, 0.0, 3.4);
                let tail = Mask::rect(-(l * 0.16) as i32, (l * 0.86) as i32, (l * 0.16) as i32, (l * 0.93) as i32);
                self.p.block(&tail, 1.8, Mat::Prime, -0.3);
                self.patches(&tail, 1.8, 2);
                self.patches(&c, 2.0, 2);
                self.patches(&d, 2.0, 1);
                let m = self.hullform(&[(0.02, 0.1), (0.05, 0.14), (0.068, 0.26), (0.07, 0.5), (0.05, 0.66), (0.02, 0.72)], 3.2, &Body { nose: (0.1, Mat::Metal), joints: &[0.3, 0.6, 0.8], chine: 0.55, ..TUBE });
                self.patches(&m, 3.2, 1);
                self.p.grille(0.0, l * 0.57, l * 0.05, l * 0.07, 3.6);
                self.p.cockpit(l * 0.18, l * 0.42, l * 0.09, 4.6, 1);
                self.p.engine((s * l * 0.153).round(), l * 1.02, l * 0.06, 2.2);
                self.p.engine((-s * l * 0.146).round(), l * 0.985, l * 0.07, 2.2);
            }
            // A racer: a stolen delta, a prong, too much engine.
            _ => {
                let a = self.foil(s, &[(0.04, 0.34), (0.12, 0.5), (0.3 + r, 0.8), (0.31 + r, 0.88), (0.18, 0.86), (0.04, 0.9)], 2.0, &one);
                self.nacelle(-s, &[(0.15, 0.06), (0.165, 0.04), (0.2, 0.2), (0.25, 0.48), (0.24, 0.66), (0.17, 0.72), (0.14, 0.5)], 2.4, &Body { mat: Mat::Second, joints: &[0.3, 0.55, 0.8], ..TUBE });
                self.p.strut((0.0, l * 0.5), (-s * l * 0.18, l * 0.5), l * 0.06, 1.8);
                self.p.strut((0.0, l * 0.62), (-s * l * 0.18, l * 0.6), l * 0.04, 1.8);
                self.p.gunpod((-s * l * 0.2).round(), l * 0.12, l * 0.56, l * 0.03, 3.0);
                self.under(&a, 2.0, &[0.4, 0.62], 0.2);
                self.patches(&a, 2.0, 3);
                let m = self.hullform(&[(0.008, 0.0), (0.028, 0.1), (0.052, 0.24), (0.072, 0.42), (0.082, 0.6), (0.08, 0.8), (0.055, 0.9)], 3.0, &Body { nose: (0.12, Mat::Accent), joints: &[0.28, 0.46, 0.6, 0.76], chine: 0.5, ..TUBE });
                self.patches(&m, 3.0, 3);
                self.p.fan(0.0, l * 0.56, l * 0.044, 3.6);
                self.foil(s, &[(0.03, 0.66), (0.045, 0.66), (0.1, 0.9), (0.09, 0.97), (0.05, 0.9)], 4.0, &two);
                self.foil(-s, &[(0.03, 0.7), (0.045, 0.7), (0.08, 0.86), (0.075, 0.93), (0.04, 0.88)], 4.0, &one);
                self.p.cockpit(l * 0.17, l * 0.4, l * 0.082, 4.6, 1);
                self.p.engine(-(l * 0.045).round(), l * 0.985, l * 0.086, 2.4);
                self.p.engine((l * 0.05).round(), l * 0.96, l * 0.07, 2.4);
                self.p.pontoon((-s * l * 0.105).round(), l * 0.6, l * 0.94, l * 0.05, 2.7, Mat::Accent);
            }
        }
        self.finish_small((0.16 * s, 0.56));
    }
}
