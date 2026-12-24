import Link from "next/link";
import { Logo } from "@/components/Logo";
import { contactDetails, navLinks, productCategories, shopUrl, socialLinks } from "@/content/site";

export function Footer() {
  return (
    <footer className="relative z-20 bg-navy px-6 pb-10 pt-16 text-white md:px-[clamp(2.5rem,6vw,7rem)]">
      <div className="grid gap-12 md:grid-cols-[1.6fr_1fr_1fr_1fr]">
        <div>
          <Logo light className="h-14 w-auto" />
          <p className="mt-6 max-w-xs text-white/80">Batteries and precision hardware for UAVs, robotics and autonomous systems.</p>
        </div>
        <div>
          <h2 className="font-semibold">Products</h2>
          <ul className="mt-4 space-y-3 text-white/80">{productCategories.map((c) => <li key={c}>{c}</li>)}</ul>
        </div>
        <div>
          <h2 className="font-semibold">Explore</h2>
          <ul className="mt-4 space-y-3 text-white/80">
            {navLinks.map((l) => <li key={l.href}><a className="hover:text-white hover:underline" href={l.href}>{l.label}</a></li>)}
          </ul>
        </div>
        <div>
          <h2 className="font-semibold">Contact</h2>
          <ul className="mt-4 space-y-3 text-white/80">
            <li><a className="hover:text-white hover:underline" href="#contact">Send an enquiry</a></li>
            <li><a className="hover:text-white hover:underline" href={shopUrl}>Online store</a></li>
            {[...contactDetails, ...socialLinks].map((l) => <li key={l.href}><a className="hover:text-white hover:underline" href={l.href}>{l.label}</a></li>)}
          </ul>
        </div>
      </div>
      <div className="mt-14 flex flex-wrap justify-between gap-4 border-t-2 border-electric pt-6 text-sm text-white/80">
        <p>© {new Date().getFullYear()} AeroPartHub</p>
        <Link href="/privacy/" className="hover:text-white hover:underline">Privacy policy</Link>
      </div>
    </footer>
  );
}
