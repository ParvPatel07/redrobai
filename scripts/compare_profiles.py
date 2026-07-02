"""Compare honeypot vs genuine HR profiles."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.boilerplate import CorpusCollisionIndex
from src.coherence import narrative_coherence
from src.loader import load_candidates
from src.role_fit import role_fit
from src.skills import verified_ai_skills
import yaml

candidates = load_candidates(ROOT / "India_runs_data_and_ai_challenge" / "candidates.jsonl")
with open(ROOT / "config" / "job_rubric.yaml", encoding="utf-8") as f:
    rubric = yaml.safe_load(f)

markers = rubric.get("boilerplate_summary_markers", [])
idx = CorpusCollisionIndex()
for c in candidates:
    idx.ingest(c)

def is_template(c):
    s = c["profile"]["summary"].lower()
    return any(m in s for m in markers)

hr = [c for c in candidates if "hr manager" in c["profile"]["current_title"].lower()]
genuine = [c for c in hr if not is_template(c)][:3]
fake = [c for c in hr if is_template(c)][:3]

for label, group in [("GENUINE", genuine), ("HONEYPOT", fake)]:
    print(f"\n=== {label} ===")
    for c in group:
        rf, title = role_fit(c, rubric)
        coh, notes = narrative_coherence(c, rubric)
        col, cnotes = idx.collision_penalty(c)
        ai_n, ai_d, verified = verified_ai_skills(c, rubric)
        print(c["candidate_id"], title)
        print("  role", rf, "coh", coh, notes, "col", col, cnotes)
        print("  ai", ai_n, verified[:4])
        print("  summary", c["profile"]["summary"][:120], "...")
