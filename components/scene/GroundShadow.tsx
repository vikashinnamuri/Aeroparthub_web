import { useMemo } from "react";
import * as THREE from "three";

export function GroundShadow() {
  const map = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = c.height = 128;
    const g = c.getContext("2d")!;
    const grad = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    grad.addColorStop(0, "rgba(16,34,84,.55)");
    grad.addColorStop(0.45, "rgba(16,34,84,.22)");
    grad.addColorStop(1, "rgba(16,34,84,0)");
    g.fillStyle = grad;
    g.fillRect(0, 0, 128, 128);
    return new THREE.CanvasTexture(c);
  }, []);
  return (
    <mesh scale={[2.5, 0.34, 1]} position-z={-1} renderOrder={-1}>
      <planeGeometry />
      <meshBasicMaterial map={map} transparent depthWrite={false} toneMapped={false} />
    </mesh>
  );
}
