import test from "node:test";
import assert from "node:assert/strict";
import { zipSync, strToU8 } from "fflate";
import { parseUsage } from "../app/usage.ts";

const amount = strToU8(
  "\uFEFFmodel,type,amount,price,api_key\r\ndeepseek-flash,request_count,2,,private\r\ndeepseek-flash,input_cache_hit_tokens,300,0.0001,private\r\ndeepseek-flash,input_cache_miss_tokens,100,0.001,private\r\ndeepseek-flash,output_tokens,20,0.002,private\r\n,function_call,1,0,private",
);
const archive = (cost) =>
  zipSync({
    "export/amount.csv": amount,
    "export/cost.csv": strToU8(
      "model,currency,cost\ndeepseek-flash,USD," + cost,
    ),
  });
test("aggregate DeepSeek ZIP by category and discard identifiers", () => {
  const u = parseUsage(archive("0.17"));
  assert.deepEqual(u, {
    model: "deepseek-flash",
    requests: 2,
    hits: 300,
    misses: 100,
    output: 20,
    bill: 0.17,
    calls: 1,
  });
  assert.equal(parseUsage(amount).bill.toFixed(2), "0.17");
});
test("mismatched billing and malformed ZIP fail closed", () => {
  assert.throws(() => parseUsage(archive("1.25")), /disagree/);
  assert.throws(() => parseUsage(strToU8("PKbad")));
});
test("normalised CSV excludes cached tokens from misses", () => {
  const u = parseUsage(
    strToU8(
      "model,requests,input_tokens,cached_input_tokens,output_tokens,cost_usd\na,2,100,60,20,0.1\na,4,200,100,30,0.2",
    ),
  );
  assert.deepEqual([u.hits, u.misses, u.output, u.requests], [160, 140, 50, 6]);
});
test("no bill is different from zero cost", () => {
  assert.equal(
    parseUsage(
      strToU8(
        "num_model_requests,input_tokens,input_cached_tokens,output_tokens\n1,150,90,20",
      ),
    ).bill,
    null,
  );
});
test("invalid or mixed usage cannot create an estimate", () => {
  const header =
    "model,requests,input_tokens,cached_input_tokens,output_tokens\n";
  for (const body of [
    "a,1,2,3,4",
    "a,0,2,1,3",
    "a,1,3,2,4\nb,1,2,1,3",
    "a,1,-1,0,2",
  ]) {
    assert.throws(() => parseUsage(strToU8(header + body)));
  }
});
