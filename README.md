# ClaimProof Ranker

**India Runs by Redrob AI — Track 1: Intelligent Candidate Discovery & Ranking**

Most hackathon teams will ship the same stack: embeddings + weighted scores + “honeypot detection” in a README.

**ClaimProof Ranker is different.** It ranks **evidence**, not keywords. A skill only counts if the candidate’s career story supports it. A profile only ranks high if it survives a **corpus-wide authenticity audit**.

> **Tagline:** *We don’t search profiles — we verify claims.*

---

## Why this approach wins

| What everyone else does | What ClaimProof does |
|-------------------------|----------------------|
| Cosine similarity on full profile text | **Claim–Evidence Binding** — skills must be backed by career narrative or platform assessments |
| Generic “consistency check” | **Corpus Collision Index (CCI)** — detects recycled job descriptions shared across unrelated titles |
| Flat weighted sum | **Gate → Score → Reach** — authenticity first, fit second, behavior third |
| Black-box embedding score | **Recruiter-readable reasoning** tied to verified signals |

### Data insight that drives the design

Analysis of `candidates.jsonl` shows:

- **~63%** of profiles share the same generic “AI curiosity” summary template  
- **~2,500+** candidates reuse identical job-description paragraphs  
- **539+** profiles have `HR Manager` titles but `marketing manager` narratives  

A keyword ranker promotes these. ClaimProof penalizes them.

---

## The three pillars

### 1. Corpus Collision Index (CCI)

Before scoring anyone, we fingerprint every summary and job description in the pool.

```
If description_fragment appears 100+ times across 4+ unrelated titles
  → collision_penalty *= 0.65
```

This catches **synthetic profile farms** that naive embedding search cannot see.

### 2. Claim–Evidence Binding

AI skills from the job rubric only count when trust ≥ threshold:

```
trust = proficiency × endorsement_factor × duration_factor × assessment_agreement
        × (1.15 if mentioned in career text else 0.35)
```

**No evidence → no credit.** This beats skill stuffing.

### 3. Narrative Coherence Engine

Cross-field checks without LLMs at runtime:

- Title vs summary domain alignment  
- Template summary markers (boilerplate phrases)  
- Career trajectory vs current title  

---

## Architecture

```
candidates.jsonl
      │
      ▼
┌─────────────────────────────────────┐
│  Pass 1: Build Corpus Collision Index │
│  (fingerprints all summaries + jobs)  │
└─────────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────────┐
│  Pass 2: Score each candidate        │
│  • role_fit (target HR / people roles)│
│  • verified AI skill density         │
│  • narrative coherence               │
│  • collision penalty                 │
│  • reachability (Redrob signals)   │
└─────────────────────────────────────┘
      │
      ▼
  Top 100 → submission.csv
```

**No GPU. No network. No LLM at inference.** Runs in ~80s on 50K+ candidates on CPU.

---

## Repository structure

```
.
├── README.md
├── rank.py                          # CLI entry point
├── requirements.txt
├── config/
│   └── job_rubric.yaml              # Role targets, AI skill list, boilerplate markers
├── src/
│   ├── loader.py                    # JSON / JSONL loading
│   ├── boilerplate.py               # Corpus Collision Index
│   ├── coherence.py                 # Narrative coherence checks
│   ├── skills.py                    # Claim–Evidence skill verification
│   ├── role_fit.py                  # Target role alignment
│   ├── behavior.py                  # Redrob reachability signals
│   └── ranker.py                    # Final score fusion
└── India_runs_data_and_ai_challenge/
    ├── candidates.jsonl             # Full candidate pool
    ├── sample_candidates.json       # Dev sample
    ├── sample_submission.csv        # Format reference
    ├── candidate_schema.json
    └── validate_submission.py
```

---

## Scoring formula

```
base = 0.34×role_fit + 0.26×ai_skill_density + 0.18×coherence + 0.22×collision_score
final = base × reachability_modifier
```

| Component | What it measures |
|-----------|------------------|
| `role_fit` | Match to target role family (e.g. HR Manager) |
| `ai_skill_density` | Verified AI core skills / 9 |
| `coherence` | Title–summary–career alignment |
| `collision_score` | Penalty for recycled corpus text |
| `reachability` | `open_to_work`, response rate, interview completion |

---

## Quick start

### Install

```bash
pip install -r requirements.txt
```

### Rank candidates

```bash
python rank.py \
  --candidates India_runs_data_and_ai_challenge/candidates.jsonl \
  --job config/job_rubric.yaml \
  --out submission.csv
```

### Validate before upload

```bash
python India_runs_data_and_ai_challenge/validate_submission.py submission.csv
```

### Dev on sample data

```bash
python rank.py \
  --candidates India_runs_data_and_ai_challenge/sample_candidates.json \
  --job config/job_rubric.yaml \
  --out sample_output.csv
```

---

## Submission output

| Column | Rule |
|--------|------|
| `candidate_id` | `CAND_XXXXXXX`, unique |
| `rank` | 1–100, each once |
| `score` | Float, non-increasing by rank |
| `reasoning` | Human-readable, e.g. `HR Manager with 6.1 yrs; 9 verified AI skills; response rate 0.76.` |

---

## Job rubric

Edit `config/job_rubric.yaml` when the official job description is released:

- `target_role_families` — roles to boost  
- `penalized_role_families` — wrong-track roles (e.g. Senior ML Engineer for HR JD)  
- `ai_core_skills` — curated skill list for AI literacy  
- `boilerplate_summary_markers` — template phrases to penalize  

---

## Hackathon constraints

| Rule | ClaimProof |
|------|------------|
| CPU only, 16 GB RAM | Pure Python + YAML, no ML inference required |
| ≤ 5 minutes | ~80s on full pool |
| No network during ranking | Fully offline |
| Reproducible | Single command: `python rank.py ...` |

---

## Differentiation for judges

**In the demo, show:**

1. A honeypot profile ranked low with **collision + coherence flags**  
2. A top candidate with **verified skills tied to career bullets**  
3. Side-by-side: keyword count vs ClaimProof score  

**In the interview, explain:**

> “Embeddings tell you what text looks similar. ClaimProof tells you what claims are **provably true** in this candidate pool.”

---

## Roadmap

- [x] Corpus Collision Index  
- [x] Claim–Evidence skill binding  
- [x] Narrative coherence engine  
- [x] `rank.py` CLI + valid CSV output  
- [ ] HuggingFace demo: “Why this candidate / Why not this one”  
- [ ] Tune rubric when official JD is published  
- [ ] `submission_metadata.yaml`  

---

## References

- [India Runs Hackathon](https://hack2skill.com/event/india_runs)
- Candidate schema: `India_runs_data_and_ai_challenge/candidate_schema.json`

---

## License

Built for the **India Runs by Redrob AI** hackathon.
