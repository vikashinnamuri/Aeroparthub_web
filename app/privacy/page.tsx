import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = { title: "Privacy policy | AeroPartHub", robots: { index: false } };

export default function Page() {
  return (
    <main className="mx-auto flex min-h-svh max-w-xl flex-col items-start justify-center gap-6 px-6">
      <h1 className="headline">Privacy policy</h1>
      <p className="text-lg text-slate">The privacy policy has not been published yet.</p>
      <Link href="/" className="btn btn-primary">Back to the website</Link>
    </main>
  );
}
