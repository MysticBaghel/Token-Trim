# Build log

## Day 1 — 2026-12-15
**Hours worked:** 30 mins
**Shipped today:** Initial project documentation and repository setup.
**Learned:** Assignment scope and technical requirements.
**Stuck on:** Nothing yet.
**Tomorrow:** Begin Phase 01.

## Day 2 — 2026-12-16
**Hours worked:** 3 hours  
**Shipped today:** Implemented the deterministic cost optimization engine, pricing registry covering 20 models across six providers, task-specific quality tiers, and API endpoints. All 38 automated tests passed. Initiated customer outreach on LinkedIn.  
**Learned:** Model recommendations require task-specific quality validation rather than price comparison alone. Also learned how caching, batch pricing, and model replacement interact without double-counting savings.  
**Stuck on:** Incomplete benchmark coverage for certain models and awaiting responses from potential interview participants.  
**Tomorrow:** Begin Phase 02 — frontend development and plain-English AI intake. Conduct customer interviews if participants respond.

## Day 3 — 2026-12-17
**Hours worked:** 6 hours
**Shipped today:** Completed Phase 02 frontend integration, redesigned the UI using Stitch, improved AI-assisted workload extraction, and fixed misleading zero-savings recommendations.
**Learned:** Limitations of cost-first optimization, task-specific quality evaluation, and the importance of balancing model capabilities with pricing.
**Customer outreach:** Sent cold DMs to 20+ LinkedIn professionals for customer discovery interviews.
**Stuck on:** Cost-first ranking repeatedly recommends the cheapest eligible model instead of balancing cost and quality.
**Tomorrow:** Improve recommendation logic, verify end-to-end functionality, follow up on customer outreach, and begin Phase 03.

## Day 4 — 2026-12-18
**Hours worked:** 6 hours
**Shipped today:** Refactored the recommendation engine with task-specific model rankings, redesigned the calculator UI/UX, implemented shareable report links, dynamic social previews, and integrated Resend for transactional emails. Expanded automated test coverage and updated project documentation.
**Learned:** The importance of avoiding overengineering, balancing product requirements with technical complexity, and prioritising user experience over unnecessary features.
**Customer outreach:** Received a response from one LinkedIn professional contacted during yesterday's outreach.
**Stuck on:** Live email delivery verification, production deployment, and completing the remaining customer discovery interviews.
**Tomorrow:** Deploy the application, configure production email delivery, run Lighthouse audits, verify end-to-end functionality, and follow up on customer outreach.

## Day 5 — 2026-12-19
**Hours worked:** 4 hours
**Shipped today:** Integrated Gmail API using OAuth 2.0 for transactional email delivery, implemented dynamic recipient selection, redesigned email reports with model comparisons, workload breakdowns and savings estimates. Verified live email delivery and passed all 142 backend tests.
**Learned:** OAuth 2.0 authentication, refresh token management, email deliverability challenges, and the importance of making reports actionable and informative.
**Customer outreach:** Continued customer discovery efforts and prepared follow-ups for pending responses.
**Stuck on:** Emails landing in spam, OAuth refresh token expiry, production deployment, and pending customer interviews.
**Tomorrow:** Deploy the application on Render, configure production environment variables and PostgreSQL, verify public report links, improve email deliverability, run Lighthouse audits, and follow up with potential customers.

## Day 6 — 2026-12-20
**Hours worked:** 3 hours  
**Shipped today:** Rechecked all application functionalities, including cost calculations, model recommendations, AI-assisted workload extraction, report sharing and email delivery. Reviewed project documentation and consolidated customer discovery findings.  
**Learned:** Users prioritise output quality, reliability and response latency alongside cost savings. Independent model evaluation and transparent recommendations are important for building user trust.  
**Customer outreach:** Completed two additional customer discovery conversations with Preeti Shukla and Ankit Pal, bringing the total to three. Gathered insights into real-world AI usage, API cost management, model selection and adoption barriers.  
**Stuck on:** Production deployment, email deliverability and final performance verification.  
**Tomorrow:** Deploy the application on Render, configure production environment variables and PostgreSQL, verify end-to-end functionality in production, run Lighthouse audits, record the demo video and complete the final submission.

## Day 7 — 2026-12-21
**Hours worked:** 1 hour  
**Shipped today:** Deployed the frontend and backend on Render, configured production environment variables, verified core functionality, recorded the product walkthrough and updated the README with the demo video link.  
**Learned:** The importance of production environment configuration, handling free-tier hosting limitations and demonstrating product functionality through real-world examples.  
**Customer outreach:** No additional outreach. Focused on deployment and final submission.  
**Stuck on:** Occasional response delays due to Render's free-tier hosting and temporary report storage using SQLite.  
**Tomorrow:** None. Project completed and submitted.