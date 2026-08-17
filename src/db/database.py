import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "release_dashboard.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _ensure_release_columns(conn):
    existing_columns = [
        row[1] for row in conn.execute("PRAGMA table_info(releases)").fetchall()
    ]
    required_columns = [
        ("release_key", "TEXT"),
        ("application_name", "TEXT"),
        ("active", "INTEGER DEFAULT 1"),
        ("created_at", "TEXT DEFAULT CURRENT_TIMESTAMP"),
        ("updated_at", "TEXT DEFAULT CURRENT_TIMESTAMP"),
        ("ticket_count", "INTEGER DEFAULT 0"),
        ("critical_ticket_count", "INTEGER DEFAULT 0"),
        ("log_issue_count", "INTEGER DEFAULT 0"),
        ("high_severity_log_count", "INTEGER DEFAULT 0"),
        ("failed_db_scripts", "INTEGER DEFAULT 0"),
        ("impacted_components", "INTEGER DEFAULT 0"),
        ("release_summary", "TEXT"),
        ("pdf_file_name", "TEXT"),
    ]

    for column_name, column_def in required_columns:
        if column_name not in existing_columns:
            conn.execute(
                f"ALTER TABLE releases ADD COLUMN {column_name} {column_def}"
            )


def _ensure_release_snapshot_columns(conn):
    existing_columns = [
        row[1] for row in conn.execute("PRAGMA table_info(release_snapshots)").fetchall()
    ]
    required_columns = [
        ("release_id", "INTEGER NOT NULL"),
        ("ingestion_run_id", "INTEGER"),
        ("captured_at", "TEXT NOT NULL"),
        ("snapshot_date", "TEXT NOT NULL"),
        ("release_name", "TEXT NOT NULL"),
        ("environment", "TEXT NOT NULL"),
        ("status", "TEXT NOT NULL"),
        ("owner", "TEXT"),
        ("notes", "TEXT"),
        ("ticket_count", "INTEGER DEFAULT 0"),
        ("critical_ticket_count", "INTEGER DEFAULT 0"),
        ("log_issue_count", "INTEGER DEFAULT 0"),
        ("high_severity_log_count", "INTEGER DEFAULT 0"),
        ("failed_db_scripts", "INTEGER DEFAULT 0"),
        ("impacted_components", "INTEGER DEFAULT 0"),
        ("release_summary", "TEXT"),
        ("pdf_file_name", "TEXT"),
        ("health_score", "INTEGER DEFAULT 0"),
        ("metrics_json", "TEXT"),
    ]

    for column_name, column_def in required_columns:
        if column_name not in existing_columns:
            conn.execute(
                f"ALTER TABLE release_snapshots ADD COLUMN {column_name} {column_def}"
            )


def _ensure_ingestion_run_columns(conn):
    existing_columns = [
        row[1] for row in conn.execute("PRAGMA table_info(ingestion_runs)").fetchall()
    ]
    required_columns = [
        ("release_id", "INTEGER NOT NULL"),
        ("trigger_type", "TEXT NOT NULL"),
        ("started_at", "TEXT NOT NULL"),
        ("finished_at", "TEXT"),
        ("status", "TEXT NOT NULL"),
        ("source_type", "TEXT NOT NULL"),
        ("source_location", "TEXT"),
        ("error_message", "TEXT"),
    ]

    for column_name, column_def in required_columns:
        if column_name not in existing_columns:
            conn.execute(
                f"ALTER TABLE ingestion_runs ADD COLUMN {column_name} {column_def}"
            )


def init_db() -> None:
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS releases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            release_key TEXT UNIQUE,
            release_name TEXT NOT NULL,
            application_name TEXT,
            environment TEXT NOT NULL,
            status TEXT NOT NULL,
            owner TEXT,
            active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            notes TEXT,
            ticket_count INTEGER DEFAULT 0,
            critical_ticket_count INTEGER DEFAULT 0,
            log_issue_count INTEGER DEFAULT 0,
            high_severity_log_count INTEGER DEFAULT 0,
            failed_db_scripts INTEGER DEFAULT 0,
            impacted_components INTEGER DEFAULT 0,
            release_summary TEXT,
            pdf_file_name TEXT
        )
        """
    )
    _ensure_release_columns(conn)
    conn.execute(
        """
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
            FOREIGN KEY(release_id) REFERENCES releases(id)
        )
        """
    )
    _ensure_ingestion_run_columns(conn)
    conn.execute(
        """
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
            ticket_count INTEGER DEFAULT 0,
            critical_ticket_count INTEGER DEFAULT 0,
            log_issue_count INTEGER DEFAULT 0,
            high_severity_log_count INTEGER DEFAULT 0,
            failed_db_scripts INTEGER DEFAULT 0,
            impacted_components INTEGER DEFAULT 0,
            release_summary TEXT,
            pdf_file_name TEXT,
            health_score INTEGER DEFAULT 0,
            metrics_json TEXT,
            FOREIGN KEY(release_id) REFERENCES releases(id)
            FOREIGN KEY(ingestion_run_id) REFERENCES ingestion_runs(id)
        )
        """
    )
    _ensure_release_snapshot_columns(conn)
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_release_snapshots_release_date ON release_snapshots(release_id, snapshot_date)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_ingestion_runs_release_started ON ingestion_runs(release_id, started_at DESC)"
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS components (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            release_id INTEGER NOT NULL,
            component TEXT NOT NULL,
            criticality TEXT,
            impact_area TEXT,
            risk_level TEXT,
            FOREIGN KEY(release_id) REFERENCES releases(id)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS snapshot_components (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            snapshot_id INTEGER NOT NULL,
            component_name TEXT NOT NULL,
            criticality TEXT,
            impact_area TEXT,
            risk_level TEXT,
            impact_reason TEXT,
            FOREIGN KEY(snapshot_id) REFERENCES release_snapshots(id)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            release_id INTEGER NOT NULL,
            source TEXT,
            ticket_id TEXT,
            summary TEXT,
            status TEXT,
            FOREIGN KEY(release_id) REFERENCES releases(id)
        )
        """
    )
    conn.execute(
        """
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
            FOREIGN KEY(snapshot_id) REFERENCES release_snapshots(id)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS log_issues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            release_id INTEGER NOT NULL,
            component TEXT,
            severity TEXT,
            pattern TEXT,
            timestamp TEXT,
            FOREIGN KEY(release_id) REFERENCES releases(id)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS snapshot_log_issues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            snapshot_id INTEGER NOT NULL,
            component TEXT,
            severity TEXT,
            pattern TEXT,
            occurrence_count INTEGER NOT NULL DEFAULT 1,
            first_seen_at TEXT,
            last_seen_at TEXT,
            FOREIGN KEY(snapshot_id) REFERENCES release_snapshots(id)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS db_scripts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            release_id INTEGER NOT NULL,
            script_name TEXT,
            execution_status TEXT,
            rollback_required INTEGER,
            FOREIGN KEY(release_id) REFERENCES releases(id)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS snapshot_db_scripts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            snapshot_id INTEGER NOT NULL,
            script_name TEXT NOT NULL,
            execution_status TEXT,
            rollback_required INTEGER NOT NULL DEFAULT 0,
            executed_at TEXT,
            FOREIGN KEY(snapshot_id) REFERENCES release_snapshots(id)
        )
        """
    )
    conn.execute(
        """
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
            FOREIGN KEY(ingestion_run_id) REFERENCES ingestion_runs(id),
            FOREIGN KEY(release_id) REFERENCES releases(id)
        )
        """
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_snapshot_components_snapshot ON snapshot_components(snapshot_id, component_name)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_snapshot_tickets_snapshot ON snapshot_tickets(snapshot_id, source, ticket_key)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_snapshot_log_issues_snapshot ON snapshot_log_issues(snapshot_id, component, severity)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_snapshot_db_scripts_snapshot ON snapshot_db_scripts(snapshot_id, script_name)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_source_artifacts_release ON source_artifacts(release_id, artifact_type)"
    )
    conn.commit()
    conn.close()


def insert_release(release_name, environment, status, owner, notes, ticket_count, critical_ticket_count, log_issue_count, high_severity_log_count, failed_db_scripts, impacted_components, release_summary=None, pdf_file_name=None):
    conn = get_connection()
    cursor = conn.execute(
        """
        INSERT INTO releases (
            release_name, environment, status, owner, notes,
            ticket_count, critical_ticket_count, log_issue_count,
            high_severity_log_count, failed_db_scripts, impacted_components,
            release_summary, pdf_file_name
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            release_name,
            environment,
            status,
            owner,
            notes,
            ticket_count,
            critical_ticket_count,
            log_issue_count,
            high_severity_log_count,
            failed_db_scripts,
            impacted_components,
            release_summary,
            pdf_file_name,
        ),
    )
    conn.commit()
    release_id = cursor.lastrowid
    conn.close()
    return release_id


def update_release(release_id, release_name=None, environment=None, status=None, owner=None, notes=None, ticket_count=None, critical_ticket_count=None, log_issue_count=None, high_severity_log_count=None, failed_db_scripts=None, impacted_components=None, release_summary=None, pdf_file_name=None):
    conn = get_connection()
    updates = []
    params = []

    fields = {
        "release_name": release_name,
        "environment": environment,
        "status": status,
        "owner": owner,
        "notes": notes,
        "ticket_count": ticket_count,
        "critical_ticket_count": critical_ticket_count,
        "log_issue_count": log_issue_count,
        "high_severity_log_count": high_severity_log_count,
        "failed_db_scripts": failed_db_scripts,
        "impacted_components": impacted_components,
        "release_summary": release_summary,
        "pdf_file_name": pdf_file_name,
    }

    for field_name, value in fields.items():
        if value is not None:
            updates.append(f"{field_name} = ?")
            params.append(value)

    if not updates:
        conn.close()
        return False

    params.append(release_id)
    conn.execute(
        f"UPDATE releases SET {', '.join(updates)} WHERE id = ?",
        tuple(params),
    )
    conn.commit()
    conn.close()
    return True


def _normalize_snapshot_datetime(captured_at=None):
    if captured_at is None:
        dt = datetime.utcnow()
    elif isinstance(captured_at, datetime):
        dt = captured_at
    else:
        text = str(captured_at)
        try:
            dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            dt = datetime.strptime(text, "%Y-%m-%d")
    return dt.isoformat(timespec="seconds"), dt.date().isoformat()


def create_release_snapshot(release_id, captured_at=None, health_score=None, release_name=None, environment=None, status=None, owner=None, notes=None, ticket_count=None, critical_ticket_count=None, log_issue_count=None, high_severity_log_count=None, failed_db_scripts=None, impacted_components=None, release_summary=None, pdf_file_name=None):
    release = get_release_by_id(release_id)
    if release is None:
        raise ValueError(f"Release id {release_id} does not exist")

    captured_at_value, snapshot_date = _normalize_snapshot_datetime(captured_at)

    values = {
        "release_id": release_id,
        "captured_at": captured_at_value,
        "snapshot_date": snapshot_date,
        "release_name": release.get("release_name") if release_name is None else release_name,
        "environment": release.get("environment") if environment is None else environment,
        "status": release.get("status") if status is None else status,
        "owner": release.get("owner") if owner is None else owner,
        "notes": release.get("notes") if notes is None else notes,
        "ticket_count": release.get("ticket_count", 0) if ticket_count is None else ticket_count,
        "critical_ticket_count": release.get("critical_ticket_count", 0) if critical_ticket_count is None else critical_ticket_count,
        "log_issue_count": release.get("log_issue_count", 0) if log_issue_count is None else log_issue_count,
        "high_severity_log_count": release.get("high_severity_log_count", 0) if high_severity_log_count is None else high_severity_log_count,
        "failed_db_scripts": release.get("failed_db_scripts", 0) if failed_db_scripts is None else failed_db_scripts,
        "impacted_components": release.get("impacted_components", 0) if impacted_components is None else impacted_components,
        "release_summary": release.get("release_summary") if release_summary is None else release_summary,
        "pdf_file_name": release.get("pdf_file_name") if pdf_file_name is None else pdf_file_name,
        "health_score": health_score if health_score is not None else 0,
    }

    conn = get_connection()
    cursor = conn.execute(
        """
        INSERT INTO release_snapshots (
            release_id, captured_at, snapshot_date, release_name, environment, status,
            owner, notes, ticket_count, critical_ticket_count, log_issue_count,
            high_severity_log_count, failed_db_scripts, impacted_components,
            release_summary, pdf_file_name, health_score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            values["release_id"],
            values["captured_at"],
            values["snapshot_date"],
            values["release_name"],
            values["environment"],
            values["status"],
            values["owner"],
            values["notes"],
            values["ticket_count"],
            values["critical_ticket_count"],
            values["log_issue_count"],
            values["high_severity_log_count"],
            values["failed_db_scripts"],
            values["impacted_components"],
            values["release_summary"],
            values["pdf_file_name"],
            values["health_score"],
        ),
    )
    conn.commit()
    snapshot_id = cursor.lastrowid
    conn.close()
    return snapshot_id


def list_release_snapshots(release_id):
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT *
        FROM release_snapshots
        WHERE release_id = ?
        ORDER BY captured_at DESC
        """,
        (release_id,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_release_snapshot_by_date(release_id, snapshot_date):
    conn = get_connection()
    row = conn.execute(
        """
        SELECT *
        FROM release_snapshots
        WHERE release_id = ? AND snapshot_date = ?
        ORDER BY captured_at DESC
        LIMIT 1
        """,
        (release_id, snapshot_date),
    ).fetchone()
    conn.close()
    return dict(row) if row is not None else None


def list_releases():
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT id, release_name, environment, status, owner, notes,
               ticket_count, critical_ticket_count, log_issue_count,
               high_severity_log_count, failed_db_scripts, impacted_components
        FROM releases
        ORDER BY id DESC
        """
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_release_by_id(release_id):
    conn = get_connection()
    row = conn.execute(
        """
        SELECT id, release_name, environment, status, owner, notes,
               ticket_count, critical_ticket_count, log_issue_count,
               high_severity_log_count, failed_db_scripts, impacted_components,
               release_summary, pdf_file_name
        FROM releases
        WHERE id = ?
        """,
        (release_id,),
    ).fetchone()
    conn.close()
    return dict(row) if row is not None else None


def _get_latest_snapshot_id(conn, release_id):
    row = conn.execute(
        """
        SELECT id
        FROM release_snapshots
        WHERE release_id = ?
        ORDER BY captured_at DESC, id DESC
        LIMIT 1
        """,
        (release_id,),
    ).fetchone()
    return row[0] if row is not None else None


def _clear_snapshot_children(conn, snapshot_id):
    conn.execute("DELETE FROM snapshot_components WHERE snapshot_id = ?", (snapshot_id,))
    conn.execute("DELETE FROM snapshot_tickets WHERE snapshot_id = ?", (snapshot_id,))
    conn.execute("DELETE FROM snapshot_log_issues WHERE snapshot_id = ?", (snapshot_id,))
    conn.execute("DELETE FROM snapshot_db_scripts WHERE snapshot_id = ?", (snapshot_id,))


def _copy_rows_into_snapshot_tables(conn, release_id, snapshot_id):
    component_rows = conn.execute(
        """
        SELECT component, criticality, impact_area, risk_level
        FROM components
        WHERE release_id = ?
        """,
        (release_id,),
    ).fetchall()
    for row in component_rows:
        conn.execute(
            """
            INSERT INTO snapshot_components (
                snapshot_id, component_name, criticality, impact_area, risk_level, impact_reason
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (snapshot_id, row[0], row[1], row[2], row[3], None),
        )

    ticket_rows = conn.execute(
        """
        SELECT source, ticket_id, summary, status
        FROM tickets
        WHERE release_id = ?
        """,
        (release_id,),
    ).fetchall()
    for row in ticket_rows:
        conn.execute(
            """
            INSERT INTO snapshot_tickets (
                snapshot_id, source, ticket_key, summary, status, priority, severity, assignee, url
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (snapshot_id, row[0], row[1], row[2], row[3], None, None, None, None),
        )

    log_rows = conn.execute(
        """
        SELECT component, severity, pattern, timestamp
        FROM log_issues
        WHERE release_id = ?
        """,
        (release_id,),
    ).fetchall()
    for row in log_rows:
        conn.execute(
            """
            INSERT INTO snapshot_log_issues (
                snapshot_id, component, severity, pattern, occurrence_count, first_seen_at, last_seen_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (snapshot_id, row[0], row[1], row[2], 1, row[3], row[3]),
        )

    script_rows = conn.execute(
        """
        SELECT script_name, execution_status, rollback_required
        FROM db_scripts
        WHERE release_id = ?
        """,
        (release_id,),
    ).fetchall()
    for row in script_rows:
        conn.execute(
            """
            INSERT INTO snapshot_db_scripts (
                snapshot_id, script_name, execution_status, rollback_required, executed_at
            ) VALUES (?, ?, ?, ?, ?)
            """,
            (snapshot_id, row[0], row[1], int(row[2] or 0), None),
        )


def backfill_mvp_data_to_snapshot_tables(release_id=None):
    """Copy the current MVP tables into the snapshot tables.

    This is intended as a one-time migration helper and is safe to run more than
    once because it rewrites the snapshot-scoped child rows for the chosen
    snapshot.
    """

    from src.services.health import compute_health_score

    conn = get_connection()
    try:
        if release_id is None:
            release_rows = conn.execute("SELECT id FROM releases ORDER BY id").fetchall()
            release_ids = [row[0] for row in release_rows]
        else:
            release_ids = [release_id]

        backfilled = []
        for current_release_id in release_ids:
            release = get_release_by_id(current_release_id)
            if release is None:
                continue

            snapshot_id = _get_latest_snapshot_id(conn, current_release_id)
            if snapshot_id is None:
                captured_at_value, snapshot_date = _normalize_snapshot_datetime()
                health_score = compute_health_score(
                    ticket_count=release.get("ticket_count", 0),
                    critical_ticket_count=release.get("critical_ticket_count", 0),
                    log_issue_count=release.get("log_issue_count", 0),
                    high_severity_log_count=release.get("high_severity_log_count", 0),
                    failed_db_scripts=release.get("failed_db_scripts", 0),
                    impacted_components=release.get("impacted_components", 0),
                )
                cursor = conn.execute(
                    """
                    INSERT INTO release_snapshots (
                        release_id, captured_at, snapshot_date, release_name, environment, status,
                        owner, notes, ticket_count, critical_ticket_count, log_issue_count,
                        high_severity_log_count, failed_db_scripts, impacted_components,
                        release_summary, pdf_file_name, health_score
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        current_release_id,
                        captured_at_value,
                        snapshot_date,
                        release.get("release_name"),
                        release.get("environment"),
                        release.get("status"),
                        release.get("owner"),
                        release.get("notes"),
                        release.get("ticket_count", 0),
                        release.get("critical_ticket_count", 0),
                        release.get("log_issue_count", 0),
                        release.get("high_severity_log_count", 0),
                        release.get("failed_db_scripts", 0),
                        release.get("impacted_components", 0),
                        release.get("release_summary"),
                        release.get("pdf_file_name"),
                        health_score,
                    ),
                )
                snapshot_id = cursor.lastrowid

            _clear_snapshot_children(conn, snapshot_id)
            _copy_rows_into_snapshot_tables(conn, current_release_id, snapshot_id)
            backfilled.append({"release_id": current_release_id, "snapshot_id": snapshot_id})

        conn.commit()
        return backfilled
    finally:
        conn.close()
