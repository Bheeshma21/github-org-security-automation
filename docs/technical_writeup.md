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
