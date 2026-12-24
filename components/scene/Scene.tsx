"use client";
import { Suspense, useEffect, useRef, useState } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { AdaptiveDpr, Environment, Lightformer, PerformanceMonitor } from "@react-three/drei";
import Lenis from "lenis";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import * as THREE from "three";
import { pose } from "@/animation/pose";
import { useStoryTimeline } from "@/animation/useStoryTimeline";
import { Battery, BATTERY_HEIGHT } from "./Battery";
import { EnergyTrail } from "./EnergyTrail";
import { GroundShadow } from "./GroundShadow";

function Rig({ onReady }: { onReady: () => void }) {
  const place = useRef<THREE.Group>(null!);
  const spin = useRef<THREE.Group>(null!);
  const shadow = useRef<THREE.Group>(null!);
  const trail = useRef({ value: 0 });
  const pointer = useRef({ x: 0, y: 0 });
  const entrance = useRef({ value: 0 });
  const viewport = useThree((s) => s.viewport);

  useEffect(() => {
    const tween = gsap.to(entrance.current, { value: 1, duration: 1.4, ease: "power3.out", onStart: onReady });
    const move = (e: PointerEvent) => {
      if (e.pointerType !== "mouse") return;
      pointer.current.x = e.clientX / window.innerWidth - 0.5;
      pointer.current.y = e.clientY / window.innerHeight - 0.5;
    };
    window.addEventListener("pointermove", move, { passive: true });
    return () => {
      tween.kill();
      window.removeEventListener("pointermove", move);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useFrame(({ clock }, delta) => {
    const t = clock.elapsedTime;
    const inn = 1 - entrance.current.value;
    const scale = (pose.size * viewport.height) / BATTERY_HEIGHT;
    const x = (pose.x * viewport.width) / 2 + inn * viewport.width * 0.35;
    const y = (pose.y * viewport.height) / 2;
    const bob = Math.sin(t * 1.1) * 0.045 * pose.float;
    place.current.position.set(x, y + bob * scale, 0);
    place.current.scale.setScalar(scale);
    const k = 1 - Math.exp(-delta * 4);
    const g = spin.current.rotation;
    g.x = THREE.MathUtils.lerp(g.x, pose.rx + pointer.current.y * 0.15, k * 2 > 1 ? 1 : k * 2);
    g.y = THREE.MathUtils.lerp(g.y, pose.ry + Math.sin(t * 0.5) * 0.09 * pose.float + pointer.current.x * 0.35 + inn * 0.9, k * 2 > 1 ? 1 : k * 2);
    g.z = pose.rz;
    shadow.current.position.set(x, y - 1.32 * scale, 0);
    shadow.current.scale.setScalar(scale * (1 - bob * 1.5));
    trail.current.value = pose.trail * entrance.current.value;
  });

  return (
    <>
      <group ref={place}>
        <group ref={spin}><Battery /></group>
        <EnergyTrail strength={trail} />
      </group>
      <group ref={shadow}><GroundShadow /></group>
    </>
  );
}

function Studio() {
  return (
    <Environment resolution={256} frames={1}>
      <color attach="background" args={["#8c8d92"]} />
      <Lightformer form="rect" intensity={3.2} position={[2, 3, 6]} scale={[6, 5, 1]} />
      <Lightformer form="rect" intensity={5} position={[-6, 2, 1]} rotation-y={Math.PI / 2} scale={[2, 7, 1]} />
      <Lightformer form="rect" intensity={4} position={[0, 7, 0]} rotation-x={Math.PI / 2} scale={[7, 3, 1]} />
      <Lightformer form="rect" intensity={2.5} color="#dce7ff" position={[6, 0, -2]} rotation-y={-Math.PI / 2} scale={[3, 6, 1]} />
    </Environment>
  );
}

export default function Scene({ onReady }: { onReady: () => void }) {
  const [active, setActive] = useState(true);
  const [maxDpr, setMaxDpr] = useState(() => (window.innerWidth >= 1024 ? 2 : 1.5));
  useStoryTimeline();

  useEffect(() => {
    const story = document.getElementById("story")!;
    const io = new IntersectionObserver(([e]) => setActive(e.isIntersecting));
    io.observe(story);
    return () => io.disconnect();
  }, []);

  useEffect(() => {
    if (!window.matchMedia("(pointer: fine)").matches) return;
    const lenis = new Lenis({ anchors: true });
    const tick = (time: number) => lenis.raf(time * 1000);
    lenis.on("scroll", ScrollTrigger.update);
    gsap.ticker.add(tick);
    return () => {
      gsap.ticker.remove(tick);
      lenis.destroy();
    };
  }, []);

  return (
    <Canvas
      style={{ pointerEvents: "none" }}
      frameloop={active ? "always" : "never"}
      dpr={[1, maxDpr]}
      camera={{ fov: 26, position: [0, 0, 12], near: 1, far: 40 }}
      gl={{ antialias: true, alpha: true, toneMapping: THREE.NeutralToneMapping }}
    >
      <PerformanceMonitor onDecline={() => setMaxDpr(1)}>
        <Suspense fallback={null}>
          <Studio />
          <directionalLight position={[3, 5, 6]} intensity={1.1} />
          <Rig onReady={onReady} />
        </Suspense>
      </PerformanceMonitor>
      <AdaptiveDpr />
    </Canvas>
  );
}
