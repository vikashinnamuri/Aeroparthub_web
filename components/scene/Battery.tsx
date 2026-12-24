import { use, useMemo } from "react";
import { RoundedBox } from "@react-three/drei";
import * as THREE from "three";
import { drawBump, drawLabel } from "./labelTexture";

/**
 * PROTOTYPE model of the 33,000 mAh battery, built from a single reference image.
 * Proportions are estimates; replace with a measured GLB, keeping the mesh names.
 */
const W = 1.24, H = 1.86, D = 0.74;
const LABEL = { w: 1.09, h: 1.56 };
export const BATTERY_HEIGHT = 2.5;

let fonts: Promise<unknown> | undefined;
const loadFonts = () => (fonts ??= Promise.allSettled([document.fonts.load('750 100px "Inter Variable"', "AeroPartHub 33000")]));

function roundedShape(w: number, h: number, top: number, bottom: number) {
  const s = new THREE.Shape(), x = w / 2, y = h / 2;
  s.moveTo(-x + bottom, -y);
  s.lineTo(x - bottom, -y); s.quadraticCurveTo(x, -y, x, -y + bottom);
  s.lineTo(x, y - top); s.bezierCurveTo(x, y - top * 0.4, x - top * 0.5, y, x - top * 1.3, y);
  s.lineTo(-x + top * 1.3, y); s.bezierCurveTo(-x + top * 0.5, y, -x, y - top * 0.4, -x, y - top);
  s.lineTo(-x, -y + bottom); s.quadraticCurveTo(-x, -y, -x + bottom, -y);
  return s;
}

function strapGeometry() {
  const path = new THREE.CatmullRomCurve3([
    [-0.5, 0.85], [-0.42, 0.95], [-0.33, 1.2], [-0.17, 1.46], [0.03, 1.55], [0.23, 1.45], [0.38, 1.2], [0.47, 0.98], [0.51, 0.85],
  ].map(([x, y]) => new THREE.Vector3(x, y, 0)));
  const outer: THREE.Vector2[] = [], inner: THREE.Vector2[] = [];
  for (let i = 0; i <= 60; i++) {
    const p = path.getPoint(i / 60), t = path.getTangent(i / 60);
    outer.push(new THREE.Vector2(p.x - t.y * 0.014, p.y + t.x * 0.014));
    inner.push(new THREE.Vector2(p.x + t.y * 0.014, p.y - t.x * 0.014));
  }
  const g = new THREE.ExtrudeGeometry(new THREE.Shape([...outer, ...inner.reverse()]), { depth: 0.27, bevelEnabled: false });
  g.translate(0, 0, -0.135);
  return g;
}

export function Battery() {
  use(loadFonts());

  const { body, strap, label, labelGeo, weave, grain, cable, wire, end, endQuat } = useMemo(() => {
    const bevel = 0.045;
    const body = new THREE.ExtrudeGeometry(roundedShape(W - bevel * 2, H - bevel * 2, 0.18, 0.05), {
      depth: D - bevel * 2, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 6, curveSegments: 20,
    });
    body.translate(0, 0, -(D - bevel * 2) / 2);

    const labelGeo = new THREE.ShapeGeometry(roundedShape(LABEL.w, LABEL.h, 0.025, 0.025), 6);
    const pos = labelGeo.attributes.position, uv = labelGeo.attributes.uv;
    for (let i = 0; i < pos.count; i++) uv.setXY(i, pos.getX(i) / LABEL.w + 0.5, pos.getY(i) / LABEL.h + 0.5);

    const x = -W / 2;
    const curve = (o: number) => new THREE.CatmullRomCurve3([
      new THREE.Vector3(x - 0.12, 0.52, o), new THREE.Vector3(x - 0.16, 0.38, o * 1.4), new THREE.Vector3(x - 0.24, 0.16, o * 1.6), new THREE.Vector3(x - 0.29, -0.08, o * 0.6),
    ]);
    const main = curve(0);
    const weave = drawBump("weave"), grain = drawBump("grain");
    weave.repeat.set(6, 6);
    grain.repeat.set(3, 3);
    return {
      body, strap: strapGeometry(), label: drawLabel(), labelGeo, weave, grain,
      cable: new THREE.TubeGeometry(main, 40, 0.05, 14), wire: new THREE.TubeGeometry(curve(0.062), 40, 0.02, 8),
      end: main.getPoint(1), endQuat: new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, -1, 0), main.getTangent(1).normalize()),
    };
  }, []);

  const rubber = <meshStandardMaterial color="#15171c" roughness={0.55} />;
  return (
    <group name="battery" position-y={-0.25}>
      <mesh name="battery_enclosure" geometry={body}>
        <meshPhysicalMaterial color="#17191e" roughness={0.42} bumpMap={grain} bumpScale={0.25} clearcoat={0.25} clearcoatRoughness={0.45} />
      </mesh>
      <mesh name="battery_label" geometry={labelGeo} position={[0, -0.075, D / 2 + 0.002]}>
        <meshStandardMaterial map={label} roughness={0.5} envMapIntensity={0.7} emissive="#fff" emissiveMap={label} emissiveIntensity={0.24} />
      </mesh>
      <mesh name="battery_strap" geometry={strap}>
        <meshStandardMaterial color="#0a55e0" roughness={0.85} bumpMap={weave} bumpScale={1.5} />
      </mesh>
      <RoundedBox name="battery_pad" args={[0.66, 0.12, 0.4]} radius={0.05} position={[0, H / 2 + 0.02, 0]}>
        <meshStandardMaterial color="#0d0e11" roughness={1} bumpMap={grain} bumpScale={3} />
      </RoundedBox>

      <group name="battery_cable">
        <mesh position={[-W / 2 - 0.1, 0.55, 0]}><cylinderGeometry args={[0.13, 0.12, 0.075, 32]} />{rubber}</mesh>
        <mesh position={[-W / 2 - 0.02, 0.55, 0]}><boxGeometry args={[0.12, 0.075, 0.2]} />{rubber}</mesh>
        <mesh geometry={cable}>{rubber}</mesh>
        <mesh geometry={wire}><meshStandardMaterial color="#d81420" roughness={0.4} /></mesh>
        <group name="battery_connector" position={end} quaternion={endQuat}>
          <mesh position-y={-0.06}><cylinderGeometry args={[0.066, 0.074, 0.18, 24]} />{rubber}</mesh>
          {[0, 1, 2, 3, 4].map((i) => (
            <mesh key={i} position-y={-0.17 - i * 0.034}><cylinderGeometry args={[0.079 + i * 0.003, 0.081 + i * 0.003, 0.021, 24]} />{rubber}</mesh>
          ))}
          <mesh position-y={-0.25}><cylinderGeometry args={[0.068, 0.072, 0.22, 24]} />{rubber}</mesh>
          <mesh position-y={-0.355}><cylinderGeometry args={[0.1, 0.098, 0.05, 28]} />{rubber}</mesh>
          <mesh position-y={-0.415}><cylinderGeometry args={[0.094, 0.094, 0.075, 28]} /><meshStandardMaterial color="#ffa400" roughness={0.4} /></mesh>
          <mesh position-y={-0.55}><cylinderGeometry args={[0.1, 0.095, 0.2, 28]} />{rubber}</mesh>
        </group>
      </group>
    </group>
  );
}
