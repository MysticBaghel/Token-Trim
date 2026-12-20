# Customer Conversations

Three customer discovery conversations were conducted to understand real-world LLM usage, API expenditure, model selection criteria, cost optimisation practices and barriers to adopting alternative AI models. The findings helped validate TokenTrim's product direction and identify areas for future improvement.

## Conversation 1

**Name:** C.D.  
**Role:** Full Stack & Web Developer at AirDive  
**Company stage:** Early-stage software development startup, founded in 2026, with 2–10 employees  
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

The biggest challenge is determining whether cheaper models can maintain the accuracy of more expensive models. Reducing token consumption or switching models can introduce subtle failures that may remain undetected without proper evaluation.

### Product decision it changed and why

This feedback reinforced the decision to move TokenTrim away from purely price-based recommendations towards task-specific model selection. The recommendation engine now considers workload categories and quality requirements before comparing costs.

The conversation also highlighted the importance of distinguishing estimated savings from experimentally validated savings. Users should evaluate cheaper alternatives on representative prompts before migrating production workloads.

## Conversation 2

**Name:** P.S.  
**Role:** .NET Developer at HCLTech  
**Company stage:** Established multinational IT services and consulting enterprise  
**Date:** 20 December 2026  
**Approximate monthly API spend:** Not disclosed  
**Medium:** LinkedIn written conversation

### Conversation summary

The discussion focused on everyday AI usage, cost awareness, evaluation criteria and willingness to adopt cheaper AI alternatives. The respondent primarily uses AI for coding and professional email communication.

She evaluates AI-generated results through code quality and relies on her organisation to monitor AI usage and expenditure. When asked whether she would trust an automated recommendation system, she expressed a preference for independently testing alternative models before switching.

The respondent also indicated that she was satisfied with her existing Copilot subscription and did not currently require additional optimisation features.

### Direct quotes

- "for coding and writing mail"
- "generally I do not but I check from code quality"
- "i would test by myself"
- "as of now I am satisfied with copilot so no need to improve anything...."

### Most surprising observation

Regular AI usage does not necessarily translate into demand for AI cost optimisation tools. Users who are satisfied with their existing subscriptions and have limited involvement in managing expenditure may have little incentive to switch platforms, even when cheaper alternatives exist.

### Product decision it changed and why

This feedback reinforced the decision to position TokenTrim primarily towards developers, engineering teams and businesses managing usage-based LLM API expenditure.

It also highlighted the importance of preserving user control through transparent model comparisons, accessible pricing information and independently verifiable recommendations. Users should be able to evaluate suggested alternatives before making any migration decisions.

## Conversation 3

**Name:** A.P.  
**Role:** Professional at Knowcraft Analytics  
**Company stage:** Established financial services and consulting company, founded in 2012, with 450+ professionals  
**Date:** 20 December 2026  
**Approximate monthly API spend:** Not disclosed  
**Medium:** Phone call conversation

### Conversation summary

The respondent works at Knowcraft Analytics, an India-based financial services and consulting company serving accounting, advisory and financial firms across the US and Canada.

The discussion covered LLM API usage for content generation, automation, summarisation and workflow optimisation. The respondent explained that model selection depends on task complexity, accuracy requirements, response latency and API costs.

Existing optimisation practices include prompt optimisation, caching repeated responses, using cheaper models for simpler tasks and reserving more capable models for complex workloads.

### Direct quotes

- "Honestly, it depends on the use case."
- "I usually look at how complex the task is, how accurate the output needs to be, response time and, of course, the API cost."
- "API costs can add up pretty quickly, especially when you're making frequent requests."
- "Sometimes faster or cheaper models don't give the same quality of output, so finding the right balance between cost, speed and accuracy is challenging."
- "Personally, I'd love to see features like automatic model recommendations, real-time token and cost tracking, comparisons between models based on speed and output quality, estimated cost savings, and automatic model switching depending on the complexity of a task."

### Most surprising observation

An established financial services company is already exploring AI optimisation techniques such as caching, prompt optimisation and workload-based model selection. Despite these practices, balancing cost, speed and accuracy remains a significant challenge.

### Product decision it changed and why

This conversation validated TokenTrim's workload-based recommendation engine, model comparisons, estimated savings calculations, caching analysis and intelligent routing simulations.

It also identified real-time token monitoring, latency comparisons and automatic model switching as potential future features that could extend TokenTrim beyond its current cost estimation capabilities.

## Key Findings Across Conversations

- Output quality and reliability significantly influence model selection decisions.
- Cost savings alone may be insufficient to convince users to switch models.
- Users value transparent recommendations and independent performance evaluation.
- Organisations already implementing optimisation techniques may still benefit from comparative cost analysis.
- Developers managing usage-based API expenditure represent a stronger target audience than individual fixed-subscription users.
- Real-time cost monitoring, automated evaluations and dynamic model routing represent potential opportunities for future development.