import Link from "next/link";
import { industries, products } from "@/content/hardware";
import { asset, categoryUrl, contactDetails, navLinks, shopUrl, socialLinks } from "@/content/site";

export function Footer() {
  const link = "inline-block py-1 hover:text-white hover:underline";
  const column = (title: string, items: { label: string; href: string }[]) => (
    <div>
      <h2 className="font-display font-semibold">{title}</h2>
      <ul className="mt-3 space-y-1 text-white/80">
        {items.map((i) => (
          <li key={i.label}>
            <a className={link} href={i.href}>{i.label}</a>
          </li>
        ))}
      </ul>
    </div>
  );
  return (
    <footer className="relative z-20 bg-navy px-6 pb-10 pt-16 text-white md:px-[clamp(2.5rem,6vw,7rem)]">
      <div className="grid grid-cols-2 gap-10 md:grid-cols-[1.7fr_1fr_1.3fr_1fr]">
        <div className="col-span-2 md:col-span-1">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={asset("/brand/logo-light.webp")} alt="AeroPartHub" width={264} height={60} loading="lazy" className="h-14 w-auto" />
          <p className="mt-5 max-w-xs text-white/80">Batteries and essential hardware for UAVs, robotics and autonomous systems.</p>
        </div>
        {column("Products", products.map((p) => ({ label: p.name, href: categoryUrl(p.id) })))}
        {column("Industries", industries.map((i) => ({ label: i.name, href: "#industries" })))}
        {column("Business", [
          ...navLinks.filter((l) => l.href !== "#industries"),
          { label: "Online store", href: shopUrl },
          ...contactDetails,
          ...socialLinks,
        ])}
      </div>
      <div className="mt-14 flex flex-wrap justify-between gap-4 border-t-2 border-electric pt-6 text-sm text-white/80">
        <p>© {new Date().getFullYear()} AeroPartHub</p>
        <div className="flex flex-wrap gap-6">
          <a href={asset("/third-party-notices.txt")} className={link}>Credits and licences</a>
          <Link href="/privacy/" className={link}>Privacy policy</Link>
        </div>
      </div>
    </footer>
  );
}
