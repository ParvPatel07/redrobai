from __future__ import annotations

import re

PROFICIENCY_WEIGHT = {
    "beginner": 0.35,
    "intermediate": 0.65,
    "advanced": 0.9,
    "expert": 1.0,
}


def _norm(name: str) -> str:
    return re.sub(r"\s+", " ", name.strip().lower())


def candidate_text_blob(candidate: dict) -> str:
    parts = [
        candidate["profile"].get("summary", ""),
        candidate["profile"].get("headline", ""),
    ]
    for role in candidate.get("career_history", []):
        parts.extend([role.get("title", ""), role.get("description", "")])
    return " ".join(parts).lower()


def verified_ai_skills(candidate: dict, rubric: dict) -> tuple[int, float, list[str]]:
    ai_core = {_norm(skill) for skill in rubric.get("ai_core_skills", [])}
    blob = candidate_text_blob(candidate)
    assessments = candidate.get("redrob_signals", {}).get("skill_assessment_scores", {})
    verified: list[str] = []

    for skill in candidate.get("skills", []):
        name = _norm(skill.get("name", ""))
        if name not in ai_core:
            continue

        endorsements = int(skill.get("endorsements", 0))
        duration = int(skill.get("duration_months", 0))
        proficiency = PROFICIENCY_WEIGHT.get(skill.get("proficiency", "beginner"), 0.3)
        mentioned = name in blob or any(part in blob for part in name.split())
        assessment = assessments.get(skill.get("name")) or assessments.get(name.title())

        trust = proficiency * (1.0 + min(endorsements, 40) / 40.0) * min(duration / 12.0, 2.5)
        if assessment is not None:
            trust *= 0.5 + assessment / 200.0
        if not mentioned and endorsements < 8:
            trust *= 0.20
        elif mentioned:
            trust *= 1.20
        elif endorsements >= 15:
            trust *= 0.55

        if trust >= 0.55:
            verified.append(skill.get("name", name))

    count = len(verified)
    density = min(count / 9.0, 1.0)
    return count, density, verified
