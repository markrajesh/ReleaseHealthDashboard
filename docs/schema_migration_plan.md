# SQLite Schema Migration Plan

This plan evolves the current MVP schema into the end-state snapshot-first design without breaking the dashboard.

## Goals

- Keep `releases` as the stable identity table.
- Keep `release_snapshots` as the immutable history header table.
- Store changing data under `snapshot_id` so Jira, log, and component history can vary by day.
- Track each scheduled run separately.
- Preserve traceability back to raw PDF, Jira, and log inputs.

## Phase 1: Add new tables alongside the current MVP schema

Create these tables first:

- `ingestion_runs`
- `release_snapshots`
- `snapshot_components`
- `snapshot_tickets`
- `snapshot_log_issues`
- `snapshot_db_scripts`
- `source_artifacts`

Keep the existing MVP tables in place during this phase. Do not remove current columns yet.

## Phase 2: Start writing snapshots on every ingestion

When a release is created or refreshed:

1. Insert or update the `releases` row.
2. Create an `ingestion_runs` row for the execution.
3. Insert one `release_snapshots` row for the captured state.
4. Insert child rows for the snapshot into the `snapshot_*` tables.
5. Insert one or more `source_artifacts` rows for the PDF, Jira export, or log files used.

This makes each daily run immutable and auditable.

## Phase 3: Backfill historical data from the MVP tables

Create a one-time backfill job that:

- copies current `releases` rows into a baseline `release_snapshots` row
- copies existing component, ticket, log, and DB script detail into the new snapshot-scoped child tables
- creates a `source_artifacts` entry for the original PDF or imported file where available

If exact historical detail is missing, store the best available roll-up values and keep the snapshot row anyway.

## Phase 4: Switch the application to snapshot-first reads

Update the dashboard so it reads from `release_snapshots` and the snapshot child tables for:

- selected release details
- historical date filters
- health metrics
- drill-down lists for tickets, impacts, logs, and DB scripts

Leave the original MVP columns in place until the new read path is stable.

## Phase 5: Deprecate redundant MVP columns

After the snapshot-first flow is stable, remove or stop writing columns that are only duplicated roll-ups, such as:

- live count-only fields that are fully represented in snapshot child tables
- any temporary fields that were added just for the MVP UI

Keep only fields that are still useful as current-state shortcuts.

## Recommended cutover order

1. Create new tables.
2. Write snapshots during current save/update flows.
3. Backfill old data.
4. Move dashboard reads to snapshot tables.
5. Add scheduler and external ingestion jobs.
6. Trim redundant MVP-only columns later.

## Validation checks

- A release can have multiple snapshots across different dates.
- A snapshot can have zero or many tickets, components, logs, and scripts.
- The dashboard can load a historical date without reading current live values.
- Every scheduled ingestion run can be traced back to raw input files.
- Adding a new impacted component does not require a schema change.

## Design rule

If a field changes over time, store it under `snapshot_id`.
If a field identifies the release itself, store it on `releases`.
If a field describes the execution of a run, store it on `ingestion_runs`.