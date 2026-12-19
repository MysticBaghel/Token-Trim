"use client";
import { useEffect, useRef, useState } from "react";
import { request } from "./core";

type Saved = { id: string; token: string; url: string };
export function Publish({
  lines,
  low,
  selected,
}: {
  lines: object[];
  low: boolean;
  selected?: string;
}) {
  const [saved, store] = useState<Saved>(),
    [emailMode, toggle] = useState(false),
    [available, configure] = useState(false),
    [busy, work] = useState(false),
    [message, tell] = useState(""),
    [done, accepted] = useState(false),
    [recipient, lock] = useState("");
  const output = useRef<HTMLInputElement>(null);
  useEffect(() => {
    request("/api/v2/sharing")
      .then((d) => configure(d.email_available))
      .catch(() => configure(false));
  }, []);
  async function save() {
    if (saved) return saved;
    const data = await request("/api/v2/reports", {
      workload: { lines },
      selected,
    });
    const report: Saved = {
      id: data.id,
      token: data.token,
      url: data.url || window.location.origin + "/report/" + data.id,
    };
    store(report);
    return report;
  }
  async function run(action: "copy" | "send" | "compose", form?: FormData) {
    if (busy) return;
    work(true);
    tell("");
    try {
      const report = await save();
      if (action === "copy") {
        try {
          await navigator.clipboard.writeText(report.url);
          tell("Report link copied.");
        } catch {
          tell("Select and copy the link below.");
          requestAnimationFrame(() => output.current?.select());
        }
      } else if (action === "compose") {
        window.location.href =
          "mailto:" +
          encodeURIComponent(String(form?.get("email") || "")) +
          "?subject=TokenTrim%20cost%20report&body=" +
          encodeURIComponent("Open the cost report at " + report.url);
        tell("Finish sending in your email app or copy the link below.");
      } else if (form) {
        const email = String(form.get("email")).trim();
        const result = await request(
          "/api/v2/reports/" + report.id + "/email",
          {
            token: report.token,
            email,
            company: form.get("company"),
            role: form.get("role"),
            spend: form.get("spend"),
            alerts: form.has("alerts"),
          },
        );
        if (result.email_status === "accepted") {
          accepted(true);
          toggle(false);
          tell("Your email was accepted for delivery.");
        } else {
          lock(email);
          tell("Email could not be confirmed. Retry or copy your link below.");
        }
      }
    } catch (err) {
      const detail = err instanceof Error ? err.message : "";
      tell(
        detail.startsWith("[")
          ? "Check your email address and contact details."
          : detail === "Failed to fetch"
            ? "Connection failed. Please retry."
            : detail || "Unable to save. Try again.",
      );
    } finally {
      work(false);
    }
  }
  const local =
    saved &&
    ["localhost", "127.0.0.1", "[::1]"].includes(new URL(saved.url).hostname);
  return (
    <section className="sharing" aria-label="Share report">
      <div className="sharehead">
        <div>
          <h3>Save &amp; share</h3>
          <p>
            Anyone with the link can see models, usage and costs. Contact
            details stay private.
          </p>
        </div>
        <div className="actions">
          <button
            className="primary"
            disabled={busy}
            onClick={() => run("copy")}
            type="button"
          >
            <svg viewBox="0 0 24 24" aria-hidden>
              <path d="M10 13a5 5 0 0 0 7 .1l4-4a5 5 0 0 0-7-7l-2 2M14 11a5 5 0 0 0-7-.1l-4 4a5 5 0 0 0 7 7l2-2" />
            </svg>
            {saved ? "Copy link" : "Create & copy link"}
          </button>
          <button
            disabled={busy || done}
            type="button"
            aria-expanded={emailMode}
            onClick={() => {
              tell("");
              toggle(!emailMode);
            }}
          >
            <svg viewBox="0 0 24 24" aria-hidden>
              <rect x="2" y="4" width="20" height="16" rx="3" />
              <path d="m3 6 9 7 9-7" />
            </svg>
            {done ? "Email accepted" : "Email report"}
          </button>
        </div>
      </div>
      {emailMode &&
        (available ? (
          <form
            className="mailform"
            onSubmit={(e) => {
              e.preventDefault();
              void run("send", new FormData(e.currentTarget));
            }}
          >
            <label>
              Recipient email address
              <input
                autoFocus
                required
                type="email"
                name="email"
                autoComplete="email"
                placeholder="recipient@example.com"
                defaultValue={recipient}
                readOnly={!!recipient}
                maxLength={254}
                pattern=".+@.+[.].+"
              />
            </label>
            <details>
              <summary>Company details (optional)</summary>
              <div className="mailfields">
                <label>
                  Company
                  <input
                    name="company"
                    autoComplete="organization"
                    maxLength={120}
                  />
                </label>
                <label>
                  Role
                  <input name="role" maxLength={80} />
                </label>
                <label>
                  Monthly API spend
                  <select name="spend">
                    <option value="">Choose a range</option>
                    {["Under $100", "$100–999", "$1,000–9,999", "$10,000+"].map(
                      (s) => (
                        <option key={s}>{s}</option>
                      ),
                    )}
                  </select>
                </label>
              </div>
            </details>
            {low && (
              <label className="optin">
                <input type="checkbox" name="alerts" />
                Join the price-drop alert waitlist
              </label>
            )}
            <p>
              We’ll save your contact details and email the cost breakdown to
              this address.
            </p>
            <button className="primary" disabled={busy}>
              {busy ? "Sending…" : "Send report"}
            </button>
          </form>
        ) : (
          <form
            className="mailform"
            onSubmit={(e) => {
              e.preventDefault();
              void run("compose", new FormData(e.currentTarget));
            }}
          >
            <label>
              Recipient email address
              <input required type="email" name="email" maxLength={254} />
            </label>
            <p>
              Automatic email is off. You can send the link from your own mail
              app.
            </p>
            <button disabled={busy} type="submit">
              Open email app ↗
            </button>
          </form>
        ))}
      <div role="status">{busy ? "Preparing your report…" : message}</div>
      {saved && (
        <>
          <div className="urlrow">
            <input
              aria-label="Report URL"
              ref={output}
              readOnly
              onFocus={(e) => e.target.select()}
              value={saved.url}
            />
            <a href={saved.url} target="_blank" rel="noreferrer">
              Open report ↗
            </a>
          </div>
          {local && (
            <p className="localnote">
              Local preview only. This link works on this computer while both
              servers are running.
            </p>
          )}
        </>
      )}
    </section>
  );
}
