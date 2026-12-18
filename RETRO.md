# Retrospective working notes

The assignment asks for five personal answers of 150–400 words each. These engineering notes are prompts for the author. They do not establish personal experience or time worked.

## 1. Hardest bug and diagnosis

The existing calculation and model index could disagree. The index divided a benchmark score by a fixed 3:1 list-price mix. The primary selection used monthly scenario costs. Reproduce with an output-heavy line, inspect baseline and effective prices, then compare the three recommendation cards. Describe your own initial hypothesis and investigation.

## 2. A decision reversed

The previous registry used knowledge as a proxy for both summarisation and RAG. The revised engine requires direct evidence or a user attestation. Explain the implications for coverage and which trade-off you chose.

## 3. Prompt evolution

The regression case is a description naming only a model family. The prompt requires an exact known ID and otherwise leaves the field for review. Include your actual failed input and observed output if available.

## 4. AI assistance and verification

ChatGPT Codex assisted with repository review, public benchmark research, implementation, test execution and documentation. The work included generating the frontend dependency manifest. The first type-check exposed an overly narrow tooltip callback in the existing UI against the selected Recharts dependency. The callback now uses inferred parameter types. Review generated changes and document a specific error you caught yourself.

## 5. Self-ratings

Give your own score out of ten with one reason each for discipline, code quality, design sense, problem-solving and product thinking. Use actual commit history and user feedback.


## AI assistance disclosure for review

ChatGPT assisted with the FastAPI tier catalog, calculator, Next.js forms, documentation and tests. An earlier design used separate rules for the shortlist and the ranking table. The new task catalog keeps them aligned. The tier assignments include editorial judgment and still need production validation. The automated tests check calculations and data consistency. They cannot establish model quality on a customer's workload.
