import { Footer } from "@/components/layout/Footer";
import { Loader } from "@/components/layout/Loader";
import { Navbar } from "@/components/layout/Navbar";
import { SmoothScroll } from "@/components/layout/SmoothScroll";
import { SceneLayer } from "@/components/scene/SceneLayer";
import { Industries } from "@/components/sections/Industries";
import { Partners } from "@/components/sections/Partners";
import { Products } from "@/components/sections/Products";
import { Story } from "@/components/sections/Story";
import { products } from "@/content/hardware";
import { siteUrl } from "@/content/site";

export default function Home() {
  const data = {
    "@context": "https://schema.org",
    "@type": "Organization",
    name: "AeroPartHub",
    slogan: "Powering every flight forward",
    description: "Supplier of batteries and drone components for UAVs, robotics and autonomous systems.",
    knowsAbout: products.map((p) => p.name),
    ...(siteUrl && { url: siteUrl }),
  };
  return (
    <>
      <Loader />
      <a href="#about" className="fixed left-4 top-2 z-[60] -translate-y-20 rounded bg-navy px-4 py-3 text-white focus:translate-y-0">Skip to content</a>
      <Navbar />
      <SmoothScroll />
      <main>
        <SceneLayer />
        <Story />
        <div className="relative z-20 bg-white">
          <Industries />
          <Products />
          <Partners />
        </div>
      </main>
      <Footer />
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(data) }} />
    </>
  );
}
