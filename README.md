# GitHub Organization Security & Access Hygiene Automation

A Python-based automation that scans a GitHub organization for repository security exposure and access hygiene.

## What It Does

The automation:

- Enumerates all repositories in a GitHub organization
- Handles pagination
- Detects archived and forked repositories
- Retrieves GitHub Dependabot/security advisory data when API access is available
- Uses clearly labeled mock advisory data when restricted by GitHub permissions
- Lists repository collaborators and permission levels
- Measures contribution using:
  - Commits in the last 12 months
  - Pull requests opened
  - Pull requests merged
  - Code reviews
  - Recency of activity
- Generates a contribution score from 0–100
- Suggests access review/removal for low-contribution members
- Always protects organization owners
- Handles bots, admins, empty repositories, new repositories, forks, archived repositories, and single-contributor repositories
- Stores results in SQLite
- Supports idempotent re-runs
- Tracks automation runs
- Handles GitHub API rate limits
- Provides a Streamlit dashboard

## Architecture

```text
GitHub Organization
        |
        v
Repository Scanner
        |
        v
Security Advisory Scanner
        |
        v
Member Access Scanner
        |
        v
Contribution Scanner
        |
        v
Contribution Scoring Engine
        |
        v
Access Recommendation Engine
        |
        v
SQLite Database
        |
        v
Streamlit Dashboard

## Dashboard Results

### Executive Security Summary

![Executive Security Summary](docs/screenshots/01_security_summary.png)

### Security Advisory Analysis

![Security Advisory Analysis](docs/screenshots/02_security_advisories.png)

### Access Review Recommendations

![Access Review Recommendations](docs/screenshots/03_access_recommendations.png)

## Submission Deliverables

- [Final PDF Report](deliverables/GitHub_Organization_Security_Access_Hygiene_Report.pdf)
- [Technical Write-up](docs/technical_writeup.md)
- [Execution & Results Report](docs/execution_results.md)
- [Dashboard Screenshots](docs/screenshots/)