# Automated test inventory

From backend/ install requirements.txt, then run `python -m pytest -q` and `python -m ruff check .`. Run one row with `python -m pytest tests/FILE.py::test_name -q`. Parametrized cases expand during collection. Tests use the snapshot date and isolated SQLite databases. Groq responses are mocked.

Frontend checks from frontend/ are `npm ci`, `npm run typecheck` and `npm run build`. Local browser smoke checks cover calculation, shared summary and preview image. Hosted services and Lighthouse require deployment.

## tests/test_eligibility.py

- `test_unknown_quality_rejected` — unknown quality rejected.
- `test_adequate_model_accepted` — adequate model accepted.
- `test_basic_model_rejected_for_frontier` — basic model rejected for frontier.
- `test_context_limit` — context limit.
- `test_output_limit` — output limit.
- `test_missing_context_rejected` — missing context rejected.

## tests/test_engine.py

- `test_baseline` — baseline.
- `test_offpeak` — offpeak.
- `test_cache` — cache.
- `test_conservation` — conservation.
- `test_no_unvalidated_switch` — no unvalidated switch.
- `test_zero` — zero.
- `test_unknown` — unknown.
- `test_negative` — negative.
- `test_health` — health.
- `test_api` — api.
- `test_batch` — batch.
- `test_routing` — routing.

## tests/test_evidence.py

- `test_distinct_pareto_choices` — distinct pareto choices.
- `test_harness_and_task_isolation` — harness and task isolation.
- `test_no_effort_transfer` — no effort transfer.
- `test_capability_before_attestation` — capability before attestation.
- `test_stale_baseline_and_revision` — stale baseline and revision.
- `test_stale_evidence` — stale evidence.
- `test_groq_batch_replaces_cache` — groq batch replaces cache.
- `test_model_usage_and_reasoning` — model usage and reasoning.
- `test_tied_percentile_and_small_cohort` — tied percentile and small cohort.
- `test_custom_validation` — custom validation.
- `test_share_privacy_and_limits` — share privacy and limits.
- `test_global_budget` — global budget.
- `test_summary_pairs_and_missing_review` — summary pairs and missing review.
- `test_unverified_discount_and_no_duplicate_saving` — unverified discount and no duplicate saving.
- `test_single_harness_tie_break` — single harness tie break.
- `test_routing_overhead_can_erase_savings` — routing overhead can erase savings.
- `test_registry_evidence_has_source_and_configuration` — registry evidence has source and configuration.

## tests/test_intake.py

- `test_missing_and_inferred` — missing and inferred.
- `test_invalid_numeric` — invalid numeric.
- `test_unknown_model` — unknown model.
- `test_fraction_normalized_for_browser` — fraction normalized for browser.
- `test_provider_failure_exposes_status` — provider failure exposes status.
- `test_ai_cannot_claim_validation` — ai cannot claim validation.
- `test_provider_success` — provider success.
- `test_prompt_does_not_guess_a_model_from_a_family_name` — prompt does not guess a model from a family name.

## tests/test_logic.py

- `test_default_strategy_is_discovered` — default strategy is discovered.
- `test_unknown_strategy_fails_clearly` — unknown strategy fails clearly.
- `test_new_registered_strategy_is_selectable_without_changing_existing_ones` — new registered strategy is selectable without changing existing ones.
- `test_api_reports_active_and_available_strategies` — api reports active and available strategies.
- `test_calculation_response_names_the_strategy` — calculation response names the strategy.
- `test_environment_variable_selects_strategy` — environment variable selects strategy.

## tests/test_phase01.py

- `test_quality_based_replacement` — quality based replacement.
- `test_unverified_model_never_recommended` — unverified model never recommended.
- `test_unverified_task_keeps_current_model` — unverified task keeps current model.
- `test_long_context_tier` — long context tier.
- `test_cache_write_premium_is_never_forced` — cache write premium is never forced.
- `test_cache_and_batch_stack_without_double_counting` — cache and batch stack without double counting.
- `test_already_efficient_workload` — already efficient workload.
- `test_existing_discounts_are_not_claimed_again` — existing discounts are not claimed again.
- `test_routing` — routing.
- `test_frontier_is_not_auto_routed` — frontier is not auto routed.
- `test_multiple_lines_add_up` — multiple lines add up.
- `test_invalid_input_returns_422` — invalid input returns 422.
- `test_api_response_shape` — api response shape.

## tests/test_ranking.py

- `test_every_task_has_a_ranked_list` — every task has a ranked list.
- `test_quality_ranks_are_independent_of_price` — quality ranks are independent of price.
- `test_rankings_include_both_cost_and_performance_columns` — rankings include both cost and performance columns.
- `test_tiers_follow_the_documented_bands` — tiers follow the documented bands.
- `test_every_registry_model_has_prices_limits_and_sources` — every registry model has prices limits and sources.
- `test_good_enough_chat_is_not_always_haiku` — good enough chat is not always haiku.
- `test_ranking_endpoint_and_task_filter` — ranking endpoint and task filter.

## tests/test_unverified_options.py

- `test_no_quality_evidence_keeps_current_model` — no quality evidence keeps current model.
- `test_user_validated_model_becomes_a_candidate` — user validated model becomes a candidate.
- `test_options_exclude_insufficient_quality_and_invalid_limits` — options exclude insufficient quality and invalid limits.
- `test_missing_sources_are_unverified` — missing sources are unverified.
- `test_zero_workload_is_already_optimal` — zero workload is already optimal.
- `test_api_serializes_options_and_preserves_quality_aliases` — api serializes options and preserves quality aliases.


## Quick comparison

The tests in backend/tests/test_shortlist.py check distinct options for each use case, exclusions, bill limits, changes in token mix, evidence links and qualification status.


## tests/test_planner.py

Run `python -m pytest -q tests/test_planner.py` from backend.

- `test_catalog_and_comparison_agree` checks all 30 combinations of task and quality, distinct models, sources, order and savings.
- `test_actual_bill_and_current_exclusion` checks bill overrides, current model removal and no cheaper alternative.
- `test_stale_and_technical_checks` excludes expired rates, oversized requests and missing features.
- `test_full_plan_reconciles` checks multiple workloads, annual totals and the exact sum of lever contributions.
- `test_easy_route_requires_validation` checks the effect of an explicitly tested routing target.
- `test_selected_report_is_repriced_and_private` checks the chosen plan, invalid IDs and public redaction.

## tests/test_shortlist.py

- `test_three_distinct_options_for_sample` — three distinct options for sample.
- `test_bill_and_exclusion` — bill and exclusion.
- `test_token_mix_changes_order` — token mix changes order.
- `test_no_hidden_attestation` — no hidden attestation.
- `test_evidence_integrity` — evidence integrity.

## tests/test_sharing.py

Run `python -m pytest -q tests/test_sharing.py` from backend/. Provider responses are simulated.

- `test_link_without_mail` checks the local link remains usable without mail credentials.
- `test_retry_and_public_fields` verifies a stable retry key, a matching link in both email formats, contact privacy and recipient locking.
- `test_email_requires_private_token_and_valid_email` checks rejected requests for a public viewer and invalid address.
- `test_provider_failure_and_quota` checks mail failures and IP throttling.

Browser smoke tests covered selecting a different model, saving a link, reading the snapshot in a separate browser context, rendering the social image, mobile width, and creating a link from Advanced. Check real inbox delivery separately.
