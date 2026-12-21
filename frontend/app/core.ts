const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
export const tasks = [
  "chat",
  "classification",
  "extraction",
  "complex reasoning",
  "mathematics",
  "creative writing",
  "classification/extraction",
  "summarisation",
  "code generation",
  "RAG/Q&A",
  "agentic/multi-step",
];
type Overrides = Record<string, Record<string, number>>;
type Line = Record<string, string | number | boolean | string[] | Overrides>;
export type Model = {
  api_id?: string;
  id: string;
  provider: string;
  source: string;
  verified_on: string;
  input: string;
  output: string;
  context: number | null;
  max_output: number | null;
  pricing_input_cap: number | null;
  long_context?: { above: number; input: string; output: string } | null;
  peak?: [string, string, string] | null;
};
export const money = (n: number) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(
    n,
  );
export const taskLabels: Record<string, string> = {
  chat: "Chat / support",
  classification: "Classification",
  extraction: "Information extraction",
  "complex reasoning": "Complex reasoning",
  mathematics: "Mathematics",
  "creative writing": "Creative writing",
  "classification/extraction": "Classification / extraction",
  summarisation: "Summarisation",
  "code generation": "Code generation",
  "RAG/Q&A": "RAG / Q&A",
  "agentic/multi-step": "Agentic / multi-step",
};
export const standardCost = (l: Line, m: Model | undefined): number | null => {
  if (
    !m ||
    ["monthly_requests", "input_tokens", "output_tokens"].some(
      (k) => typeof l[k] !== "number",
    )
  )
    return null;
  const i = Number(l.input_tokens),
    o = Number(l.output_tokens),
    n = Number(l.monthly_requests);
  if (
    i < 0 ||
    o < 0 ||
    n < 0 ||
    (m.context !== null && i + o > m.context) ||
    (m.max_output !== null && o > m.max_output) ||
    (m.pricing_input_cap != null && i > m.pricing_input_cap)
  )
    return null;
  const r = m.long_context && i > m.long_context.above ? m.long_context : m;
  const regular = i * Number(r.input) + o * Number(r.output);
  const peak = m.peak
    ? Number(l.peak_share) * (i * Number(m.peak[0]) + o * Number(m.peak[1])) +
      (1 - Number(l.peak_share)) * regular
    : regular;
  return (n * peak) / 1e6;
};
export async function request(path: string, body?: unknown) {
  const r = await fetch(
    API + path,
    body === undefined
      ? undefined
      : {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        },
  );
  const data = await r.json();
  if (!r.ok)
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : JSON.stringify(data.detail),
    );
  return data;
}

export type Pick = {
  model_id: string;
  use: string;
  trade_off: string;
  monthly_cost: number;
  difference: number | null;
  source: string;
  evidence: string;
  pricing_source: string;
  qualified: boolean;
  quality_tier: string;
  cache: boolean;
  batch: boolean;
};
