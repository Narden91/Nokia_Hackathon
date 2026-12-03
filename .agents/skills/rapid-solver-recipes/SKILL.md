---
name: rapid-solver-recipes
description: >-
  Use this skill when writing or adapting Python solver, machine learning, optimization,
  anomaly detection, GNSS-denied positioning, graph routing, cybersecurity, or log/PDF
  retrieval code during the hackathon. Locks imports to verified local Python 3.14 packages
  and provides fast, reproducible implementations.
---

# Rapid Solver Recipes (Verified Python 3.14 Environment)

Build fast, deterministic backend modules in `src/` without hitting missing-package errors or slow training loops.

## 1. Hard Environment Rules (Do Not Violate)

- **Installed and safe to import:** `numpy`, `scipy`, `pandas`, `sklearn`, `torch`, `networkx`, `streamlit` (`1.63.0`), `plotly`, `matplotlib`, `fastapi`, `pydantic`, `requests`, `yaml`, `bs4`, `pypdf`, `fitz` (PyMuPDF), `PIL` (Pillow), `pptx`.
- **NOT installed (never import):** `cv2` (OpenCV), `lightgbm`, `xgboost`, `polars`, `duckdb`, `httpx`, `openai`, `google.genai`.
- **Replacements:**
  - Need gradient boosted trees? Use `sklearn.ensemble.HistGradientBoostingClassifier` or `HistGradientBoostingRegressor`.
  - Need PDF text extraction? Use `fitz.open(path)` (PyMuPDF).
  - Need image manipulation? Use `PIL.Image` + `numpy`.
  - Need optional external LLM calls? Call REST HTTP via `requests.post(..., timeout=3.0)` wrapped in `try/except` that falls back immediately to deterministic local output.
  - Streamlit 1.63 rule: use `width="stretch"` instead of deprecated `use_container_width=True`.

## 2. Select the Matching Solver Pattern

- **Archetypes 1–5 (Streaming Telemetry + Monte Carlo Digital Twin):**
  Extend [src/simulator.py](../../../src/simulator.py) and [configs/scenarios.json](../../../configs/scenarios.json) directly.
- **Archetypes 6–10 (Graph LP, GNSS Trilateration, Cyber Entropy, Cited Log/PDF Triage, Tabular ML):**
  Read [references/python_recipes.md](./references/python_recipes.md) and copy the matching tested function into `src/`.

## 3. Mandatory Scientific & Verification Checks

1. **Reproducibility:** Pass explicit `seed: int` into `np.random.default_rng(seed)` and `random_state=seed`. Keep scenario constants in JSON under `configs/`.
2. **Leakage-free evaluation:** For tabular or sequential data, split by `GroupKFold` (device/cell/site ID) or strict time order—never random row shuffle on time series.
3. **Visible blocked candidate:** Always evaluate at least one naive/unsafe action alongside the constrained optimum so the Streamlit UI shows why the safety check matters.
4. **Verification command:** Run `python -m pytest tests/ -q --tb=short -x` (keep test files to at most 3 focused math/bound test functions with `@pytest.mark.parametrize`) and headless `streamlit.testing.v1.AppTest`.
