# Release Health Dashboard

A simple Python-based dashboard for tracking release health, impacted components, ticket references, log anomalies, and DB script readiness.

## Project structure

- `src/dashboard/` - Streamlit dashboard UI
- `src/ingestion/` - PDF, Jira, ServiceNow, log, and DB script ingestion modules
- `src/services/` - business logic and health scoring
- `src/db/` - SQLite data access and schema management
- `data/raw/` - raw uploaded files and sample inputs
- `requirements.txt` - Python dependencies
- `.gitignore` - local environment exclusions

## MVP goals

- Upload release PDF
- Parse release summary and impacted components
- Pull Jira and ServiceNow references
- Review log anomalies from release window
- Track deployment / DB scripts
- Show overall release health score
- Display runbook and escalation guidance

## Suggested first run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run src/dashboard/app.py
```
