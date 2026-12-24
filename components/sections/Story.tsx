import { assemblyStages, batteryFacts, batteryPortfolio, ecosystem, productFamilies } from "@/content/hardware";
import { asset, categoryUrl, shopUrl } from "@/content/site";

function Stage({ id, anchor, height, phone, className = "", children }: { id: string; anchor?: string; height: number; phone: number; className?: string; children: React.ReactNode }) {
  return (
    <section id={anchor ?? id} data-stage={id} className="stage" style={{ "--h": height, "--hm": phone } as React.CSSProperties} aria-labelledby={`${id}-title`}>
      <div className="stage-inner">
        <div data-copy className={`copy ${className}`}>{children}</div>
      </div>
    </section>
  );
}

/** A render shown in place of the 3D view when real-time 3D is off. */
function Still({ name, alt, width, height, eager }: { name: string; alt: string; width: number; height: number; eager?: boolean }) {
  // eslint-disable-next-line @next/next/no-img-element
  return <img src={asset(`/renders/${name}.webp`)} alt={alt} width={width} height={height} loading={eager ? "eager" : "lazy"} className="still-only mx-auto mb-8 h-auto max-h-[60svh] w-auto max-w-full" />;
}

export function Story() {
  return (
    <div id="story" className="relative z-10">
      <Stage id="top" height={150} phone={135} className="md:w-[50%]">
        <Still name="still-battery" alt="AeroPartHub 33,000 mAh solid state battery with blue carrying strap" width={900} height={1100} eager />
        <p className="hero-in eyebrow hidden md:block">Power systems for intelligent flight</p>
        <div className="hero-in mb-5 mt-4 hidden h-1 w-24 bg-flame md:block" />
        <h1 id="top-title" className="hero-title">
          <span className="line">
            <span>Powering every</span>
          </span>
          <span className="line text-electric">
            <span>flight forward.</span>
          </span>
        </h1>
        <p className="hero-in lede mt-4 md:mt-6" style={{ "--d": "0.45s" } as React.CSSProperties}>
          Discover the power systems and essential hardware behind next-generation UAVs, robotics and autonomous technology.
        </p>
        <div className="hero-in mt-6 flex flex-wrap gap-3 md:mt-9 md:gap-5" style={{ "--d": "0.6s" } as React.CSSProperties}>
          <a href="#ecosystem" className="btn btn-primary">
            Explore Our Ecosystem
          </a>
          <a href={shopUrl} className="btn btn-outline">
            Shop Products
          </a>
        </div>
        <a href="#about" className="scroll-cue">
          <span aria-hidden="true" className="text-2xl">
            ↓
          </span>
          Scroll to explore
        </a>
      </Stage>

      <Stage id="about" height={220} phone={185} className="md:ml-auto md:w-[46%]">
        <h2 id="about-title" className="headline">
          Built for What Flies Next.
        </h2>
        <p className="lede mt-4 md:mt-6">
          AeroPartHub brings together power systems, propulsion components and intelligent hardware for the evolving world of drones, robotics and autonomous technology.
        </p>
        <p className="lede mt-4 hidden md:block">
          Our ecosystem helps engineers, innovators and businesses discover the components required to build their next generation of systems.
        </p>
        <ul className="mt-5 md:mt-9">
          {productFamilies.map((f, i) => (
            <li key={f.name} data-reveal={0.1 + i * 0.3} className="rule py-2.5 md:py-4">
              <h3 className="font-display text-lg font-semibold md:text-2xl">{f.name}</h3>
              <p className="phone-tight text-[.95rem] text-slate md:mt-1 md:text-lg">{f.text}</p>
            </li>
          ))}
        </ul>
      </Stage>

      <Stage id="power-systems" height={250} phone={205} className="md:w-[36%] lg:w-[33%]">
        <h2 id="power-systems-title" className="headline">
          Power at the Core.
        </h2>
        <p className="lede mt-3 md:mt-5">Batteries are our flagship. Everything else on an aircraft depends on them.</p>
        <ul className="mt-4 grid grid-cols-2 gap-x-4 md:mt-7 md:grid-cols-1">
          {batteryPortfolio.map((b, i) => (
            <li key={b} data-reveal={i * 0.12} className="rule py-2 text-[.95rem] font-semibold leading-snug md:py-3 md:text-lg">
              {b}
            </li>
          ))}
        </ul>
        <dl className="facts mt-3 md:mt-6">
          {batteryFacts.map((f) => (
            <div key={f.label}>
              <dt>{f.label}</dt>
              <dd>{f.value}</dd>
            </div>
          ))}
        </dl>
        <p className="mt-2 hidden text-sm text-slate md:block">Featured pack shown for illustration. Confirm specifications before ordering.</p>
        <a href={categoryUrl("batteries")} className="btn btn-primary mt-4 md:mt-6">
          Explore Battery Solutions
        </a>
      </Stage>

      <Stage id="ecosystem" height={480} phone={380} className="md:w-[33%]">
        <Still name="still-exploded" alt="Exploded view of a multirotor: battery, frame, motors, propellers, speed controllers, flight electronics, sensors and camera" width={1400} height={1200} />
        <h2 id="ecosystem-title" className="headline">
          Every Component. <span className="text-electric">One Ecosystem.</span>
        </h2>
        <ul data-groups data-active="-1" className="groups mt-4 md:mt-8">
          {ecosystem.map((g, i) => (
            <li key={g.id} className="rule">
              <h3>
                <button type="button" data-group-index={i}>
                  {g.name}
                </button>
              </h3>
              <div className="more">
                <p className="phone-tight font-medium">{g.parts}</p>
                <p className="mt-1 text-slate">{g.text}</p>
                <a href={categoryUrl(g.category)} className="link">
                  {g.cta} <span aria-hidden="true">→</span>
                </a>
              </div>
            </li>
          ))}
        </ul>
      </Stage>

      <Stage id="technology" height={680} phone={540} className="md:w-[32%]">
        <Still name="still-drone" alt="The assembled multirotor with the AeroPartHub battery mounted on top" width={1600} height={1000} />
        <h2 id="technology-title" className="headline">
          Engineered to Come Together.
        </h2>
        <ol data-steps data-current="0" className="steps mt-4 md:mt-8">
          {assemblyStages.map((s, i) => (
            <li key={s.name}>
              <span className="num">{i + 1}</span>
              <div>
                <h3>{s.name}</h3>
                <p>{s.text}</p>
              </div>
            </li>
          ))}
        </ol>
        <p className="mt-4 text-xs text-slate md:text-sm">Illustrative configuration, not a tested or certified aircraft.</p>
      </Stage>

      <Stage id="flight" height={220} phone={190} className="flight-copy md:mx-auto md:max-w-5xl md:text-center">
        <h2 id="flight-title" className="hero-title">
          From Power <span className="text-electric">to Flight.</span>
        </h2>
        <p className="lede mt-4 md:mx-auto">The battery powers it. Motors lift it. Electronics control it. Sensors give it awareness.</p>
      </Stage>
    </div>
  );
}
