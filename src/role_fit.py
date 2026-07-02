from __future__ import annotations


def _contains_any(text: str, phrases: list[str]) -> bool:
    lowered = text.lower()
    return any(phrase in lowered for phrase in phrases)


def role_fit(candidate: dict, rubric: dict) -> tuple[float, str]:
    profile = candidate["profile"]
    title = profile.get("current_title", "")
    summary = profile.get("summary", "")
    years = float(profile.get("years_of_experience", 0))

    target = rubric.get("target_role_families", [])
    adjacent = rubric.get("adjacent_role_families", [])
    penalized = rubric.get("penalized_role_families", [])
    career_titles = " ".join(r.get("title", "") for r in candidate.get("career_history", []))

    score = 0.20
    if _contains_any(title, target):
        score = 1.0
        if _contains_any(summary, target) or _contains_any(career_titles, target):
            score = 1.0
        elif _contains_any(summary, adjacent):
            score = 0.92
    elif _contains_any(summary, target):
        score = 0.72
    elif _contains_any(career_titles, target):
        score = 0.62
    elif _contains_any(title, adjacent):
        score = 0.48
    elif _contains_any(summary, adjacent):
        score = 0.40

    if _contains_any(title, penalized):
        score *= 0.22
    elif _contains_any(summary, penalized) or _contains_any(career_titles, penalized):
        score *= 0.35

    min_years = rubric.get("min_years_experience", 0)
    max_years = rubric.get("max_years_experience", 50)
    if years < min_years:
        score *= 0.65
    elif years > max_years:
        score *= 0.82

    return max(min(score, 1.0), 0.05), title
