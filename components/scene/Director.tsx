import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import { sampleCamera } from "@/animation/camera";
import { mix } from "@/animation/math";
import { flightState } from "@/animation/parts";
import { story } from "@/animation/store";
import { rig } from "./rig";

const target = new THREE.Vector3();
const smooth = new THREE.Vector2();

/** The only code that moves the camera. */
export function Director() {
  useFrame(({ camera, size }, delta) => {
    const cam = camera as THREE.PerspectiveCamera;
    const k = sampleCamera(story.p);
    const a = story.boxes[k.a.s];
    const b = story.boxes[k.b.s];
    const box = { cx: mix(a.cx, b.cx, k.t), cy: mix(a.cy, b.cy, k.t), w: mix(a.w, b.w, k.t), h: mix(a.h, b.h, k.t) };

    const tan = Math.tan(THREE.MathUtils.degToRad(cam.fov) / 2);
    const aspect = size.width / size.height;
    const intro = 1 - Math.pow(1 - rig.intro, 3);
    // far enough that the subject fits its box in both directions, on any screen shape
    const distance = Math.max(k.rw / (tan * aspect * box.w), k.rh / (tan * box.h)) * (1 + 0.24 * (1 - intro));

    smooth.lerp(rig.pointer, 1 - Math.exp(-delta * 3));
    const az = THREE.MathUtils.degToRad(k.az + smooth.x * 4);
    const el = THREE.MathUtils.degToRad(k.el - smooth.y * 2);
    target.set(k.x, k.y + flightState(story.p).lift * 0.72, k.z);
    cam.position.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)).multiplyScalar(distance).add(target);
    cam.lookAt(target);
    // shift the lens rather than the camera, so moving the subject across the screen does not distort it
    cam.setViewOffset(size.width, size.height, (0.5 - box.cx) * size.width, (0.5 - box.cy) * size.height, size.width, size.height);
  });
  return null;
}
