import { useMemo } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";

const vertexShader = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }`;
const fragmentShader = `
uniform float uTime, uStrength, uGlow; varying vec2 vUv;
void main(){
  float d = fract(vUv.x - uTime * .06);
  float comet = pow(d, 4.);
  float a = mix(.22 + comet, .05 + comet * .16, uGlow) * uStrength;
  vec3 c = mix(vec3(.25,.52,1.), vec3(.03,.36,.92), comet);
  gl_FragColor = vec4(c, a);
}`;

/** Thin orbit that passes in front of and behind the battery. */
export function EnergyTrail({ strength }: { strength: React.RefObject<{ value: number }> }) {
  const { core, glow, coreMat, glowMat } = useMemo(() => {
    const pts = Array.from({ length: 96 }, (_, i) => {
      const a = (i / 96) * Math.PI * 2;
      return new THREE.Vector3(Math.cos(a) * 1.45, 0, Math.sin(a) * 1.25);
    });
    const curve = new THREE.CatmullRomCurve3(pts, true);
    const mat = (g: number) => new THREE.ShaderMaterial({
      vertexShader, fragmentShader, transparent: true, depthWrite: false,
      uniforms: { uTime: { value: 0 }, uStrength: { value: 0 }, uGlow: { value: g } },
    });
    return { core: new THREE.TubeGeometry(curve, 220, 0.006, 6, true), glow: new THREE.TubeGeometry(curve, 220, 0.026, 8, true), coreMat: mat(0), glowMat: mat(1) };
  }, []);
  useFrame(({ clock }) => {
    for (const m of [coreMat, glowMat]) {
      m.uniforms.uTime.value = clock.elapsedTime;
      m.uniforms.uStrength.value = strength.current.value;
    }
  });
  return (
    <group position-y={-0.3} rotation={[0.3, 0, 0.2]}>
      <mesh geometry={glow} material={glowMat} />
      <mesh geometry={core} material={coreMat} />
    </group>
  );
}
