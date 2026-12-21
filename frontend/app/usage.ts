import Papa from "papaparse";
import { unzipSync } from "fflate";

export type Usage = {
  model: string;
  requests: number;
  calls: number;
  hits: number;
  misses: number;
  output: number;
  bill: number | null;
};
const limit = 8 * 1024 * 1024;
type Row = Record<string, string>;
function check(ok: unknown, message: string): asserts ok {
  if (!ok) throw new Error(message);
}
function amount(text: string, decimal = false) {
  check(
    (decimal ? /^\d+(\.\d+)?([eE][-+]?\d+)?$/ : /^\d+$/).test(text) &&
      Number.isFinite(+text),
    "Missing or invalid usage count or price.",
  );
  return +text;
}
function table(bytes: Uint8Array) {
  const parsed = Papa.parse<Row>(
    new TextDecoder("utf-8", { fatal: true }).decode(bytes),
    {
      header: true,
      delimiter: ",",
      skipEmptyLines: "greedy",
      transformHeader: (h) => h.trim().toLowerCase().replace(/\s+/g, "_"),
      transform: (v) => v.trim(),
    },
  );
  check(
    !parsed.errors.length && parsed.data.length && !parsed.meta.renamedHeaders,
    "Check the CSV headers, quoting and rows.",
  );
  return parsed.data;
}

export function parseUsage(bytes: Uint8Array): Usage {
  check(
    bytes.length > 0 && bytes.length <= limit,
    "Choose a nonempty CSV or ZIP up to 8 MB.",
  );
  const tables: Row[][] = [];
  if (bytes[0] === 80 && bytes[1] === 75) {
    let count = 0,
      size = 0;
    try {
      const files = unzipSync(bytes, {
        filter: (entry) => {
          if (!/\.csv$/i.test(entry.name) || entry.name.includes("__MACOSX"))
            return false;
          size += entry.originalSize;
          check(++count <= 2 && size <= limit, "Invalid size");
          return true;
        },
      });
      check(count && Object.keys(files).length === count, "Missing files");
      for (const file of Object.values(files)) tables.push(table(file));
    } catch {
      throw new Error(
        "Choose a ZIP with one usage CSV and an optional cost CSV (8 MB expanded maximum).",
      );
    }
  } else tables.push(table(bytes));
  const usage = tables.filter(
    (rows) => "type" in rows[0] || "input_tokens" in rows[0],
  );
  check(
    usage.length === 1,
    "Import a DeepSeek amount CSV, the full export ZIP or a usage CSV with input_tokens.",
  );
  const rows = usage[0];
  const costs = tables.find((t) => t !== rows);
  const models = new Set<string>();
  const u: Usage = {
    model: "",
    requests: 0,
    calls: 0,
    hits: 0,
    misses: 0,
    output: 0,
    bill: null,
  };
  let charge = 0,
    priced = true;
  function identify(r: Row) {
    if (r.model) models.add(r.model);
    check(!r.currency || r.currency === "USD", "Only USD costs are supported.");
  }
  for (const r of rows) {
    identify(r);
    if ("type" in r) {
      const n = amount(r.amount);
      switch (r.type) {
        case "request_count":
          u.requests += n;
          continue;
        case "function_call":
          u.calls += n;
          break;
        case "input_cache_hit_tokens":
          u.hits += n;
          break;
        case "input_cache_miss_tokens":
          u.misses += n;
          break;
        case "output_tokens":
          u.output += n;
          break;
        default:
          throw new Error(
            "Unsupported usage category. Use the template for this provider.",
          );
      }
      if (r.price) charge += n * amount(r.price, true);
      else priced = false;
    } else {
      u.requests += amount(
        r.requests ?? r.request_count ?? r.num_model_requests,
      );
      const input = amount(r.input_tokens),
        cached = amount(
          r.cached_input_tokens ??
            r.input_cached_tokens ??
            r.cached_tokens ??
            "0",
        );
      check(cached <= input, "Cached tokens cannot exceed total input.");
      u.hits += cached;
      u.misses += input - cached;
      u.output += amount(r.output_tokens);
      if (r.cost_usd || r.cost) charge += amount(r.cost_usd || r.cost, true);
      else priced = false;
    }
  }
  if (costs) {
    let bill = 0;
    for (const row of costs) {
      identify(row);
      bill += amount(row.cost, true);
    }
    check(
      !priced || Math.abs(charge - bill) < 0.01,
      "Cost and usage totals disagree. Check the export period.",
    );
    u.bill = bill;
  } else if (priced) u.bill = charge;
  check(
    models.size <= 1,
    "This export includes multiple models. Import one model at a time.",
  );
  u.model = [...models][0] ?? "";
  check(
    u.requests > 0 && u.requests <= 1e9 && u.hits + u.misses + u.output > 0,
    "Include model request counts and token usage.",
  );
  check(
    [u.hits + u.misses, u.output, u.calls].every(Number.isSafeInteger) &&
      Math.max(u.hits + u.misses, u.output) / u.requests <= 1050000 &&
      (u.bill ?? 0) <= 1e12,
    "The usage exceeds calculator limits.",
  );
  return u;
}
