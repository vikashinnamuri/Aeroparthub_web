import * as THREE from "three";

/** Runtime state shared inside the canvas. */
export const rig = {
  /** True once the battery model is on screen. */
  ready: false,
  /** 0 to 1 over the opening reveal. */
  intro: 0,
  pointer: new THREE.Vector2(0, 0),
  overUi: false,
  hovered: null as string | null,
  /** Objects that callouts and hover can attach to, keyed by part name. */
  parts: new Map<string, THREE.Object3D>(),
};
