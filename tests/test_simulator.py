"""Focused math, data-leakage, and safety-bound tests across all 10 archetypes."""

from __future__ import annotations

import networkx as nx
import numpy as np
import pytest

from src.simulator import (
    calibrate_detector,
    evaluate_digital_twin,
    load_config,
    run_benchmark_episodes,
    score_stream,
    simulate_window,
)
from src.solvers import (
    DEFAULT_SPEC_CHUNKS,
    cluster_log_templates,
    localize_gnss_denied,
    retrieve_cited_spans,
    run_non_ran_archetype,
    shannon_entropy_norm,
    solve_min_congestion_routing,
    trace_root_cause_node,
)

SCENARIO_IDS = ("twinguard", "edgepulse", "intentnet", "ecowave", "photon_nordic")
NON_RAN_IDS = ("dc_routing", "gnss_defense", "cyber_ddos", "log_copilot", "tabular_maint")


@pytest.mark.parametrize("scenario_id", SCENARIO_IDS)
def test_mahalanobis_detector_separates_nominal_and_fault(scenario_id: str) -> None:
    scenario = load_config()["scenarios"][scenario_id]
    nom = simulate_window(scenario, mode="nominal", n_steps=36)
    flt = simulate_window(scenario, mode="fault", n_steps=36)

    assert float(np.max(nom["ewma_score"])) < nom["threshold"] * 1.15
    assert float(flt["ewma_score"][-1]) > flt["threshold"]

    # Boundary input: constant calibration column and custom CSV matrix must stay finite.
    const_calib = np.ones((20, 4), dtype=float)
    det_const = calibrate_detector(scenario, calibration_matrix=const_calib)
    _, ewma_const, _ = score_stream(const_calib, det_const)
    assert np.all(np.isfinite(ewma_const))
    assert float(np.max(ewma_const)) == pytest.approx(0.0, abs=1e-9)

    custom_trace = np.vstack([np.ones((12, 4)), np.full((6, 4), 8.0)])
    custom_sim = simulate_window(scenario, mode="fault", custom_samples=custom_trace)
    assert custom_sim["ewma_score"][-1] > custom_sim["threshold"]


@pytest.mark.parametrize("scenario_id", SCENARIO_IDS)
def test_digital_twin_blocks_unsafe_and_selects_valid_candidate(scenario_id: str) -> None:
    scenario = load_config()["scenarios"][scenario_id]
    bounds = scenario["sla_bounds"]

    candidates, selected = evaluate_digital_twin(scenario, offline_mode=False)
    assert any(not c.passed for c in candidates)
    assert selected.passed
    assert selected.p95_rtt_ms <= bounds["max_p95_rtt_ms"]
    assert selected.p95_loss_pct <= bounds["max_p95_loss_pct"]
    assert selected.mean_power_w <= bounds["max_power_w"]
    assert selected.neighbor_interference_db <= bounds["max_neighbor_interference_db"]

    # Boundary input: severing upstream backhaul must restrict selection to local fallback.
    _, offline_selected = evaluate_digital_twin(scenario, offline_mode=True)
    assert offline_selected.passed
    assert offline_selected.local_fallback is True


@pytest.mark.parametrize("scenario_id", SCENARIO_IDS)
def test_benchmark_episodes_reproducibility_and_improvement(scenario_id: str) -> None:
    scenario = load_config()["scenarios"][scenario_id]
    run_a = run_benchmark_episodes(scenario, offline_mode=False, n_episodes=200)
    run_b = run_benchmark_episodes(scenario, offline_mode=False, n_episodes=200)

    assert run_a == run_b
    assert run_a["rem_p95_rtt_ms"] < run_a["fault_p95_rtt_ms"]
    assert run_a["rem_p95_loss_pct"] < run_a["fault_p95_loss_pct"]
    assert 0.0 < run_a["rtt_reduction_pct"] < 100.0


def test_non_ran_math_primitives_and_boundaries() -> None:
    # 1. Routing LP: splits demand across parallel paths below 80% ceiling
    g = nx.DiGraph()
    g.add_edge("S", "T", capacity_gbps=100.0, latency_ms=1.0)
    g.add_edge("S", "M", capacity_gbps=100.0, latency_ms=1.5)
    g.add_edge("M", "T", capacity_gbps=100.0, latency_ms=1.5)
    lp = solve_min_congestion_routing(g, "S", "T", demand_gbps=120.0, max_util_ceiling=0.80)
    assert lp["passes_ceiling"] is True
    assert lp["peak_load_ratio"] == pytest.approx(0.60, abs=1e-4)

    # 2. GNSS Huber trilateration: flags 400 m spoof and absorbs +70 m single-tower NLOS outlier
    anchors = np.array([[0.0, 0.0], [1000.0, 0.0], [1000.0, 1000.0], [0.0, 1000.0], [500.0, 1200.0]])
    true_xy = np.array([450.0, 520.0])
    ranges = np.linalg.norm(anchors - true_xy, axis=1)
    ranges[0] += 70.0
    loc = localize_gnss_denied(anchors, ranges, range_sigma_m=2.5, reported_gnss_xy=true_xy + np.array([300.0, -280.0]))
    assert loc["gnss_spoof_detected"] is True
    assert float(np.linalg.norm(loc["estimated_xy"] - true_xy)) < 6.0

    # 3. Entropy & span-cited retrieval boundary checks (single-bucket = 0.0; ungrounded query -> empty)
    assert shannon_entropy_norm(np.array([50, 50, 50, 50])) == pytest.approx(1.0, abs=1e-6)
    assert shannon_entropy_norm(np.array([200, 0, 0])) == 0.0
    assert len(cluster_log_templates(["ERR peer 10.0.0.1 code 0x1a", "ERR peer 10.0.0.2 code 0x2f"])) == 1
    dep = nx.DiGraph([("Opt", "Leaf"), ("Leaf", "DU")])
    assert trace_root_cause_node(dep, {"Leaf", "DU"}) == "Leaf"
    assert len(retrieve_cited_spans(DEFAULT_SPEC_CHUNKS, "optical rx power protection lambda-2")) >= 1
    assert retrieve_cited_spans(DEFAULT_SPEC_CHUNKS, "quantum submarine banana recipe", min_score=0.18) == []


@pytest.mark.parametrize("archetype_id", NON_RAN_IDS)
def test_non_ran_archetypes_safety_and_offline_fallback(archetype_id: str) -> None:
    online_run = run_non_ran_archetype(archetype_id, mode="fault", offline_mode=False)
    assert any(not c.passed for c in online_run.candidates)
    assert online_run.selected.passed is True

    offline_run = run_non_ran_archetype(archetype_id, mode="remediated", offline_mode=True)
    assert offline_run.selected.passed is True
    assert offline_run.selected.local_fallback is True
