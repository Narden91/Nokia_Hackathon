# 04 — Broad AI Problem Playbook (Non-RAN & Wildcard Prompts)

If tomorrow's 10:00 AM prompt is **not** a radio telemetry loop, pick the matching recipe below. Every recipe uses **only Python 3.14 packages already installed on your machine** (`numpy`, `scipy`, `pandas`, `scikit-learn`, `networkx`, `torch`, `streamlit`, `plotly`, `pypdf`, `fitz`, `PIL`).

---

## 1. Archetype 6 — Data Center GPU Fabric & Optical Rerouting (`SR Linux` + `EDA` + `Infinera`)

### When to Use
Prompt mentions AI data centers, GPU cluster tail latency, lossless Ethernet (`RoCEv2`), IP/MPLS traffic engineering, optical fiber cuts, or green carbon-aware workload routing.

### Mathematical Formulation (Linear / MILP Min-Cost Multi-Path Flow)
Given directed network graph $G = (V, E)$ with link capacities $c_e$ (Gbps), base latencies $d_e$ (ms), optical health risk $r_e \in [0, 1]$, and traffic demands $k \in \mathcal{K}$ of volume $B_k$ from $s_k \to t_k$:
$$
\min_{f_{k,e} \ge 0, \, u \ge 0} \; u + \lambda \sum_{k \in \mathcal{K}} \sum_{e \in E} (d_e + \gamma r_e) f_{k,e}
$$
subject to flow conservation at every node $v \in V$, maximum link load $\sum_k f_{k,e} \le u \cdot c_e$ with congestion ceiling $u \le 0.80$ (prevents `RoCEv2` PFC pause storms), and per-flow latency cap.

### Fast Implementation (`scipy.optimize.linprog` + `networkx`)
- Build $G$ in `networkx` (`12–30` switches/optical nodes).
- Inject event: optical transceiver `OSNR` degradation ($r_e \uparrow$) or GPU AllReduce burst ($B_k \uparrow$).
- Solve LP in `< 15 ms` via `scipy.optimize.linprog(..., method="highs")`.
- **Safety check (`EDA` Digital Twin):** Verify maximum post-reroute link load $u^\star \le 80\%$ and zero BGP/ECMP blackholes before emitting a typed `SR Linux` YANG JSON patch.

---

## 2. Archetype 7 — GNSS-Denied Positioning & Tactical Multi-Link Failover (`Nokia Defense` + `NestAI` + `ZaiNar`)

### When to Use
Prompt mentions GPS jamming/spoofing (major Eastern Finland / North Karelia issue), drone/vehicle tracking, border/emergency resilience, rescue teams, or tactical communications under interference.

### Mathematical Formulation (Huber-Weighted Range / TDoA Trilateration)
Suppose $M \ge 4$ cellular base stations at known coordinates $p_i = (x_i, y_i)$ report noisy range or phase-derived distance estimates $\tilde{\rho}_i = \|p - p_i\|_2 + b + \varepsilon_i$, while spoofed GNSS reports a shifted coordinate $p_{\text{GNSS}} = p + \Delta_{\text{spoof}}$.
1. **Spoof Detector (Consistency Residual):** Check whether GNSS position violates cellular range innovation:
   $$
   R_{\text{GNSS}} = \frac{1}{M} \sum_{i=1}^M \frac{(\|p_{\text{GNSS}} - p_i\|_2 - \hat{\rho}_i)^2}{\sigma_i^2} > \chi^2_{0.99, M}
   $$
2. **Terrestrial RF Position Solver:** Solve outlier-resistant nonlinear least squares via `scipy.optimize.least_squares(..., loss="huber")`:
   $$
   \hat{p} = \arg\min_{p \in \mathbb{R}^2} \sum_{i=1}^M \ell_{\text{Huber}}\!\left(\frac{\|p - p_i\|_2 - \hat{\rho}_i}{\sigma_i}\right)
   $$
3. **Contested Link Switcher:** Rank available bearers (`5G Tactical Bubble`, `Point-to-Point Microwave`, `LEO Satellite NTN`) by jamming-adjusted link margin and keep emergency C2 telemetry alive when primary RF drops.

---

## 3. Archetype 8 — Cyber, DDoS, Signaling Storm & Anti-Fraud Triage (`NetGuard` + `Deepfield` + `CAMARA`)

### When to Use
Prompt mentions DDoS, botnets, IoT compromise, signaling storms, API abuse, banking/telecom fraud, SIM-swap attacks, or EU NIS2 security automation.

### Mathematical Formulation (Flow Entropy + Isolation Forest + Cost-Bounded Containment)
1. **Line-Rate Volumetric Detector (`< 5 ms`):** Compute normalized Shannon entropy over destination ports and source subnets in sliding window $W_t$:
   $$
   H(W_t) = -\frac{1}{\log K} \sum_{j=1}^K p_j \log p_j
   $$
   During a carpet-bomb or amplification DDoS, destination-IP or source-port entropy shifts sharply ($|H(W_t) - H_0| > 3\sigma_H$).
2. **Multivariate Behavioral Detector:** Run `sklearn.ensemble.IsolationForest(n_estimators=150, random_state=42)` on `[packets_per_sec, syn_ack_ratio, payload_byte_entropy, signaling_retries, geo_velocity_km_h]`.
3. **Safety Check Before Blocking (`NetGuard` Guardrail):** Never blackhole an hospital/emergency subnet! Check subnet criticality whitelist + verify `POST /sim-swap/v1/check` before revoking session tokens; apply rate-limiting (`policer_mbps`) first and require SOC 1-click sign-off for hard BGP blackholing, auto-generating an **EU NIS2 24-hour early-warning JSON report**.

---

## 4. Archetype 9 — R&D Log Root-Cause & Cited Spec Copilot (Software / Text Prompts)

### When to Use
Prompt hands out server/RAN/build logs, alarm floods (`10,000` alerts from `1` root fault), customer tickets, or technical PDF/Markdown specs (3GPP, YANG, hardware manuals) and asks for fast root-cause triage or developer assistance.

### Zero-Hallucination Engineering Design
1. **Step 1 — Deterministic Log Template Extraction (`< 20 ms`):** Mask dynamic hex IDs, IPs, timestamps, and numbers with regex (`<IP>`, `<HEX>`, `<NUM>`) to collapse `10,000` raw lines into `15–40` canonical templates; rank burstiness via log-odds ratio between pre-incident and incident windows.
2. **Step 2 — Causal Fault Propagation Graph (`networkx.DiGraph`):** Map component dependencies (`Optical -> Switch -> DU -> CU -> Slice`). When 5 nodes alarm simultaneously, trace to the **topological ancestor** so operators fix the root cause instead of chasing downstream symptoms.
3. **Step 3 — Span-Cited Retrieval (`sklearn.feature_extraction.text.TfidfVectorizer` + Cosine / BM25):**
   - Index manual/spec paragraphs locally in `< 100 ms` (works 100% offline; load PDFs with `fitz` / PyMuPDF).
   - Every recommended command or explanation **must** carry a verified `[Source: file#chunk, score=0.84]` span quote; suppress answer generation whenever top retrieval similarity falls below `0.25`.

---

## 5. Archetype 10 — Tabular Dataset / Industrial Predictive Maintenance (`Nokia DAC` + `MXIE`)

### When to Use
Prompt provides a CSV/Parquet dataset (equipment failure, battery/transceiver degradation, SLA churn, quality inspection, traffic forecasting) and scores predictive accuracy + business value.

### Strict Scientific & Business Recipe (`research-code` Compliant)
1. **Leakage-Free Split:** Split by **asset/cell/group ID** (`GroupKFold`) or **strict timestamp** (train on past, calibrate on middle, test on future)—never random-shuffle correlated time rows!
2. **Two-Model Ladder (`< 3 s` fit time):**
   - **Baseline 1:** `Pipeline([StandardScaler(), LogisticRegression()])` (or `Ridge()` for regression).
   - **Primary Model:** `HistGradientBoostingClassifier(max_iter=200, random_state=42)` (native missing-value support, fast on CPU, strong tabular benchmark without needing `lightgbm`/`xgboost`).
3. **Uncertainty + Cost-Optimal Decision Threshold:**
   - Calibrate probabilities via `CalibratedClassifierCV(..., method="isotonic")` on calibration fold.
   - Instead of naive `p >= 0.50`, optimize threshold $t^\star \in (0, 1)$ against explicit operational costs ($C_{\text{outage}}$ vs. $C_{\text{truck\_roll}}$):
     $$
     t^\star = \arg\min_{t \in (0,1)} \Big[ C_{\text{FN}} \cdot \text{FN}(t) + C_{\text{FP}} \cdot \text{FP}(t) \Big]
     $$
   - Plot **Expected Euro/Watt Cost vs. Threshold $t$** alongside feature permutation importance (`sklearn.inspection.permutation_importance`) in Streamlit!

---

## 6. Verified Local Python 3.14 Package Cheatsheet

| Need | Installed Package to Use | Do NOT Import (Not Installed) |
| :--- | :--- | :--- |
| Arrays, stats, LP/MILP, curve fit | `numpy`, `scipy.stats`, `scipy.optimize.linprog` / `milp` / `least_squares` | — |
| Tabular data & ML | `pandas`, `sklearn` (`HistGradientBoosting*`, `IsolationForest`, `TfidfVectorizer`) | `polars`, `duckdb`, `lightgbm`, `xgboost` |
| Deep nets / tensors | `torch` | `tensorflow`, `jax` |
| Graphs & topologies | `networkx` | `igraph` |
| UI & interactive charts | `streamlit` (`1.63.0`, use `width="stretch"`), `plotly`, `matplotlib` | `gradio`, `dash` |
| PDFs & images | `fitz` (PyMuPDF), `pypdf`, `PIL` (Pillow) | `cv2` (OpenCV) |
| HTTP / optional LLM API | `requests`, `pydantic`, `fastapi` | `httpx`, `openai`, `google.genai` |
| Slides | `pptx` (`python-pptx`) via `scripts/build_pitch_deck.py` | — |
