import { Suspense, useEffect, useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import { useGLTF } from "@react-three/drei";
import * as THREE from "three";
import { batteryState, flightState, partDefs, partState, type PartDef } from "@/animation/parts";
import { groupSlots } from "@/animation/useStoryScroll";
import { story } from "@/animation/store";
import { ecosystem, type GroupId } from "@/content/hardware";
import { asset } from "@/content/site";
import { rig } from "./rig";

const BATTERY_URL = asset("/models/battery.glb");
const DRONE_URL = asset("/models/drone.glb");
useGLTF.preload(BATTERY_URL, false);

const GHOST = new THREE.Color("#c9d6f2");

type Surface = { m: THREE.MeshStandardMaterial; color: THREE.Color; emissive: THREE.Color; glow: number; metal: number };

/** Gives a part its own materials, so it can be faded back without affecting its siblings. */
function ownSurfaces(root: THREE.Object3D): Surface[] {
  const copies = new Map<THREE.Material, THREE.MeshStandardMaterial>();
  const out: Surface[] = [];
  root.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh) return;
    const source = mesh.material as THREE.MeshStandardMaterial;
    let m = copies.get(source);
    if (!m) {
      m = source.clone();
      if (m.map) m.map.anisotropy = 8;
      copies.set(source, m);
      out.push({ m, color: m.color.clone(), emissive: m.emissive.clone(), glow: m.emissiveIntensity, metal: m.metalness });
    }
    mesh.material = m;
  });
  return out;
}

function setDim(surfaces: Surface[], d: number) {
  for (const s of surfaces) {
    s.m.color.copy(s.color).lerp(GHOST, d * 0.8);
    s.m.emissive.copy(s.emissive).lerp(GHOST, d);
    s.m.emissiveIntensity = s.glow + (0.3 - s.glow) * d;
    s.m.metalness = s.metal * (1 - d);
  }
}

const activeGroup = (p: number): GroupId | null => {
  const i = groupSlots.findIndex(([a, b]) => p >= a - 0.004 && p < b - 0.004);
  return i < 0 ? null : ecosystem[i].id;
};

/** Which parts can be hovered right now: the exploded view and the finished aircraft. */
const hoverable = (p: number) => (p > 0.3 && p < 0.45) || (p > 0.89 && p < 0.925);
const hitBox = new THREE.Box3();
const hitPoint = new THREE.Vector3();
const raycaster = new THREE.Raycaster();

function Battery() {
  const { scene } = useGLTF(BATTERY_URL, false);
  const group = useRef<THREE.Group>(null!);
  const bits = useMemo(() => {
    const root = scene.getObjectByName("battery")!;
    const strap = scene.getObjectByName("batt_strap")!;
    return {
      root,
      strap,
      show: scene.getObjectByName("batt_lead_show")!,
      mount: scene.getObjectByName("batt_lead_mount")!,
      surfaces: ownSurfaces(root),
    };
  }, [scene]);
  const dim = useRef(0);
  const sway = useRef(new THREE.Vector2());

  useEffect(() => {
    rig.parts.set("battery", group.current);
    rig.ready = true;
    document.documentElement.classList.add("loaded");
    return () => {
      rig.parts.delete("battery");
    };
  }, []);

  useFrame(({ clock }, delta) => {
    const p = story.p;
    const s = batteryState(p);
    const t = clock.elapsedTime;
    const intro = 1 - Math.pow(1 - rig.intro, 3);
    const float = s.showcase;
    sway.current.lerp(rig.pointer, 1 - Math.exp(-delta * 4));
    const g = group.current;
    g.position.set(0, s.y + Math.sin(t * 1.1) * 0.045 * float - (1 - intro) * 0.35, s.z);
    g.rotation.x = (-Math.PI / 2) * s.turn - sway.current.y * 0.08 * float;
    g.rotation.y = (Math.sin(t * 0.5) * 0.07 + sway.current.x * 0.18) * float - (1 - intro) * 1.1;
    bits.strap.scale.y = 1 - 0.84 * s.strapFold;
    bits.show.visible = !s.mounted;
    bits.mount.visible = s.mounted;

    const active = activeGroup(p);
    const want = rig.hovered ? (rig.hovered === "battery" ? 0 : 0.6) : active && active !== "power" ? 1 : 0;
    const next = THREE.MathUtils.damp(dim.current, want, 8, delta);
    if (Math.abs(next - dim.current) > 0.001) setDim(bits.surfaces, (dim.current = next));
  });

  return (
    <group ref={group}>
      <primitive object={bits.root} />
    </group>
  );
}

type Live = { def: PartDef; object: THREE.Object3D; home: THREE.Vector3; surfaces: Surface[]; dim: number };

function discTexture() {
  const c = document.createElement("canvas");
  c.width = c.height = 256;
  const g = c.getContext("2d")!;
  const grad = g.createRadialGradient(128, 128, 20, 128, 128, 128);
  grad.addColorStop(0, "rgba(40,60,110,0)");
  grad.addColorStop(0.35, "rgba(40,60,110,.35)");
  grad.addColorStop(0.86, "rgba(40,60,110,.22)");
  grad.addColorStop(0.9, "rgba(244,119,33,.6)");
  grad.addColorStop(0.99, "rgba(244,119,33,0)");
  g.fillStyle = grad;
  g.fillRect(0, 0, 256, 256);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function Drone() {
  const { scene } = useGLTF(DRONE_URL, false);
  const { live, rotors } = useMemo(() => {
    const live: Live[] = partDefs.map((def) => {
      const object = scene.getObjectByName(def.name)!;
      return { def, object, home: object.position.clone(), surfaces: ownSurfaces(object), dim: 0 };
    });
    const rotors = ["FR", "FL", "RL", "RR"].map((c, i) => ({
      prop: scene.getObjectByName(`prop_${c}`)!,
      bell: scene.getObjectByName(`bell_${c}`)!,
      home: scene.getObjectByName(`prop_${c}`)!.position.clone(),
      direction: i % 2 ? -1 : 1,
      angle: 0,
    }));
    return { live, rotors };
  }, [scene]);
  const disc = useMemo(discTexture, []);
  const discs = useRef<(THREE.Mesh | null)[]>([]);
  const state = useRef({ x: 0, y: 0, z: 0, arrived: 0 });

  useEffect(() => {
    for (const l of live) rig.parts.set(l.def.name, l.object);
    return () => {
      for (const l of live) rig.parts.delete(l.def.name);
    };
  }, [live]);

  useFrame(({ camera }, delta) => {
    const p = story.p;
    const active = activeGroup(p);

    // hover picking against each part's bounds
    rig.hovered = null;
    if (hoverable(p) && !rig.overUi && !story.mobile && (rig.pointer.x || rig.pointer.y)) {
      raycaster.setFromCamera(rig.pointer, camera);
      let best = Infinity;
      for (const [name, object] of rig.parts) {
        if (!object.visible) continue;
        hitBox.setFromObject(object);
        if (raycaster.ray.intersectBox(hitBox, hitPoint)) {
          const d = hitPoint.distanceTo(camera.position);
          if (d < best) {
            best = d;
            rig.hovered = name;
          }
        }
      }
    }

    for (const l of live) {
      const s = partState(l.def, p, state.current);
      const o = l.object;
      o.visible = s.arrived > 0.001;
      if (!o.visible) continue;
      o.position.set(l.home.x + s.x, l.home.y + s.y, l.home.z + s.z);
      o.scale.setScalar(0.35 + 0.65 * s.arrived);
      const want = rig.hovered ? (rig.hovered === l.def.name ? 0 : 0.6) : active && active !== l.def.group ? 1 : 0;
      const next = THREE.MathUtils.damp(l.dim, want, 8, delta);
      if (Math.abs(next - l.dim) > 0.001) setDim(l.surfaces, (l.dim = next));
    }

    const spin = flightState(p).spin;
    rotors.forEach((r, i) => {
      if (spin > 0) r.angle = (r.angle + delta * spin * 38 * r.direction) % (Math.PI * 2);
      else r.angle = THREE.MathUtils.damp(r.angle, 0, 10, delta);
      r.prop.rotation.y = r.angle;
      r.bell.rotation.y = r.angle;
      const d = discs.current[i];
      if (d) {
        d.visible = spin > 0.02;
        (d.material as THREE.MeshBasicMaterial).opacity = spin * 0.55;
      }
    });
  });

  return (
    <>
      <primitive object={scene} />
      {rotors.map((r, i) => (
        <mesh key={i} ref={(m) => void (discs.current[i] = m)} position={[r.home.x, r.home.y + 0.02, r.home.z]} rotation-x={-Math.PI / 2} visible={false}>
          <circleGeometry args={[2.7, 64]} />
          <meshBasicMaterial map={disc} transparent depthWrite={false} opacity={0} side={THREE.DoubleSide} toneMapped={false} />
        </mesh>
      ))}
    </>
  );
}

/** One persistent set of hardware for the whole story. The battery loads first; the rest follows. */
export function Aircraft() {
  const group = useRef<THREE.Group>(null!);
  const glow = useRef<THREE.PointLight>(null!);
  useFrame(() => {
    const p = story.p;
    const { lift } = flightState(p);
    group.current.position.y = lift;
    group.current.rotation.set(lift * 0.014, 0, lift * -0.01);
    glow.current.intensity = batteryState(p).glow * 40;
  });
  return (
    <group ref={group}>
      <Battery />
      <Suspense fallback={null}>
        <Drone />
      </Suspense>
      <pointLight ref={glow} position={[0, -0.6, 0.9]} color="#3f8dff" distance={8} intensity={0} />
    </group>
  );
}
