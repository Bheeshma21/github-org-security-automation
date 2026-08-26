# GitHub Organization Security & Access Hygiene Automation

## Overview

This project implements a Python-based automation that scans a GitHub organization for repository security exposure and access hygiene. It enumerates organization repositories, retrieves security advisory information, analyzes repository collaborators and their contribution activity, calculates a contribution score, generates access-review recommendations, and presents the results in a Streamlit dashboard.

The solution was intentionally built as a code-first internal tooling workflow using Python, the GitHub REST API, SQLite, Pandas, and Streamlit. Access removal is never executed automatically; the system only produces recommendations for human review.

## Contribution Scoring Logic

Contribution is evaluated over a 12-month lookback window using five signals:

* Commits: maximum 30 points
* Pull requests opened: maximum 15 points
* Pull requests merged: maximum 20 points
* Code reviews: maximum 15 points
* Activity recency: maximum 20 points

The total score is capped at 100.

This weighting gives more value to code contribution, merged work, and recent activity while still rewarding collaboration through pull requests and reviews. A score below 20 is considered low contribution and generates an access-removal suggestion, unless an edge-case protection applies.

## Edge Cases and Assumptions

The automation handles several cases explicitly:

* Organization owners are always protected from removal suggestions.
* Admin users are not automatically flagged for removal and require human review.
* Bots and service accounts are treated as manual-review cases.
* Archived repositories are treated cautiously because inactivity is expected.
* Forked repositories are marked for review because contributions may happen upstream.
* Brand-new repositories are protected because insufficient activity history exists.
* Single-contributor repositories are protected to avoid accidental lockout.
* Empty repositories are handled without failing when GitHub returns a `409 Conflict`.

The test organization exposed some GitHub API permission limitations. Dependabot alerts and collaborator endpoints returned `403 Forbidden`, so clearly labeled mock data was used for those restricted areas. Repository enumeration and contribution-related APIs were attempted against live GitHub data where available. This is allowed by the assignment when security APIs are impractical to access.

## Reliability and Idempotency

The automation is re-runnable and uses SQLite `UPSERT` behavior so repository, advisory, member, score, and recommendation records are updated instead of duplicated. A separate `scan_runs` table records each execution for auditability.

A second full run confirmed that repository, advisory, member, score, and recommendation counts remained unchanged while only the scan-run count increased. This demonstrates idempotent behavior as required.

The GitHub client also inspects `X-RateLimit-Remaining` and `X-RateLimit-Reset`. When the remaining request count becomes low, execution waits until the reset window instead of continuously sending requests.

## Production-Ready Improvements

For a production deployment, I would replace mock data with a GitHub App or organization-approved token with the required security permissions, add structured logging and retry/backoff handling, parallelize safe repository scans while respecting rate limits, support team-based and outside-collaborator access more deeply, store historical contribution trends, and deploy the dashboard behind authentication.

The current implementation focuses on correctness, safe access recommendations, idempotency, API-aware execution, and a dashboard that a security lead can review quickly.

## Automation Challenges

The main challenge was GitHub API permission restrictions. The Dependabot alerts and collaborator endpoints returned `403 Forbidden` for the test organization. Instead of hiding this limitation, the automation attempts the live API first and then falls back to clearly labeled mock data where access is impractical.

Another challenge was handling empty repositories. GitHub returned `409 Conflict` for commit-history requests on empty repositories. This was handled explicitly and recorded as `EMPTY_REPO` so the full workflow could continue safely.

API rate limits were also considered. The GitHub client checks the remaining request quota and reset time and pauses when the request budget becomes low.

## Features Built on Top of Existing Tools

The solution adds several features beyond simply calling GitHub APIs:

- Idempotent SQLite persistence using UPSERT logic
- Scan-run audit history
- Contribution scoring from multiple activity signals
- Human-safe access recommendation rules
- Organization-owner protection
- Edge-case handling for bots, admins, forks, archived repositories, new repositories, single-contributor repositories, and empty repositories
- Automatic live/mock source labeling
- A security-focused Streamlit dashboard
- One-command orchestration through `python -m app.main`

A future production improvement would be to add historical trend analysis so security leads could see whether repository risk and access hygiene are improving or degrading over time.

## AI / LLM Usage

An AI coding assistant was used during development to help structure the Python modules, suggest GitHub REST API integration patterns, review implementation logic, and assist with documentation.

AI-generated suggestions were not treated as automatically correct. Outputs were verified by running the code against the test GitHub organization and checking actual API responses.

Examples where AI output required verification or adjustment included:

- GitHub token permissions for Dependabot alerts
- `403 Forbidden` responses from restricted GitHub APIs
- Handling `409 Conflict` for empty repositories
- Streamlit API changes such as replacing deprecated `use_container_width`
- Ensuring organization owners could never receive removal suggestions
- Confirming idempotency through repeated full automation runs

The final implementation decisions were based on observed runtime behavior and the assignment requirements rather than relying only on AI-generated code.