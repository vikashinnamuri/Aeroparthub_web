import { assemblySteps, components, productAreas, shopUrl } from "@/content/site";

function Stage({ id, height, className = "", children }: { id: string; height: number; className?: string; children: React.ReactNode }) {
  return (
    <section id={id} data-stage={id} className="stage" style={{ height: `${height}svh` }} aria-labelledby={`${id}-title`}>
      <div className="stage-inner"><div data-copy className={className}>{children}</div></div>
    </section>
  );
}

export function Story() {
  return (
    <div id="story" className="relative z-10">
      <Stage id="top" height={140} className="md:w-[52%]">
        <p className="hidden font-bold uppercase tracking-[0.18em] text-navy md:block">Power systems for intelligent flight</p>
        <div className="mb-5 mt-4 hidden h-1 w-24 bg-flame md:block" />
        <h1 id="top-title" className="text-[clamp(2.6rem,5.6vw,6rem)] font-[750] leading-[1.02] tracking-[-0.04em]">
          Powering every <span className="block text-electric">flight forward.</span>
        </h1>
        <p className="mt-4 max-w-[34rem] text-[1.05rem] leading-relaxed text-slate md:mt-6 md:text-xl">
          Discover high-capacity batteries and precision hardware for UAVs, robotics and autonomous systems.
        </p>
        <div className="mt-6 flex flex-wrap gap-3 md:mt-9 md:gap-5">
          <a href="#technology" className="btn btn-primary">Explore Our Technology</a>
          <a href={shopUrl} className="btn btn-outline">View Products</a>
        </div>
        <a href="#about" className="absolute bottom-6 left-1/2 hidden -translate-x-1/2 flex-col items-center gap-1 text-sm font-medium md:flex">
          <span aria-hidden="true" className="text-2xl">↓</span>Scroll to explore
        </a>
      </Stage>

      <Stage id="about" height={200} className="md:ml-auto md:w-[46%]">
        <h2 id="about-title" className="headline">Built for what flies next.</h2>
        <p className="mt-4 max-w-xl leading-relaxed text-slate md:mt-6 md:text-xl">
          AeroPartHub is a hardware and power systems brand serving UAV, robotics and autonomous technology.
        </p>
        <ul className="mt-5 md:mt-10">
          {productAreas.map((p) => (
            <li key={p.name} data-reveal className="border-t border-navy/15 py-3 md:py-5">
              <h3 className="font-semibold md:text-2xl">{p.name}</h3>
              <p className="text-[.95rem] text-slate md:mt-1 md:text-lg">{p.text}</p>
            </li>
          ))}
        </ul>
      </Stage>

      <Stage id="power-systems" height={170} className="flex flex-col md:h-full md:justify-between">
        <h2 id="power-systems-title" className="headline md:mx-auto md:text-center">Every component. <span className="text-electric">One ecosystem.</span></h2>
        <ul className="mt-5 grid grid-cols-2 gap-x-5 md:mt-0 md:h-[66%] md:grid-flow-col md:grid-rows-4 md:gap-x-[38vw]">
          {components.map((c, i) => (
            <li key={c.name} data-reveal className={`border-t border-navy/15 py-2.5 md:py-4 ${i < 4 ? "md:text-right" : ""}`}>
              <h3 className="text-[.95rem] font-semibold leading-snug md:text-xl">{c.name}</h3>
              <p className="hidden text-slate md:block">{c.text}</p>
            </li>
          ))}
        </ul>
      </Stage>

      <Stage id="technology" height={200} className="md:w-[48%]">
        <h2 id="technology-title" className="headline">Engineered to come together.</h2>
        <ol className="mt-5 md:mt-10">
          {assemblySteps.map((s, i) => (
            <li key={s} data-step className="flex gap-4 py-[.3rem] font-medium md:py-2 md:text-xl">
              <span className="w-5 tabular-nums text-electric">{i + 1}</span>{s}
            </li>
          ))}
        </ol>
      </Stage>

      <Stage id="flight" height={120} className="md:mx-auto md:max-w-4xl md:text-center">
        <h2 id="flight-title" className="text-[clamp(2.6rem,7vw,7rem)] font-[750] leading-none tracking-[-0.04em]">From power <span className="block text-electric">to flight.</span></h2>
        <p className="mt-5 text-lg text-slate md:mx-auto md:max-w-xl md:text-xl">Separate components become one autonomous system.</p>
      </Stage>
    </div>
  );
}
