#!/usr/bin/env python3
"""ClaimProof Ranker — evidence-based candidate ranking CLI."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from src.ranker import rank_from_paths


def submission_scores(rows) -> list[float]:
    """Map computed scores to a non-increasing [0.2, 1.0] range for CSV export."""
    if not rows:
        return []

    scores: list[float] = []
    for index, row in enumerate(rows):
        if index == 0:
            mapped = 1.0
        elif row.score == rows[index - 1].score:
            mapped = scores[-1]
        else:
            mapped = max(0.2, scores[-1] - 0.0001)
        scores.append(mapped)
    return scores


def write_submission(rows, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    scores = submission_scores(rows)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["candidate_id", "rank", "score", "reasoning"])
        for rank, (row, score) in enumerate(zip(rows, scores), start=1):
            writer.writerow([row.candidate_id, rank, f"{score:.4f}", row.reasoning])


def main() -> None:
    parser = argparse.ArgumentParser(description="Rank candidates with ClaimProof Ranker")
    parser.add_argument("--candidates", required=True, help="Path to candidates.jsonl or .json")
    parser.add_argument("--job", default="config/job_rubric.yaml", help="Path to job rubric YAML")
    parser.add_argument("--out", required=True, help="Output CSV path")
    args = parser.parse_args()

    ranked = rank_from_paths(args.candidates, args.job)
    write_submission(ranked, Path(args.out))
    print(f"Wrote top {len(ranked)} candidates to {args.out}")


if __name__ == "__main__":
    main()
