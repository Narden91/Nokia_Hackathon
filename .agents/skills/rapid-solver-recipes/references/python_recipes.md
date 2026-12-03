# Tested Python 3.14 Solver Recipes (Archetypes 6–10)

## Contents
1. Data Center / Optical Min-Congestion Flow Rerouter (`scipy.optimize.linprog` + `networkx`)
2. GNSS-Denied Spoof Detector & Huber RF Trilateration (`scipy.optimize.least_squares`)
3. DDoS / Signaling Flow Entropy + Isolation Forest (`sklearn.ensemble.IsolationForest`)
4. Log Template Clustering + Span-Cited TF-IDF Retrieval (`TfidfVectorizer`)
5. Group-Split Calibrated Tabular Classifier + Minimum-Cost Threshold (`HistGradientBoostingClassifier`)

---

## 1. Data Center / Optical Min-Congestion Flow Rerouter

```python
from __future__ import annotations
import networkx as nx
import numpy as np
from scipy.optimize import linprog


def solve_min_congestion_routing(
    graph: nx.DiGraph,
    source: str,
    target: str,
    demand_gbps: float,
    max_util_ceiling: float = 0.80,
) -> dict[str, object]:
    """Minimize peak link load u + latency penalty across directed edges (capacity, latency_ms)."""
    nodes = list(graph.nodes())
    edges = list(graph.edges(data=True))
    n_edges = len(edges)
    # Variables: [f_0, ..., f_{E-1}, u]; small tie-break weight keeps congestion u primary
    lat_scale = 1e-4 / max(demand_gbps, 1.0)
    c = np.array([lat_scale * ed["latency_ms"] for _, _, ed in edges] + [1.0], dtype=float)

    # Flow conservation A_eq x = b_eq
    a_eq = np.zeros((len(nodes), n_edges + 1), dtype=float)
    b_eq = np.zeros(len(nodes), dtype=float)
    node_idx = {n: i for i, n in enumerate(nodes)}
    for e_i, (u_n, v_n, _) in enumerate(edges):
        a_eq[node_idx[u_n], e_i] = 1.0
        a_eq[node_idx[v_n], e_i] = -1.0
    b_eq[node_idx[source]] = demand_gbps
    b_eq[node_idx[target]] = -demand_gbps

    # Capacity coupling: f_e - cap_e * u <= 0
    a_ub = np.zeros((n_edges, n_edges + 1), dtype=float)
    b_ub = np.zeros(n_edges, dtype=float)
    for e_i, (_, _, ed) in enumerate(edges):
        a_ub[e_i, e_i] = 1.0
        a_ub[e_i, n_edges] = -float(ed["capacity_gbps"])

    bounds = [(0.0, float(ed["capacity_gbps"])) for _, _, ed in edges] + [(0.0, None)]
    res = linprog(c, A_ub=a_ub, b_ub=b_ub, A_eq=a_eq, b_eq=b_eq, bounds=bounds, method="highs")
    if not res.success:
        raise RuntimeError(f"Routing LP infeasible: {res.message}")

    flows = res.x[:n_edges]
    peak_load = float(res.x[n_edges])
    return {
        "peak_load_ratio": peak_load,
        "passes_rocev2_ceiling": peak_load <= max_util_ceiling,
        "edge_flows_gbps": {f"{u}->{v}": float(flows[i]) for i, (u, v, _) in enumerate(edges) if flows[i] > 1e-4},
    }
```

---

## 2. GNSS-Denied Spoof Detector & Huber RF Trilateration

```python
from __future__ import annotations
import numpy as np
from scipy.optimize import least_squares
from scipy.stats import chi2


def localize_gnss_denied(
    anchors_xy: np.ndarray,
    measured_ranges_m: np.ndarray,
    range_sigma_m: float,
    reported_gnss_xy: np.ndarray,
) -> dict[str, object]:
    """Detect GNSS spoofing via chi-square range innovation and estimate Huber-weighted RF position."""
    gnss_dists = np.linalg.norm(anchors_xy - reported_gnss_xy, axis=1)
    chi2_stat = float(np.sum(((gnss_dists - measured_ranges_m) / range_sigma_m) ** 2))
    spoof_detected = chi2_stat > float(chi2.ppf(0.995, df=len(anchors_xy)))

    x0 = anchors_xy.mean(axis=0)
    res = least_squares(
        lambda p: (np.linalg.norm(anchors_xy - p, axis=1) - measured_ranges_m) / range_sigma_m,
        x0=x0,
        loss="huber",
        f_scale=1.5,
    )
    return {
        "gnss_spoof_detected": spoof_detected,
        "innovation_chi2": chi2_stat,
        "estimated_xy": res.x,
    }
```

---

## 3. DDoS / Signaling Flow Entropy + Isolation Forest

```python
from __future__ import annotations
import numpy as np
from sklearn.ensemble import IsolationForest


def shannon_entropy_norm(counts: np.ndarray) -> float:
    pos = counts[counts > 0].astype(float)
    if len(pos) <= 1:
        return 0.0
    probs = pos / pos.sum()
    return float(-np.sum(probs * np.log(probs)) / np.log(len(pos)))


def score_security_flows(train_features: np.ndarray, live_features: np.ndarray, seed: int = 42) -> np.ndarray:
    """Return anomaly flags (True = anomalous flow window) using seeded IsolationForest."""
    clf = IsolationForest(n_estimators=120, contamination=0.02, random_state=seed)
    clf.fit(train_features)
    return clf.predict(live_features) == -1
```

---

## 4. Log Template Clustering + Span-Cited TF-IDF Retrieval

```python
from __future__ import annotations
from collections import Counter
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

MASK_PATTERNS = [
    (re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b"), "<IP>"),
    (re.compile(r"0x[0-9a-fA-F]+"), "<HEX>"),
    (re.compile(r"\b\d+(?:\.\d+)?\b"), "<NUM>"),
]


def cluster_log_templates(lines: list[str]) -> list[tuple[str, int]]:
    masked = []
    for line in lines:
        cur = line.strip()
        for pat, token in MASK_PATTERNS:
            cur = pat.sub(token, cur)
        masked.append(cur)
    return Counter(masked).most_common(10)


def retrieve_cited_spans(chunks: list[dict[str, str]], query: str, min_score: float = 0.20) -> list[dict[str, object]]:
    """chunks = [{'id': 'spec.md#L12', 'text': '...'}]. Suppresses ungrounded matches below min_score."""
    vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
    mat = vec.fit_transform([c["text"] for c in chunks])
    q_vec = vec.transform([query])
    scores = (mat @ q_vec.T).toarray().ravel()
    ranked = np.argsort(scores)[::-1]
    return [
        {"citation": chunks[i]["id"], "score": float(scores[i]), "quote": chunks[i]["text"]}
        for i in ranked[:3]
        if scores[i] >= min_score
    ]
```

---

## 5. Group-Split Calibrated Tabular Classifier + Minimum-Cost Threshold

```python
from __future__ import annotations
import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.frozen import FrozenEstimator


def fit_cost_optimal_classifier(
    x_train: np.ndarray,
    y_train: np.ndarray,
    x_cal: np.ndarray,
    y_cal: np.ndarray,
    cost_fn: float = 500.0,
    cost_fp: float = 25.0,
    seed: int = 42,
) -> tuple[CalibratedClassifierCV, float, float]:
    """Fit calibrated gradient boosting and find probability cutoff minimizing operational cost."""
    base = HistGradientBoostingClassifier(max_iter=150, max_depth=5, random_state=seed)
    base.fit(x_train, y_train)
    cal = CalibratedClassifierCV(FrozenEstimator(base), method="isotonic")
    cal.fit(x_cal, y_cal)

    probs = cal.predict_proba(x_cal)[:, 1]
    thresholds = np.linspace(0.05, 0.95, 91)
    best_t, best_cost = 0.5, float("inf")
    for t in thresholds:
        preds = probs >= t
        fn = int(np.sum((y_cal == 1) & (~preds)))
        fp = int(np.sum((y_cal == 0) & preds))
        total_cost = cost_fn * fn + cost_fp * fp
        if total_cost < best_cost:
            best_cost, best_t = float(total_cost), float(t)
    return cal, best_t, best_cost
```
