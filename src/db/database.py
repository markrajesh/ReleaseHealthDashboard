import sqlite3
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


def init_db() -> None:
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS releases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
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
            pdf_file_name TEXT
        )
        """
    )
    _ensure_release_columns(conn)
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
