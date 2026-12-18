# Calculation map

The website calls app/api.py. The catalog in app/logic/catalog.py joins tiers.json to versioned models and observations. The planner in app/logic/planner.py computes estimates from validated workload lines. Each comparison removes the current model, unsupported capabilities, prices over 30 days old and benchmark placements over 90 days old. Revision mismatches require review. Classification/extraction maps to extraction for compatibility.

A simple request compares three models in one tier. Cost equals requests times the sum of input tokens times input price and billed output tokens times output price, divided by one million. Round the monthly bills to cents before subtracting. A positive difference qualifies for the cheaper list. No matching model means only that these candidates failed the filters.

Advanced accepts the selected tier or higher. It prices each full plan and keeps the lowest cost, preferring fewer changes for ties. It also returns up to three individual alternatives, including cost increases where relevant. Tiers are trial recommendations. User validation is explicit. A tested easy model can handle the declared easy share. The assumed share defaults to zero because a safe split cannot be inferred from volume.

For each configuration the cost function splits ordinary and repeatable input. Prefix misses pay the write rate where documented. The hit rate applies only to repeated tokens. Long prices apply to all tokens above the configured threshold. Peak and off-peak mix before applying batch prices to the eligible fraction. Batch without its own cache rate replaces caching for that fraction.

The line-level usage map is keyed by model ID. input_multiplier and output_multiplier default to one. Round scaled token counts up. Add only reasoning_tokens omitted from visible output. retry_fraction multiplies request and tool costs. cache_storage_monthly is a full-volume estimate prorated with routed traffic. Routing requires a user-validated easy model, adds routing_cost_monthly and bills fallback_share of routed requests again on the original model. The estimate assumes equal request sizes in both segments.

The waterfall prices the original configuration, changes model or route, applies cache settings and then batch settings. Each difference uses the previous stage as its baseline. Negative contributions are possible when switching loses a discount. Keeping the original is always an option. The 20% Meterline scenario is hypothetical and separate. No live routing or provider change occurs.
