import { EnquiryForm } from "./EnquiryForm";
import { opportunities, shopUrl } from "@/content/site";

export function Partners() {
  return (
    <section id="partners" aria-labelledby="partners-title" className="grid gap-14 bg-mist px-6 py-20 md:px-[clamp(2.5rem,6vw,7rem)] md:py-32 lg:grid-cols-2 lg:gap-24">
      <div>
        <h2 id="partners-title" className="headline">Build what’s next.</h2>
        <p className="mt-5 max-w-lg text-lg text-slate md:text-xl">Tell us what you are building and the hardware it needs.</p>
        <ul className="mt-8">{opportunities.map((o) => <li key={o} className="border-t border-navy/15 py-4 text-lg font-medium md:text-xl">{o}</li>)}</ul>
        <div className="mt-6 flex flex-wrap gap-4">
          <a href="#contact" className="btn btn-primary">Partner With Us</a>
          <a href={shopUrl} className="btn btn-outline">Shop Online</a>
        </div>
      </div>
      <EnquiryForm />
    </section>
  );
}
