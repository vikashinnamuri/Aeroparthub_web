"use client";
import { useState } from "react";
import { opportunities } from "@/content/hardware";
import { contactEmail, enquiryEndpoint } from "@/content/site";

type Status = "idle" | "sending" | "sent" | "opened" | "failed";
const messages: Record<Status, string> = {
  idle: "",
  sending: "Sending…",
  sent: "Enquiry sent. We will reply by email.",
  opened: "Your email app should now be open with the enquiry filled in. Press send there to deliver it.",
  failed: "The enquiry could not be sent. Check your connection and try again.",
};
/** A form service if configured, otherwise the visitor's email app, otherwise nothing is offered as sendable. */
const route = enquiryEndpoint ? "endpoint" : contactEmail ? "email" : "none";

export function EnquiryForm() {
  const [status, setStatus] = useState<Status>("idle");

  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    const data = Object.fromEntries(new FormData(form)) as Record<string, string>;
    if (route === "email") {
      const body = Object.entries(data).map(([k, v]) => `${k}: ${v}`).join("\n");
      window.location.href = `mailto:${contactEmail}?subject=${encodeURIComponent(`Enquiry: ${data.requirement}`)}&body=${encodeURIComponent(body)}`;
      return setStatus("opened");
    }
    setStatus("sending");
    try {
      const res = await fetch(enquiryEndpoint, { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(data) });
      if (!res.ok) throw new Error(String(res.status));
      form.reset();
      setStatus("sent");
    } catch {
      setStatus("failed");
    }
  }

  const label = "mb-1.5 block font-medium";
  return (
    <form id="contact" onSubmit={submit} className="grid content-start gap-5 md:grid-cols-2" aria-label="Business enquiry">
      {route === "none" && (
        <p className="rounded-lg border-l-4 border-flame bg-white p-4 md:col-span-2">Online enquiries are not connected yet, so this form cannot send. Please check back soon.</p>
      )}
      <div><label className={label} htmlFor="name">Name</label><input className="field" id="name" name="name" autoComplete="name" required /></div>
      <div><label className={label} htmlFor="company">Company</label><input className="field" id="company" name="company" autoComplete="organization" /></div>
      <div><label className={label} htmlFor="email">Email</label><input className="field" id="email" name="email" type="email" autoComplete="email" required /></div>
      <div><label className={label} htmlFor="phone">Contact number (optional)</label><input className="field" id="phone" name="phone" type="tel" autoComplete="tel" /></div>
      <div className="md:col-span-2">
        <label className={label} htmlFor="requirement">Requirement type</label>
        <select className="field" id="requirement" name="requirement" required defaultValue="">
          <option value="" disabled>Choose one</option>
          {opportunities.map((o) => <option key={o}>{o}</option>)}
        </select>
      </div>
      <div className="md:col-span-2"><label className={label} htmlFor="message">Message</label><textarea className="field" id="message" name="message" rows={5} required /></div>
      <button className="btn btn-primary md:col-span-2" disabled={route === "none" || status === "sending"}>Send enquiry</button>
      <p role="status" className="min-h-6 font-medium md:col-span-2">{messages[status]}</p>
    </form>
  );
}
