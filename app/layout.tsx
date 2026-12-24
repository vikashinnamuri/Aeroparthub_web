import type { Metadata, Viewport } from "next";
import "@fontsource-variable/inter/wght.css";
import "./globals.css";
import { siteUrl } from "@/content/site";

const description = "High-capacity batteries and precision hardware for UAVs, robotics and autonomous systems.";

export const metadata: Metadata = {
  title: "AeroPartHub | Powering every flight forward",
  description,
  ...(siteUrl ? { metadataBase: new URL(siteUrl), alternates: { canonical: siteUrl } } : {}),
  robots: siteUrl ? undefined : { index: false, follow: false },
  openGraph: { title: "AeroPartHub", description, type: "website" },
};
export const viewport: Viewport = { themeColor: "#ffffff" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="font-sans">{children}</body>
    </html>
  );
}
