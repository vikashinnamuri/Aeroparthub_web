"use client";
import dynamic from "next/dynamic";
import { useEffect, useState } from "react";
import { basePath } from "@/content/site";

const Scene = dynamic(() => import("./Scene"), { ssr: false });

function canRender3D() {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return false;
  try {
    return !!document.createElement("canvas").getContext("webgl2");
  } catch {
    return false;
  }
}

/** Fixed layer behind the story. Falls back to a still image without WebGL or when reduced motion is requested. */
export function SceneLayer() {
  const [mode, setMode] = useState<"pending" | "3d" | "still">("pending");
  const [ready, setReady] = useState(false);
  useEffect(() => setMode(canRender3D() ? "3d" : "still"), []);

  const still = (
    // eslint-disable-next-line @next/next/no-img-element
    <img src={`${basePath}/battery-poster.webp`} alt="AeroPartHub 33,000 mAh solid state battery with blue carrying strap"
      className="absolute left-1/2 top-[4.5rem] h-[44svh] w-auto -translate-x-1/2 object-contain md:left-auto md:right-0 md:top-[12svh] md:h-[80svh] md:translate-x-0" />
  );
  return (
    <>
      <div aria-hidden="true" className="backdrop fixed inset-x-0 top-0 h-lvh" />
      {mode === "3d" && (
        <div className="pointer-events-none fixed inset-x-0 top-0 h-svh" role="img" aria-label="AeroPartHub 33,000 mAh solid state battery in 3D">
          {!ready && <div className="scene-loading absolute left-1/2 top-[14svh] h-[28svh] w-[18svh] -translate-x-1/2 rounded-3xl bg-electric/20 md:left-[68%] md:top-[26svh] md:h-[56svh] md:w-[34svh]" />}
          <Scene onReady={() => setReady(true)} />
        </div>
      )}
      {mode === "still" && <div className="absolute inset-x-0 top-0 h-svh">{still}</div>}
      <noscript><div className="absolute inset-x-0 top-0 h-svh">{still}</div></noscript>
    </>
  );
}
