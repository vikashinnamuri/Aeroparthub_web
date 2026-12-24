"use client";
import { useEffect, useRef, useState } from "react";
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { industries } from "@/content/hardware";
import { asset } from "@/content/site";

/** A second pinned sequence: one full-width environment per industry, crossfading as you scroll. */
export function Industries() {
  const root = useRef<HTMLElement>(null);
  const [active, setActive] = useState(0);

  useEffect(() => {
    gsap.registerPlugin(ScrollTrigger);
    const section = root.current!;
    const slides = [...section.querySelectorAll<HTMLElement>(".slide")];
    const n = slides.length;
    const trigger = ScrollTrigger.create({
      trigger: section,
      start: "top top",
      end: "bottom bottom",
      onUpdate: (self) => {
        if (document.documentElement.classList.contains("still")) return;
        const at = self.progress * (n - 1);
        setActive(Math.round(at));
        slides.forEach((slide, i) => {
          const d = at - i; // 0 when this slide is the subject
          slide.style.opacity = String(Math.max(0, Math.min(1, 1.6 * (1 - Math.abs(d)) - 0.3)));
          slide.style.setProperty("--drift", String(Math.max(-1, Math.min(1, d))));
        });
      },
    });
    return () => trigger.kill();
  }, []);

  const goTo = (i: number) => {
    const section = root.current!;
    const top = section.getBoundingClientRect().top + window.scrollY;
    window.scrollTo({ top: top + ((section.offsetHeight - window.innerHeight) * i) / (industries.length - 1), behavior: "smooth" });
  };

  return (
    <section id="industries" ref={root} className="industries" style={{ "--n": industries.length } as React.CSSProperties} aria-labelledby="industries-title">
      <div className="ind-pin">
        <h2 id="industries-title" className="ind-title headline">
          Powering Industries Forward.
          <span>Applications our hardware can support.</span>
        </h2>
        <ul className="ind-slides">
          {industries.map((s, i) => (
            <li key={s.id} className="slide" style={{ opacity: i === 0 ? 1 : 0, "--fx": `${s.focus}%` } as React.CSSProperties}>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={asset(`/renders/ind-${s.id}.webp`)} alt={`Illustration: ${s.name.toLowerCase()}`} width={1600} height={1000} loading="lazy" decoding="async" />
              <div className="ind-text">
                <h3>{s.name}</h3>
                <p>{s.text}</p>
              </div>
            </li>
          ))}
        </ul>
        <div className="ind-dots">
          {industries.map((s, i) => (
            <button key={s.id} type="button" onClick={() => goTo(i)} aria-current={i === active} aria-label={`Show ${s.name}`}>
              <span />
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}
