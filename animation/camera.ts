import { ease, mix } from "./math";
import type { StageId } from "./store";

/**
 * Camera keyframes: what to frame (target, half-width rw, half-height rh), from where (azimuth and elevation in
 * degrees) and which section's screen box it belongs in.
 */
type Key = { p: number; s: StageId; t: [number, number, number]; rw: number; rh: number; az: number; el: number };

export const cameraKeys: Key[] = [
  { p: 0.0, s: "top", t: [-0.16, 0.3, 0], rw: 1.02, rh: 1.4, az: 27, el: 6 },
  { p: 0.035, s: "top", t: [-0.16, 0.3, 0], rw: 1.02, rh: 1.4, az: 27, el: 6 },
  { p: 0.1, s: "about", t: [-0.16, 0.3, 0], rw: 1.02, rh: 1.4, az: -30, el: 9 },
  { p: 0.17, s: "about", t: [-0.16, 0.3, 0], rw: 1.02, rh: 1.4, az: -18, el: 9 },
  { p: 0.2, s: "power-systems", t: [-0.12, 0.3, 0], rw: 0.98, rh: 1.34, az: 24, el: 8 },
  { p: 0.265, s: "power-systems", t: [-0.24, 0.28, 0], rw: 0.94, rh: 1.3, az: -8, el: 13 },
  { p: 0.305, s: "ecosystem", t: [0, 0.2, 0], rw: 6.6, rh: 5.4, az: 14, el: 19 },
  { p: 0.44, s: "ecosystem", t: [0, 0.2, 0], rw: 6.6, rh: 5.4, az: 30, el: 21 },
  { p: 0.47, s: "technology", t: [0, 0.1, 0], rw: 6.2, rh: 5.2, az: 36, el: 26 },
  { p: 0.55, s: "technology", t: [0, 0.1, 0], rw: 5.8, rh: 4.8, az: 34, el: 27 },
  { p: 0.645, s: "technology", t: [0, 0.0, 0], rw: 5.8, rh: 4.6, az: 56, el: 22 },
  { p: 0.69, s: "technology", t: [0, 0.0, 0], rw: 4.8, rh: 4.0, az: 40, el: 31 },
  { p: 0.745, s: "technology", t: [0, 0.2, 1.2], rw: 4.6, rh: 3.9, az: 40, el: 20 },
  { p: 0.82, s: "technology", t: [0, -0.9, 0], rw: 4.4, rh: 3.0, az: 50, el: 14 },
  { p: 0.865, s: "technology", t: [0, -0.7, 0], rw: 5.8, rh: 3.5, az: 30, el: 24 },
  { p: 0.915, s: "technology", t: [0, -1.15, 0], rw: 5.6, rh: 3.3, az: 36, el: 17 },
  { p: 0.945, s: "flight", t: [0, -1.25, 0], rw: 5.6, rh: 3.3, az: 8, el: 10 },
  { p: 0.975, s: "flight", t: [0, -1.25, 0], rw: 5.9, rh: 3.4, az: -34, el: 8 },
  { p: 1.0, s: "flight", t: [0, -1.1, 0], rw: 6.2, rh: 3.6, az: -52, el: 4 },
];

export function sampleCamera(p: number) {
  let i = cameraKeys.findIndex((k) => k.p >= p);
  if (i < 0) i = cameraKeys.length - 1;
  const b = cameraKeys[i];
  const a = cameraKeys[Math.max(0, i - 1)];
  const t = a === b ? 1 : ease(a.p, b.p, p);
  return {
    a,
    b,
    t,
    x: mix(a.t[0], b.t[0], t),
    y: mix(a.t[1], b.t[1], t),
    z: mix(a.t[2], b.t[2], t),
    rw: mix(a.rw, b.rw, t),
    rh: mix(a.rh, b.rh, t),
    az: mix(a.az, b.az, t),
    el: mix(a.el, b.el, t),
  };
}
