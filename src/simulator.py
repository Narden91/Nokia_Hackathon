"""Two-timescale network detector and digital twin evaluator for Team Initial C."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import time
from typing import Any

import numpy as np
from scipy.stats import chi2

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent / "configs" / "scenarios.json"
METRIC_DIM = 4
EWMA_ALPHA = 0.35
COV_RIDGE = 1e-4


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


def _sample_state_matrix(params: dict[str, float], n_samples: int, rng: np.random.Generator) -> np.ndarray:
    """Draw [rtt_ms, loss_pct, power_w, aux_val] samples with non-negative physical clipping."""
    rtt = np.clip(rng.normal(params["rtt_ms"], max(params["rtt_std"], 1e-6), size=n_samples), 0.5, None)
    loss = np.clip(rng.normal(params["loss_pct"], max(params["loss_std"], 1e-6), size=n_samples), 0.0, 100.0)
    power = np.clip(rng.normal(params["power_w"], max(params["power_std"], 1e-6), size=n_samples), 1.0, None)
    aux = rng.normal(params["aux_val"], max(params["aux_std"], 1e-6), size=n_samples)
    return np.column_stack([rtt, loss, power, aux])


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


def score_stream(samples: np.ndarray, detector: DetectorModel, ewma_alpha: float = EWMA_ALPHA) -> tuple[np.ndarray, np.ndarray, float]:
    """Compute per-tick Mahalanobis distance, EWMA score, and wall-clock execution time in ms."""
    t0 = time.perf_counter()
    diffs = samples - detector.mean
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
            reasons.append(f"P95 RTT {p95_rtt:.1f} ms > {bounds['max_p95_rtt_ms']:.1f} ms")
        if p95_loss > bounds["max_p95_loss_pct"]:
            reasons.append(f"P95 loss {p95_loss:.2f}% > {bounds['max_p95_loss_pct']:.2f}%")
        if mean_power > bounds["max_power_w"]:
            reasons.append(f"Power {mean_power:.0f} W > {bounds['max_power_w']:.0f} W")
        if neighbor_db > bounds["max_neighbor_interference_db"]:
            reasons.append(f"Neighbor dB {neighbor_db:.1f} > {bounds['max_neighbor_interference_db']:.1f}")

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
) -> dict[str, Any]:
    """Simulate a 36-step telemetry window for 'nominal', 'fault', or 'remediated' state."""
    detector = calibrate_detector(scenario)
    candidates, selected = evaluate_digital_twin(scenario, offline_mode=offline_mode)
    rng = np.random.default_rng(int(scenario["seed"]) + 303)

    base_steps = n_steps if mode == "nominal" else 22
    stream_parts = [_sample_state_matrix(scenario["baseline"], base_steps, rng)]

    if mode == "fault":
        stream_parts.append(_sample_state_matrix(scenario["fault"], n_steps - base_steps, rng))
    elif mode == "remediated":
        stream_parts.append(_sample_state_matrix(scenario["fault"], 6, rng))
        chosen_spec = next(c for c in scenario["candidates"] if c["action_id"] == selected.action_id)
        rem_params = {
            "rtt_ms": chosen_spec["post_rtt_ms"],
            "rtt_std": chosen_spec["post_rtt_std"],
            "loss_pct": chosen_spec["post_loss_pct"],
            "loss_std": chosen_spec["post_loss_std"],
            "power_w": chosen_spec["post_power_w"],
            "power_std": 8.0,
            "aux_val": chosen_spec["post_aux_val"],
            "aux_std": scenario["baseline"]["aux_std"],
        }
        stream_parts.append(_sample_state_matrix(rem_params, n_steps - base_steps - 6, rng))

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
    chosen_spec = next(c for c in scenario["candidates"] if c["action_id"] == selected.action_id)

    fault_draws = _sample_state_matrix(scenario["fault"], n_episodes, rng)
    rem_params = {
        "rtt_ms": chosen_spec["post_rtt_ms"],
        "rtt_std": chosen_spec["post_rtt_std"],
        "loss_pct": chosen_spec["post_loss_pct"],
        "loss_std": chosen_spec["post_loss_std"],
        "power_w": chosen_spec["post_power_w"],
        "power_std": 8.0,
        "aux_val": chosen_spec["post_aux_val"],
        "aux_std": scenario["baseline"]["aux_std"],
    }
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
