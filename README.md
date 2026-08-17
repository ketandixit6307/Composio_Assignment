# AI Product Ops Intern — Take-home

## Files
- `index.html` — self-contained case study / submission page.
- `data/apps_research.csv` — 100-app research matrix.
- `research_agent.py` — evidence-checking research pipeline.
- `data/research_run.json` — generated after a run.
- `data/review_queue.csv` — contradictions / pages requiring human verification.

## Run
```bash
python research_agent.py
python -m http.server 8000
# open http://localhost:8000
```

## Production upgrade
Add Playwright/browser-use for JS-heavy documentation, a second independent evidence source for access/gating claims, and an LLM judge constrained to evidence spans. Never let the model silently turn an unavailable credential path into “self-serve”.

## Honesty
The included CSV is a structured research snapshot designed for the take-home. The agent is the reproducible verification layer; it does not pretend that authenticated developer accounts were tested.
