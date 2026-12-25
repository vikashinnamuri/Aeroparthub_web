import type { GroupId } from "@/content/hardware";
import { ease, mix } from "./math";

type V = [number, number, number];
export type PartDef = {
  /** Node name in drone.glb; its transform there is the assembled position. */
  name: string;
  group: GroupId;
  /** Offset from assembled position in the exploded view. */
  explode: V;
  /** Progress window in which the part arrives. */
  enter: [number, number];
  /** Progress window in which it moves to its assembled position. */
  join: [number, number];
  /** Approach from above: line up over the mount during `join`, then drop during this window. */
  drop?: [number, number];
  /** For lids: travel only part of the way during `join`, and finish during this window. */
  close?: { keep: number; window: [number, number] };
};

const corners: [string, number, number][] = [["FR", 1, 1], ["FL", -1, 1], ["RL", -1, -1], ["RR", 1, -1]];

const fixed: PartDef[] = [
  { name: "plate_bottom", group: "airframe", explode: [0, -0.55, 0], enter: [0.272, 0.3], join: [0.466, 0.495] },
  { name: "standoffs", group: "airframe", explode: [0, 0.5, 0], enter: [0.29, 0.314], join: [0.5, 0.525] },
  { name: "plate_top", group: "airframe", explode: [0, 1.25, 0], enter: [0.284, 0.31], join: [0.505, 0.535], close: { keep: 0.75, window: [0.705, 0.728] } },
  { name: "battery_tray", group: "airframe", explode: [0, 1.95, 0], enter: [0.296, 0.318], join: [0.52, 0.548], close: { keep: 0.75, window: [0.705, 0.728] } },
  { name: "gear_L", group: "airframe", explode: [-1.0, -0.9, 0], enter: [0.292, 0.318], join: [0.515, 0.548] },
  { name: "gear_R", group: "airframe", explode: [1.0, -0.9, 0], enter: [0.292, 0.318], join: [0.515, 0.548] },
  { name: "pdb", group: "power", explode: [0, -1.35, 0], enter: [0.346, 0.364], join: [0.668, 0.69] },
  { name: "flight_controller", group: "control", explode: [0, 2.6, 0], enter: [0.366, 0.382], join: [0.674, 0.7] },
  { name: "gps", group: "control", explode: [-1.0, 1.35, -0.9], enter: [0.37, 0.386], join: [0.684, 0.71] },
  { name: "rangefinder", group: "control", explode: [0, -1.6, -1.2], enter: [0.374, 0.388], join: [0.69, 0.714] },
  { name: "receiver", group: "control", explode: [1.5, 1.0, 1.0], enter: [0.374, 0.39], join: [0.694, 0.718] },
  { name: "telemetry", group: "imaging", explode: [1.6, 1.35, -0.9], enter: [0.39, 0.408], join: [0.698, 0.722] },
  { name: "camera", group: "imaging", explode: [0, -1.7, 1.7], enter: [0.388, 0.406], join: [0.7, 0.728] },
];

export const partDefs: PartDef[] = [
  ...fixed,
  ...corners.flatMap(([c, sx, sz], i): PartDef[] => {
    const lag = i * 0.005;
    return [
      { name: `arm_${c}`, group: "airframe", explode: [sx * 0.9, 0, sz * 0.9], enter: [0.278 + lag, 0.304 + lag], join: [0.482 + lag, 0.52 + lag] },
      { name: `motor_${c}`, group: "propulsion", explode: [sx * 1.0, 1.15, sz * 1.0], enter: [0.318 + lag / 2, 0.334 + lag / 2], join: [0.552 + lag, 0.59 + lag], drop: [0.6 + lag, 0.63 + lag] },
      { name: `esc_${c}`, group: "propulsion", explode: [sx * 0.55, -1.25, sz * 0.55], enter: [0.326 + lag / 2, 0.34 + lag / 2], join: [0.65 + lag, 0.678 + lag] },
      { name: `prop_${c}`, group: "propulsion", explode: [sx * 1.0, 2.45, sz * 1.0], enter: [0.322 + lag / 2, 0.34 + lag / 2], join: [0.832 + lag, 0.862 + lag / 2], drop: [0.868 + lag / 2, 0.884 + lag / 2] },
    ];
  }),
];

/** Pure function of progress: offset from the assembled position and how far the part has arrived (0 to 1). */
export function partState(def: PartDef, p: number, out: { x: number; y: number; z: number; arrived: number }) {
  const arrived = ease(def.enter[0], def.enter[1], p);
  let j = ease(def.join[0], def.join[1], p);
  if (def.close) j = def.close.keep * j + (1 - def.close.keep) * ease(def.close.window[0], def.close.window[1], p);
  const approach = 1 - arrived; // arrives from further out along its own explode direction
  const [ex, ey, ez] = def.explode;
  const rest = 1 - j + approach * 0.55;
  out.x = ex * rest;
  out.z = ez * rest;
  out.y = ey * rest;
  if (def.drop) {
    const hover = 0.85;
    out.y = mix(ey, hover, j) * (1 - ease(def.drop[0], def.drop[1], p)) + ey * approach * 0.55;
  }
  out.arrived = arrived;
  return out;
}

/** Where the pack sits once fitted (BATTERY_MOUNT_Y in tools/blender/hardware.py). */
const MOUNT_Y = -1.3;

/**
 * The battery: on the bench, lifted above the exploded view, then turned flat, brought down in front of the
 * aircraft and slid into its mount under the frame.
 */
export function batteryState(p: number) {
  const lift = ease(0.27, 0.305, p);
  const turn = ease(0.735, 0.778, p);
  const settle = ease(0.778, 0.816, p);
  return {
    y: mix(mix(0, 3.9, lift), MOUNT_Y, ease(0.746, 0.78, p)),
    z: 3.9 * ease(0.735, 0.764, p) * (1 - settle),
    turn,
    strapFold: ease(0.762, 0.795, p),
    mounted: p > 0.806,
    glow: ease(0.812, 0.828, p) * (1 - ease(0.832, 0.86, p)),
    /** 1 while the battery is the product on display, 0 once it is part of the aircraft. */
    showcase: 1 - ease(0.262, 0.3, p),
  };
}

export const flightState = (p: number) => ({
  spin: ease(0.93, 0.962, p),
  lift: Math.pow(ease(0.958, 1, p), 1.4) * 5.4,
});
