from __future__ import annotations

import re


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z]{3,}", text.lower()))


def narrative_coherence(candidate: dict, rubric: dict) -> tuple[float, list[str]]:
    profile = candidate["profile"]
    title = profile.get("current_title", "").lower()
    summary = profile.get("summary", "").lower()
    headline = profile.get("headline", "").lower()
    notes: list[str] = []

    score = 1.0
    title_tokens = _tokens(title)
    summary_tokens = _tokens(summary)

    for marker in rubric.get("boilerplate_summary_markers", []):
        if marker in summary:
            score *= 0.15
            notes.append("template_summary")
            break

    if summary.startswith("professional with") and "lately i've been curious" in summary:
        score *= 0.12
        notes.append("template_summary")

    if "marketing manager" in summary and "hr" in title:
        score *= 0.10
        notes.append("title_summary_conflict")

    if "marketing manager" in summary and title_tokens.isdisjoint({"marketing", "manager", "hr", "human", "people", "talent"}):
        score *= 0.25
        notes.append("summary_role_drift")

    career_domains: set[str] = set()
    for role in candidate.get("career_history", []):
        career_domains.update(_tokens(role.get("title", "")))
        career_domains.update(_tokens(role.get("description", "")))

    if title_tokens and career_domains and title_tokens.isdisjoint(career_domains):
        score *= 0.6
        notes.append("career_title_gap")

    if any(token in headline for token in title_tokens):
        score = min(1.0, score + 0.05)

    return max(min(score, 1.0), 0.1), notes
