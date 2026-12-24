import { useEffect } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { desktopPoses, mobilePoses, pose, stages } from "./pose";

const HEADER = 72;

/** On phones the text sits at the bottom, so centre the battery in whatever space is left above it. */
function fitAboveCopy(story: HTMLElement, view: number) {
  const fitted = { ...mobilePoses };
  for (const id of stages) {
    if (id === "flight") continue;
    const copy = story.querySelector<HTMLElement>(`[data-stage="${id}"] [data-copy]`)!;
    const free = Math.max(copy.offsetTop - HEADER, view * 0.16);
    fitted[id] = { ...fitted[id], y: 1 - (2 * (HEADER + free * 0.49)) / view, size: Math.min(0.46, (free * 0.8) / view) };
  }
  return fitted;
}

/** Maps scroll position to the battery pose and text reveals. One timeline unit is one pixel of scroll, so it plays both ways. */
export function useStoryTimeline() {
  useEffect(() => {
    gsap.registerPlugin(ScrollTrigger);
    const story = document.getElementById("story");
    if (!story) return;
    let ctx: gsap.Context | undefined;

    const build = () => {
      ctx?.revert();
      ctx = gsap.context(() => {
        const view = window.innerHeight;
        const poses = window.innerWidth >= 768 || window.innerWidth > view * 1.2 ? desktopPoses : fitAboveCopy(story, view);
        Object.assign(pose, poses.top);
        const tl = gsap.timeline({
          defaults: { ease: "none" },
          scrollTrigger: { trigger: story, start: "top top", end: "bottom bottom", scrub: true },
        });
        const total = story.offsetHeight - view;
        tl.set({}, {}, total);

        stages.forEach((id, i) => {
          const el = story.querySelector<HTMLElement>(`[data-stage="${id}"]`)!;
          const start = el.offsetTop;
          const hold = Math.max(el.offsetHeight - view, view * 0.2);
          if (i > 0) tl.fromTo(pose, { ...poses[stages[i - 1]] }, { ...poses[id], duration: view, ease: "power1.inOut", immediateRender: false }, start - view);
          if (i > 0) tl.fromTo(el.querySelector("[data-copy]"), { autoAlpha: 0 }, { autoAlpha: 1, duration: view * 0.35 }, start - view * 0.4);
          const next = i < stages.length - 1;
          if (next) tl.fromTo(el.querySelector("[data-copy]"), { autoAlpha: 1 }, { autoAlpha: 0, duration: view * 0.35, immediateRender: false }, start + el.offsetHeight - view);
          const reveals = el.querySelectorAll("[data-reveal]");
          if (reveals.length) tl.fromTo(reveals, { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: hold * 0.3, stagger: (hold * 0.45) / reveals.length }, start - view * 0.25);
          const steps = el.querySelectorAll("[data-step]");
          if (steps.length) tl.fromTo(steps, { opacity: 0.35 }, { opacity: 1, duration: (hold * 0.8) / steps.length, stagger: (hold * 0.8) / steps.length }, start);
        });
      });
    };

    let timer = 0;
    const observer = new ResizeObserver(() => {
      clearTimeout(timer);
      timer = window.setTimeout(build, 120);
    });
    build();
    observer.observe(story);
    return () => {
      clearTimeout(timer);
      observer.disconnect();
      ctx?.revert();
    };
  }, []);
}
