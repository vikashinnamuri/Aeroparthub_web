/** Battery placement. x and y are fractions of half the viewport; size is the battery's height as a fraction of the viewport. */
export type Pose = { x: number; y: number; size: number; rx: number; ry: number; rz: number; float: number; trail: number };

export const stages = ["top", "about", "power-systems", "technology", "flight"] as const;
export type StageId = (typeof stages)[number];

export const desktopPoses: Record<StageId, Pose> = {
  top: { x: 0.47, y: -0.08, size: 0.76, rx: 0.06, ry: 0.55, rz: 0, float: 1, trail: 1 },
  about: { x: -0.52, y: -0.06, size: 0.74, rx: 0.1, ry: -0.5, rz: 0, float: 0.5, trail: 0.35 },
  "power-systems": { x: 0, y: -0.22, size: 0.58, rx: 0.22, ry: 0.35, rz: 0, float: 0.3, trail: 0 },
  technology: { x: 0.5, y: -0.06, size: 0.66, rx: 0.42, ry: 0.85, rz: 0, float: 0.1, trail: 0 },
  flight: { x: 0, y: 2.6, size: 0.6, rx: 0.1, ry: 2.4, rz: 0.12, float: 0, trail: 0 },
};

export const mobilePoses: Record<StageId, Pose> = {
  top: { x: 0.08, y: 0.3, size: 0.4, rx: 0.06, ry: 0.5, rz: 0, float: 1, trail: 1 },
  about: { x: -0.05, y: 0.44, size: 0.29, rx: 0.1, ry: -0.5, rz: 0, float: 0.5, trail: 0.35 },
  "power-systems": { x: 0, y: 0.36, size: 0.35, rx: 0.22, ry: 0.35, rz: 0, float: 0.3, trail: 0 },
  technology: { x: 0, y: 0.42, size: 0.29, rx: 0.42, ry: 0.85, rz: 0, float: 0.1, trail: 0 },
  flight: { x: 0, y: 2.4, size: 0.34, rx: 0.1, ry: 2.4, rz: 0.12, float: 0, trail: 0 },
};

/** Single mutable pose shared by the scroll timeline (writes) and the render loop (reads). */
export const pose: Pose = { ...desktopPoses.top };
