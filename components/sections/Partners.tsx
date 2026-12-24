import { EnquiryForm } from "./EnquiryForm";
import { opportunities } from "@/content/hardware";
import { shopUrl } from "@/content/site";

export function Partners() {
  return (
    <section id="partners" aria-labelledby="partners-title" className="grid gap-14 bg-mist px-6 py-20 md:px-[clamp(2.5rem,6vw,7rem)] md:py-32 lg:grid-cols-2 lg:gap-24">
      <div>
        <h2 id="partners-title" className="headline">
          Build the Future With Us.
        </h2>
        <p className="lede mt-5">Tell us what you are building and the hardware it needs.</p>
        <ul className="mt-8">
          {opportunities.map((o) => (
            <li key={o} className="rule py-4 text-lg font-medium md:text-xl">
              {o}
            </li>
          ))}
        </ul>
        <div className="mt-6 flex flex-wrap gap-4">
          <a href="#contact" className="btn btn-primary">
            Contact Our Team
          </a>
          <a href={shopUrl} className="btn btn-outline">
            Explore Online Store
          </a>
        </div>
      </div>
      <EnquiryForm />
    </section>
  );
}
