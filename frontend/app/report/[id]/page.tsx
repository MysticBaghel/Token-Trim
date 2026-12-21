import { read, usd, type Props } from "./data";
import { PrintReport } from "./print";
import Link from "next/link";
export async function generateMetadata(p: Props) {
  const r = await read(p);
  const title =
    usd(r.monthly_savings) + " estimated monthly savings | TokenTrim";
  const site = (process.env.PUBLIC_SITE_URL || "http://localhost:3000").replace(
    /\/+$/,
    "",
  );
  const url = site + "/report/" + (await p.params).id;
  const description =
    "Compare " +
    usd(r.baseline) +
    " in monthly costs with a projected " +
    usd(r.optimized) +
    ".";
  const images = [
    { url: url + "/image", width: 1200, height: 630, alt: title },
  ];
  return {
    title,
    description,
    robots: { index: false, follow: false },
    openGraph: { title, description, url, images },
    twitter: { card: "summary_large_image", title, description, images },
  };
}
export default async function Report(p: Props) {
  const r = await read(p);
  return (
    <main className="snapshot">
      <div className="sharehead">
        <div>
          <small>TOKENTRIM &nbsp; / &nbsp; SHARED REPORT</small>
          <h1>API cost estimate</h1>
        </div>
        <PrintReport />
      </div>
      <div className="receipt">
        <div className="receiptmain">
          <div>
            Potential monthly savings<strong>{usd(r.monthly_savings)}</strong>
          </div>
          <div>
            Potential annual savings<strong>{usd(r.annual_savings)}</strong>
          </div>
        </div>
        {["baseline", "optimized"].map((k, i) => (
          <div className="receiptbar" key={k}>
            <span>
              {i
                ? "Projected"
                : r.baseline_source === "reported"
                  ? "Reported"
                  : r.baseline_source === "estimated"
                    ? "Estimated"
                    : "Current"}{" "}
              / month
            </span>
            <i>
              <b
                style={{
                  width: (+r.baseline ? (100 * +r[k]) / +r.baseline : 0) + "%",
                }}
              />
            </i>
            <strong>{usd(r[k])}</strong>
          </div>
        ))}
      </div>
      <h2>Workload breakdown</h2>
      {r.lines.map((l: Record<string, string>, i: number) => (
        <article key={i}>
          <div className="sharehead">
            <h3>{l.task}</h3>
            <b>
              {usd(l.baseline)} → {usd(l.optimized)} / mo
            </b>
          </div>
          <p>
            {l.model_id}
            {l.selected ? " → " + l.selected : ""}
          </p>
          <p>
            {Number(l.monthly_requests).toLocaleString("en-US")} requests /
            month{" "}
            {l.input_tokens != null && (
              <>
                {" "}
                · {Number(l.input_tokens).toLocaleString("en-US")} input and{" "}
                {Number(l.output_tokens).toLocaleString("en-US")} output tokens
                per request
              </>
            )}
          </p>
          <div className="verdict">{l.recommendation}</div>
        </article>
      ))}
      <p>
        Pricing snapshot {r.registry_version}. Test quality and billed token
        counts before switching.
      </p>
      <Link href="/">Calculate your own costs →</Link>
    </main>
  );
}
