"use client";
import dynamic from "next/dynamic";
import { Component, useEffect, useState, type ReactNode } from "react";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { useStoryScroll } from "@/animation/useStoryScroll";
import { callouts } from "@/content/callouts";

const Scene = dynamic(() => import("./Scene"), { ssr: false });

/** Switches the page to still images: the same story, without real-time 3D. */
function goStill() {
  document.documentElement.classList.add("still", "loaded");
  requestAnimationFrame(() => ScrollTrigger.refresh());
}

class Guard extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  componentDidCatch() {
    goStill();
  }
  render() {
    return this.state.failed ? null : this.props.children;
  }
}

function Story3D() {
  useStoryScroll();
  return (
    <>
      <div className="scene-only pointer-events-none fixed inset-x-0 top-0 h-svh" role="img" aria-label="3D view: the AeroPartHub battery, then the components of a drone assembling around it as you scroll">
        <Scene />
      </div>
      <div className="callouts scene-only" aria-hidden="true">
        <svg className="absolute inset-0 size-full">
          {callouts.map((c) => (
            <g key={c.id} data-line={c.id}>
              <line />
              <circle r="4" />
            </g>
          ))}
        </svg>
        {callouts.map((c) => (
          <div key={c.id} data-label={c.id} className="callout">
            <strong>{c.title}</strong>
            {c.text && <span>{c.text}</span>}
          </div>
        ))}
      </div>
    </>
  );
}

export function SceneLayer() {
  const [on, setOn] = useState(false);
  useEffect(() => {
    // the inline script in the layout has already chosen still mode where 3D is unsuitable
    if (document.documentElement.classList.contains("still")) return;
    setOn(true);
    const fail = () => {
      setOn(false);
      goStill();
    };
    window.addEventListener("scene-failed", fail);
    return () => window.removeEventListener("scene-failed", fail);
  }, []);
  return (
    <>
      <div aria-hidden="true" className="backdrop fixed inset-x-0 top-0 h-lvh" />
      {on && (
        <Guard>
          <Story3D />
        </Guard>
      )}
    </>
  );
}
