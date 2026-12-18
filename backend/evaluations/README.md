# Offline paired evaluation

Run from backend/

```sh
python -m evaluations.runner evaluations/datasets/synthetic.jsonl --task classification --critical billing --margin 0.02
```

The four invented tickets exercise the evaluator only. They deliberately fail and are never registered as model evidence. No credentials or paid calls are needed.

Collect anonymised, held-out prompts sampled across languages, lengths, difficulty and rare failures. Use identical prompts, tool budgets and retrieval snapshots for both deployments. Record served revisions, effort and prompt hashes with the experiment. Choose a non-inferiority margin and critical failures before collecting results. Do not tune on the holdout.

Supply one JSON object per line with a unique id, gold, current, candidate and a human or deterministic critical_pass boolean. Optional current_usd and candidate_usd are observed total charges per case. Classification uses string labels and a required critical class. Extraction uses flat JSON objects and exact typed schemas. Summaries require human review. Gold contains points and limit. Each answer contains claims, supported, covered and words. Use independently checked annotations. Other tasks use exact equality on pre-scored outputs only. Do not apply string equality to open-ended prose.

The runner uses 2,000 seeded paired bootstrap samples, stratified by true class for classification. It tests the one-sided 95% lower bound against minus the specified margin. It also requires every critical check, 100 pairs by default and two examples per observed stratum. Pilot sizes do not guarantee adequate power. Use a larger sample for rare errors or tight margins. Bootstrap intervals can collapse on identical outcomes. Inspect errors and class coverage before attesting.

After a successful review add the exact tested model in Validated alternatives for the same workload. A user attestation permits cost comparison without manufacturing a public score. The calculator still labels projected savings as estimates. Keep real prompts, annotations, evaluation outputs and keys outside Git.
