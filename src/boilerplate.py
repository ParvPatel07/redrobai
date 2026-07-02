from __future__ import annotations

import hashlib
import re
from collections import Counter, defaultdict


def _normalize(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"\s+", " ", text)
    return text


def _fingerprint(text: str, length: int = 160) -> str:
    snippet = _normalize(text)[:length]
    return hashlib.sha1(snippet.encode()).hexdigest()[:16]


class CorpusCollisionIndex:
    """
    Maps recycled text fragments across the candidate pool.
    Fragments reused across many unrelated titles indicate synthetic profiles.
    """

    def __init__(self) -> None:
        self.summary_counts: Counter[str] = Counter()
        self.description_counts: Counter[str] = Counter()
        self.description_titles: dict[str, set[str]] = defaultdict(set)

    def ingest(self, candidate: dict) -> None:
        profile = candidate["profile"]
        title = profile["current_title"].lower()
        self.summary_counts[_fingerprint(profile.get("summary", ""))] += 1
        for role in candidate.get("career_history", []):
            desc = role.get("description", "")
            fp = _fingerprint(desc)
            self.description_counts[fp] += 1
            self.description_titles[fp].add(role.get("title", "").lower())

    def collision_penalty(self, candidate: dict) -> tuple[float, list[str]]:
        reasons: list[str] = []
        penalty = 1.0
        profile = candidate["profile"]
        summary_fp = _fingerprint(profile.get("summary", ""))
        if self.summary_counts[summary_fp] >= 30:
            penalty *= 0.35
            reasons.append("recycled_summary")

        for role in candidate.get("career_history", []):
            fp = _fingerprint(role.get("description", ""))
            count = self.description_counts[fp]
            titles = self.description_titles[fp]
            if count >= 50 and len(titles) >= 3:
                penalty *= 0.55
                reasons.append("recycled_job_description")
                break

        return max(penalty, 0.15), reasons
