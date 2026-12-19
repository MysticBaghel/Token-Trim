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