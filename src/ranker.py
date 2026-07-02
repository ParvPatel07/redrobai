from __future__ import annotations

from dataclasses import dataclass

import yaml

from src.authenticity import authenticity_multiplier, is_template_profile
from src.behavior import reachability_score
from src.boilerplate import CorpusCollisionIndex
from src.coherence import narrative_coherence
from src.loader import load_candidates
from src.role_fit import role_fit
from src.skills import verified_ai_skills


@dataclass
class RankedCandidate:
    candidate_id: str
    score: float
    reasoning: str
    debug: dict


def load_rubric(path: str) -> dict:
    with open(path, encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def build_collision_index(candidates: list[dict]) -> CorpusCollisionIndex:
    index = CorpusCollisionIndex()
    for candidate in candidates:
        index.ingest(candidate)
    return index


def build_reasoning(
    title: str,
    years: float,
    ai_count: int,
    response: float,
    coherence_notes: list[str],
    collision_notes: list[str],
    authenticity_notes: list[str],
) -> str:
    parts = [f"{title} with {years:.1f} yrs; {ai_count} AI core skills; response rate {response:.2f}."]
    flags = coherence_notes + collision_notes + authenticity_notes
    if flags:
        parts.append(f"Flags: {', '.join(flags[:3])}.")
    return " ".join(parts)


def score_candidate(candidate: dict, rubric: dict, collision_index: CorpusCollisionIndex) -> RankedCandidate:
    role_score, title = role_fit(candidate, rubric)
    coherence_score, coherence_notes = narrative_coherence(candidate, rubric)
    collision_score, collision_notes = collision_index.collision_penalty(candidate)
    ai_count, ai_density, verified = verified_ai_skills(candidate, rubric)
    behavior = reachability_score(candidate.get("redrob_signals", {}))
    auth_multiplier, auth_notes = authenticity_multiplier(candidate, rubric, coherence_notes)
    years = candidate["profile"].get("years_of_experience", 0)
    response = candidate.get("redrob_signals", {}).get("recruiter_response_rate", 0)

    base = (
        0.44 * role_score
        + 0.30 * ai_density
        + 0.14 * coherence_score
        + 0.12 * collision_score
    )
    final = base * auth_multiplier * behavior

    if is_template_profile(candidate, rubric):
        final = min(final, 0.05)
    elif role_score < 0.55:
        final *= 0.45

    reasoning = build_reasoning(
        title,
        years,
        ai_count,
        response,
        coherence_notes,
        collision_notes,
        auth_notes,
    )

    return RankedCandidate(
        candidate_id=candidate["candidate_id"],
        score=round(final, 6),
        reasoning=reasoning,
        debug={
            "role_score": role_score,
            "ai_count": ai_count,
            "coherence_score": coherence_score,
            "collision_score": collision_score,
            "behavior": behavior,
            "auth_multiplier": auth_multiplier,
            "coherence_notes": coherence_notes,
            "collision_notes": collision_notes,
            "authenticity_notes": auth_notes,
            "verified_skills": verified[:5],
        },
    )


def rank_candidates(candidates: list[dict], rubric: dict) -> list[RankedCandidate]:
    collision_index = build_collision_index(candidates)
    scored = [score_candidate(candidate, rubric, collision_index) for candidate in candidates]
    scored.sort(key=lambda item: (-item.score, item.candidate_id))
    return scored[:100]


def rank_from_paths(candidates_path: str, rubric_path: str) -> list[RankedCandidate]:
    candidates = load_candidates(candidates_path)
    rubric = load_rubric(rubric_path)
    return rank_candidates(candidates, rubric)
