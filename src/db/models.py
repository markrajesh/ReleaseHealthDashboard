from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class ComponentImpact:
    component: str
    criticality: str
    impact_area: str
    risk_level: str = "Medium"


@dataclass
class TicketRef:
    source: str
    ticket_id: str
    summary: str
    status: str


@dataclass
class LogIssue:
    component: str
    severity: str
    pattern: str
    timestamp: str


@dataclass
class DBScript:
    script_name: str
    execution_status: str
    rollback_required: bool = False


@dataclass
class RunbookStep:
    title: str
    instructions: str
    owner: str


@dataclass
class Release:
    release_name: str
    environment: str
    status: str
    owner: str
    impacted_components: List[ComponentImpact] = field(default_factory=list)
    tickets: List[TicketRef] = field(default_factory=list)
    log_issues: List[LogIssue] = field(default_factory=list)
    db_scripts: List[DBScript] = field(default_factory=list)
    runbook_steps: List[RunbookStep] = field(default_factory=list)
    notes: Optional[str] = None


@dataclass
class ReleaseSnapshot:
    release_id: int
    captured_at: str
    snapshot_date: str
    release_name: str
    environment: str
    status: str
    owner: Optional[str] = None
    notes: Optional[str] = None
    ticket_count: int = 0
    critical_ticket_count: int = 0
    log_issue_count: int = 0
    high_severity_log_count: int = 0
    failed_db_scripts: int = 0
    impacted_components: int = 0
    release_summary: Optional[str] = None
    pdf_file_name: Optional[str] = None
    health_score: Optional[int] = None
