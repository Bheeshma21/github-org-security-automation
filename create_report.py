from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


OUTPUT = Path(
    "deliverables/"
    "GitHub_Organization_Security_Access_Hygiene_Report.pdf"
)

SCREENSHOT_DIR = Path("docs/screenshots")


styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    "TitleCustom",
    parent=styles["Title"],
    alignment=TA_CENTER,
    fontSize=20,
    leading=25,
    spaceAfter=18,
)

heading_style = ParagraphStyle(
    "HeadingCustom",
    parent=styles["Heading2"],
    fontSize=14,
    leading=18,
    spaceBefore=12,
    spaceAfter=8,
)

body_style = ParagraphStyle(
    "BodyCustom",
    parent=styles["BodyText"],
    fontSize=9.5,
    leading=14,
    spaceAfter=7,
)

small_style = ParagraphStyle(
    "SmallCustom",
    parent=styles["BodyText"],
    fontSize=8,
    leading=11,
)


def add_page_number(canvas, doc):
    canvas.saveState()

    canvas.setFont(
        "Helvetica",
        8,
    )

    canvas.drawRightString(
        A4[0] - 40,
        25,
        f"Page {doc.page}",
    )

    canvas.restoreState()


def add_screenshot(story, filename, caption):
    path = SCREENSHOT_DIR / filename

    if not path.exists():
        story.append(
            Paragraph(
                f"Screenshot not found: {filename}",
                body_style,
            )
        )
        return

    story.append(
        Paragraph(
            caption,
            heading_style,
        )
    )

    image = Image(
        str(path),
    )

    max_width = 7.1 * inch
    max_height = 8.3 * inch

    scale = min(
        max_width / image.imageWidth,
        max_height / image.imageHeight,
    )

    image.drawWidth = (
        image.imageWidth * scale
    )

    image.drawHeight = (
        image.imageHeight * scale
    )

    story.append(image)
    story.append(Spacer(1, 12))


def build_report():
    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=42,
        bottomMargin=40,
        title=(
            "GitHub Organization Security "
            "& Access Hygiene Automation"
        ),
        author="Bheeshma Reddy",
    )

    story = []

    story.append(
        Paragraph(
            "GitHub Organization Security & "
            "Access Hygiene Automation",
            title_style,
        )
    )

    story.append(
        Paragraph(
            "SDE / Automation Engineer Interview Task",
            styles["Heading3"],
        )
    )

    story.append(
        Spacer(
            1,
            10,
        )
    )

    story.append(
        Paragraph(
            "<b>GitHub Organization:</b> my-test-org",
            body_style,
        )
    )

    story.append(
        Paragraph(
            "<b>Implementation:</b> Python, GitHub REST API, "
            "SQLite, Pandas, Streamlit",
            body_style,
        )
    )

    story.append(
        Paragraph(
            "<b>Repository:</b> "
            "https://github.com/Bheeshma21/"
            "github-org-security-automation",
            body_style,
        )
    )

    story.append(
        Spacer(
            1,
            12,
        )
    )

    story.append(
        Paragraph(
            "1. Project Overview",
            heading_style,
        )
    )

    story.append(
        Paragraph(
            "This project implements an automated GitHub "
            "organization security and access-hygiene workflow. "
            "It scans repositories, evaluates security advisories, "
            "analyzes repository access and contribution activity, "
            "calculates contribution scores, produces safe access "
            "recommendations, and presents the findings in a "
            "Streamlit dashboard.",
            body_style,
        )
    )

    story.append(
        Paragraph(
            "Access removal is never automatically executed. "
            "The system only creates recommendations for human review.",
            body_style,
        )
    )

    story.append(
        Paragraph(
            "2. Automation Workflow",
            heading_style,
        )
    )

    workflow = [
        ["Step", "Component"],
        ["1", "Repository Scan"],
        ["2", "Security Advisory Scan"],
        ["3", "Member Access Scan"],
        ["4", "Contribution Analysis"],
        ["5", "Contribution Scoring"],
        ["6", "Access Recommendation Engine"],
        ["7", "SQLite Persistence"],
        ["8", "Streamlit Dashboard"],
    ]

    table = Table(
        workflow,
        colWidths=[
            0.7 * inch,
            5.7 * inch,
        ],
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.lightgrey,
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.grey,
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP",
                ),
                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    9,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
            ]
        )
    )

    story.append(table)

    story.append(
        Paragraph(
            "3. Contribution Scoring Logic",
            heading_style,
        )
    )

    scoring = [
        ["Signal", "Maximum Points"],
        ["Commits", "30"],
        ["Pull Requests Opened", "15"],
        ["Pull Requests Merged", "20"],
        ["Code Reviews", "15"],
        ["Activity Recency", "20"],
        ["Total", "100"],
    ]

    score_table = Table(
        scoring,
        colWidths=[
            4.5 * inch,
            1.7 * inch,
        ],
    )

    score_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.lightgrey,
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.grey,
                ),
                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    9,
                ),
                (
                    "ALIGN",
                    (1, 1),
                    (1, -1),
                    "CENTER",
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
            ]
        )
    )

    story.append(score_table)

    story.append(
        Spacer(
            1,
            8,
        )
    )

    story.append(
        Paragraph(
            "A contribution score below 20 produces an access-removal "
            "suggestion only when no protection or manual-review rule "
            "applies.",
            body_style,
        )
    )

    story.append(
        Paragraph(
            "4. Edge Cases and Safety Rules",
            heading_style,
        )
    )

    edge_cases = (
        "- Organization owners are always protected.<br/>"
        "- Admin users require human review.<br/>"
        "- Bots and service accounts require manual review.<br/>"
        "- Archived repositories are treated cautiously because "
        "inactivity is expected.<br/>"
        "- Forked repositories may have upstream activity.<br/>"
        "- Brand-new repositories are protected from premature "
        "inactivity decisions.<br/>"
        "- Single-contributor repositories are protected.<br/>"
        "- Empty repositories returning HTTP 409 are handled safely."
    )

    story.append(
        Paragraph(
            edge_cases,
            body_style,
        )
    )

    story.append(
        Paragraph(
            "5. Live and Mock Data",
            heading_style,
        )
    )

    story.append(
        Paragraph(
            "Repository enumeration used live GitHub API data. "
            "The test environment returned HTTP 403 for restricted "
            "Dependabot-alert and collaborator endpoints. The project "
            "therefore attempts the live API first and uses clearly "
            "labeled MOCK data when those restricted APIs cannot be "
            "accessed. Empty-repository contribution responses are "
            "labeled EMPTY_REPO.",
            body_style,
        )
    )

    story.append(
        Paragraph(
            "6. Execution Results",
            heading_style,
        )
    )

    result_data = [
        ["Metric", "Result"],
        ["Repositories scanned", "3"],
        ["Advisories", "3"],
        ["Open advisories", "2"],
        ["Critical advisories", "1"],
        ["Member relationships", "5"],
        ["Access-removal suggestions", "1"],
        ["Protected owner", "Bheeshma21"],
    ]

    result_table = Table(
        result_data,
        colWidths=[
            4.2 * inch,
            2 * inch,
        ],
    )

    result_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.lightgrey,
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.grey,
                ),
                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    9,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
            ]
        )
    )

    story.append(result_table)

    story.append(
        Spacer(
            1,
            10,
        )
    )

    story.append(
        Paragraph(
            "<b>Access recommendation example:</b> "
            "inactive-dev in foobar received score 0/100 and "
            "SUGGEST_REMOVAL. dev-user-1 received 67/100 and KEEP. "
            "Bheeshma21 remained protected as the organization owner "
            "regardless of contribution score.",
            body_style,
        )
    )

    story.append(
        Paragraph(
            "7. Idempotency Verification",
            heading_style,
        )
    )

    idempotency = [
        [
            "Table",
            "Before Run 2",
            "After Run 2",
        ],
        [
            "Repositories",
            "3",
            "3",
        ],
        [
            "Advisories",
            "3",
            "3",
        ],
        [
            "Members",
            "5",
            "5",
        ],
        [
            "Scores",
            "5",
            "5",
        ],
        [
            "Recommendations",
            "5",
            "5",
        ],
        [
            "Scan Runs",
            "1",
            "2",
        ],
    ]

    idem_table = Table(
        idempotency,
        colWidths=[
            2.7 * inch,
            1.7 * inch,
            1.7 * inch,
        ],
    )

    idem_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.lightgrey,
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.grey,
                ),
                (
                    "ALIGN",
                    (1, 1),
                    (-1, -1),
                    "CENTER",
                ),
                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    9,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
            ]
        )
    )

    story.append(idem_table)

    story.append(
        Paragraph(
            "The operational tables remained unchanged after the "
            "second execution. Only the scan-run audit count increased, "
            "demonstrating idempotent behavior.",
            body_style,
        )
    )

    story.append(
        Paragraph(
            "8. Rate-Limit Handling",
            heading_style,
        )
    )

    story.append(
        Paragraph(
            "The GitHub API client checks X-RateLimit-Remaining and "
            "X-RateLimit-Reset. When the remaining request budget falls "
            "below the configured safety threshold, the client waits for "
            "the reset period instead of continuously issuing requests. "
            "For production-scale organizations, further improvements "
            "would include conditional requests, caching, concurrency "
            "limits, exponential backoff, and GitHub App authentication.",
            body_style,
        )
    )

    story.append(PageBreak())

    add_screenshot(
        story,
        "01_security_summary.png",
        "9. Dashboard - Executive Security Summary",
    )

    story.append(PageBreak())

    add_screenshot(
        story,
        "02_security_advisories.png",
        "10. Dashboard - Security Advisory Analysis",
    )

    story.append(PageBreak())

    add_screenshot(
        story,
        "03_access_recommendations.png",
        "11. Dashboard - Access Review Recommendations",
    )

    story.append(PageBreak())

    story.append(
        Paragraph(
            "12. Challenges and AI Usage",
            heading_style,
        )
    )

    story.append(
        Paragraph(
            "Key implementation challenges included restricted GitHub "
            "API permissions, empty-repository HTTP 409 responses, "
            "API-rate-limit considerations, and Streamlit compatibility "
            "changes. These were handled through explicit error paths, "
            "source labeling, safe fallbacks, and runtime verification.",
            body_style,
        )
    )

    story.append(
        Paragraph(
            "An AI coding assistant was used to help structure modules, "
            "review implementation approaches, and assist with "
            "documentation. AI-generated suggestions were validated "
            "against actual runtime results. Token permissions, 403 "
            "responses, 409 handling, owner protection, Streamlit API "
            "changes, and idempotency were manually verified and "
            "corrected where required.",
            body_style,
        )
    )

    story.append(
        Paragraph(
            "13. Production Improvements",
            heading_style,
        )
    )

    improvements = (
        "- Replace demonstration mock data with organization-approved "
        "GitHub App permissions.<br/>"
        "- Add retry/backoff and structured logging.<br/>"
        "- Add historical risk and access-hygiene trends.<br/>"
        "- Improve team and outside-collaborator resolution.<br/>"
        "- Add authenticated deployment for the dashboard.<br/>"
        "- Introduce safe parallelism and caching for organizations "
        "with 100+ repositories."
    )

    story.append(
        Paragraph(
            improvements,
            body_style,
        )
    )

    story.append(
        Paragraph(
            "14. Final Outcome",
            heading_style,
        )
    )

    story.append(
        Paragraph(
            "The final solution provides a re-runnable, API-aware, "
            "auditable GitHub security and access-hygiene automation. "
            "It consolidates repository security exposure and access "
            "recommendations into a dashboard while ensuring that "
            "access-removal decisions always remain under human control.",
            body_style,
        )
    )

    doc.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number,
    )

    print(
        f"PDF created successfully: {OUTPUT}"
    )


if __name__ == "__main__":
    build_report()