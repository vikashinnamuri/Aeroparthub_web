"use client";
import { useEffect } from "react";
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { assemblyStages, ecosystem } from "@/content/hardware";
import { clamp01 } from "./math";
import { desktopBoxes, stageIds, stageRanges, story, type StageId } from "./store";

const HEADER = 72;
/** Progress spans during which each ecosystem group is the subject. */
export const groupSlots: [number, number][] = ecosystem.map((_, i) => [0.302 + i * 0.022, 0.302 + (i + 1) * 0.022]);

type Stage = { el: HTMLElement; copy: HTMLElement; id: StageId; top: number; hold: number; reveals: HTMLElement[] };

/** Turns scroll position into master progress (reversible by construction) and keeps the HTML in step with it. */
export function useStoryScroll() {
  useEffect(() => {
    gsap.registerPlugin(ScrollTrigger);
    const root = document.getElementById("story");
    if (!root) return;
    let stages: Stage[] = [];
    let points: [number, number][] = [];
    let view = window.innerHeight;
    const groupsEl = root.querySelector<HTMLElement>("[data-groups]");
    const stepsEl = root.querySelector<HTMLElement>("[data-steps]");
    const bar = document.getElementById("progress");

    const measure = () => {
      view = window.innerHeight;
      const base = root.getBoundingClientRect().top + window.scrollY;
      stages = stageIds.map((id) => {
        const el = root.querySelector<HTMLElement>(`[data-stage="${id}"]`)!;
        const copy = el.querySelector<HTMLElement>("[data-copy]")!;
        return { el, copy, id, top: base + el.offsetTop, hold: Math.max(el.offsetHeight - view, 1), reveals: [...el.querySelectorAll<HTMLElement>("[data-reveal]")] };
      });
      points = stages.flatMap((s) => [[s.top, stageRanges[s.id][0]], [s.top + s.hold, stageRanges[s.id][1]]] as [number, number][]);

      story.mobile = window.innerWidth < 768 && window.innerWidth < view * 1.2;
      story.boxes = { ...desktopBoxes };
      if (story.mobile) {
        for (const s of stages) {
          // phones: the text sits at the bottom, so the subject takes whatever is free above it
          const free = Math.max(s.copy.offsetTop - HEADER, view * 0.2);
          story.boxes[s.id] = { cx: 0.5, cy: (HEADER + free / 2) / view, w: 0.94, h: (free / view) * 0.94 };
        }
      }
    };

    const progressAt = (y: number) => {
      if (y <= points[0][0]) return points[0][1];
      for (let i = 1; i < points.length; i++) {
        const [y1, p1] = points[i];
        if (y <= y1) {
          const [y0, p0] = points[i - 1];
          return p0 + ((p1 - p0) * (y - y0)) / Math.max(1, y1 - y0);
        }
      }
      return points[points.length - 1][1];
    };

    const update = () => {
      const y = window.scrollY;
      const p = progressAt(y);
      story.target = p;
      stages.forEach((s, i) => {
        const fadeIn = i === 0 ? 1 : clamp01((y - (s.top - view * 0.4)) / (view * 0.35));
        const fadeOut = i === stages.length - 1 ? 1 : 1 - clamp01((y - (s.top + s.hold)) / (view * 0.35));
        const o = Math.min(fadeIn, fadeOut);
        s.copy.style.opacity = String(o);
        s.el.style.setProperty("--o", String(o));
        s.copy.style.pointerEvents = o < 0.2 ? "none" : "";
        for (const r of s.reveals) r.classList.toggle("on", y >= s.top + s.hold * Number(r.dataset.reveal) - view * 0.25);
      });
      if (groupsEl) {
        const i = groupSlots.findIndex(([a, b]) => p >= a - 0.004 && p < b - 0.004);
        groupsEl.dataset.active = String(i);
      }
      if (stepsEl) {
        let current = 0;
        assemblyStages.forEach((s, i) => p >= s.at && (current = i));
        stepsEl.dataset.current = String(current);
        [...stepsEl.children].forEach((li, i) => {
          li.classList.toggle("current", i === current);
          li.classList.toggle("done", i < current);
        });
      }
      const max = document.documentElement.scrollHeight - view;
      if (bar) bar.style.transform = `scaleX(${max > 0 ? y / max : 0})`;
    };

    // clicking a group name scrolls to the moment that group is highlighted
    const pick = (e: Event) => {
      const button = (e.target as HTMLElement).closest<HTMLElement>("[data-group-index]");
      const s = stages.find((x) => x.id === "ecosystem");
      if (!button || !s) return;
      const [a, b] = groupSlots[Number(button.dataset.groupIndex)];
      const [p0, p1] = stageRanges.ecosystem;
      window.scrollTo({ top: s.top + (s.hold * ((a + b) / 2 - p0)) / (p1 - p0), behavior: "smooth" });
    };
    groupsEl?.addEventListener("click", pick);
    groupsEl?.classList.add("live");

    const trigger = ScrollTrigger.create({
      start: 0,
      end: "max",
      onUpdate: update,
      onRefresh: () => {
        measure();
        update();
      },
    });
    measure();
    update();
    story.p = story.target;
    let timer = 0;
    const observer = new ResizeObserver(() => {
      clearTimeout(timer);
      timer = window.setTimeout(() => ScrollTrigger.refresh(), 150);
    });
    observer.observe(root);
    return () => {
      clearTimeout(timer);
      observer.disconnect();
      trigger.kill();
      groupsEl?.removeEventListener("click", pick);
    };
  }, []);
}
