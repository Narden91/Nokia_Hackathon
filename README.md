# `LaminarFlow` — Team Initial C (Nokia AI Challenge 2026)

**Team Initial C:** Emanuele Nardone · Chivintar Amenty · Nikita Solonovich  
**Affiliation:** University of Eastern Finland (UEF), Joensuu  
**Event:** Futura F101 · 04.12.2026 (`12:30` pitch session)

---

## 1. Quick Commands (PowerShell)

```powershell
# 1. Run math and safety-bound tests
python -m pytest

# 2. Start the LaminarFlow interactive cockpit (supports custom topology .csv upload)
python -m streamlit run src/app.py
```

---

## 2. Project Files

- [idea_1.md](idea_1.md) — Final `LaminarFlow` 5-slide pitch script, GPU State-of-Health (`SoH`) + water-saving evaluation, and Q&A defense notes.
- [src/app.py](src/app.py) — Streamlit 1.63 live demo locked to `LaminarFlow` with `Offline Mode` toggle, custom topology `.csv` upload, and JSON export.
- [src/solvers.py](src/solvers.py) — Min-congestion linear-programming router (`HiGHS`) and deterministic `80%` `RoCEv2` safety check (`dc_routing`).
- [docs/4_12_2026_Challenge.pdf](docs/4_12_2026_Challenge.pdf) — Official challenge rules, tracks, and Slide-12 deliverables.
- [docs/knowledge/01_NOKIA_2026_STACK.md](docs/knowledge/01_NOKIA_2026_STACK.md) — Nokia 2026 portfolio and Finland hubs (`Espoo`, `Oulu`, `Tampere`) for the Nokia use case.
- [docs/presentation/Nokia_Pitch_Template_2026.pptx](docs/presentation/Nokia_Pitch_Template_2026.pptx) — Presentation template.
