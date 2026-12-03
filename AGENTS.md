# Repository Guide (Team Initial C — Nokia AI Challenge 2026)

## 1. Quick Commands (PowerShell)

```powershell
# Run math, data-leakage, and safety-bound tests (< 3 s)
python -m pytest

# Start the 10-archetype interactive decision cockpit
python -m streamlit run src/app.py

# Rebuild the 10-slide UEF pitch deck for a telemetry scenario
python scripts/build_pitch_deck.py --scenario twinguard
```

## 2. Module Responsibilities

- `src/simulator.py` — Archetypes 1–5: ridge-regularized Mahalanobis + EWMA drift detector and 200-rollout Monte Carlo digital twin. Accepts custom 2D numeric CSV arrays and configurable metric labels (`metric_meta`).
- `src/solvers.py` — Shared `SolverRun` output contract, Archetypes 6–10 (`dc_routing`, `gnss_defense`, `cyber_ddos`, `log_copilot`, `tabular_maint`), and `.csv` / `.log` / `.txt` / `.pdf` file parsers.
- `src/app.py` — Unified Streamlit 1.63 view layer (`width="stretch"`, `.streamlit/config.toml`). Renders all 10 archetypes, loads uploaded competition files, and saves reproducible JSON summaries to `outputs/`.
- `configs/scenarios.json` — Seeded parameters, SLA ceilings, and candidate actions for Archetypes 1–5.
- `scripts/build_pitch_deck.py` — Builds `docs/presentation/Nokia_Pitch_Template_2026.pptx` on UEF Slide Masters with live computed numbers.

## 3. Adapting to Any Unknown Hackathon Topic (< 10 Minutes)

1. **Match the prompt** using `docs/knowledge/00_DECISION_MATRIX.md` or `.agents/skills/nokia-prompt-router/SKILL.md`.
2. **If competition data is provided (`.csv`, `.log`, `.txt`, `.pdf`):** upload it directly in the `src/app.py` sidebar, or point a loader in `src/solvers.py` to the file path.
3. **If customizing parameters or domain labels:**
   - Streaming KPI / sensor problem: edit `configs/scenarios.json` (add `metric_meta` to rename RTT/loss/power units to temperature, voltage, vibration, or queue delay).
   - Graph, spatial, cyber, text/RAG, or tabular ML problem: edit the matching function in `src/solvers.py` while keeping the `SolverRun` return type intact.
4. **Always keep the 4-stage safety structure:** (1) real or seeded input, (2) `< 50 ms` CPU math/ML solver, (3) deterministic verifier that visibly blocks at least one unsafe candidate, and (4) `offline_mode=True` local fallback.

## 4. Environment & Coding Rules (Python 3.14)

- **Safe installed packages:** `numpy`, `scipy`, `pandas`, `sklearn`, `torch`, `networkx`, `streamlit`, `plotly`, `matplotlib`, `fastapi`, `pydantic`, `requests`, `fitz` (PyMuPDF), `pypdf`, `PIL`, `pptx`.
- **Never import (not installed):** `cv2`, `lightgbm`, `xgboost`, `polars`, `duckdb`, `httpx`, `openai`, `google.genai`.
- **Scientific integrity:** fix all random seeds (`np.random.default_rng(seed)`), split tabular/temporal data by disjoint groups or time order (never random row shuffle), and keep slide numbers identical to code output.
