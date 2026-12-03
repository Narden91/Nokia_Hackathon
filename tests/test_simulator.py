"""Focused math and safety-bound tests for the two-timescale simulator."""

from __future__ import annotations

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

SCENARIO_IDS = ("twinguard", "edgepulse", "intentnet", "ecowave", "photon_nordic")


@pytest.mark.parametrize("scenario_id", SCENARIO_IDS)
def test_mahalanobis_detector_separates_nominal_and_fault(scenario_id: str) -> None:
    scenario = load_config()["scenarios"][scenario_id]
    nom = simulate_window(scenario, mode="nominal", n_steps=36)
    flt = simulate_window(scenario, mode="fault", n_steps=36)

    assert float(np.max(nom["ewma_score"])) < nom["threshold"] * 1.15
    assert float(flt["ewma_score"][-1]) > flt["threshold"]

    # Boundary input: constant calibration column must not produce NaN or singular matrix failure.
    const_calib = np.ones((20, 4), dtype=float)
    det_const = calibrate_detector(scenario, calibration_matrix=const_calib)
    _, ewma_const, _ = score_stream(const_calib, det_const)
    assert np.all(np.isfinite(ewma_const))
    assert float(np.max(ewma_const)) == pytest.approx(0.0, abs=1e-9)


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

    # Boundary input: severing upstream backhaul must restrict selection to local SRAM fallback.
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
