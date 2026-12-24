import { industries } from "@/content/site";

/** Line drawings stand in until photography is supplied. */
const drawings: Record<(typeof industries)[number]["id"], React.ReactNode> = {
  agri: <>{[-260, -170, -90, -30, 30, 90, 170, 260].map((x) => <path key={x} d={`M${200 + x * 0.12} 110Q${200 + x * 0.5} 170 ${200 + x * 1.5} 260`} />)}<path d="M0 110Q110 84 200 100T400 104" /><circle cx="305" cy="58" r="22" className="accent" /></>,
  inspect: <><path d="M160 260 192 40H208L240 260M168 205 232 205M175 155H225M182 108H218M168 205 225 155M232 205 175 155M175 155 218 108M225 155 182 108M130 78H270M146 52H254" /><path className="accent" d="M0 62Q70 104 130 78M270 78Q330 104 400 62M0 38Q80 78 146 52M254 52Q320 78 400 38" /></>,
  robotics: <><path d="M130 240H250M150 240V214H230V240M190 214V190M190 190 150 104M206 184 166 98" /><circle cx="194" cy="182" r="17" /><circle cx="156" cy="96" r="17" /><path className="accent" d="M170 86 270 66M174 104 274 84M272 58V92L292 86M272 58 296 54" /></>,
  mapping: <>{[1, 0.78, 0.56, 0.35].map((s) => <path key={s} transform={`translate(${200 - 200 * s} ${135 - 135 * s}) scale(${s})`} d="M60 140C50 60 150 20 230 42S370 90 344 170 210 262 140 236 66 200 60 140Z" />)}<path className="accent" d="M212 96V134M193 115H231" /></>,
  research: <><rect x="70" y="46" width="260" height="178" rx="10" />{[1, 2, 3, 4].map((i) => <path key={i} opacity=".35" d={`M${70 + i * 52} 46V224`} />)}<path opacity=".35" d="M70 135H330" /><path className="accent" d="M70 135C96 40 122 40 148 135S200 230 226 135 278 40 304 135L330 188" /></>,
  logistics: <><path d="M60 214 150 170 240 214 150 258ZM60 214V160L150 116 240 160V214M150 258V204M60 160 150 204 240 160M105 138 195 182" /><path className="accent" strokeDasharray="10 9" d="M214 96C250 20 330 24 350 110" /><path className="accent" d="M336 98 351 114 362 94" /></>,
};

export function Industries() {
  return (
    <section id="industries" aria-labelledby="industries-title" className="py-20 md:py-32">
      <div className="px-6 md:px-[clamp(2.5rem,6vw,7rem)]">
        <h2 id="industries-title" className="headline">Powering industries forward.</h2>
        <p className="mt-5 max-w-xl text-lg text-slate md:text-xl">Potential applications for AeroPartHub power systems and hardware.</p>
      </div>
      <ul tabIndex={0} aria-label="Industry applications" className="mt-10 grid gap-10 px-6 md:mt-14 md:flex md:snap-x md:snap-proximity md:gap-6 md:overflow-x-auto md:scroll-px-[clamp(2.5rem,6vw,7rem)] md:px-[clamp(2.5rem,6vw,7rem)] md:pb-6">
        {industries.map((i) => (
          <li key={i.id} className="md:w-[min(30rem,40vw)] md:shrink-0 md:snap-start">
            <svg viewBox="0 0 400 270" aria-hidden="true" fill="none" stroke="#071b50" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" className="w-full rounded-lg bg-[#e9f0fe] [&_.accent]:stroke-electric [&_.accent]:[stroke-width:4]">{drawings[i.id]}</svg>
            <h3 className="mt-5 text-xl font-semibold md:text-2xl">{i.name}</h3>
            <p className="mt-2 max-w-md text-slate md:text-lg">{i.text}</p>
          </li>
        ))}
      </ul>
    </section>
  );
}
