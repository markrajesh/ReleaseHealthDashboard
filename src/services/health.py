from typing import List


def compute_health_score(
    ticket_count: int = 0,
    critical_ticket_count: int = 0,
    log_issue_count: int = 0,
    high_severity_log_count: int = 0,
    failed_db_scripts: int = 0,
    impacted_components: int = 0,
) -> int:
    score = 100
    score -= ticket_count * 2
    score -= critical_ticket_count * 10
    score -= log_issue_count * 3
    score -= high_severity_log_count * 8
    score -= failed_db_scripts * 15
    score -= min(impacted_components * 3, 30)

    return max(0, min(100, score))


def health_status(score: int) -> str:
    if score >= 80:
        return "Green"
    if score >= 50:
        return "Amber"
    return "Red"
