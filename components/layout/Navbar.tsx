"use client";
import { useEffect, useState } from "react";
import { asset, navLinks, shopUrl } from "@/content/site";

export function Navbar() {
  const [open, setOpen] = useState(false);
  useEffect(() => {
    if (!open) return;
    const close = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    window.addEventListener("keydown", close);
    return () => window.removeEventListener("keydown", close);
  }, [open]);

  const shop = (
    <a href={shopUrl} className="btn whitespace-nowrap bg-navy !px-5 text-white hover:bg-electric">
      Shop Online <span aria-hidden="true">↗</span>
    </a>
  );
  return (
    <header className="nav fixed inset-x-0 top-0 z-40 border-b border-navy/10 bg-white/90 backdrop-blur">
      <div className="flex h-[4.5rem] items-center justify-between gap-6 px-5 md:px-[clamp(1.5rem,4vw,5rem)]">
        <a href="#top" className="shrink-0">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={asset("/brand/logo.webp")} alt="AeroPartHub, powering every flight forward" width={198} height={45} className="h-9 w-auto md:h-11" />
        </a>
        <nav aria-label="Main" className="hidden items-center gap-[clamp(1.25rem,2.6vw,3rem)] font-semibold lg:flex">
          {navLinks.map((l) => (
            <a key={l.href} href={l.href} className="whitespace-nowrap py-3 hover:text-electric">
              {l.label}
            </a>
          ))}
        </nav>
        <div className="hidden lg:block">{shop}</div>
        <button type="button" className="-mr-2 grid size-12 place-items-center lg:hidden" aria-expanded={open} aria-controls="mobile-menu" aria-label={open ? "Close menu" : "Open menu"} onClick={() => setOpen(!open)}>
          <svg width="26" height="26" viewBox="0 0 26 26" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" aria-hidden="true">
            <path d={open ? "M5 5 21 21M21 5 5 21" : "M3 8H23M3 18H23"} />
          </svg>
        </button>
      </div>
      <div id="progress" aria-hidden="true" className="absolute inset-x-0 -bottom-px h-0.5 origin-left scale-x-0 bg-electric" />
      {open && (
        <nav id="mobile-menu" aria-label="Main" className="flex max-h-[calc(100svh-4.5rem)] flex-col overflow-y-auto border-t border-navy/10 bg-white px-5 pb-6 pt-2 lg:hidden">
          {navLinks.map((l) => (
            <a key={l.href} href={l.href} onClick={() => setOpen(false)} className="border-b border-navy/10 py-4 text-lg font-semibold">
              {l.label}
            </a>
          ))}
          <div className="mt-5 grid">{shop}</div>
        </nav>
      )}
    </header>
  );
}
