import type { GroupId } from "./hardware";

export type Callout = {
  id: string;
  /** "battery" or a node name in drone.glb. */
  part: string;
  /** Point on the part, relative to its pivot. */
  at: [number, number, number];
  title: string;
  text?: string;
  /** Label position relative to the anchor, in pixels. */
  dx: number;
  dy: number;
  /** Progress window, or the ecosystem group whose highlight shows it. */
  range?: [number, number];
  group?: GroupId;
  /** Also shown on phones. */
  phone?: boolean;
};

export const callouts: Callout[] = [
  { id: "capacity", part: "battery", at: [0.45, 0.02, 0.39], title: "33,000 mAh", text: "Capacity, as labelled", dx: 120, dy: 20, range: [0.19, 0.272], phone: true },
  { id: "chemistry", part: "battery", at: [0.36, 0.45, 0.39], title: "Solid state", text: "Cell chemistry", dx: 130, dy: -80, range: [0.205, 0.272] },
  { id: "connector", part: "battery", at: [-0.9, -0.55, 0.06], title: "Power connector", text: "Keyed plug on a sleeved lead", dx: -175, dy: 70, range: [0.228, 0.272] },
  { id: "strap", part: "battery", at: [-0.33, 1.2, 0.12], title: "Carry strap", text: "Woven webbing", dx: -160, dy: -40, range: [0.215, 0.272] },

  { id: "g-chassis", part: "plate_top", at: [0.9, 0, 0.5], title: "Central chassis", dx: 130, dy: -30, group: "airframe", phone: true },
  { id: "g-arm", part: "arm_FL", at: [-0.6, 0.15, 0.6], title: "Frame arm", dx: -110, dy: -55, group: "airframe" },
  { id: "g-gear", part: "gear_R", at: [0.34, -1.5, 1.3], title: "Landing structure", dx: 70, dy: 45, group: "airframe" },
  { id: "g-motor", part: "motor_FR", at: [0.45, 0.35, 0], title: "Brushless motor", dx: 80, dy: -40, group: "propulsion", phone: true },
  { id: "g-prop", part: "prop_FL", at: [-0.6, 0.05, 0.6], title: "Propeller", dx: -90, dy: -50, group: "propulsion" },
  { id: "g-esc", part: "esc_RR", at: [0.2, 0, 0.1], title: "Speed controller", dx: 90, dy: 50, group: "propulsion" },
  { id: "g-battery", part: "battery", at: [0.5, 0.1, 0.39], title: "Battery", text: "33,000 mAh", dx: 130, dy: -10, group: "power", phone: true },
  { id: "g-pdb", part: "pdb", at: [0.55, 0, 0.3], title: "Power distribution", dx: 140, dy: 30, group: "power" },
  { id: "g-fc", part: "flight_controller", at: [0.3, 0.1, 0.3], title: "Flight controller", dx: 140, dy: -20, group: "control", phone: true },
  { id: "g-gps", part: "gps", at: [-0.3, 1.25, 0], title: "GPS module", dx: -120, dy: -35, group: "control" },
  { id: "g-rx", part: "receiver", at: [0.2, 0.1, 0.1], title: "Receiver", dx: 80, dy: 35, group: "control" },
  { id: "g-camera", part: "camera", at: [0.3, -0.45, 0.35], title: "Camera gimbal", dx: 120, dy: 20, group: "imaging", phone: true },
  { id: "g-radio", part: "telemetry", at: [0.2, 0.3, 0], title: "Telemetry radio", dx: 80, dy: -55, group: "imaging" },

  { id: "a-motor", part: "motor_FR", at: [0.45, 0.45, 0], title: "Propulsion", text: "Motors turn power into thrust", dx: 110, dy: -130, range: [0.575, 0.645] },
  { id: "a-fc", part: "flight_controller", at: [0.2, 0.15, 0.2], title: "Control", text: "Electronics keep it stable and aware", dx: 130, dy: -110, range: [0.655, 0.702] },
  { id: "a-battery", part: "battery", at: [0.55, 0.3, 0], title: "Power", text: "The battery supplies every system", dx: 140, dy: -70, range: [0.744, 0.832] },
];
