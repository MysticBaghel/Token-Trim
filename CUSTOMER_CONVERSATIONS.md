# Customer conversations

Pending real conversations. Complete each entry in 150–300 words from a 10–15 minute conversation with someone who pays for LLM APIs. Keep private details out of the public version. Do not treat a cold message or a synthetic test as an interview.


## Conversation 1

**Name:** C.D.  
**Role:** Full Stack & Web Developer at AirDive  
**Company stage:** Not disclosed  
**Date:** 18 December 2026  
**Approximate monthly API spend:** Not disclosed  
**Medium:** LinkedIn written conversation

### Conversation summary

The discussion focused on existing LLM cost-tracking practices, challenges in reducing API expenditure, and the potential usefulness of an LLM cost optimisation tool. The respondent highlighted provider dashboards, feature-level token usage tracking, budget alerts and rate limits as common methods for managing expenditure.

### Direct quotes

- "Usually through provider usage dashboards, logging token usage per feature/endpoint, and setting budget alerts or rate limits."
- "Without proper automated evals, cutting tokens can quietly break edge cases."
- "Yes, it would be genuinely useful—especially if it benchmarks quality vs. cost on real prompts before recommending a cheaper model or caching/routing change."

### Most surprising observation

The biggest challenge is not identifying cheaper models but determining whether they can maintain the accuracy of more expensive models. Reducing token consumption or switching models can introduce subtle failures that may remain undetected without proper evaluation.

### Product decision it changed and why

This feedback reinforced the decision to move TokenTrim away from purely price-based recommendations towards task-specific model selection. The recommendation engine now considers workload categories and quality requirements before comparing costs.

The conversation also highlighted the importance of distinguishing estimated savings from experimentally validated savings. Users should evaluate cheaper alternatives on representative prompts before migrating production workloads.

## Conversation 2

- Name or initials, role and company stage
- Approximate monthly API spend and date of conversation
- Three or more direct quotes from your notes
- Most surprising observation
- Product decision it changed and why

## Conversation 3

- Name or initials, role and company stage
- Approximate monthly API spend and date of conversation
- Three or more direct quotes from your notes
- Most surprising observation
- Product decision it changed and why
