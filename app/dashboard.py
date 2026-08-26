import sqlite3

import pandas as pd
import streamlit as st

from app.db import DB_PATH


st.set_page_config(
    page_title="GitHub Security & Access Hygiene",
    layout="wide",
)


def load_data(query):
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(query, conn)


st.title("GitHub Organization Security & Access Hygiene Dashboard")


advisories = load_data(
    """
    SELECT *
    FROM advisories
    """
)

members = load_data(
    """
    SELECT
        m.repo_name,
        m.username,
        m.permission,
        c.commit_count,
        c.pr_opened,
        c.pr_merged,
        c.reviews,
        c.last_activity,
        s.score,
        s.score_source
    FROM members m
    LEFT JOIN contributions c
        ON m.repo_name = c.repo_name
        AND m.username = c.username
    LEFT JOIN contribution_scores s
        ON m.repo_name = s.repo_name
        AND m.username = s.username
    ORDER BY
        m.repo_name,
        s.score DESC
    """
)

recommendations = load_data(
    """
    SELECT *
    FROM access_recommendations
    ORDER BY
        CASE
            WHEN recommendation = 'SUGGEST_REMOVAL' THEN 1
            WHEN recommendation = 'REVIEW' THEN 2
            ELSE 3
        END,
        score ASC
    """
)

scan_runs = load_data(
    """
    SELECT *
    FROM scan_runs
    ORDER BY run_id DESC
    LIMIT 5
    """
)


# ---------------------------------------------------------
# EXECUTIVE SUMMARY
# ---------------------------------------------------------

st.subheader("Executive Security Summary")

col1, col2, col3, col4 = st.columns(4)

total_alerts = len(advisories)

open_alerts = (
    len(advisories[advisories["state"] == "open"])
    if not advisories.empty
    else 0
)

critical_alerts = (
    len(advisories[advisories["severity"] == "critical"])
    if not advisories.empty
    else 0
)

removal_count = (
    len(
        recommendations[
            recommendations["recommendation"]
            == "SUGGEST_REMOVAL"
        ]
    )
    if not recommendations.empty
    else 0
)

col1.metric(
    "Total Advisories",
    total_alerts,
)

col2.metric(
    "Open Advisories",
    open_alerts,
)

col3.metric(
    "Critical Advisories",
    critical_alerts,
)

col4.metric(
    "Access Removal Suggestions",
    removal_count,
)


# ---------------------------------------------------------
# OLDEST UNRESOLVED ADVISORY
# ---------------------------------------------------------

st.divider()

st.subheader("Oldest Unresolved Advisory")

open_advisories = advisories[
    advisories["state"] == "open"
].copy()

if open_advisories.empty:
    st.success(
        "No unresolved advisories."
    )

else:
    oldest = open_advisories.sort_values(
        "age_days",
        ascending=False,
    ).iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Repository",
        oldest["repo_name"],
    )

    col2.metric(
        "Severity",
        str(oldest["severity"]).upper(),
    )

    col3.metric(
        "Package",
        oldest["package_name"],
    )

    col4.metric(
        "Age",
        f"{oldest['age_days']} days",
    )


# ---------------------------------------------------------
# ADVISORY SUMMARY
# ---------------------------------------------------------

st.divider()

st.subheader("Security Advisory Summary")

if advisories.empty:

    st.info(
        "No advisory data available."
    )

else:

    col1, col2 = st.columns(2)

    severity_counts = (
        advisories
        .groupby("severity")
        .size()
        .reset_index(
            name="count"
        )
    )

    status_counts = (
        advisories
        .groupby("state")
        .size()
        .reset_index(
            name="count"
        )
    )

    with col1:
        st.write(
            "Advisories by Severity"
        )

        st.bar_chart(
            severity_counts.set_index(
                "severity"
            )
        )

    with col2:
        st.write(
            "Advisories by Status"
        )

        st.bar_chart(
            status_counts.set_index(
                "state"
            )
        )


# ---------------------------------------------------------
# MOST AFFECTED REPOSITORIES
# ---------------------------------------------------------

st.divider()

st.subheader(
    "Repositories Most Affected"
)

if advisories.empty:

    st.info(
        "No repository advisory data available."
    )

else:

    repo_alert_counts = (
        advisories
        .groupby("repo_name")
        .size()
        .reset_index(
            name="advisory_count"
        )
        .sort_values(
            "advisory_count",
            ascending=False,
        )
    )

    st.bar_chart(
        repo_alert_counts.set_index(
            "repo_name"
        )
    )

    st.dataframe(
        repo_alert_counts,
        width="stretch",
    )


# ---------------------------------------------------------
# ADVISORY DETAILS
# ---------------------------------------------------------

st.divider()

st.subheader(
    "Advisory Details"
)

if advisories.empty:

    st.info(
        "No advisory details available."
    )

else:

    st.dataframe(
        advisories[
            [
                "repo_name",
                "severity",
                "package_name",
                "state",
                "age_days",
            ]
        ],
        width="stretch",
    )


# ---------------------------------------------------------
# MEMBER CONTRIBUTIONS
# ---------------------------------------------------------

st.divider()

st.subheader(
    "Repository Member Contribution Breakdown"
)

repo_options = sorted(
    members[
        "repo_name"
    ]
    .dropna()
    .unique()
    .tolist()
)

selected_repo = st.selectbox(
    "Select repository",
    [
        "All repositories"
    ]
    + repo_options,
)

if selected_repo == "All repositories":

    member_view = members

else:

    member_view = members[
        members["repo_name"]
        == selected_repo
    ]


st.dataframe(
    member_view,
    width="stretch",
)


# ---------------------------------------------------------
# ACCESS RECOMMENDATIONS
# ---------------------------------------------------------

st.divider()

st.subheader(
    "Access Review Recommendations"
)

removal_view = recommendations[
    recommendations[
        "recommendation"
    ]
    == "SUGGEST_REMOVAL"
]

if removal_view.empty:

    st.success(
        "No access removals currently suggested."
    )

else:

    st.warning(
        "These are suggestions for human review only. "
        "No access is automatically removed."
    )

    st.dataframe(
        removal_view[
            [
                "repo_name",
                "username",
                "permission",
                "score",
                "recommendation",
                "reason",
                "source",
            ]
        ],
        width="stretch",
    )


# ---------------------------------------------------------
# RECENT AUTOMATION RUNS
# ---------------------------------------------------------

st.divider()

st.subheader(
    "Recent Automation Runs"
)

if scan_runs.empty:

    st.info(
        "No recorded scan runs."
    )

else:

    st.dataframe(
        scan_runs[
            [
                "run_id",
                "started_at",
                "completed_at",
                "status",
                "repository_count",
            ]
        ],
        width="stretch",
    )


st.divider()

st.caption(
    "Access removal is never automated. "
    "Recommendations require human review."
)