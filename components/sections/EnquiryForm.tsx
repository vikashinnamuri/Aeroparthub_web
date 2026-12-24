"use client";
import { useState } from "react";
import { enquiryEndpoint, opportunities } from "@/content/site";

type Status = "idle" | "sending" | "sent" | "failed" | "unconfigured";
const messages: Record<Status, string> = {
  idle: "",
  sending: "Sending…",
  sent: "Enquiry sent. We will reply by email.",
  failed: "The enquiry could not be sent. Check your connection and try again.",
  unconfigured: "Nothing was sent: this form is not connected to an inbox yet.",
};

export function EnquiryForm() {
  const [status, setStatus] = useState<Status>("idle");

  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    if (!enquiryEndpoint) return setStatus("unconfigured");
    setStatus("sending");
    try {
      const res = await fetch(enquiryEndpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify(Object.fromEntries(new FormData(form))),
      });
      if (!res.ok) throw new Error(String(res.status));
      form.reset();
      setStatus("sent");
    } catch {
      setStatus("failed");
    }
  }

  const label = "mb-1.5 block font-medium";
  return (
    <form id="contact" onSubmit={submit} className="grid content-start gap-5" aria-label="Business enquiry">
      <div><label className={label} htmlFor="name">Name</label><input className="field" id="name" name="name" autoComplete="name" required /></div>
      <div><label className={label} htmlFor="company">Company</label><input className="field" id="company" name="company" autoComplete="organization" /></div>
      <div><label className={label} htmlFor="email">Email</label><input className="field" id="email" name="email" type="email" autoComplete="email" required /></div>
      <div>
        <label className={label} htmlFor="requirement">Requirement</label>
        <select className="field" id="requirement" name="requirement" required defaultValue="">
          <option value="" disabled>Choose one</option>
          {opportunities.map((o) => <option key={o}>{o}</option>)}
        </select>
      </div>
      <div><label className={label} htmlFor="message">Message</label><textarea className="field" id="message" name="message" rows={5} required /></div>
      <button className="btn btn-primary" disabled={status === "sending"}>Send enquiry</button>
      <p role="status" className="min-h-6 font-medium">{messages[status]}</p>
    </form>
  );
}
