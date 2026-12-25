import { useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import { ease, mix } from "@/animation/math";
import { batteryState, flightState } from "@/animation/parts";
import { story } from "@/animation/store";
import { asset } from "@/content/site";
import { rig } from "./rig";

const vertexShader = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }`;
const fragmentShader = `
uniform float uTime, uStrength, uGlow; varying vec2 vUv;
void main(){
  float comet = pow(fract(vUv.x - uTime * .06), 4.);
  float a = mix(.2 + comet, .04 + comet * .16, uGlow) * uStrength;
  gl_FragColor = vec4(mix(vec3(.25,.52,1.), vec3(.03,.36,.92), comet), a);
}`;

function useTrail() {
  return useMemo(() => {
    const curve = new THREE.CatmullRomCurve3(
      Array.from({ length: 64 }, (_, i) => {
        const a = (i / 64) * Math.PI * 2;
        return new THREE.Vector3(Math.cos(a) * 1.55, 0, Math.sin(a) * 1.25);
      }),
      true,
    );
    const material = (glow: number) =>
      new THREE.ShaderMaterial({ vertexShader, fragmentShader, transparent: true, depthWrite: false, uniforms: { uTime: { value: 0 }, uStrength: { value: 0 }, uGlow: { value: glow } } });
    return {
      core: new THREE.TubeGeometry(curve, 180, 0.006, 6, true),
      halo: new THREE.TubeGeometry(curve, 180, 0.028, 8, true),
      coreMat: material(0),
      haloMat: material(1),
    };
  }, []);
}

function shadowTexture() {
  const c = document.createElement("canvas");
  c.width = c.height = 128;
  const g = c.getContext("2d")!;
  const grad = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  grad.addColorStop(0, "rgba(14,30,74,.5)");
  grad.addColorStop(0.45, "rgba(14,30,74,.2)");
  grad.addColorStop(1, "rgba(14,30,74,0)");
  g.fillStyle = grad;
  g.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c);
}

/** Orbit trail around the battery, and the soft shadows that ground it and the aircraft. */
export function Effects() {
  const trail = useTrail();
  const texture = useMemo(shadowTexture, []);
  // the finished aircraft's own contact shadow, computed offline by tools/blender/bake_shadow.py
  const baked = useMemo(() => {
    const t = new THREE.TextureLoader().load(asset("/renders/ground-shadow.webp"));
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, []);
  const contact = useRef<THREE.Mesh>(null!);
  const orbit = useRef<THREE.Group>(null!);
  const bench = useRef<THREE.Mesh>(null!);
  const ground = useRef<THREE.Mesh>(null!);

  useFrame(({ clock }) => {
    const p = story.p;
    const { showcase } = batteryState(p);
    const strength = showcase * mix(1, 0.3, ease(0.04, 0.1, p)) * (1 - ease(0.18, 0.21, p)) * rig.intro;
    for (const m of [trail.coreMat, trail.haloMat]) {
      m.uniforms.uTime.value = clock.elapsedTime;
      m.uniforms.uStrength.value = strength;
    }
    orbit.current.visible = strength > 0.01;

    (bench.current.material as THREE.MeshBasicMaterial).opacity = showcase * rig.intro;
    bench.current.visible = showcase > 0.01;

    const { lift } = flightState(p);
    const built = ease(0.47, 0.56, p);
    const height = Math.max(0.15, 1 - lift / 6.5);
    const complete = ease(0.84, 0.9, p); // soft stand-in shadow while parts move, the real one once built
    for (const [mesh, amount] of [[ground.current, built * (1 - complete)], [contact.current, complete]] as const) {
      (mesh.material as THREE.MeshBasicMaterial).opacity = amount * height;
      mesh.visible = amount > 0.01;
      mesh.scale.setScalar(1 + lift * 0.09);
    }
  });

  return (
    <>
      <group ref={orbit} position={[0, -0.3, 0]} rotation={[0.3, 0, 0.2]}>
        <mesh geometry={trail.halo} material={trail.haloMat} />
        <mesh geometry={trail.core} material={trail.coreMat} />
      </group>
      <mesh ref={bench} position={[0, -0.95, 0]} rotation-x={-Math.PI / 2} renderOrder={-1}>
        <planeGeometry args={[3.6, 2.6]} />
        <meshBasicMaterial map={texture} transparent depthWrite={false} toneMapped={false} />
      </mesh>
      <mesh ref={ground} position={[0, -3.87, 0]} rotation-x={-Math.PI / 2} renderOrder={-1}>
        <planeGeometry args={[11, 11]} />
        <meshBasicMaterial map={texture} transparent depthWrite={false} toneMapped={false} opacity={0} />
      </mesh>
      <mesh ref={contact} position={[0, -3.865, 0]} rotation-x={-Math.PI / 2} renderOrder={-1}>
        <planeGeometry args={[11, 11]} />
        <meshBasicMaterial map={baked} transparent depthWrite={false} toneMapped={false} opacity={0} />
      </mesh>
    </>
  );
}
