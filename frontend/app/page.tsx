"use client";
import { useEffect, useState, useRef } from "react";
import type { Usage } from "./usage";
import Tools from "./tools";
import { Publish } from "./publish";
import Link from "next/link";
import { tasks, taskLabels, Model, Pick, request, money } from "./core";

const sample = {
  cachePercent: "",
  quality: "basic",
  task: "code generation",
  model_id: "",
  monthly_requests: "100000",
  input_tokens: "1000",
  output_tokens: "300",
  monthly_spend: "700",
};
type Form = typeof sample;
type Answer = {
  form: Form;
  bill: number;
  rows: Pick[];
  alternatives: Pick[];
  status: string;
};
function payload(f: Form, usage?: Usage) {
  const { cachePercent, ...rest } = f;
  const rate = Number(cachePercent) / 100;
  return {
    ...rest,
    monthly_requests: +f.monthly_requests,
    input_tokens: +f.input_tokens,
    output_tokens: +f.output_tokens,
    monthly_spend: f.monthly_spend === "" ? null : +f.monthly_spend,
    currently_cached: rate > 0,
    cache_hit_share: rate,
    repeated_prefix_share: rate > 0 ? 1 : 0,
    measured: usage
      ? { hits: usage.hits, misses: usage.misses, output: usage.output }
      : undefined,
  };
}
function name(id: string) {
  return id
    .split("/")
    .pop()!
    .split("-")
    .map(
      (s) =>
        ({ gpt: "GPT", oss: "OSS", deepseek: "DeepSeek" })[s] ||
        s[0].toUpperCase() + s.slice(1),
    )
    .join(" ")
    .replace(/(\d) (\d)(?= |$)/g, "$1.$2");
}
function Icon({ path }: { path: string }) {
  return (
    <svg
      width="18"
      height="18"
      fill="none"
      viewBox="0 0 24 24"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      <path d={path} />
    </svg>
  );
}
function CopyID({ id }: { id: string }) {
  const [message, set] = useState("");
  return (
    <button
      type="button"
      className="copyid"
      title={id}
      onClick={async () => {
        try {
          await navigator.clipboard.writeText(id);
          set("Copied");
        } catch {
          set(id);
        }
      }}
    >
      {message || (
        <>
          <Icon path="M8 8h12v13H8zM4 16H3V3h12v1" />
          Copy model ID
        </>
      )}
    </button>
  );
}
export default function Calculator() {
  const [multiple, multi] = useState(false);
  const [mode, switchMode] = useState(0);
  const [usage, imported] = useState<Usage>();
  async function upload(file: File) {
    read(true);
    notify("");
    fail("");
    try {
      if (file.size > 8388608)
        throw new Error("Choose a CSV or ZIP up to 8 MB.");
      const { parseUsage } = await import("./usage");
      const u = parseUsage(new Uint8Array(await file.arrayBuffer()));
      const input = u.hits + u.misses;
      const model = models.find(
        (m) =>
          m.id === u.model ||
          m.api_id === u.model ||
          m.id.split("/").pop() === u.model,
      );
      const next = {
        ...empty,
        task: form.task,
        quality: form.quality,
        model_id: model?.id ?? "",
        monthly_requests: String(u.requests),
        input_tokens: String(Math.round(input / u.requests)),
        output_tokens: String(Math.round(u.output / u.requests)),
        monthly_spend: u.bill === null ? "" : u.bill.toFixed(2),
        cachePercent: input ? ((100 * u.hits) / input).toFixed(4) : "0",
      };
      imported(u);
      save(next, true);
      show(undefined);
      period(false);
      notify(
        (model ? "" : "Select your model or enter a bill. ") +
          (u.bill === null ? "No price found. Check the baseline. " : "") +
          "Review the task and quality before comparing.",
      );
    } catch (e) {
      notify(
        (e instanceof Error ? e.message : "Unable to read this file.") +
          " The previous inputs are unchanged.",
      );
    } finally {
      read(false);
    }
  }
  const [prompt, write] = useState("");
  const [reading, read] = useState(false);
  const [note, notify] = useState("");
  const empty = {
    ...sample,
    task: "",
    quality: "",
    monthly_requests: "",
    input_tokens: "",
    output_tokens: "",
    monthly_spend: "",
  };
  const [form, set] = useState(empty),
    [models, load] = useState<Model[]>([]),
    [answer, show] = useState<Answer>(),
    [error, fail] = useState(""),
    [busy, wait] = useState(false),
    [year, period] = useState(false),
    [choice, select] = useState(0),
    [example, demo] = useState(false);
  const panel = useRef<HTMLElement>(null),
    sequence = useRef(0);
  function edit(k: keyof Form, v: string) {
    const keep =
      !!usage && ["quality", "task", "monthly_spend", "model_id"].includes(k);
    if (usage && !keep) {
      imported(undefined);
      show(undefined);
      notify("Using edited averages instead of the exact imported totals.");
    }
    save({ ...form, [k]: v }, keep);
  }
  async function fill() {
    read(true);
    notify("");
    fail("");
    try {
      const { lines } = await request("/api/v1/intake", { text: prompt });
      if (lines.length !== 1) {
        notify(
          "For more than one workload, open Multiple workloads and choose Describe it.",
        );
        return;
      }
      const { fields: x, warnings } = lines[0];
      imported(undefined);
      show(undefined);
      save({
        ...empty,
        monthly_spend: String(x.monthly_spend ?? ""),
        cachePercent:
          x.cache_hit_share == null
            ? ""
            : String(
                Number(
                  (
                    100 *
                    x.cache_hit_share *
                    (x.repeated_prefix_share ?? 1)
                  ).toFixed(6),
                ),
              ),
        task:
          tasks.includes(x.task) && x.task !== "classification/extraction"
            ? x.task
            : "",
        quality:
          (
            {
              must_stay_frontier: "frontier",
              good_enough: "adequate",
              cheapest_that_works: "basic",
            } as Record<string, string>
          )[x.quality] ??
          (["basic", "adequate", "frontier"].includes(x.quality)
            ? x.quality
            : ""),
        model_id: models.some((m) => m.id === x.model_id) ? x.model_id : "",
        monthly_requests: String(x.monthly_requests ?? ""),
        input_tokens: String(x.input_tokens ?? ""),
        output_tokens: String(x.output_tokens ?? ""),
      });
      switchMode(0);
      notify(
        [
          x.monthly_spend != null
            ? "Review the reported bill and usage before comparing."
            : "No monthly USD bill detected. Enter one or use your model’s estimated cost.",
          ...(warnings ?? []),
        ].join(" "),
      );
    } catch {
      notify(
        "We couldn’t read this description. Try again or enter the numbers manually. Your fields are unchanged.",
      );
    } finally {
      read(false);
    }
  }
  function save(next: Form, privateImport = false) {
    set(next);
    try {
      if (privateImport) localStorage.removeItem("tt-comparison");
      else localStorage.setItem("tt-comparison", JSON.stringify(next));
    } catch {}
    demo(false);
    fail("");
    sequence.current++;
    wait(false);
  }
  async function calculate(f: Form, initial = false) {
    const id = ++sequence.current;
    const bill = f.monthly_spend === "" ? null : Number(f.monthly_spend);
    if (bill === null && !f.model_id) {
      fail(
        "Choose a model that fits these token counts or enter your monthly bill.",
      );
      return;
    }
    if (+f.input_tokens + +f.output_tokens === 0) {
      fail("Enter input or output tokens above zero.");
      return;
    }
    wait(true);
    fail("");
    try {
      const data = await request(
        "/api/v2/alternatives",
        payload(f, initial ? undefined : usage),
      );
      if (id !== sequence.current) return;
      show({
        form: f,
        bill: Number(data.baseline),
        rows: data.shortlist,
        alternatives: data.alternatives,
        status: data.status,
      });
      select(0);
      if (!initial)
        requestAnimationFrame(() => {
          panel.current?.focus({ preventScroll: true });
          if (innerWidth <= 820)
            panel.current?.scrollIntoView({ block: "start" });
        });
    } catch (err) {
      if (id === sequence.current)
        fail(
          err instanceof Error && err.message !== "Failed to fetch"
            ? err.message
            : "Could not reach the API. Check the backend and retry.",
        );
    } finally {
      if (id === sequence.current) wait(false);
    }
  }
  useEffect(() => {
    request("/api/v1/models")
      .then((r) => load(r.models))
      .catch(() => load([]));

    try {
      const raw = localStorage.getItem("tt-comparison");
      if (raw) {
        const value = { cachePercent: "", ...JSON.parse(raw) };
        if (Object.keys(sample).every((k) => typeof value[k] === "string")) {
          set(value);
          demo(false);
        }
      }
    } catch {}
    const sync = () => multi(location.hash === "#multiple");
    sync();
    window.addEventListener("hashchange", sync);
    return () => {
      window.removeEventListener("hashchange", sync);
      sequence.current++;
    };
  }, []);
  const stale =
    answer &&
    (Object.keys(form) as (keyof Form)[]).some(
      (k) => answer.form[k] !== form[k],
    );
  const reported = answer?.form.monthly_spend !== "";
  const baselineLabel = year
    ? reported
      ? "Annualised bill"
      : "Est. annual cost"
    : reported
      ? "Reported bill"
      : "Estimated cost";
  const top = answer?.rows[choice],
    usd = (n: number) => money(Number(n) * (year ? 12 : 1));
  function field(
    k: "monthly_requests" | "input_tokens" | "output_tokens" | "monthly_spend",
    title: string,
  ) {
    const cash = k === "monthly_spend";
    return (
      <label>
        {title}
        <span className="box">
          {cash && <span>$</span>}
          <input
            type="number"
            inputMode={cash ? "decimal" : "numeric"}
            min={k === "monthly_requests" ? 1 : 0}
            max={cash ? 1e12 : k === "monthly_requests" ? 1e9 : 1050000}
            step={cash ? 0.01 : 1}
            required={!cash || !form.model_id}
            placeholder={
              cash
                ? form.model_id
                  ? "Use model rates"
                  : "Enter monthly bill"
                : "0"
            }
            value={form[k]}
            onChange={(e) => edit(k, e.target.value)}
          />
          {cash && <span>USD</span>}
        </span>
      </label>
    );
  }
  return (
    <>
      <div className="intro">
        <div>
          <h1>Compare AI model costs</h1>
          <p>
            See what the same API traffic would cost on other models that match
            your task and quality level.
          </p>
        </div>
        <a href={multiple ? "#single" : "#multiple"}>
          {multiple ? "← Single workload" : "Multiple workloads & discounts →"}
        </a>
      </div>
      {multiple && <Tools />}
      <main className="desk" hidden={multiple}>
        <div className="workspace">
          <form
            className="sheet entry"
            onSubmit={(e) => {
              e.preventDefault();
              demo(false);
              void calculate(form);
            }}
          >
            <div className="between">
              <h2>
                <Icon path="M3 7h4m4 0h10M3 17h10m4 0h4M7 4v6h4V4zM13 14v6h4v-6z" />
                Your workload
              </h2>
              <button
                disabled={reading}
                className="reset"
                type="button"
                onClick={() => {
                  try {
                    localStorage.removeItem("tt-comparison");
                  } catch {}
                  imported(undefined);
                  set(sample);
                  switchMode(0);
                  notify("");
                  demo(true);
                  period(false);
                  void calculate(sample, true);
                }}
              >
                Load example
              </button>
            </div>
            <div className="methods">
              {["Manual", "Describe usage", "Import CSV / ZIP"].map(
                (label, i) => (
                  <button
                    type="button"
                    key={label}
                    disabled={reading}
                    aria-pressed={mode === i}
                    onClick={() => {
                      switchMode(i);
                      notify("");
                    }}
                  >
                    {label}
                  </button>
                ),
              )}
            </div>
            {mode === 2 && (
              <div className="draft importBox">
                <label>
                  {usage
                    ? "Replace imported usage"
                    : "Import one month of usage"}
                  <input
                    onClick={(e) => {
                      e.currentTarget.value = "";
                    }}
                    type="file"
                    accept=".csv,.zip"
                    disabled={reading}
                    onChange={(e) => {
                      const file = e.target.files?.[0];

                      if (file) void upload(file);
                    }}
                  />
                </label>
                <p>
                  Choose a DeepSeek ZIP, amount CSV or use the{" "}
                  <a href="/usage-template.csv" download>
                    CSV template
                  </a>{" "}
                  with one model. Files stay in this browser. Only usage totals
                  and settings go to the calculator.
                </p>
                {reading && <p role="status">Reading usage…</p>}
              </div>
            )}
            {mode === 1 && (
              <div className="draft">
                <label>
                  Describe one workload
                  <textarea
                    rows={4}
                    disabled={reading}
                    value={prompt}
                    maxLength={8000}
                    onChange={(e) => write(e.target.value)}
                    placeholder="We summarise 20,000 articles a month, averaging 1,500 input and 200 output tokens per article."
                  />
                </label>
                <p>
                  Exclude sensitive data. AI will replace the fields below for
                  you to review.
                </p>
                <button
                  type="button"
                  disabled={reading || !prompt.trim()}
                  onClick={fill}
                >
                  {reading ? "Reading…" : "Fill in the form ↓"}
                </button>
              </div>
            )}
            {note && <p role="status">{note}</p>}
            <fieldset className="manualFields" disabled={reading}>
              <div className="twins">
                <label>
                  Task
                  <select
                    required
                    value={form.task}
                    onChange={(e) => edit("task", e.target.value)}
                  >
                    <option value="" disabled>
                      Select task
                    </option>
                    {tasks
                      .filter((t) => t !== "classification/extraction")
                      .map((t) => (
                        <option key={t} value={t}>
                          {t === "code generation"
                            ? "Coding & debugging"
                            : taskLabels[t]}
                        </option>
                      ))}
                  </select>
                </label>
                <label>
                  Quality level
                  <select
                    required
                    value={form.quality}
                    onChange={(e) => edit("quality", e.target.value)}
                  >
                    <option value="" disabled>
                      Select quality
                    </option>
                    <option value="basic">Basic · routine tasks</option>
                    <option value="adequate">Adequate · everyday work</option>
                    <option value="frontier">Frontier · demanding tasks</option>
                  </select>
                </label>
              </div>
              <label>
                Current model <small>Optional</small>
                <select
                  value={form.model_id}
                  onChange={(e) => edit("model_id", e.target.value)}
                >
                  <option value="">Enter my bill instead</option>
                  {models.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.provider} / {name(m.id)}
                    </option>
                  ))}
                </select>
              </label>
              {field("monthly_requests", "Requests per month")}
              <div>
                <b>Average tokens per request</b>
                <div className="pair">
                  {field("input_tokens", "Input · prompt")}
                  {field("output_tokens", "Output · reply")}
                </div>
              </div>
              <label>
                Cached input <small>% of input tokens</small>
                <span className="box">
                  <input
                    type="number"
                    min="0"
                    max="100"
                    step="any"
                    placeholder="0"
                    value={form.cachePercent}
                    onChange={(e) => edit("cachePercent", e.target.value)}
                  />
                  %
                </span>
              </label>
              <div>
                {field("monthly_spend", "Actual monthly bill")}
                {form.model_id && (
                  <p>
                    Your bill takes priority. Leave blank to estimate it from
                    usage.
                  </p>
                )}
              </div>
              <button className="run" disabled={busy}>
                {busy ? "Calculating…" : "Compare models"}{" "}
                <Icon path="M4 12h16m-6-6 6 6-6 6" />
              </button>
            </fieldset>
            {error && <p role="alert">{error}</p>}
          </form>
          <section
            className="sheet outcome"
            ref={panel}
            tabIndex={-1}
            aria-live="polite"
          >
            <div className="between">
              <h2>
                {example
                  ? "Example results"
                  : stale || !answer
                    ? "Usage summary"
                    : "Cost comparison"}
              </h2>
              {answer && !stale && (
                <div className="switch">
                  {["Monthly", "Yearly"].map((t, i) => (
                    <button
                      key={t}
                      aria-pressed={year === !!i}
                      onClick={() => period(!!i)}
                    >
                      {t}
                    </button>
                  ))}
                </div>
              )}
            </div>
            {answer && !stale && !error && !busy && (
              <p className="costBasis">
                <strong>
                  {example
                    ? "Example bill"
                    : reported
                      ? "Reported monthly bill"
                      : "Estimated monthly cost"}{" "}
                  · {money(answer.bill)}
                </strong>
                {reported
                  ? "Using the bill provided, including any discounts."
                  : "Calculated from model rates and cache usage. Enter your bill to override this estimate."}
                {year && " Annual figures assume 12 identical months."}
              </p>
            )}
            {usage && (
              <div className="breakdown">
                <div className="between">
                  <b>Imported usage</b>
                  <button
                    type="button"
                    className="reset"
                    onClick={() => {
                      imported(undefined);
                      save(empty);
                      notify("");
                      show(undefined);
                      switchMode(2);
                    }}
                  >
                    Clear import
                  </button>
                </div>
                <dl>
                  {[
                    ["Model requests", usage.requests],
                    ["Function calls (excluded from averages)", usage.calls],
                    ["Cached input", usage.hits],
                    ["Uncached input", usage.misses],
                    ["Total input", usage.hits + usage.misses],
                    ["Output", usage.output],
                    ["Total tokens", usage.hits + usage.misses + usage.output],
                  ].map(([label, n]) => (
                    <div key={label}>
                      <dt>{label}</dt>
                      <dd>{n.toLocaleString("en-US")}</dd>
                    </div>
                  ))}
                </dl>
                <p>
                  Cache hit rate <b>{Number(form.cachePercent).toFixed(2)}%</b>
                  {usage.bill !== null && (
                    <>
                      {" "}
                      · Export cost <b>{money(usage.bill)}</b>
                    </>
                  )}
                  . Prices use exact totals. Per-request fields are rounded.
                </p>
              </div>
            )}
            {+form.cachePercent > 0 && (
              <p className="cacheNote">
                Estimates assume the same cache hit rate where cached rates are
                available. Other models use standard rates. Peak rates apply
                when prices vary by time. Your bill takes priority.
              </p>
            )}
            {busy ? (
              <div className="pause">Comparing costs…</div>
            ) : error || stale || !answer ? (
              <div className="guide">
                {!usage && (
                  <div className="total">
                    <span>Monthly tokens</span>
                    <strong>
                      {form.monthly_requests &&
                      form.input_tokens &&
                      form.output_tokens
                        ? (
                            +form.monthly_requests *
                            (+form.input_tokens + +form.output_tokens)
                          ).toLocaleString("en-US")
                        : "—"}
                    </strong>
                    <p>Monthly requests × average tokens per request</p>
                    <svg viewBox="0 0 154 96" aria-hidden="true">
                      {[23, 36, 30, 55, 44, 70, 88].map((h, i) => (
                        <rect
                          key={i}
                          x={i * 22}
                          y={96 - h}
                          width="15"
                          height={h}
                          rx="4"
                          fill={i === 6 ? "#bdffa5" : "#58bf99"}
                          opacity={0.35 + i * 0.1}
                        />
                      ))}
                    </svg>
                  </div>
                )}
                <h3>
                  {stale
                    ? "Inputs changed. Compare again to update costs."
                    : "How the comparison works"}
                </h3>
                {[
                  [
                    "Choose a quality level",
                    "Use Basic for routine tasks, Adequate for everyday work or Frontier for demanding tasks.",
                  ],
                  [
                    "Set your starting cost",
                    "Enter your monthly bill or choose your current model to estimate it from token prices.",
                  ],
                  [
                    "Compare potential savings",
                    "See estimates in USD, switch between monthly and yearly costs, and select a model to inspect its savings.",
                  ],
                ].map(([title, body], i) => (
                  <div className="step" key={title}>
                    <span>{i + 1}</span>
                    <div>
                      <b>{title}</b>
                      <p>{body}</p>
                    </div>
                  </div>
                ))}
                <Link href="/rankings">Explore model rankings →</Link>
              </div>
            ) : !top ? (
              answer.status === "already_optimised" ? (
                <div className="checked">
                  <div className="recommend">
                    <h3>Already optimised</h3>
                    <p>
                      No model we could price in the selected tier beats your{" "}
                      {year ? "yearly" : "monthly"} cost of{" "}
                      <b>{usd(answer.bill)}</b> for this task.
                    </p>
                    <p>
                      Estimated savings <b>{usd(0)}</b>
                    </p>
                  </div>
                  <h4>Alternatives checked</h4>
                  {answer.alternatives.map((row) => (
                    <div className="priceLine" key={row.model_id}>
                      <div>
                        <a
                          href={row.pricing_source}
                          target="_blank"
                          rel="noreferrer"
                        >
                          {name(row.model_id)} ↗
                        </a>
                        <small>
                          {row.cache ? "Cache pricing" : "Standard rates"}
                        </small>
                      </div>
                      <b>{usd(row.monthly_cost)}</b>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="pause">
                  <h3>No comparable models</h3>
                  <p>
                    We couldn’t price another model in this tier for your
                    workload. Savings are unknown. Check the token limits or
                    review the rankings.
                  </p>
                  <Link href="/rankings">View model rankings →</Link>
                </div>
              )
            ) : (
              <>
                <div className="recommend">
                  <div className="caption">
                    <span>
                      {choice === 0
                        ? "Lowest estimated cost"
                        : "Selected alternative"}
                    </span>
                    <CopyID key={top.model_id} id={top.model_id} />
                  </div>
                  <h3>{name(top.model_id)}</h3>
                  <p>
                    {top.quality_tier} · {top.use}
                  </p>
                  <div className="figures">
                    <div>
                      {baselineLabel}
                      <strong>{usd(answer.bill)}</strong>
                    </div>
                    <div>
                      {year ? "Yearly" : "Monthly"} cost
                      <strong>{usd(top.monthly_cost)}</strong>
                    </div>
                    <div>
                      {year ? "Annual savings" : "Monthly savings"}
                      <strong>
                        {usd(top.difference!)}{" "}
                        <small>
                          ↓{" "}
                          {Math.round(
                            (1000 * Number(top.difference)) / answer.bill,
                          ) / 10}
                          %
                        </small>
                      </strong>
                    </div>
                  </div>
                </div>
                <div className="between graphhead">
                  <h4>{year ? "Yearly" : "Monthly"} cost comparison</h4>
                  <small>Select a model</small>
                </div>
                <div className="bars">
                  <div className="barrow">
                    <span>
                      {form.model_id ? name(form.model_id) : "Reported bill"}
                    </span>
                    <i>
                      <em />
                    </i>
                    <b>{usd(answer.bill)}</b>
                  </div>
                  {answer.rows.map((r, i) => (
                    <button
                      key={r.model_id}
                      className="barrow"
                      onClick={() => select(i)}
                      aria-pressed={choice === i}
                    >
                      <span>{name(r.model_id)}</span>
                      <i>
                        <em
                          style={{
                            width:
                              (100 * Number(r.monthly_cost)) / answer.bill +
                              "%",
                          }}
                        />
                      </i>
                      <b>{usd(r.monthly_cost)}</b>
                    </button>
                  ))}
                </div>
                <div className="why">
                  <Icon path="M12 22a10 10 0 1 1 0-20 10 10 0 1 1 0 20M12 11v5m0-9v.2" />
                  <div>
                    {top.qualified
                      ? "Meets the registry quality threshold."
                      : top.trade_off}{" "}
                    <a href={top.source} target="_blank" rel="noreferrer">
                      Evidence
                    </a>
                    <p>
                      Estimates assume equal token usage at{" "}
                      {top.cache ? "cache-adjusted" : "standard"}{" "}
                      <a
                        href={top.pricing_source}
                        target="_blank"
                        rel="noreferrer"
                      >
                        list prices
                      </a>
                      .
                    </p>
                  </div>
                </div>
              </>
            )}
          </section>
        </div>
        {answer &&
          !stale &&
          !busy &&
          !error &&
          !example &&
          answer.status !== "no_match" && (
            <div className="savebox">
              <p>
                {!top
                  ? "Save a summary of this comparison."
                  : Number(top?.difference ?? 0) > 1000
                    ? "Ask Meterline about committed capacity. Its hypothetical 20% discount is separate."
                    : Number(top?.difference ?? 0) < 50
                      ? "Limited potential savings. Open Multiple workloads for caching or batch discounts."
                      : "Estimated annual savings · " +
                        money(12 * Number(top?.difference ?? 0))}
              </p>
              {Number(top?.difference ?? 0) > 1000 &&
                process.env.NEXT_PUBLIC_BOOKING_URL && (
                  <a href={process.env.NEXT_PUBLIC_BOOKING_URL}>
                    Book a Meterline call →
                  </a>
                )}

              <Publish
                key={JSON.stringify(payload(form, usage)) + choice}
                selected={top?.model_id ?? ""}
                low={Number(top?.difference ?? 0) < 50}
                lines={[payload(form, usage)]}
              />
            </div>
          )}
        {answer && !stale && (
          <div className="deskfoot">
            <Link href="/rankings">View model rankings →</Link>
          </div>
        )}
      </main>
    </>
  );
}
