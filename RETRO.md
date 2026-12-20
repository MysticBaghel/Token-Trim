# Retrospective

## 1. What was the hardest bug you encountered, and how did you diagnose and fix it?

The most challenging issue I encountered was the recommendation engine repeatedly suggesting the cheapest available model across different workloads, regardless of task complexity and expected output quality.

Initially, I assumed there was an error in the pricing calculations or model registry. However, after testing different combinations of workloads, token consumption and quality requirements, I realised that the calculations were mathematically correct. The problem existed in the recommendation methodology itself.

The engine heavily prioritised cost reduction, which allowed inexpensive models to dominate recommendations even when more capable alternatives were better suited to the workload. Another issue was that the model ranking system and recommendation engine used different evaluation methodologies, occasionally producing inconsistent results.

To resolve this, I redesigned the recommendation engine around task-specific model capabilities, quality tiers and benchmark-backed evidence. I separated model eligibility from cost optimisation and introduced a shared model catalogue for rankings and recommendations.

I also addressed scenarios where insufficient quality evidence resulted in misleading zero-savings recommendations.

This experience taught me that a system can produce mathematically accurate results while still delivering poor product outcomes. Debugging requires questioning the underlying assumptions and business logic alongside the implementation. It also helped me understand the importance of testing applications from an end user's perspective instead of relying entirely on automated test results.

## 2. What was one technical or product decision you reversed during development?

One major decision I reversed was how TokenTrim determined which LLM models should be recommended to users.

During the initial development phase, my primary objective was to maximise potential cost savings. I assumed that users would naturally prefer the cheapest available model capable of handling their workload. The initial recommendation engine was designed around this assumption.

However, while experimenting with different use cases, I noticed that the same inexpensive models frequently appeared across unrelated workloads. A model suitable for basic classification could also appear as a recommendation for complex reasoning or advanced coding tasks.

I decided to restructure the recommendation methodology by introducing task-specific rankings, model capability assessments and three quality tiers: Basic, Adequate and Frontier. I also reduced reliance on general knowledge benchmarks as substitutes for specialised capabilities such as summarisation and retrieval-augmented generation.

Customer discovery conversations further reinforced this decision. One developer highlighted the possibility of introducing silent failures through aggressive token optimisation, while another respondent explained the importance of balancing accuracy, response time and API expenditure.

This reversal required additional research, changes to the backend architecture, frontend modifications and expanded testing. Although it increased development complexity, it made the recommendations more meaningful and easier to justify.

I learned that maximising a single metric can negatively affect the overall usefulness of a product. Understanding the trade-offs users actually care about is essential when designing recommendation systems.

## 3. How did your AI prompt evolve throughout the project?

Initially, I approached the AI-assisted workload extraction feature as a straightforward natural language processing task. The objective was to allow users to describe their existing LLM usage in plain English and automatically populate the calculator.

As development progressed, I realised that real-world workload descriptions could contain incomplete information, ambiguous model names, inconsistent units and multiple use cases within a single paragraph.

For example, a user might enter a description such as "We use GPT for customer support and process around 50,000 requests every month." Although this provides some useful information, it does not specify the exact model, input token consumption or output token consumption.

Automatically assuming these values could significantly affect the calculated expenditure and potential savings.

I refined the prompt to enforce structured JSON output, restrict model identification to recognised registry entries, handle multiple workloads and leave uncertain information available for manual review. I also introduced backend schema validation and retained an editable confirmation step before performing calculations.

Another important decision was separating AI-assisted extraction from the mathematical calculation engine. The LLM is responsible for interpreting user descriptions, while the deterministic backend handles pricing, eligibility and savings calculations.

This process taught me that effective prompt engineering involves defining boundaries, handling uncertainty and designing reliable fallback mechanisms. A well-designed AI feature should allow users to identify and correct mistakes before those mistakes influence important decisions.

## 4. How did you use AI during development, and how did you verify its output?

I used ChatGPT and Codex extensively throughout the development of TokenTrim for architectural planning, implementation, debugging, benchmark research, test generation and documentation. I also used Google Stitch to explore frontend layouts and improve the visual presentation of the application.

AI significantly accelerated development, particularly when implementing unfamiliar features such as Gmail OAuth 2.0, transactional email delivery, dynamic social previews and task-specific model comparisons.

However, I encountered several situations where AI-generated implementations required further investigation and correction.

One significant example was the initial recommendation engine. Although the generated implementation followed the defined mathematical rules and passed automated tests, I noticed during manual testing that inexpensive models dominated recommendations across multiple workload categories. I questioned the underlying methodology and iteratively redesigned the recommendation system.

Another issue involved TypeScript compatibility with Recharts, where an overly restrictive tooltip callback caused type-checking failures. The implementation was corrected using inferred parameter types.

I verified changes through automated backend tests, frontend type checking, production builds, manual workload comparisons and live email delivery testing. By Day 5, all 142 backend tests were passing.

I learned that the effectiveness of AI-assisted development depends heavily on the developer's ability to evaluate generated solutions, identify incorrect assumptions and communicate precise requirements. AI accelerated implementation, while technical judgement remained essential for determining whether the resulting product actually solved the intended problem.

## 5. How would you rate yourself across the following parameters?

### Discipline — 8/10

I consistently worked on TokenTrim across six consecutive days, investing approximately 22.5 hours while managing academic commitments and upcoming university examinations. I maintained daily build logs, documented progress and continued customer outreach alongside development. However, I could have allocated more time to deployment and customer discovery during the earlier stages.

### Code Quality — 8/10

I maintained a modular backend architecture, separated AI-assisted extraction from deterministic calculations, implemented schema validation and expanded automated test coverage to 142 passing backend tests. There is still room for improvement in production monitoring, integration testing and long-term maintainability.

### Design Sense — 7/10

I redesigned the frontend multiple times to improve readability, simplify navigation and make cost-saving recommendations easier to understand. I prioritised clear comparisons, actionable reports and a straightforward calculator experience. Further usability testing with actual customers would help improve the interface.

### Problem-Solving — 8/10

I identified and addressed recommendation inconsistencies, misleading zero-savings scenarios, AI workload extraction limitations and email authentication challenges. I became more comfortable questioning existing implementations and revisiting architectural decisions when the results were unsatisfactory.

### Product Thinking — 8/10

I reached out to more than 20 professionals and completed three customer discovery conversations. These discussions helped me understand the importance of output quality, user trust, independent evaluation and customer segmentation. However, validating the product with organisations directly responsible for substantial LLM API expenditure remains an important next step.

## AI Assistance Disclosure

ChatGPT, Codex and Google Stitch were used throughout the development process for research, architectural planning, code generation, debugging, UI exploration, automated testing and documentation.

I was responsible for defining product requirements, evaluating generated solutions, identifying functional inconsistencies, selecting the recommendation methodology, conducting customer discovery and reviewing application behaviour.

Model quality classifications involve benchmark interpretation and engineering judgement. Estimated savings are based on supplied workload information and available pricing data. Actual savings and model performance require validation against representative production workloads.