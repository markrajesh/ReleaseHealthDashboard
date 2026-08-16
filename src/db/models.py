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
