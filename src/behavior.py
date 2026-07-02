from __future__ import annotations

from datetime import datetime


def reachability_score(signals: dict) -> float:
    response = float(signals.get("recruiter_response_rate", 0))
    score = 0.82 + 0.18 * response

    if signals.get("open_to_work_flag"):
        score *= 1.08

    interview_rate = float(signals.get("interview_completion_rate", 0))
    score *= 0.9 + 0.1 * interview_rate

    saved = int(signals.get("saved_by_recruiters_30d", 0))
    if saved > 0:
        score *= 1.02

    last_active = signals.get("last_active_date")
    if last_active:
        try:
            days = (datetime(2026, 6, 19) - datetime.fromisoformat(last_active)).days
            if days > 120:
                score *= 0.92
        except ValueError:
            pass

    return max(min(score, 1.25), 0.5)
