---
name: rapid-solver-recipes
description: >-
  Use this skill when adapting Python solver, machine learning, optimization,
  anomaly detection, GNSS-denied positioning, graph routing, cybersecurity, or log/PDF
  retrieval code during the hackathon. Locks imports to verified local Python 3.14 packages
  and maps directly to live functions in src/simulator.py and src/solvers.py.
---

# Rapid Solver Recipes (Verified Python 3.14 Environment)

Adapt tested backend modules in `src/` without missing-package errors or data leakage.

## 1. Hard Environment Rules (Do Not Violate)

- **Installed and safe to import:** `numpy`, `scipy`, `pandas`, `sklearn`, `torch`, `networkx`, `streamlit` (`1.63.0`), `plotly`, `matplotlib`, `fastapi`, `pydantic`, `requests`, `yaml`, `bs4`, `pypdf`, `fitz` (PyMuPDF), `PIL` (Pillow), `pptx`.
- **NOT installed (never import):** `cv2` (OpenCV), `lightgbm`, `xgboost`, `polars`, `duckdb`, `httpx`, `openai`, `google.genai`.
- **Replacements:**
  - Gradient boosted trees: `sklearn.ensemble.HistGradientBoostingClassifier` / `HistGradientBoostingRegressor`.
  - PDF text extraction: `fitz.open(stream=raw_bytes, filetype="pdf")`.
  - Image arrays: `PIL.Image` + `numpy`.
  - Optional external REST call: `requests.post(..., timeout=3.0)` inside `try/except` with immediate local fallback.
  - Streamlit 1.63 layout: `width="stretch"` (never `use_container_width=True`).

## 2. Live Code Entry Points (All 10 Archetypes Already Built)

- **Archetypes 1–5 (Multivariate Drift + Monte Carlo Digital Twin):**
  Edit [configs/scenarios.json](../../../configs/scenarios.json) (including optional `metric_meta` unit/label overrides) and [src/simulator.py](../../../src/simulator.py).
- **Archetypes 6–10 (Graph LP, GNSS Trilateration, Cyber Entropy, Cited Log/PDF Triage, Tabular ML):**
  Import and customize the live functions in [src/solvers.py](../../../src/solvers.py). Read [references/python_recipes.md](./references/python_recipes.md) for exact function signatures and CSV/PDF column conventions.

## 3. Mandatory Scientific & Verification Checks

1. **Reproducibility:** Pass explicit `seed: int` into `np.random.default_rng(seed)` and `random_state=seed`.
2. **Leakage-free evaluation:** Split tabular or sequential data by disjoint groups (`GroupShuffleSplit`) or strict time order—never random row shuffle.
3. **Visible blocked candidate:** Always include at least one naive/unsafe candidate in `SolverRun.candidates` so the UI shows why the safety check matters.
4. **Verification command:** Run `python -m pytest` and headless `streamlit.testing.v1.AppTest`.
