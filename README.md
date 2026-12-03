# Nokia AI Challenge 2026 — Team Initial C Prep Kit

**Team Initial C:** Emanuele Nardone · Chivintar Amenty · Nikita Solonovich  
**Affiliation:** University of Eastern Finland (UEF), Joensuu  
**Venue & Sprint Window:** Futura F101 · 04/12/2026 · 10:00–14:30  

---

## 1. Quick Commands (PowerShell)

```powershell
# 1. Verify math, digital twin safety bounds, and deterministic seeds (< 2.5 s)
python -m pytest tests/test_simulator.py -q --tb=short -x

# 2. Launch interactive network & AI control cockpit
python -m streamlit run src/app.py

# 3. Rebuild the 10-slide UEF-branded pitch template in place
python scripts/build_pitch_deck.py
```

---

## 2. Knowledge Base (`docs/knowledge/`)

- [00_DECISION_MATRIX.md](docs/knowledge/00_DECISION_MATRIX.md) — **Start here at 10:00 AM:** 10-archetype universal router (across time-series, graphs, logs/RAG, cyber, GNSS-denied defense, and tabular CSVs), 3-person schedule, and topic-agnostic mentor questions.
- [01_NOKIA_2026_STACK.md](docs/knowledge/01_NOKIA_2026_STACK.md) — Full 2026 Nokia portfolio (`AgenticOps`, `AI-RAN`, `SR Linux` + `EDA` + `Infinera` optical, `Nokia Defense` + `NestAI` + `ZaiNar` + `ISAC`, `NetGuard` + `Deepfield` + `CAMARA v1/MCP`, and `Nokia DAC` + `MX Industrial Edge`).
- [02_BLUEPRINTS_AND_MATH.md](docs/knowledge/02_BLUEPRINTS_AND_MATH.md) — Two-timescale Mahalanobis + Digital Twin formulation for Archetypes 1–5 (`twinguard`, `edgepulse`, `intentnet`, `ecowave`, `photon_nordic`).
- [03_PITCH_AND_QA.md](docs/knowledge/03_PITCH_AND_QA.md) — Timed 3m50s 3-speaker script, 13:30 check, and 10 hostile Q&A answers.
- [04_BROAD_PROBLEM_PLAYBOOK.md](docs/knowledge/04_BROAD_PROBLEM_PLAYBOOK.md) — Non-RAN math & code playbook for Archetypes 6–10 (DC/Optical LP routing, GNSS-denied trilateration, Cyber/DDoS entropy, Cited Log/Spec RAG, and Tabular/OT ML) + verified local Python 3.14 package table.

---

## 3. Local Workspace Agent Skills (`.agents/skills/`)

Auto-discovered by Antigravity and shareable with teammates in this repo:

- [`.agents/skills/nokia-prompt-router/SKILL.md`](.agents/skills/nokia-prompt-router/SKILL.md) — Paste tomorrow's 10:00 AM prompt to map it to one of the 10 archetypes, pick the solver + safety check, generate 3 mentor questions, and split tasks across Emanuele, Chivintar, and Nikita.
- [`.agents/skills/rapid-solver-recipes/SKILL.md`](.agents/skills/rapid-solver-recipes/SKILL.md) — Copy-ready, tested Python 3.14 implementations (`linprog`/`milp`, Huber trilateration, `IsolationForest` + entropy, cited TF-IDF/BM25 log triage, and cost-calibrated `HistGradientBoosting`) restricted strictly to installed local packages.
- [`.agents/skills/developing-with-streamlit/SKILL.md`](.agents/skills/developing-with-streamlit/SKILL.md) — Official Streamlit 1.63.0 skill bundle for layouts, widgets, state, performance, and `AppTest` verification.
- [`.agents/skills/uef-pitch-sync/SKILL.md`](.agents/skills/uef-pitch-sync/SKILL.md) — Adapts `docs/presentation/Nokia_Pitch_Template_2026.pptx` to any topic while keeping UEF margins (`x >= 1.65"`), code-to-slide number parity, speaker notes, and zero banned words.

---

## 4. Presentation & Runnable Code

- [docs/presentation/Nokia_Pitch_Template_2026.pptx](docs/presentation/Nokia_Pitch_Template_2026.pptx) & [scripts/build_pitch_deck.py](scripts/build_pitch_deck.py) — 7 core pitch slides + 3 Q&A backup slides built on UEF Slide Masters.
- [configs/scenarios.json](configs/scenarios.json), [src/simulator.py](src/simulator.py), [src/app.py](src/app.py), & [tests/test_simulator.py](tests/test_simulator.py) — Ready-to-run baseline control loop and `pytest` suite.
