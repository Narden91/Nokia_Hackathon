"""Two-timescale multivariate drift detector and Monte Carlo digital twin evaluator."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import time
from typing import Any

import numpy as np
from scipy.stats import chi2

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent / "configs" / "scenarios.json"
EWMA_ALPHA = 0.35
COV_RIDGE = 1e-4

DEFAULT_METRIC_META: dict[str, str] = {
    "primary_label": "Window P95 RTT",
    "primary_unit": "ms",
    "secondary_label": "Window P95 Loss",
    "secondary_unit": "%",
    "power_label": "Site Power Draw",
    "power_unit": "W",
    "neighbor_label": "Neighbor (dB)",
    "tick_label": "Control Tick (100 ms / step)",
}


@dataclass(frozen=True)
class DetectorModel:
    mean: np.ndarray
    inv_cov: np.ndarray
    threshold: float


@dataclass(frozen=True)
class CandidateResult:
    action_id: str
    label: str
    local_fallback: bool
    passed: bool
    rejection_reasons: tuple[str, ...]
    p95_rtt_ms: float
    p95_loss_pct: float
    mean_power_w: float
    neighbor_interference_db: float
    objective_cost: float
    payload_preview: dict[str, Any]


def load_config(config_path: Path = DEFAULT_CONFIG_PATH) -> dict[str, Any]:
    with config_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def get_metric_meta(scenario: dict[str, Any]) -> dict[str, str]:
    """Return display labels and units for a telemetry scenario, with sensible defaults."""
    merged = dict(DEFAULT_METRIC_META)
    merged["aux_label"] = scenario.get("aux_label", "Aux Telemetry")
    merged.update(scenario.get("metric_meta", {}))
    return merged


def _sample_state_matrix(params: dict[str, float], n_samples: int, rng: np.random.Generator) -> np.ndarray:
    """Draw [primary, secondary, power, aux] samples with non-negative physical clipping."""
    primary = np.clip(rng.normal(params["rtt_ms"], max(params["rtt_std"], 1e-6), size=n_samples), 0.5, None)
    secondary = np.clip(rng.normal(params["loss_pct"], max(params["loss_std"], 1e-6), size=n_samples), 0.0, 100.0)
    power = np.clip(rng.normal(params["power_w"], max(params["power_std"], 1e-6), size=n_samples), 1.0, None)
    aux = rng.normal(params["aux_val"], max(params["aux_std"], 1e-6), size=n_samples)
    return np.column_stack([primary, secondary, power, aux])


def _build_remediated_params(scenario: dict[str, Any], chosen_action_id: str) -> dict[str, float]:
    """Build post-action state distribution parameters from the selected candidate spec."""
    chosen_spec = next(c for c in scenario["candidates"] if c["action_id"] == chosen_action_id)
    return {
        "rtt_ms": float(chosen_spec["post_rtt_ms"]),
        "rtt_std": float(chosen_spec["post_rtt_std"]),
        "loss_pct": float(chosen_spec["post_loss_pct"]),
        "loss_std": float(chosen_spec["post_loss_std"]),
        "power_w": float(chosen_spec.get("post_power_w", scenario["baseline"]["power_w"])),
        "power_std": float(chosen_spec.get("post_power_std", 8.0)),
        "aux_val": float(chosen_spec["post_aux_val"]),
        "aux_std": float(scenario["baseline"]["aux_std"]),
    }


def calibrate_detector(
    scenario: dict[str, Any],
    n_calib: int = 240,
    alpha_quantile: float = 0.995,
    calibration_matrix: np.ndarray | None = None,
) -> DetectorModel:
    """Fit baseline mean and ridge-regularized inverse covariance; set analytical chi threshold."""
    if calibration_matrix is None:
        rng = np.random.default_rng(int(scenario["seed"]))
        samples = _sample_state_matrix(scenario["baseline"], n_calib, rng)
    else:
        samples = np.asarray(calibration_matrix, dtype=float)
        if samples.ndim != 2 or samples.shape[0] < 2:
            raise ValueError("calibration_matrix must be 2D with at least 2 rows.")

    dim = samples.shape[1]
    mean = samples.mean(axis=0)
    # Ridge term prevents singular covariance when a counter stays constant across calibration ticks.
    cov = np.cov(samples, rowvar=False, ddof=1) + COV_RIDGE * np.eye(dim)
    inv_cov = np.linalg.inv(cov)
    threshold = float(np.sqrt(chi2.ppf(alpha_quantile, df=dim)))
    return DetectorModel(mean=mean, inv_cov=inv_cov, threshold=threshold)


def score_stream(
    samples: np.ndarray,
    detector: DetectorModel,
    ewma_alpha: float = EWMA_ALPHA,
) -> tuple[np.ndarray, np.ndarray, float]:
    """Compute per-tick Mahalanobis distance, EWMA score, and wall-clock execution time in ms."""
    t0 = time.perf_counter()
    arr = np.asarray(samples, dtype=float)
    diffs = arr - detector.mean
    quad = np.einsum("ni,ij,nj->n", diffs, detector.inv_cov, diffs)
    raw_dist = np.sqrt(np.maximum(quad, 0.0))

    ewma = np.empty_like(raw_dist)
    ewma[0] = raw_dist[0]
    for idx in range(1, len(raw_dist)):
        ewma[idx] = ewma_alpha * raw_dist[idx] + (1.0 - ewma_alpha) * ewma[idx - 1]
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return raw_dist, ewma, elapsed_ms


def evaluate_digital_twin(
    scenario: dict[str, Any],
    offline_mode: bool = False,
    n_mc: int = 200,
) -> tuple[list[CandidateResult], CandidateResult]:
    """Run seeded Monte Carlo twin rollouts across candidate actions and select lowest-cost safe option."""
    rng = np.random.default_rng(int(scenario["seed"]) + 101)
    bounds = scenario["sla_bounds"]
    meta = get_metric_meta(scenario)
    p_unit = meta["primary_unit"]
    s_unit = meta["secondary_unit"]
    w_unit = meta["power_unit"]
    results: list[CandidateResult] = []

    for cand in scenario["candidates"]:
        rtt_draws = np.clip(rng.normal(cand["post_rtt_ms"], cand["post_rtt_std"], size=n_mc), 0.5, None)
        loss_draws = np.clip(rng.normal(cand["post_loss_pct"], cand["post_loss_std"], size=n_mc), 0.0, 100.0)
        power_draws = np.clip(rng.normal(cand["post_power_w"], 8.0, size=n_mc), 1.0, None)

        p95_rtt = float(np.percentile(rtt_draws, 95))
        p95_loss = float(np.percentile(loss_draws, 95))
        mean_power = float(np.mean(power_draws))
        neighbor_db = float(cand["neighbor_interference_db"])

        reasons: list[str] = []
        if offline_mode and not cand["local_fallback"]:
            reasons.append("Requires upstream SMO/Cloud link (offline mode active)")
        if not cand["security_ok"]:
            reasons.append("Failed CAMARA SIM-Swap / Location check")
        if p95_rtt > bounds["max_p95_rtt_ms"]:
            reasons.append(f"P95 {p95_rtt:.1f} {p_unit} > {bounds['max_p95_rtt_ms']:.1f} {p_unit}")
        if p95_loss > bounds["max_p95_loss_pct"]:
            reasons.append(f"P95 {p95_loss:.2f}{s_unit} > {bounds['max_p95_loss_pct']:.2f}{s_unit}")
        if mean_power > bounds["max_power_w"]:
            reasons.append(f"Power {mean_power:.0f} {w_unit} > {bounds['max_power_w']:.0f} {w_unit}")
        if neighbor_db > bounds["max_neighbor_interference_db"]:
            reasons.append(f"Neighbor {neighbor_db:.1f} > {bounds['max_neighbor_interference_db']:.1f}")

        objective_cost = (
            0.50 * (p95_rtt / bounds["max_p95_rtt_ms"])
            + 0.30 * (p95_loss / bounds["max_p95_loss_pct"])
            + 0.20 * (mean_power / bounds["max_power_w"])
        )

        results.append(
            CandidateResult(
                action_id=cand["action_id"],
                label=cand["label"],
                local_fallback=bool(cand["local_fallback"]),
                passed=(len(reasons) == 0),
                rejection_reasons=tuple(reasons),
                p95_rtt_ms=p95_rtt,
                p95_loss_pct=p95_loss,
                mean_power_w=mean_power,
                neighbor_interference_db=neighbor_db,
                objective_cost=float(objective_cost),
                payload_preview=cand["payload_preview"],
            )
        )

    valid = [r for r in results if r.passed]
    if not valid:
        raise RuntimeError(f"No valid candidate found for scenario {scenario['id']} (offline={offline_mode}).")
    best = min(valid, key=lambda item: item.objective_cost)
    return results, best


def simulate_window(
    scenario: dict[str, Any],
    mode: str,
    offline_mode: bool = False,
    n_steps: int = 36,
    custom_samples: np.ndarray | None = None,
) -> dict[str, Any]:
    """Simulate or score a telemetry window for 'nominal', 'fault', or 'remediated' state."""
    candidates, selected = evaluate_digital_twin(scenario, offline_mode=offline_mode)

    if custom_samples is not None:
        arr = np.asarray(custom_samples, dtype=float)
        if arr.ndim != 2 or arr.shape[0] < 6 or arr.shape[1] < 2:
            raise ValueError("custom_samples must be a 2D numeric array with shape >= (6, 2).")
        calib_len = max(4, len(arr) // 3)
        detector = calibrate_detector(scenario, calibration_matrix=arr[:calib_len])
        samples = arr
    else:
        detector = calibrate_detector(scenario)
        rng = np.random.default_rng(int(scenario["seed"]) + 303)
        base_steps = n_steps if mode == "nominal" else min(22, max(1, n_steps - 14))
        stream_parts = [_sample_state_matrix(scenario["baseline"], base_steps, rng)]

        if mode == "fault":
            stream_parts.append(_sample_state_matrix(scenario["fault"], n_steps - base_steps, rng))
        elif mode == "remediated":
            fault_len = min(6, max(1, n_steps - base_steps - 1))
            stream_parts.append(_sample_state_matrix(scenario["fault"], fault_len, rng))
            rem_params = _build_remediated_params(scenario, selected.action_id)
            stream_parts.append(_sample_state_matrix(rem_params, n_steps - base_steps - fault_len, rng))

        samples = np.vstack(stream_parts)

    raw_dist, ewma_score, fast_cpu_ms = score_stream(samples, detector)
    return {
        "samples": samples,
        "raw_dist": raw_dist,
        "ewma_score": ewma_score,
        "threshold": detector.threshold,
        "fast_cpu_ms": fast_cpu_ms,
        "candidates": candidates,
        "selected": selected,
    }


def run_benchmark_episodes(
    scenario: dict[str, Any],
    offline_mode: bool = False,
    n_episodes: int = 200,
) -> dict[str, float]:
    """Compare unmitigated fault vs. twin-verified action across N seeded episodes."""
    rng = np.random.default_rng(int(scenario["seed"]) + 909)
    _, selected = evaluate_digital_twin(scenario, offline_mode=offline_mode)

    fault_draws = _sample_state_matrix(scenario["fault"], n_episodes, rng)
    rem_params = _build_remediated_params(scenario, selected.action_id)
    rem_draws = _sample_state_matrix(rem_params, n_episodes, rng)

    fault_p95_rtt = float(np.percentile(fault_draws[:, 0], 95))
    rem_p95_rtt = float(np.percentile(rem_draws[:, 0], 95))
    fault_p95_loss = float(np.percentile(fault_draws[:, 1], 95))
    rem_p95_loss = float(np.percentile(rem_draws[:, 1], 95))
    fault_mean_power = float(np.mean(fault_draws[:, 2]))
    rem_mean_power = float(np.mean(rem_draws[:, 2]))

    return {
        "n_episodes": float(n_episodes),
        "fault_p95_rtt_ms": fault_p95_rtt,
        "rem_p95_rtt_ms": rem_p95_rtt,
        "rtt_reduction_pct": float((fault_p95_rtt - rem_p95_rtt) / fault_p95_rtt * 100.0),
        "fault_p95_loss_pct": fault_p95_loss,
        "rem_p95_loss_pct": rem_p95_loss,
        "loss_reduction_pct": float((fault_p95_loss - rem_p95_loss) / fault_p95_loss * 100.0),
        "fault_mean_power_w": fault_mean_power,
        "rem_mean_power_w": rem_mean_power,
        "power_delta_pct": float((fault_mean_power - rem_mean_power) / fault_mean_power * 100.0),
    }
