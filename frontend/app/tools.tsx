"use client";
import { Publish } from "./publish";
import { useEffect, useState } from "react";
import {
  tasks,
  Model,
  money,
  taskLabels,
  standardCost,
  request,
  Pick,
} from "./core";
const qualities = ["frontier", "adequate", "basic"];
const qualityLabels: Record<string, string> = {
  frontier: "Frontier — highest quality",
  adequate: "Adequate — good enough",
  basic: "Basic — cheapest that works",
};
const qualityAliases: Record<string, string> = {
  must_stay_frontier: "frontier",
  good_enough: "adequate",
  cheapest_that_works: "basic",
};
const normalizeQuality = (line: Line): Line => ({
  ...line,
  quality: qualityAliases[String(line.quality)] ?? line.quality,
});
const leverHints: Record<string, string> = {
  caching:
    "Requires repeated prefix and cache hit fractions in Advanced levers, plus cache pricing for the model.",
  batch:
    "Requires a batch eligible fraction in Advanced levers and batch pricing for the model.",
  routing:
    "Requires an easy request fraction and an eligible or user-validated easy model.",
};
const leverLabels: Record<string, string> = {
  replacement: "Model swap",
  routing: "Routing",
  caching: "Prompt caching",
  batch: "Batch API",
};
const numeric = [
  "monthly_requests",
  "input_tokens",
  "output_tokens",
  "repeated_prefix_share",
  "cache_hit_share",
  "batch_eligible_share",
  "peak_share",
  "easy_share",
];
const labels: Record<string, string> = {
  monthly_requests: "Monthly requests",
  input_tokens: "Input tokens / request",
  output_tokens: "Output tokens / request",
  repeated_prefix_share: "Repeated prefix fraction",
  cache_hit_share: "Cache hit fraction",
  batch_eligible_share: "Batch eligible fraction",
  peak_share: "Peak traffic fraction",
  easy_share: "Easy request fraction",
};
type Overrides = Record<string, Record<string, number>>;
type Line = Record<string, string | number | boolean | string[] | Overrides>;
type RankRow = {
  coverage: number;
  rank: number | null;
  model_id: string;
  provider: string;
  quality_tier: string;
  evidence: string;
  example_cost: number;
  price_current: boolean;
  input_price: number;
  output_price: number;
  blended_cost_per_million: number;
  value_score: number | null;
  pricing_source?: string;
  benchmark_sources?: string[];
  benchmark_reason?: string;
};
type Alternative = {
  coverage: number;
  confidence: string;
  configuration?: { effort?: string; harness?: string };
  benchmark_sources?: string[];
  cache: boolean;
  batch: boolean;
  model_id: string;
  optimized_cost: number;
  quality_tier: string;
  trade_off: string;
  pricing_source: string;
  benchmark_score?: number | null;
  value_score?: number | null;
  value_rank?: number | null;
  eligible_value_rank?: number | null;
  performance_rank?: number | null;
  cost_rank?: number | null;
};
type UnverifiedOption = {
  optimized_cost?: number;
  reason?: string;
  model_id: string;
  standard_cost: number;
  pricing_source: string;
};
type ResultLine = {
  shortlist?: Pick[];
  comparison_spend?: number;
  recommendations?: Record<string, Alternative | null>;
  warnings?: string[];
  quality_tolerance?: number;
  rejected_models?: Record<string, string>;
  task?: string;
  status: "savings_found" | "no_quality_evidence" | "already_optimal";
  unverified_options: UnverifiedOption[];
  model_id: string;
  recommendation: string;
  baseline: number;
  optimized: number;
  alternatives: Pick[];
  pricing_sources: string[];
  best_value?: {
    model_id: string;
    optimized_cost: number;
    quality_tier: string;
    benchmark_score?: number | null;
    value_score?: number | null;
    value_rank?: number | null;
    eligible_value_rank?: number | null;
    trade_off: string;
  } | null;
};
type Result = {
  baseline: number;
  optimized: number;
  monthly_savings: number;
  annual_savings: number;
  savings_percentage: number;
  registry_version: string;
  logic_engine?: string;
  hypothetical_commitment_savings: number;
  savings_by_lever: Record<string, number>;
  assumptions: string[];
  lines: ResultLine[];
};
type Draft = {
  fields: Line;
  provenance: Record<string, string>;
  warnings: string[];
};
const blank = (): Line => ({
  model_id: "",
  monthly_requests: 100000,
  input_tokens: 1000,
  output_tokens: 300,
  task: "chat",
  quality: "adequate",
  repeated_prefix_share: 0,
  cache_hit_share: 0,
  batch_eligible_share: 0,
  peak_share: 1,
  easy_share: 0,
  currently_cached: false,
  currently_batched: false,
  validated_alternatives: [],
  validated_easy_models: [],
});
const rate = (n: number) =>
  "$" +
  Number(n).toLocaleString("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 6,
  });
const short = (n: number | null | undefined) =>
  n === null || n === undefined
    ? "—"
    : new Intl.NumberFormat("en-US", { maximumFractionDigits: 2 }).format(
        Number(n),
      );
const count = (n: number) => n.toLocaleString("en-US");
function TierBadge({ tier }: { tier: string }) {
  return <span className={`tier tier-${tier}`}>{tier}</span>;
}
function ModelPicker({
  label,
  value,
  models,
  onChange,
}: {
  label: string;
  value: string[];
  models: Model[];
  onChange: (v: string[]) => void;
}) {
  const selected = value ?? [];
  return (
    <fieldset className="model-picker">
      <legend>{label}</legend>
      <div className="picker-grid">
        {selected.map((id) => (
          <button
            type="button"
            key={id}
            className="pick on"
            aria-label={`Remove ${id} from ${label}`}
            onClick={() => onChange(selected.filter((v) => v !== id))}
          >
            {id} ×
          </button>
        ))}
      </div>
      <select
        aria-label={`Add ${label.toLowerCase()}`}
        value=""
        onChange={(e) => {
          if (e.target.value) onChange([...selected, e.target.value]);
        }}
      >
        <option value="">+ Add model</option>
        {models
          .filter((m) => !selected.includes(m.id))
          .map((m) => (
            <option key={m.id} value={m.id}>
              {m.id}
            </option>
          ))}
      </select>
      <p className="muted picker-help">
        Only add models you have tested on representative prompts.
      </p>
    </fieldset>
  );
}

function Picks({ rows }: { rows: Pick[] }) {
  if (!rows.length)
    return (
      <p className="picknotice">
        No matching alternatives at these settings. Check the spend, token
        limits or filters.
      </p>
    );
  return (
    <div className="picks">
      {rows.map((r, i) => (
        <article key={r.model_id}>
          <div className="pickline">
            <span>0{i + 1}</span>
            <small>
              {r.qualified
                ? "Meets " + r.quality_tier + " filter"
                : r.quality_tier + " · trial"}
            </small>
          </div>
          <h3>{r.model_id.split("/").pop()}</h3>
          <p>{r.use}</p>
          <small>{r.trade_off}</small>
          <div className="amount">
            {money(Number(r.monthly_cost))}
            <small> / month</small>
          </div>
          {r.difference != null && (
            <strong>
              {Number(r.difference) > 0
                ? "Save"
                : Number(r.difference) < 0
                  ? "Extra cost"
                  : "Same cost"}{" "}
              {money(Math.abs(Number(r.difference)))}/mo
            </strong>
          )}
          <small>
            {r.cache ? "With caching " : ""}
            {r.batch ? "With batching" : ""}
          </small>
          <footer>
            <a href={r.source} target="_blank" rel="noreferrer">
              {r.evidence} ↗
            </a>
            <a href={r.pricing_source} target="_blank" rel="noreferrer">
              {r.model_id.split("/")[0]} rates ↗
            </a>
          </footer>
        </article>
      ))}
    </div>
  );
}
export default function Tools({ index = false }: { index?: boolean }) {
  const [query, setQuery] = useState(""),
    [providerFilter, setProviderFilter] = useState<string[]>([]),
    [tierFilter, setTierFilter] = useState<string[]>([]),
    [rankError, setRankError] = useState(""),
    [registryVersion, setRegistryVersion] = useState("");
  const [models, setModels] = useState<Model[]>([]),
    [rankings, setRankings] = useState<Record<string, RankRow[]>>({}),
    [rankTask, setRankTask] = useState(tasks[0]),
    [lines, setLines] = useState<Line[]>([blank()]),
    [drafts, setDrafts] = useState<Draft[]>([]),
    [mode, setMode] = useState("manual"),
    [prompt, setPrompt] = useState(""),
    [ready, setReady] = useState(false),
    [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [result, setResult] = useState<Result | null>(null),
    [confirmed, setConfirmed] = useState(false);
  useEffect(() => {
    request("/api/v1/models")
      .then((d) => {
        setModels(d.models);
        setRegistryVersion(d.version);
      })
      .catch((e) => setError(e.message));
    if (index)
      request("/api/v2/rankings")
        .then((d) => setRankings(d.tasks))
        .catch((e) => setRankError(e.message));
    if (index) return;
    try {
      const saved = JSON.parse(localStorage.getItem("tokentrim-v1") || "null");
      if (Array.isArray(saved) && saved.length > 0 && saved.length <= 20)
        setLines(saved.map(normalizeQuality));
    } catch {}
    setReady(true);
  }, []);
  useEffect(() => {
    if (ready)
      try {
        localStorage.setItem("tokentrim-v1", JSON.stringify(lines));
      } catch {}
  }, [lines, ready]);
  function update(i: number, k: string, v: Line[string]) {
    setLines((old) =>
      old.map((l, j) =>
        j === i
          ? {
              ...l,
              ...(k === "task" ? { harness: "general" } : {}),
              ...([
                "task",
                "model_id",
                "reasoning",
                "quality",
                "harness",
                "required_capabilities",
                "usage",
              ].includes(k)
                ? { validated_alternatives: [], validated_easy_models: [] }
                : {}),
              [k]: k === "monthly_spend" && v === "" ? undefined : v,
            }
          : l,
      ),
    );
    setConfirmed(false);
    setResult(null);
  }
  async function extract() {
    setBusy(true);
    setError("");
    try {
      const d = await request("/api/v1/intake", { text: prompt });
      setDrafts(d.lines);
      setLines(
        d.lines.map((x: Draft) =>
          normalizeQuality({
            ...blank(),
            ...Object.fromEntries(
              [
                "model_id",
                "monthly_requests",
                "input_tokens",
                "output_tokens",
                "task",
                "quality",
              ].map((k) => [k, ""]),
            ),
            ...x.fields,
          }),
        ),
      );
      setConfirmed(false);
      setResult(null);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function calculate(workload: Line[] = lines) {
    setBusy(true);
    setError("");
    try {
      const data = await request("/api/v2/calculate", { lines: workload });
      setResult(data);
      setTimeout(
        () =>
          document
            .getElementById("results")
            ?.scrollIntoView({ behavior: "smooth" }),
        50,
      );
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  function validateAndCalculate(i: number, modelId: string) {
    const next = lines.map((l, j) =>
      j === i
        ? {
            ...l,
            validated_alternatives: Array.from(
              new Set([
                ...((l.validated_alternatives as string[]) ?? []),
                modelId,
              ]),
            ),
          }
        : l,
    );
    setLines(next);
    setResult(null);
    void calculate(next);
  }
  const noEvidence =
    !!result &&
    Number(result.monthly_savings) === 0 &&
    result.lines.some((l) => l.status === "no_quality_evidence");
  const valid = lines.every(
    (l) =>
      models.some((m) => m.id === l.model_id) &&
      tasks.includes(String(l.task)) &&
      qualities.includes(String(l.quality)) &&
      numeric.every(
        (k, i) =>
          typeof l[k] === "number" &&
          Number(l[k]) >= 0 &&
          (i < 3
            ? Number.isInteger(l[k]) &&
              Number(l[k]) <= (i === 0 ? 1e9 : 1050000)
            : Number(l[k]) <= 1),
      ),
  );
  const providers = Array.from(new Set(models.map((m) => m.provider)));
  const rankRows = (rankings[rankTask] ?? []).filter(
    (r) =>
      (!query.trim() ||
        `${r.model_id} ${r.provider}`
          .toLowerCase()
          .includes(query.trim().toLowerCase())) &&
      (!providerFilter.length || providerFilter.includes(r.provider)) &&
      (!tierFilter.length || tierFilter.includes(r.quality_tier)),
  );
  const totalRequests = lines.reduce(
    (n, l) =>
      n + (typeof l.monthly_requests === "number" ? l.monthly_requests : 0),
    0,
  );
  const costs = lines.map((l) =>
    standardCost(
      l,
      models.find((m) => m.id === l.model_id),
    ),
  );
  const totalListCost = costs.every((n) => n !== null)
    ? costs.reduce<number>((a, n) => a + (n ?? 0), 0)
    : null;
  const taskMix = tasks
    .map((t) => ({
      name: t,
      count: lines
        .filter((l) => l.task === t)
        .reduce(
          (a, l) =>
            a +
            (typeof l.monthly_requests === "number" ? l.monthly_requests : 0),
          0,
        ),
    }))
    .filter((t) => t.count > 0);
  const toggleFilter = (v: string, old: string[], set: (a: string[]) => void) =>
    set(old.includes(v) ? old.filter((x) => x !== v) : [...old, v]);
  const rankedCount = rankRows.filter((r) => r.rank !== null).length;
  return (
    <>
      <main>
        {index ? (
          <section className="section models-section" id="models">
            <div className="section-head">
              <div>
                <h2>Model rankings</h2>
              </div>
              <p className="section-note">
                Three options per tier, sorted by estimated cost for 10,000
                example requests. Tier placements are judgments. Open the source
                to check the evidence.
              </p>
            </div>
            <div className="index-layout">
              <aside className="index-filters">
                <label className="field">
                  Search
                  <input
                    type="search"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder="Model or provider"
                  />
                </label>
                <label className="field">
                  Task
                  <select
                    value={rankTask}
                    onChange={(e) => setRankTask(e.target.value)}
                  >
                    {tasks.map((t) => (
                      <option key={t} value={t}>
                        {taskLabels[t]}
                      </option>
                    ))}
                  </select>
                </label>
                <fieldset>
                  <legend>Providers</legend>
                  {providers.map((v) => (
                    <label className="check" key={v}>
                      <input
                        type="checkbox"
                        checked={providerFilter.includes(v)}
                        onChange={() =>
                          toggleFilter(v, providerFilter, setProviderFilter)
                        }
                      />
                      {v}
                    </label>
                  ))}
                </fieldset>
                <fieldset>
                  <legend>Quality tier</legend>
                  {["frontier", "adequate", "basic"].map((v) => (
                    <label className="check" key={v}>
                      <input
                        type="checkbox"
                        checked={tierFilter.includes(v)}
                        onChange={() =>
                          toggleFilter(v, tierFilter, setTierFilter)
                        }
                      />
                      {v}
                    </label>
                  ))}
                </fieldset>
                <button
                  className="btn-small"
                  type="button"
                  onClick={() => {
                    setQuery("");
                    setProviderFilter([]);
                    setTierFilter([]);
                  }}
                >
                  Clear filters
                </button>
              </aside>
              <div className="leaderboard-shell">
                <div className="leaderboard-top">
                  <span className="leaderboard-count">
                    {rankRows.length} models · {rankedCount} ranked
                  </span>
                  <span className="mono muted">USD / 1M tokens</span>
                </div>
                <div
                  className="table-wrap"
                  tabIndex={0}
                  role="region"
                  aria-label="Model index table, scroll horizontally if needed"
                >
                  <table className="leaderboard">
                    <thead>
                      <tr>
                        <th scope="col">Rank</th>
                        <th scope="col">Model</th>
                        <th scope="col">Tier</th>
                        <th scope="col">Basis</th>
                        <th scope="col">Input / output</th>
                        <th scope="col">Example bill</th>
                      </tr>
                    </thead>
                    <tbody>
                      {rankRows.map((r) => (
                        <tr key={r.model_id}>
                          <td>
                            <span
                              className={`rank ${r.rank !== null && r.rank <= 3 ? "top" : ""}`}
                            >
                              {r.rank ?? "—"}
                            </span>
                          </td>
                          <td>
                            <span className="model-name">{r.model_id}</span>
                            <span className="provider">{r.provider}</span>
                            {r.pricing_source && (
                              <a
                                className="source-link"
                                href={r.pricing_source}
                                target="_blank"
                                rel="noreferrer"
                              >
                                Rate card ↗
                              </a>
                            )}
                          </td>
                          <td>
                            <TierBadge tier={r.quality_tier} />
                          </td>
                          <td>
                            <span
                              className="score-cell"
                              title={r.benchmark_reason}
                            >
                              {r.evidence}
                            </span>
                            {r.benchmark_sources?.length ? (
                              <a
                                className="source-link"
                                href={r.benchmark_sources[0]}
                                target="_blank"
                                rel="noreferrer"
                              >
                                Evidence ↗
                              </a>
                            ) : null}
                          </td>
                          <td>
                            <span className="price">
                              {rate(r.input_price)} / {rate(r.output_price)}
                            </span>
                          </td>
                          <td>
                            <span className="value">
                              {r.price_current
                                ? money(r.example_cost)
                                : "Refresh rates"}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                  {!rankRows.length && (
                    <p className="muted leaderboard-empty">
                      {rankError
                        ? `Unable to load rankings: ${rankError}`
                        : Object.keys(rankings).length
                          ? "No models match these filters."
                          : "Loading the registry…"}
                    </p>
                  )}
                </div>
                <div className="leaderboard-note">
                  Each task uses its own example token counts. Your actual bill
                  depends on input and output length. Rates assume peak traffic.
                </div>
              </div>
            </div>
          </section>
        ) : (
          <>
            <section className="section" id="workload">
              <div className="section-head">
                <div>
                  <h2>Multiple workloads</h2>
                </div>
                <p className="section-note">
                  Use average monthly traffic and tokens per request. AI intake
                  is optional; the calculator works without it.
                </p>
              </div>
              <div className="tabs" role="tablist" aria-label="Input mode">
                <button
                  type="button"
                  role="tab"
                  aria-selected={mode === "manual"}
                  className={`tab ${mode === "manual" ? "active" : ""}`}
                  onClick={() => setMode("manual")}
                >
                  Manual input
                </button>
                <button
                  type="button"
                  role="tab"
                  aria-selected={mode === "ai"}
                  className={`tab ${mode === "ai" ? "active" : ""}`}
                  onClick={() => setMode("ai")}
                >
                  Describe it
                </button>
              </div>
              {mode === "ai" && (
                <div className="panel ai-panel">
                  <div className="ai-head">
                    <div>
                      <span className="eyebrow">Plain English</span>
                      <h3>Describe the job. We'll draft the lines.</h3>
                    </div>
                  </div>
                  <label className="field">
                    Describe your LLM usage
                    <textarea
                      value={prompt}
                      maxLength={8000}
                      onChange={(e) => setPrompt(e.target.value)}
                      placeholder="We use Claude Sonnet for 100,000 coding requests per month…"
                    />
                  </label>
                  <div className="ai-foot">
                    <p>
                      Don't include confidential data. Extracted fields are
                      shown for review before any cost is calculated.
                    </p>
                    <button
                      type="button"
                      className="btn-primary"
                      disabled={busy || !prompt.trim()}
                      onClick={extract}
                    >
                      Draft my workload <span aria-hidden="true">→</span>
                    </button>
                  </div>
                </div>
              )}
              <form
                className="workload-form"
                onSubmit={(e) => {
                  e.preventDefault();
                  if (!busy && valid && (!drafts.length || confirmed))
                    void calculate();
                }}
              >
                <div className="workload-lines">
                  <fieldset className="workload-fields" disabled={busy}>
                    {lines.map((l, i) => (
                      <div className="panel line-card" key={i}>
                        <div className="linehead">
                          <div className="line-index">
                            <span>Line {String(i + 1).padStart(2, "0")}</span>
                            <strong>
                              {String(l.model_id || "New workload")}
                            </strong>
                          </div>
                          <div className="line-actions">
                            <button
                              type="button"
                              className="btn-small"
                              disabled={lines.length >= 20}
                              onClick={() => {
                                setLines([...lines, { ...l }]);
                                setDrafts((old) =>
                                  old.length
                                    ? [
                                        ...Array.from(
                                          { length: lines.length },
                                          (_, j) =>
                                            old[j] ?? {
                                              fields: {},
                                              provenance: {},
                                              warnings: [],
                                            },
                                        ),
                                        old[i] ?? {
                                          fields: {},
                                          provenance: {},
                                          warnings: [],
                                        },
                                      ]
                                    : old,
                                );
                                setConfirmed(false);
                                setResult(null);
                              }}
                            >
                              Duplicate
                            </button>
                            <button
                              type="button"
                              className="btn-small btn-danger"
                              disabled={lines.length === 1}
                              onClick={() => {
                                setLines(lines.filter((_, j) => i !== j));
                                setDrafts((old) =>
                                  old.filter((_, j) => i !== j),
                                );
                                setConfirmed(false);
                                setResult(null);
                              }}
                            >
                              Remove
                            </button>
                          </div>
                        </div>
                        {drafts[i] && (
                          <div className="notice">
                            <strong>Review extracted values.</strong>{" "}
                            {Object.entries(drafts[i].provenance)
                              .filter(([, v]) => v !== "explicit")
                              .map(([k, v]) => (
                                <span className="tag" key={k}>
                                  {k} · {v}
                                </span>
                              ))}
                            {drafts[i].warnings.join(" ")}
                          </div>
                        )}
                        <div className="fields fields-top">
                          <label className="field">
                            Model
                            <select
                              required
                              value={String(l.model_id)}
                              onChange={(e) =>
                                update(i, "model_id", e.target.value)
                              }
                            >
                              <option value="">Select model</option>
                              {models.map((m) => (
                                <option key={m.id}>{m.id}</option>
                              ))}
                            </select>
                          </label>
                          <label className="field">
                            Task
                            <select
                              required
                              value={String(l.task)}
                              onChange={(e) =>
                                update(i, "task", e.target.value)
                              }
                            >
                              <option value="">Select task</option>
                              {tasks.map((t) => (
                                <option key={t} value={t}>
                                  {taskLabels[t]}
                                </option>
                              ))}
                            </select>
                          </label>
                          <label className="field">
                            Quality requirement
                            <select
                              required
                              value={String(l.quality)}
                              onChange={(e) =>
                                update(i, "quality", e.target.value)
                              }
                            >
                              <option value="">Select quality</option>
                              {qualities.map((q) => (
                                <option key={q} value={q}>
                                  {qualityLabels[q]}
                                </option>
                              ))}
                            </select>
                          </label>
                          {l.monthly_spend != null && (
                            <label className="field">
                              Reported bill for model comparison (USD)
                              <input
                                type="number"
                                min="0"
                                step="0.01"
                                value={String(l.monthly_spend)}
                                onChange={(e) =>
                                  update(
                                    i,
                                    "monthly_spend",
                                    e.target.value === ""
                                      ? ""
                                      : Number(e.target.value),
                                  )
                                }
                              />
                            </label>
                          )}
                          {numeric.slice(0, 3).map((k, j) => (
                            <label className="field" key={k}>
                              {labels[k]}
                              <input
                                required
                                type="number"
                                min="0"
                                max={j === 0 ? 1e9 : 1050000}
                                step="1"
                                value={String(l[k])}
                                onChange={(e) =>
                                  update(
                                    i,
                                    k,
                                    e.target.value === ""
                                      ? ""
                                      : Number(e.target.value),
                                  )
                                }
                              />
                            </label>
                          ))}
                        </div>
                        {l.task === "code generation" && (
                          <label className="field">
                            Evaluation environment
                            <select
                              value={String(l.harness || "general")}
                              onChange={(e) =>
                                update(i, "harness", e.target.value)
                              }
                            >
                              <option value="general">
                                General coding / debugging
                              </option>
                              <option>Codex</option>
                              <option>Claude Code</option>
                            </select>
                            <small>
                              Terminal-Bench 4.1 applies only to the selected
                              agent at max effort.
                            </small>
                          </label>
                        )}
                        <details className="advanced">
                          <summary>
                            <span>Caching, batching &amp; validation</span>
                          </summary>
                          <div className="advanced-body">
                            <UsageFields
                              models={models}
                              value={(l.usage || {}) as Overrides}
                              change={(v) => update(i, "usage", v)}
                            />

                            <div className="fields fields-4">
                              <label className="field">
                                Reasoning
                                <select
                                  value={String(l.reasoning || "auto")}
                                  onChange={(e) =>
                                    update(i, "reasoning", e.target.value)
                                  }
                                >
                                  {[
                                    "auto",
                                    "off",
                                    "on",
                                    "low",
                                    "medium",
                                    "high",
                                    "xhigh",
                                    "max",
                                  ].map((x) => (
                                    <option key={x}>{x}</option>
                                  ))}
                                </select>
                              </label>
                              {[
                                "reasoning_tokens",
                                "fallback_share",
                                "routing_cost_monthly",
                              ].map((k, j) => (
                                <label key={k} className="field">
                                  {
                                    [
                                      "Extra billed reasoning tokens / request",
                                      "Fallback share (0–1)",
                                      "Router fee ($ / mo)",
                                    ][j]
                                  }
                                  <input
                                    type="number"
                                    min="0"
                                    max={[1050000, 1, 10000000][j]}
                                    step={j === 0 ? 1 : "any"}
                                    value={Number(l[k] ?? 0)}
                                    onChange={(e) =>
                                      update(i, k, Number(e.target.value))
                                    }
                                  />
                                </label>
                              ))}
                            </div>
                            <div className="toggles">
                              {[
                                "tools",
                                "vision",
                                "json",
                                "structured_output",
                                "batch",
                              ].map((x) => {
                                const flags = (l.required_capabilities ||
                                  []) as string[];
                                return (
                                  <label key={x} className="check">
                                    <input
                                      type="checkbox"
                                      checked={flags.includes(x)}
                                      onChange={(e) =>
                                        update(
                                          i,
                                          "required_capabilities",
                                          e.target.checked
                                            ? [...flags, x]
                                            : flags.filter((f) => f !== x),
                                        )
                                      }
                                    />
                                    Require {x.replace("_", " ")}
                                  </label>
                                );
                              })}
                            </div>
                            <p className="muted">
                              Caching, batching and routing stay at $0 without
                              the matching workload fractions. Positive
                              fractions do not guarantee savings.
                            </p>
                            <div className="fields fields-4">
                              {numeric.slice(3).map((k) => (
                                <label className="field" key={k}>
                                  {labels[k]} (0–1)
                                  <input
                                    type="number"
                                    min="0"
                                    max="1"
                                    step="any"
                                    value={String(l[k])}
                                    onChange={(e) =>
                                      update(
                                        i,
                                        k,
                                        e.target.value === ""
                                          ? ""
                                          : Number(e.target.value),
                                      )
                                    }
                                  />
                                </label>
                              ))}
                            </div>
                            <div className="pickers">
                              <ModelPicker
                                label="Validated alternatives"
                                value={l.validated_alternatives as string[]}
                                models={models}
                                onChange={(v) =>
                                  update(i, "validated_alternatives", v)
                                }
                              />
                              <ModelPicker
                                label="Validated easy models"
                                value={l.validated_easy_models as string[]}
                                models={models}
                                onChange={(v) =>
                                  update(i, "validated_easy_models", v)
                                }
                              />
                            </div>
                            <div className="toggles">
                              {["currently_cached", "currently_batched"].map(
                                (k) => (
                                  <label className="check" key={k}>
                                    <input
                                      type="checkbox"
                                      checked={Boolean(l[k])}
                                      onChange={(e) =>
                                        update(i, k, e.target.checked)
                                      }
                                    />
                                    {k.replaceAll("_", " ")}
                                  </label>
                                ),
                              )}
                            </div>
                          </div>
                        </details>
                      </div>
                    ))}
                  </fieldset>
                  <div className="form-footer">
                    <div className="actions">
                      <button
                        type="button"
                        className="btn-small"
                        disabled={busy || lines.length >= 20}
                        onClick={() => {
                          setLines([...lines, blank()]);
                          setConfirmed(false);
                          setResult(null);
                        }}
                      >
                        + Add another line
                      </button>
                      <button
                        type="button"
                        className="btn-small"
                        disabled={busy}
                        onClick={() => {
                          setLines([blank()]);
                          setDrafts([]);
                          setResult(null);
                          setConfirmed(false);
                        }}
                      >
                        Reset
                      </button>
                    </div>
                  </div>
                </div>
                <aside className="panel workload-summary">
                  <div className="summary-head">
                    <span className="eyebrow">Workload summary</span>
                    <span className="mono">
                      {lines.length} {lines.length === 1 ? "line" : "lines"}
                    </span>
                  </div>
                  <div className="summary-row">
                    <span>Total monthly requests</span>
                    <strong>{count(totalRequests)}</strong>
                  </div>
                  <div className="summary-row">
                    <span>Est. list spend / mo</span>
                    <strong>
                      {totalListCost === null ? "—" : money(totalListCost)}
                    </strong>
                  </div>
                  <p className="muted summary-note">
                    Before cache and batch discounts. Exact costs are calculated
                    by the backend.
                  </p>
                  <div className="mix">
                    <span className="eyebrow">Task mix</span>
                    {taskMix.map((t) => (
                      <div className="mix-row" key={t.name}>
                        <div>
                          <span>{taskLabels[t.name]}</span>
                          <b>{Math.round((t.count / totalRequests) * 100)}%</b>
                        </div>
                        <div className="mix-track">
                          <i
                            style={{
                              width: `${(t.count / totalRequests) * 100}%`,
                            }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                  <p className="summary-note">
                    Quality gates are checked before price.
                  </p>
                  <div className="form-submit">
                    {drafts.length > 0 && (
                      <label className="check confirm">
                        <input
                          type="checkbox"
                          checked={confirmed}
                          onChange={(e) => setConfirmed(e.target.checked)}
                        />
                        I reviewed the extracted values and assumptions.
                      </label>
                    )}
                    <button
                      className="btn-primary btn-xl"
                      disabled={
                        busy || !valid || (drafts.length > 0 && !confirmed)
                      }
                    >
                      {busy ? "Working…" : "Calculate savings"}{" "}
                      <span aria-hidden="true">→</span>
                    </button>
                  </div>
                  {error && (
                    <p role="alert" className="error">
                      {error}
                    </p>
                  )}
                </aside>
              </form>
            </section>
            {result && (
              <section id="results" className="section results-section">
                <div className="section-head">
                  <div>
                    <h2>Cheaper models for your workload</h2>
                  </div>
                </div>
                {result.lines.map((line, i) => (
                  <div className="auditpicks" key={i}>
                    <h3>
                      {taskLabels[String(line.task)]} · {line.model_id} ·{" "}
                      {lines[i]?.monthly_spend != null
                        ? "Reported bill"
                        : "Estimated cost"}{" "}
                      · {money(Number(line.comparison_spend ?? line.baseline))}
                      /mo
                    </h3>
                    <p>{line.recommendation}</p>
                    <Picks rows={line.alternatives ?? []} />
                  </div>
                ))}
                <p className="footnote">
                  Potential savings are estimates. The audit considers your tier
                  and higher tiers. Validate the suggested plan on real prompts.
                </p>
                <details open className="panel assumptions">
                  <summary>
                    Detailed audit · {money(Number(result.monthly_savings))}/mo
                    in estimated savings
                  </summary>
                  <div className="result-grid">
                    <div className="panel savings-card">
                      <span className="eyebrow">Annual savings</span>
                      <h3>{money(result.annual_savings)}</h3>
                      <p>
                        {noEvidence
                          ? "No lower bill found. Review the evidence below."
                          : `${result.savings_percentage}% below the current list-rate estimate.`}
                      </p>
                      {!noEvidence && (
                        <div className="meter">
                          <i
                            style={{
                              width: `${Math.max(0, Math.min(100, Number(result.savings_percentage)))}%`,
                            }}
                          />
                        </div>
                      )}
                      <div className="savings-split">
                        <span>
                          Estimated current cost <b>{money(result.baseline)}</b>
                        </span>
                        <span>
                          Optimized <b>{money(result.optimized)}</b>
                        </span>
                      </div>
                    </div>
                    <div className="stats-grid">
                      <div className="panel stat">
                        <span>Monthly savings</span>
                        <b>{money(result.monthly_savings)}</b>
                      </div>
                      <div className="panel stat">
                        <span>Estimated current cost / month</span>
                        <b>{money(result.baseline)}</b>
                      </div>
                      <div className="panel stat">
                        <span>Optimized / month</span>
                        <b>{money(result.optimized)}</b>
                      </div>
                      <div className="panel stat stat-accent">
                        <span>Commitment upside / mo</span>
                        <b>{money(result.hypothetical_commitment_savings)}</b>
                        <small>Hypothetical · separate 20% discount</small>
                      </div>
                    </div>
                  </div>
                  <div>
                    <div className="panel lever-panel">
                      <div className="panel-title">
                        <h3>Savings breakdown</h3>
                        <span>How money is saved</span>
                      </div>
                      <div className="lever-list">
                        {Object.entries(result.savings_by_lever).map(
                          ([k, v]) => (
                            <div
                              className={`lever ${Number(v) === 0 ? "muted" : ""}`}
                              key={k}
                            >
                              <div className="lever-head">
                                <span>{leverLabels[k] ?? k}</span>
                                <b>{money(Number(v))}</b>
                              </div>
                              <div className="lever-bar">
                                <i
                                  style={{
                                    width: `${Math.max(0, ...Object.values(result.savings_by_lever).map(Number)) > 0 ? (Number(v) / Math.max(...Object.values(result.savings_by_lever).map(Number))) * 100 : 0}%`,
                                  }}
                                />
                              </div>
                              <p>
                                {Number(v) === 0
                                  ? "No savings modeled with these settings. "
                                  : ""}
                                {leverHints[k]}
                              </p>
                            </div>
                          ),
                        )}
                      </div>
                    </div>
                  </div>
                  {result.lines.map((l, i) => (
                    <article className="panel result-line" key={i}>
                      <div className="result-line-head">
                        <div>
                          <span className="eyebrow">
                            Workload {String(i + 1).padStart(2, "0")}
                          </span>
                          <h3>{l.model_id}</h3>
                          <p className="muted line-task">
                            {taskLabels[l.task ?? String(lines[i]?.task)]} ·{" "}
                            {count(Number(lines[i]?.monthly_requests ?? 0))}{" "}
                            requests / mo
                          </p>
                        </div>
                        <div className="line-cost">
                          {money(l.baseline)} <span>→</span>{" "}
                          {money(l.optimized)} <small>/ month</small>
                        </div>
                      </div>
                      <p className="result-rec">{l.recommendation}</p>
                      {l.warnings?.map((w) => (
                        <p className="notice" key={w}>
                          {w}
                        </p>
                      ))}
                      <details>
                        <summary>Eligibility decisions</summary>
                        {Object.entries(l.rejected_models ?? {}).map(
                          ([id, reason]) => (
                            <p key={id}>
                              {id} · {reason}
                            </p>
                          ),
                        )}
                      </details>
                      {(l.unverified_options ?? []).length > 0 && (
                        <div className="unverified">
                          <h4>Cheaper, but untested for this task</h4>
                          <p>
                            These are potential costs after applicable
                            discounts, not verified savings. Click a model only
                            after you have tested it against your quality bar.
                          </p>
                          <div className="unverified-list">
                            {l.unverified_options.map((a) => (
                              <div className="unverified-item" key={a.model_id}>
                                <strong>{a.model_id}</strong>
                                <span>
                                  {money(
                                    Number(a.optimized_cost ?? a.standard_cost),
                                  )}{" "}
                                  / month
                                </span>
                                <a
                                  href={a.pricing_source}
                                  target="_blank"
                                  rel="noreferrer"
                                >
                                  Pricing source ↗
                                </a>
                                <button
                                  type="button"
                                  className="btn-small"
                                  disabled={
                                    busy ||
                                    !valid ||
                                    (drafts.length > 0 && !confirmed)
                                  }
                                  onClick={() =>
                                    validateAndCalculate(i, a.model_id)
                                  }
                                >
                                  I've tested this — recalculate
                                </button>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                      <div className="sources">
                        {l.pricing_sources.map((s) => (
                          <a key={s} href={s} target="_blank" rel="noreferrer">
                            {s}
                          </a>
                        ))}
                      </div>
                    </article>
                  ))}
                  <details className="panel assumptions">
                    <summary>
                      <span>Assumptions and caveats</span>
                    </summary>
                    <ul>
                      {result.assumptions.map((a) => (
                        <li key={a}>{a}</li>
                      ))}
                    </ul>
                    <p className="muted">
                      Hypothetical commitment discount:{" "}
                      {money(result.hypothetical_commitment_savings)} additional
                      savings (not included above).
                    </p>
                  </details>
                </details>
                <div className="cta-band">
                  <div>
                    <span className="eyebrow">Next step</span>
                    <h3>
                      {noEvidence
                        ? "Validate cheaper models first"
                        : result.monthly_savings > 1000
                          ? "Meterline can lock in more of this"
                          : result.monthly_savings < 50
                            ? "Limited estimated savings"
                            : "Explore more of the savings"}
                    </h3>
                    <p>
                      {noEvidence
                        ? "Keep your current setup until you have a real quality test. Then add the winning model as a validated alternative."
                        : result.monthly_savings > 1000
                          ? "Committed capacity applies a flat 20% on top of list pricing and is modeled separately from the numbers above."
                          : result.monthly_savings < 50
                            ? "No invented savings here. A price-drop alert for this stack is the honest next step."
                            : "Share the loadout with your team and test the top option on a sample of real prompts."}
                    </p>
                  </div>
                  {result.monthly_savings > 1000 &&
                    process.env.NEXT_PUBLIC_BOOKING_URL && (
                      <a href={process.env.NEXT_PUBLIC_BOOKING_URL}>
                        Book a Meterline call ↗
                      </a>
                    )}
                </div>
                <Publish
                  key={JSON.stringify(lines)}
                  lines={lines}
                  low={result.monthly_savings < 50}
                />
                <div className="panel method-note">
                  <strong>No LLM in the math.</strong>
                  <span>
                    AI only turns prose into a draft workload. Pricing, quality
                    gates and rankings are deterministic code.
                  </span>
                </div>
              </section>
            )}
          </>
        )}{" "}
      </main>
    </>
  );
}

function UsageFields({
  models,
  value,
  change,
}: {
  models: Model[];
  value: Overrides;
  change: (v: Overrides) => void;
}) {
  const [id, select] = useState("");
  return (
    <details>
      <summary>
        Per-model token and cost adjustments ({Object.keys(value).length})
      </summary>
      <p>
        Use actual traces where available. Input and output factors multiply the
        line averages. Only add reasoning excluded from visible output.
      </p>
      <label className="field">
        Adjust model
        <select value={id} onChange={(e) => select(e.target.value)}>
          <option value="">Select a model</option>
          {models.map((m) => (
            <option value={m.id} key={m.id}>
              {m.id}
              {value[m.id] ? " •" : ""}
            </option>
          ))}
        </select>
      </label>
      {id && (
        <div className="fields fields-4">
          {[
            "input_multiplier",
            "output_multiplier",
            "reasoning_tokens",
            "retry_fraction",
            "tool_cost_per_request",
            "cache_storage_monthly",
          ].map((k, j) => (
            <label key={k} className="field">
              {k.replaceAll("_", " ")}
              <input
                type="number"
                min={j < 2 ? 0.001 : 0}
                step={j === 2 ? 1 : "any"}
                value={value[id]?.[k] ?? (j < 2 ? 1 : 0)}
                onChange={(e) =>
                  change({
                    ...value,
                    [id]: { ...value[id], [k]: Number(e.target.value) },
                  })
                }
              />
            </label>
          ))}
          <button
            type="button"
            className="btn-small"
            onClick={() => {
              const next = { ...value };
              delete next[id];
              change(next);
            }}
          >
            Reset model
          </button>
        </div>
      )}
    </details>
  );
}
