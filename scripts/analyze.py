"""Quick dataset analysis for tuning."""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.ranker import rank_from_paths

path = ROOT / "India_runs_data_and_ai_challenge" / "candidates.jsonl"
titles = Counter()
templates = 0
hr_managers = 0
n = 0
markers = [
    "marketing manager roles",
    "lately i've been curious",
    "experimented with chatgpt",
]
with path.open(encoding="utf-8") as f:
    for line in f:
        if not line.strip():
            continue
        c = json.loads(line)
        n += 1
        t = c["profile"]["current_title"]
        titles[t.lower()] += 1
        s = c["profile"].get("summary", "").lower()
        if any(m in s for m in markers):
            templates += 1
        if "hr manager" in t.lower():
            hr_managers += 1

print("total", n)
print("hr managers", hr_managers)
print("template summaries", templates)
print("top titles", titles.most_common(12))

ranked = rank_from_paths(
    str(path),
    str(ROOT / "config" / "job_rubric.yaml"),
)
print("\nTop 15 current ranker:")
for i, r in enumerate(ranked[:15], 1):
    print(i, r.candidate_id, r.score, r.reasoning[:80])
