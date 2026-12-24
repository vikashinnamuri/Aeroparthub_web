import type { Metadata, Viewport } from "next";
import "@fontsource-variable/inter/wght.css";
import "@fontsource-variable/space-grotesk/wght.css";
import "./globals.css";
import { siteUrl } from "@/content/site";

const description = "Batteries, propulsion, electronics and essential hardware for UAVs, robotics and autonomous systems.";

export const metadata: Metadata = {
  title: "AeroPartHub | Powering every flight forward",
  description,
  ...(siteUrl ? { metadataBase: new URL(siteUrl), alternates: { canonical: siteUrl } } : {}),
  robots: siteUrl ? undefined : { index: false, follow: false },
  openGraph: { title: "AeroPartHub", description, type: "website", ...(siteUrl && { images: [`${siteUrl.replace(/\/$/, "")}/renders/social.jpg`] }) },
  twitter: { card: "summary_large_image", title: "AeroPartHub", description },
};
export const viewport: Viewport = { themeColor: "#ffffff" };

// Runs before first paint: pick still images where real-time 3D is unwanted or impossible.
const chooseMode = `(function(){var d=document.documentElement,ok=false;
try{ok=!matchMedia("(prefers-reduced-motion: reduce)").matches&&!!document.createElement("canvas").getContext("webgl2")}catch(e){}
d.classList.add("js");if(!ok)d.classList.add("still","loaded")})()`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: chooseMode }} />
        <noscript>
          <style>{`.loader{display:none!important}.still-only{display:block!important}.stage{height:auto!important}.stage-inner{position:static!important;height:auto!important}.industries{height:auto!important}.ind-pin{position:static!important;height:auto!important}.slide{position:relative!important;opacity:1!important;min-height:70svh}.ind-dots{display:none}`}</style>
        </noscript>
      </head>
      <body className="font-sans">{children}</body>
    </html>
  );
}
