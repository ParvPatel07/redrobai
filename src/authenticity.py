from __future__ import annotations


def _summary_text(candidate: dict) -> str:
    return candidate["profile"].get("summary", "").lower()


def _title_text(candidate: dict) -> str:
    return candidate["profile"].get("current_title", "").lower()


def is_template_profile(candidate: dict, rubric: dict) -> bool:
    summary = _summary_text(candidate)
    if not summary:
        return True

    for marker in rubric.get("boilerplate_summary_markers", []):
        if marker in summary:
            return True

    if summary.startswith("professional with") and "lately i've been curious" in summary:
        return True

    if "my professional background is in marketing manager" in summary:
        return True

    if "i'm a marketing manager with substantial experience" in summary:
        return True

    return False


def authenticity_multiplier(candidate: dict, rubric: dict, coherence_notes: list[str]) -> tuple[float, list[str]]:
    """
    Hard authenticity gate for synthetic / honeypot profiles.
    Returns a multiplier in (0, 1] applied after component scoring.
    """
    notes: list[str] = []
    summary = _summary_text(candidate)
    title = _title_text(candidate)

    if is_template_profile(candidate, rubric):
        notes.append("template_profile")
        return 0.04, notes

    multiplier = 1.0

    if "title_summary_conflict" in coherence_notes:
        multiplier *= 0.12
        notes.append("title_summary_conflict")

    if "summary_role_drift" in coherence_notes:
        multiplier *= 0.35
        notes.append("summary_role_drift")

    if "career_title_gap" in coherence_notes:
        multiplier *= 0.55
        notes.append("career_title_gap")

    if "marketing manager" in summary and "hr" in title:
        multiplier *= 0.10
        notes.append("hr_title_marketing_narrative")

    return max(multiplier, 0.04), notes
