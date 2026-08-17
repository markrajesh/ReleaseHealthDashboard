PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS releases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    release_key TEXT UNIQUE,
    release_name TEXT NOT NULL,
    application_name TEXT,
    environment TEXT NOT NULL,
    owner TEXT,
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ingestion_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    release_id INTEGER NOT NULL,
    trigger_type TEXT NOT NULL,
    started_at TEXT NOT NULL,
    finished_at TEXT,
    status TEXT NOT NULL,
    source_type TEXT NOT NULL,
    source_location TEXT,
    error_message TEXT,
    FOREIGN KEY (release_id) REFERENCES releases(id)
);

CREATE TABLE IF NOT EXISTS release_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    release_id INTEGER NOT NULL,
    ingestion_run_id INTEGER,
    captured_at TEXT NOT NULL,
    snapshot_date TEXT NOT NULL,
    release_name TEXT NOT NULL,
    environment TEXT NOT NULL,
    status TEXT NOT NULL,
    owner TEXT,
    notes TEXT,
    ticket_count INTEGER NOT NULL DEFAULT 0,
    critical_ticket_count INTEGER NOT NULL DEFAULT 0,
    log_issue_count INTEGER NOT NULL DEFAULT 0,
    high_severity_log_count INTEGER NOT NULL DEFAULT 0,
    failed_db_scripts INTEGER NOT NULL DEFAULT 0,
    impacted_components_count INTEGER NOT NULL DEFAULT 0,
    health_score INTEGER NOT NULL DEFAULT 0,
    release_summary TEXT,
    metrics_json TEXT,
    FOREIGN KEY (release_id) REFERENCES releases(id),
    FOREIGN KEY (ingestion_run_id) REFERENCES ingestion_runs(id)
);

CREATE TABLE IF NOT EXISTS snapshot_components (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    snapshot_id INTEGER NOT NULL,
    component_name TEXT NOT NULL,
    criticality TEXT,
    impact_area TEXT,
    risk_level TEXT,
    impact_reason TEXT,
    FOREIGN KEY (snapshot_id) REFERENCES release_snapshots(id)
);

CREATE TABLE IF NOT EXISTS snapshot_tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    snapshot_id INTEGER NOT NULL,
    source TEXT NOT NULL,
    ticket_key TEXT NOT NULL,
    summary TEXT,
    status TEXT,
    priority TEXT,
    severity TEXT,
    assignee TEXT,
    url TEXT,
    FOREIGN KEY (snapshot_id) REFERENCES release_snapshots(id)
);

CREATE TABLE IF NOT EXISTS snapshot_log_issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    snapshot_id INTEGER NOT NULL,
    component TEXT,
    severity TEXT,
    pattern TEXT,
    occurrence_count INTEGER NOT NULL DEFAULT 1,
    first_seen_at TEXT,
    last_seen_at TEXT,
    FOREIGN KEY (snapshot_id) REFERENCES release_snapshots(id)
);

CREATE TABLE IF NOT EXISTS snapshot_db_scripts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    snapshot_id INTEGER NOT NULL,
    script_name TEXT NOT NULL,
    execution_status TEXT,
    rollback_required INTEGER NOT NULL DEFAULT 0,
    executed_at TEXT,
    FOREIGN KEY (snapshot_id) REFERENCES release_snapshots(id)
);

CREATE TABLE IF NOT EXISTS source_artifacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ingestion_run_id INTEGER,
    release_id INTEGER NOT NULL,
    artifact_type TEXT NOT NULL,
    source_name TEXT NOT NULL,
    source_path TEXT,
    checksum TEXT,
    extracted_text TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ingestion_run_id) REFERENCES ingestion_runs(id),
    FOREIGN KEY (release_id) REFERENCES releases(id)
);

CREATE INDEX IF NOT EXISTS idx_ingestion_runs_release_started
    ON ingestion_runs(release_id, started_at DESC);

CREATE INDEX IF NOT EXISTS idx_release_snapshots_release_date
    ON release_snapshots(release_id, snapshot_date, captured_at DESC);

CREATE INDEX IF NOT EXISTS idx_snapshot_components_snapshot
    ON snapshot_components(snapshot_id, component_name);

CREATE INDEX IF NOT EXISTS idx_snapshot_tickets_snapshot
    ON snapshot_tickets(snapshot_id, source, ticket_key);

CREATE INDEX IF NOT EXISTS idx_snapshot_log_issues_snapshot
    ON snapshot_log_issues(snapshot_id, component, severity);

CREATE INDEX IF NOT EXISTS idx_snapshot_db_scripts_snapshot
    ON snapshot_db_scripts(snapshot_id, script_name);

CREATE INDEX IF NOT EXISTS idx_source_artifacts_release
    ON source_artifacts(release_id, artifact_type);