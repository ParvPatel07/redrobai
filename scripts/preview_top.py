"""Find best genuine HR candidates by improved scoring preview."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import yaml
from src.behavior import reachability_score
from src.boilerplate import CorpusCollisionIndex
from src.coherence import narrative_coherence
from src.loader import load_candidates
from src.role_fit import role_fit
from src.skills import verified_ai_skills

candidates = load_candidates(ROOT / "India_runs_data_and_ai_challenge" / "candidates.jsonl")
with open(ROOT / "config" / "job_rubric.yaml", encoding="utf-8") as f:
    rubric = yaml.safe_load(f)

idx = CorpusCollisionIndex()
for c in candidates:
    idx.ingest(c)

def is_template(c):
    s = c["profile"]["summary"].lower()
    return any(m in s for m in rubric.get("boilerplate_summary_markers", []))

def preview_score(c):
    if is_template(c):
        return None
    rf, _ = role_fit(c, rubric)
    if rf < 0.65:
        return None
    coh, _ = narrative_coherence(c, rubric)
    col, _ = idx.collision_penalty(c)
    ai_n, ai_d, _ = verified_ai_skills(c, rubric)
    beh = reachability_score(c.get("redrob_signals", {}))
    base = 0.42 * rf + 0.32 * ai_d + 0.16 * coh + 0.10 * col
    return base * beh, ai_n, rf

scored = []
for c in candidates:
    s = preview_score(c)
    if s:
        scored.append((s[0], c["candidate_id"], c["profile"]["current_title"], s[1], s[2]))

scored.sort(key=lambda x: (-x[0], x[1]))
print("Top 20 with preview gate:")
for row in scored[:20]:
    print(f"{row[1]} {row[0]:.4f} {row[2]} ai={row[3]} role={row[4]}")
