import os
import sys
from pathlib import Path

import pymupdf
import streamlit as st

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.db.database import (
    get_release_by_id,
    init_db,
    insert_release,
    list_releases,
    update_release,
)
from src.services.health import compute_health_score, health_status


def extract_pdf_text(uploaded_file) -> str:
    if uploaded_file is None:
        return ""

    try:
        pdf_bytes = uploaded_file.getvalue()
        document = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        pages = [page.get_text() for page in document]
        document.close()
        text = "\n\n".join(page for page in pages if page.strip())
        return text.strip()
    except Exception:
        return ""

st.set_page_config(page_title="Release Health Dashboard", layout="wide")

init_db()

st.title("Release Health Dashboard")
st.caption("Simple release overview for tech leads and application support")

releases = list_releases()
release_options = [(release["id"], release["release_name"]) for release in releases]

with st.sidebar:
    st.header("Release Filter")
    if release_options:
        selected_release_id = st.selectbox(
            "Select release",
            options=[row[0] for row in release_options],
            format_func=lambda release_id: next(
                name for id_, name in release_options if id_ == release_id
            ),
            index=0,
        )
    else:
        selected_release_id = None
        st.info("No releases saved yet.")

    st.markdown("---")
    st.header("Add Release")
    with st.form("release_form"):
        release_name = st.text_input("Release name", "Release 2026.08")
        environment = st.selectbox("Environment", ["Production", "Pre-prod", "UAT"])
        owner = st.text_input("Owner", "Tech Lead")
        status = st.selectbox("Release status", ["Green", "Amber", "Red"])
        notes = st.text_area("Notes", "Describe key risks or release notes")
        uploaded_pdf = st.file_uploader("Upload release PDF", type=["pdf"])
        extracted_summary = extract_pdf_text(uploaded_pdf)
        release_summary = st.text_area(
            "Release summary from PDF",
            height=180,
            value=(
                extracted_summary
                or "- Added task priority and due date support\n"
                "- Updated backend service to support task deletion\n"
                "- Refactored UI for task status toggling"
            ),
        )

        ticket_count = st.number_input("Open tickets", min_value=0, value=2)
        critical_ticket_count = st.number_input("Critical tickets", min_value=0, value=0)
        log_issue_count = st.number_input("Log issues", min_value=0, value=1)
        high_severity_log_count = st.number_input("High severity log issues", min_value=0, value=0)
        failed_db_scripts = st.number_input("Failed DB scripts", min_value=0, value=0)
        impacted_components = st.number_input("Impacted components", min_value=0, value=2)

        submitted = st.form_submit_button("Save Release")

        if submitted:
            pdf_file_name = ""
            if uploaded_pdf is not None:
                raw_dir = Path(PROJECT_ROOT) / "data" / "raw"
                raw_dir.mkdir(parents=True, exist_ok=True)
                safe_name = uploaded_pdf.name.replace(" ", "_")
                target_path = raw_dir / safe_name
                with open(target_path, "wb") as file_handle:
                    file_handle.write(uploaded_pdf.getvalue())
                pdf_file_name = safe_name

            insert_release(
                release_name=release_name,
                environment=environment,
                status=status,
                owner=owner,
                notes=notes,
                ticket_count=int(ticket_count),
                critical_ticket_count=int(critical_ticket_count),
                log_issue_count=int(log_issue_count),
                high_severity_log_count=int(high_severity_log_count),
                failed_db_scripts=int(failed_db_scripts),
                impacted_components=int(impacted_components),
                release_summary=release_summary,
                pdf_file_name=pdf_file_name,
            )
            st.success("Release saved successfully")
            st.rerun()

selected_release = get_release_by_id(selected_release_id) if selected_release_id is not None else None

if selected_release:
    score = compute_health_score(
        ticket_count=selected_release.get("ticket_count", 0),
        critical_ticket_count=selected_release.get("critical_ticket_count", 0),
        log_issue_count=selected_release.get("log_issue_count", 0),
        high_severity_log_count=selected_release.get("high_severity_log_count", 0),
        failed_db_scripts=selected_release.get("failed_db_scripts", 0),
        impacted_components=selected_release.get("impacted_components", 0),
    )
    overall_status = health_status(score)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Overall Health", overall_status)
    with col2:
        st.metric("Health Score", f"{score}/100")
    with col3:
        st.metric("Open Tickets", selected_release.get("ticket_count", 0))
    with col4:
        st.metric("Impacted Components", selected_release.get("impacted_components", 0))

    st.subheader("Selected Release Summary")
    st.write(f"Release: {selected_release['release_name']}")
    st.write(f"Environment: {selected_release['environment']}")
    st.write(f"Owner: {selected_release['owner']}")
    st.write(f"Status: {selected_release['status']}")
    st.write(f"Notes: {selected_release['notes'] or 'No notes provided'}")

    if selected_release.get("pdf_file_name"):
        st.write(f"PDF file: {selected_release['pdf_file_name']}")

    st.text_area(
        "Release summary from PDF / entered text",
        value=(selected_release.get("release_summary") or "No summary available."),
        height=200,
        disabled=True,
    )

    st.markdown("---")
    st.subheader("Attach PDF to this release")
    with st.form(f"update_release_pdf_{selected_release['id']}"):
        uploaded_pdf = st.file_uploader(
            "Upload a PDF for this release",
            type=["pdf"],
            key=f"existing_release_pdf_{selected_release['id']}",
        )
        summary_text = st.text_area(
            "Release summary",
            value=(selected_release.get("release_summary") or ""),
            height=180,
            key=f"existing_release_summary_{selected_release['id']}",
        )
        submitted = st.form_submit_button("Save PDF & Summary")

        if submitted:
            pdf_file_name = selected_release.get("pdf_file_name") or ""
            extracted_summary = summary_text

            if uploaded_pdf is not None:
                raw_dir = Path(PROJECT_ROOT) / "data" / "raw"
                raw_dir.mkdir(parents=True, exist_ok=True)
                safe_name = uploaded_pdf.name.replace(" ", "_")
                target_path = raw_dir / safe_name
                with open(target_path, "wb") as file_handle:
                    file_handle.write(uploaded_pdf.getvalue())
                pdf_file_name = safe_name
                extracted_summary = extract_pdf_text(uploaded_pdf) or summary_text

            update_release(
                release_id=selected_release["id"],
                release_summary=extracted_summary,
                pdf_file_name=pdf_file_name,
            )
            st.success("PDF and summary updated for the selected release.")
            st.rerun()
else:
    st.info("Select a release from the sidebar or add a new one to begin.")

st.subheader("Saved Releases")
if releases:
    st.dataframe(releases, width="stretch")
else:
    st.write("No release records available.")

summary_tab, impact_tab, tickets_tab, logs_tab, db_tab, runbook_tab = st.tabs([
    "Summary",
    "Impact",
    "Tickets",
    "Logs",
    "DB Scripts",
    "Runbook",
])

with summary_tab:
    if selected_release:
        st.info(f"{selected_release['release_name']} is currently tracked as {overall_status}.")
    else:
        st.info("Add a release to see summary details.")

with impact_tab:
    st.warning("Impacted components and business risk summary will appear here.")

with tickets_tab:
    st.success("Jira and ServiceNow references will appear here.")

with logs_tab:
    st.error("Log anomalies and any custom alerting will appear here.")

with db_tab:
    st.info("Database script execution status and rollback readiness will appear here.")

with runbook_tab:
    st.write("- Validate release prerequisites")
    st.write("- Confirm migration scripts")
    st.write("- Check dependency health")
    st.write("- Validate logs and ticket status")
    st.write("- Rollback if critical anomalies are detected")
