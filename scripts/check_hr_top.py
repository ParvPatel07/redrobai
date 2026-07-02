"""Find top genuine HR candidates by AI skill count."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import yaml
from src.authenticity import is_template_profile
from src.behavior import reachability_score
from src.loader import load_candidates
from src.skills import verified_ai_skills

candidates = load_candidates(ROOT / "India_runs_data_and_ai_challenge" / "candidates.jsonl")
with open(ROOT / "config" / "job_rubric.yaml", encoding="utf-8") as f:
    rubric = yaml.safe_load(f)

rows = []
for c in candidates:
    if "hr manager" not in c["profile"]["current_title"].lower():
        continue
    if is_template_profile(c, rubric):
        continue
    ai_n, ai_d, verified = verified_ai_skills(c, rubric)
    resp = c.get("redrob_signals", {}).get("recruiter_response_rate", 0)
    rows.append((ai_n, ai_d, resp, c["candidate_id"], verified[:5]))

rows.sort(key=lambda x: (-x[0], -x[2], x[3]))
print("Top genuine HR by verified AI skills:")
for row in rows[:15]:
    print(row[3], "skills=", row[0], "resp=", f"{row[2]:.2f}", row[4])

submitted = {line.split(",")[0] for line in Path("submission.csv").read_text(encoding="utf-8").splitlines()[1:101]}
print("\nIn submission:", sum(1 for r in rows[:200] if r[3] in submitted))
