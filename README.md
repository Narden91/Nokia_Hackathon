# Nokia AI Challenge 2026 — Team Initial C General-Purpose Kit

**Team Initial C:** Emanuele Nardone · Chivintar Amenty · Nikita Solonovich  
**Affiliation:** University of Eastern Finland (UEF), Joensuu  
**Venue & Sprint Window:** Futura F101 · 04/12/2026 · 10:00–14:30  

---

## 1. Quick Commands (PowerShell)

```powershell
# 1. Run math, leakage-free ML, and safety-bound tests across all 10 archetypes
python -m pytest

# 2. Start the 10-archetype interactive decision cockpit (supports .csv, .log, .txt, .pdf upload)
python -m streamlit run src/app.py

# 3. Rebuild the 10-slide UEF pitch template for a chosen scenario
python scripts/build_pitch_deck.py --scenario twinguard
```

---

## 2. Clean Codebase Layout

- [AGENTS.md](AGENTS.md) — Fast adaptation rules, module map, and verified Python 3.14 package list.
- [src/simulator.py](src/simulator.py) & [configs/scenarios.json](configs/scenarios.json) — Archetypes 1–5: multivariate Mahalanobis + EWMA detector and 200-rollout Monte Carlo digital twin with configurable metric names and custom CSV trace support.
- [src/solvers.py](src/solvers.py) — Archetypes 6–10: Data Center LP routing (`linprog`), GNSS-denied Huber trilateration (`least_squares`), DDoS entropy + `IsolationForest`, causal log clustering + span-cited `TfidfVectorizer` retrieval, and group-disjoint calibrated `HistGradientBoostingClassifier` with minimum-cost thresholding.
- [src/app.py](src/app.py) & [.streamlit/config.toml](.streamlit/config.toml) — Unified Streamlit 1.63 cockpit across all 10 archetypes with live `.csv` / `.log` / `.txt` / `.pdf` upload, offline survivability toggle, and reproducible JSON export.
- [tests/test_simulator.py](tests/test_simulator.py) — Parametrized `pytest` suite covering all 10 archetypes and boundary inputs.
- [scripts/build_pitch_deck.py](scripts/build_pitch_deck.py) & [docs/presentation/Nokia_Pitch_Template_2026.pptx](docs/presentation/Nokia_Pitch_Template_2026.pptx) — 7 core pitch slides + 3 Q&A backup slides built on UEF Slide Masters.

---

## 3. Knowledge Base (`docs/knowledge/`)

- [00_DECISION_MATRIX.md](docs/knowledge/00_DECISION_MATRIX.md) — **Start here at 10:00 AM:** 10-archetype selector, 3-person schedule, and topic-agnostic mentor questions.
- [01_NOKIA_2026_STACK.md](docs/knowledge/01_NOKIA_2026_STACK.md) — Verified 2026 Nokia portfolio (`AgenticOps`, `AI-RAN`, `SR Linux` + `EDA` + `Infinera`, `Nokia Defense` + `NestAI` + `ZaiNar` + `ISAC`, `NetGuard` + `Deepfield` + `CAMARA v1/MCP`, `Nokia DAC` + `MXIE`).
- [02_BLUEPRINTS_AND_MATH.md](docs/knowledge/02_BLUEPRINTS_AND_MATH.md) — Two-timescale Mahalanobis + Digital Twin equations for Archetypes 1–5.
- [03_PITCH_AND_QA.md](docs/knowledge/03_PITCH_AND_QA.md) — Timed 3m50s 3-speaker script, 13:30 pre-pitch check, and 10 Q&A answers.
- [04_BROAD_PROBLEM_PLAYBOOK.md](docs/knowledge/04_BROAD_PROBLEM_PLAYBOOK.md) — Non-RAN math & engineering specifications for Archetypes 6–10.

---

## 4. Workspace Skills (`.agents/skills/`)

- [`.agents/skills/nokia-prompt-router/SKILL.md`](.agents/skills/nokia-prompt-router/SKILL.md) — Maps tomorrow's prompt to one of the 10 runnable archetypes, defines the safety check, writes 3 mentor questions, and splits tasks across the 3 teammates.
- [`.agents/skills/rapid-solver-recipes/SKILL.md`](.agents/skills/rapid-solver-recipes/SKILL.md) — Guides customization of `src/simulator.py` and `src/solvers.py` using verified local Python 3.14 packages.
- [`.agents/skills/developing-with-streamlit/SKILL.md`](.agents/skills/developing-with-streamlit/SKILL.md) — Lean Streamlit 1.63 reference bundle for layouts, widgets, caching, and headless `AppTest` checks.
- [`.agents/skills/uef-pitch-sync/SKILL.md`](.agents/skills/uef-pitch-sync/SKILL.md) — Keeps `Nokia_Pitch_Template_2026.pptx` aligned with UEF margins (`x >= 1.65"`), live solver metrics, and speaker notes.
