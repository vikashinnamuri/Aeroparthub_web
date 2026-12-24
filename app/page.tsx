import { Footer } from "@/components/layout/Footer";
import { Navbar } from "@/components/layout/Navbar";
import { SceneLayer } from "@/components/scene/SceneLayer";
import { Industries } from "@/components/sections/Industries";
import { Partners } from "@/components/sections/Partners";
import { Story } from "@/components/sections/Story";
import { siteUrl } from "@/content/site";

export default function Home() {
  const org = { "@context": "https://schema.org", "@type": "Organization", name: "AeroPartHub", slogan: "Powering every flight forward", ...(siteUrl && { url: siteUrl }) };
  return (
    <>
      <a href="#about" className="fixed left-4 top-2 z-50 -translate-y-20 rounded bg-navy px-4 py-3 text-white focus:translate-y-0">Skip to content</a>
      <Navbar />
      <SceneLayer />
      <main>
        <Story />
        <div className="relative z-20 bg-white">
          <Industries />
          <Partners />
        </div>
      </main>
      <Footer />
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(org) }} />
    </>
  );
}
