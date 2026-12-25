"use client";
import { Suspense, useEffect, useState } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { AdaptiveDpr, Environment, Lightformer, PerformanceMonitor, useProgress } from "@react-three/drei";
import * as THREE from "three";
import { story } from "@/animation/store";
import { asset } from "@/content/site";
import { Aircraft } from "./Aircraft";
import { Callouts } from "./Callouts";
import { Director } from "./Director";
import { Effects } from "./Effects";
import { rig } from "./rig";

/** Damps progress once per frame, before anything reads it. */
function Clock() {
  useFrame((_, delta) => {
    const dt = Math.min(delta, 0.05);
    story.p += (story.target - story.p) * (1 - Math.exp(-dt * 7));
    if (Math.abs(story.target - story.p) < 0.00005) story.p = story.target;
    if (rig.ready) rig.intro = Math.min(1, rig.intro + dt / 1.8);
  }, -1);
  return null;
}

/** A photographed studio (Poly Haven, CC0) for believable reflections, with softboxes and rim strips added. */
function Studio() {
  return (
    <>
      <Environment files={asset("/env/studio.exr")} resolution={256} frames={1} environmentIntensity={0.62}>
        <Lightformer form="rect" intensity={1.2} position={[3, 4, 6]} scale={[6, 5, 1]} />
        <Lightformer form="rect" intensity={2.6} position={[-6, 2, 1]} rotation-y={Math.PI / 2} scale={[1.2, 8, 1]} />
        <Lightformer form="rect" intensity={1.8} position={[0, 8, 0]} rotation-x={Math.PI / 2} scale={[8, 4, 1]} />
        <Lightformer form="rect" intensity={1.6} color="#cfe0ff" position={[6, 0, -2]} rotation-y={-Math.PI / 2} scale={[1.6, 7, 1]} />
        <Lightformer form="rect" intensity={2.4} color="#7fa8ff" position={[0, 2, -7]} scale={[8, 1.5, 1]} />
      </Environment>
      <directionalLight position={[4, 7, 6]} intensity={0.9} />
      <directionalLight position={[-6, 3, -4]} intensity={0.9} color="#9cbcff" />
    </>
  );
}

/** Reports real asset-loading progress to the loader, which lives in the server-rendered page. */
function Progress() {
  const progress = useProgress((s) => s.progress);
  useEffect(() => {
    const bar = document.getElementById("loader-bar");
    if (bar) bar.style.transform = `scaleX(${Math.max(0.08, progress / 100)})`;
  }, [progress]);
  return null;
}

export default function Scene() {
  const [active, setActive] = useState(true);
  const [maxDpr, setMaxDpr] = useState(() => (window.innerWidth >= 1024 ? 2 : 1.5));

  useEffect(() => {
    const target = document.getElementById("story")!;
    const io = new IntersectionObserver(([e]) => setActive(e.isIntersecting));
    io.observe(target);
    const move = (e: PointerEvent) => {
      if (e.pointerType !== "mouse") return;
      rig.pointer.set((e.clientX / window.innerWidth) * 2 - 1, -(e.clientY / window.innerHeight) * 2 + 1);
      rig.overUi = !!(e.target as HTMLElement).closest?.("a,button,input,select,textarea,header");
    };
    window.addEventListener("pointermove", move, { passive: true });
    return () => {
      io.disconnect();
      window.removeEventListener("pointermove", move);
    };
  }, []);

  return (
    <>
      <Progress />
      <Canvas
        style={{ pointerEvents: "none" }}
        frameloop={active ? "always" : "never"}
        dpr={[1, maxDpr]}
        camera={{ fov: 24, position: [0, 0, 14], near: 0.5, far: 400 }}
        gl={{ antialias: true, alpha: true, toneMapping: THREE.NeutralToneMapping, powerPreference: "high-performance" }}
        onCreated={({ gl, scene, camera }) => {
          // inspection handle for the browser checks in tools/qa; only present under automation
          if (navigator.webdriver) Object.assign(window, { __scene: { gl, scene, camera, story, rig } });
          gl.domElement.addEventListener("webglcontextlost", () => window.dispatchEvent(new Event("scene-failed")));
        }}
      >
        <PerformanceMonitor onDecline={() => setMaxDpr(1)}>
          <Clock />
          <Suspense fallback={null}>
            <Studio />
          </Suspense>
          <Director />
          <Suspense fallback={null}>
            <Aircraft />
          </Suspense>
          <Effects />
          <Callouts />
        </PerformanceMonitor>
        <AdaptiveDpr />
      </Canvas>
    </>
  );
}
