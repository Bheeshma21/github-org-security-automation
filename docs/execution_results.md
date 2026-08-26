# GitHub Organization Security & Access Hygiene Automation
## Execution & Results Report

## 1. Test Environment

The automation was demonstrated using the GitHub organization:

```text
my-test-org
```

The organization contained 3 repositories:

```text
my-test-org/test-888
my-test-org/foobar
my-test-org/hello-world
```

The project was executed using Python in a virtual environment and stores processed results in SQLite.

---

## 2. Full Automation Command

The complete workflow can be executed with one command:

```bash
python -m app.main
```

The automation executes six stages:

```text
Repository Scan
      ↓
Advisory Scan
      ↓
Member Scan
      ↓
Contribution Scan
      ↓
Contribution Scoring
      ↓
Access Recommendations
```

---

## 3. Repository Scan

The first stage enumerated repositories from the configured GitHub organization.

Output:

```text
Organization: my-test-org
Repositories found: 3
Repository data saved successfully.
```

Result:

```text
my-test-org/test-888
my-test-org/foobar
my-test-org/hello-world
```

Repository metadata including archived and fork status is persisted for later access-review decisions.

---

## 4. Security Advisory Scan

The live Dependabot endpoint returned `403 Forbidden` because the test token did not have access to repository Dependabot alerts.

For demonstration, clearly labeled mock advisory records were used.

Output:

```text
my-test-org/hello-world: 1 alerts | source=MOCK
my-test-org/foobar: 1 alerts | source=MOCK
my-test-org/test-888: 1 alerts | source=MOCK

Repositories scanned: 3
Total alerts found: 3
```

The collected advisory fields include:

```text
Repository
Severity
Affected package
State
Age
```

Dashboard result:

```text
Total Advisories: 3
Open Advisories: 2
Critical Advisories: 1
```

The oldest unresolved advisory in the demonstration dataset was:

```text
Repository: test-888
Severity: CRITICAL
Package: django
Age: 98 days
```

---

## 5. Repository Member Scan

The collaborator endpoint was restricted by the GitHub token and returned `403 Forbidden`.

Clearly labeled mock collaborator data was therefore used.

Output:

```text
Repository: my-test-org/hello-world | source=MOCK
- Bheeshma21 | permission=admin
- dev-user-1 | permission=write

Repository: my-test-org/foobar | source=MOCK
- Bheeshma21 | permission=admin
- inactive-dev | permission=write

Repository: my-test-org/test-888 | source=MOCK
- Bheeshma21 | permission=admin
```

Total repository-member relationships stored:

```text
5
```

---

## 6. Contribution Analysis

Contribution analysis uses a 365-day lookback window.

Signals evaluated:

```text
Commits authored
Pull requests opened
Pull requests merged
Code reviews
Last activity
```

Observed output:

```text
foobar | Bheeshma21 | commits=0 | prs_opened=0 | prs_merged=0 | reviews=0 | last_activity=None | source=EMPTY_REPO

foobar | inactive-dev | commits=0 | prs_opened=0 | prs_merged=0 | reviews=0 | last_activity=None | source=EMPTY_REPO

hello-world | Bheeshma21 | commits=0 | prs_opened=0 | prs_merged=0 | reviews=0 | last_activity=None | source=EMPTY_REPO

hello-world | dev-user-1 | commits=0 | prs_opened=0 | prs_merged=0 | reviews=0 | last_activity=None | source=EMPTY_REPO

test-888 | Bheeshma21 | commits=0 | prs_opened=0 | prs_merged=0 | reviews=0 | last_activity=None | source=LIVE
```

Empty repositories returning GitHub `409 Conflict` are handled safely and recorded as `EMPTY_REPO` instead of terminating the workflow.

---

## 7. Contribution Scoring

Contribution is converted into a score from 0 to 100.

Weighting:

| Signal | Maximum Points |
|---|---:|
| Commits | 30 |
| PRs opened | 15 |
| PRs merged | 20 |
| Code reviews | 15 |
| Activity recency | 20 |
| Total | 100 |

A small clearly labeled mock contribution scenario was used to demonstrate how different activity levels affect recommendations.

Output:

```text
foobar | Bheeshma21 | score=0/100 | source=LIVE
foobar | inactive-dev | score=0/100 | source=MOCK
hello-world | Bheeshma21 | score=0/100 | source=LIVE
hello-world | dev-user-1 | score=67/100 | source=MOCK
test-888 | Bheeshma21 | score=0/100 | source=LIVE
```

The removal-review threshold is:

```text
score < 20
```

---

## 8. Access Recommendations

The automation never removes GitHub access automatically.

It generates one of:

```text
KEEP
REVIEW
SUGGEST_REMOVAL
```

Organization owner protection was verified:

```text
Protected org owners: Bheeshma21
Removal threshold: 20/100
```

Result:

```text
foobar | Bheeshma21
score=0
recommendation=KEEP
reason=Organization owner protected from removal

foobar | inactive-dev
score=0
recommendation=SUGGEST_REMOVAL
reason=Contribution score 0 is below threshold 20

hello-world | dev-user-1
score=67
recommendation=KEEP
reason=Contribution level justifies current access

hello-world | Bheeshma21
score=0
recommendation=KEEP
reason=Organization owner protected from removal

test-888 | Bheeshma21
score=0
recommendation=KEEP
reason=Organization owner protected from removal
```

The demonstration produced:

```text
Access Removal Suggestions: 1
```

No access was automatically revoked.

---

## 9. Edge-Case Handling

The implementation includes explicit handling for:

```text
Organization owners
Admin accounts
Bots/service accounts
Archived repositories
Forked repositories
Brand-new repositories
Single-contributor repositories
Empty repositories
Low-activity contributors
GitHub API permission failures
```

Owners are always protected.

Admins and service accounts require human review.

Archived repositories are not judged solely on inactivity.

Forked repositories are reviewed cautiously because contribution may occur upstream.

---

## 10. Idempotency Test

The automation was executed twice to verify that repeated runs do not duplicate operational data.

Before second run:

```text
repos=3
advisories=3
members=5
scores=5
recommendations=5
runs=1
```

After second run:

```text
repos=3
advisories=3
members=5
scores=5
recommendations=5
runs=2
```

Result:

```text
PASS
```

Repository, advisory, member, score, and recommendation counts remained unchanged.

Only `scan_runs` increased because every execution is intentionally recorded for audit history.

---

## 11. GitHub API Rate-Limit Handling

The GitHub client monitors:

```text
X-RateLimit-Remaining
X-RateLimit-Reset
```

When the remaining request budget becomes low, the automation waits for the reset window rather than continuously issuing requests.

This provides a basic safeguard for larger organizations.

---

## 12. Dashboard

The dashboard is launched with:

```bash
python -m streamlit run app/dashboard.py
```

The Streamlit dashboard provides:

```text
Executive Security Summary
Oldest Unresolved Advisory
Advisories by Severity
Advisories by Status
Repositories Most Affected
Advisory Details
Repository Member Contribution Breakdown
Access Review Recommendations
Recent Automation Runs
```

Current demonstration summary:

```text
Total Advisories: 3
Open Advisories: 2
Critical Advisories: 1
Access Removal Suggestions: 1
```

The dashboard explicitly states:

```text
Access removal is never automated.
Recommendations require human review.
```

---

## 13. Final Result

The automation successfully demonstrates an end-to-end GitHub organization security and access-hygiene workflow.

```text
GitHub API
    ↓
Repository + Security + Access Collection
    ↓
Contribution Analysis
    ↓
Contribution Scoring
    ↓
Safe Access Recommendations
    ↓
SQLite Persistence
    ↓
Streamlit Security Dashboard
```

Restricted GitHub API areas are clearly marked as mock data rather than presented as live results.

The workflow is re-runnable, API-aware, auditable, and designed so that access-removal decisions always remain under human control.