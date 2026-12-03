"""Streamlit two-timescale network control cockpit for Team Initial C."""

from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path
import sys

import numpy as np
import plotly.graph_objects as go
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.simulator import load_config, run_benchmark_episodes, simulate_window  # noqa: E402

st.set_page_config(
    page_title="Team Initial C — Nokia Network Control Cockpit",
    layout="wide",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.4rem; padding-bottom: 1.5rem; }
    div[data-testid="stMetric"] {
        background-color: #F3F6F7;
        border-left: 4px solid #005D7B;
        padding: 10px 14px;
        border-radius: 4px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

cfg = load_config()
scenarios = cfg["scenarios"]
team_info = cfg["team"]

if "sim_mode" not in st.session_state:
    st.session_state.sim_mode = "nominal"
if "action_log" not in st.session_state:
    st.session_state.action_log = []
if "active_scenario" not in st.session_state:
    st.session_state.active_scenario = "twinguard"

with st.sidebar:
    st.markdown("### Team Initial C")
    st.caption(
        f"{', '.join(team_info['members'])}\n\n"
        f"{team_info['affiliation']} · {team_info['date']}"
    )
    st.divider()

    scenario_ids = list(scenarios.keys())
    chosen_id = st.selectbox(
        "Select Challenge Archetype",
        options=scenario_ids,
        format_func=lambda sid: scenarios[sid]["short_label"],
        index=scenario_ids.index(st.session_state.active_scenario),
    )
    if chosen_id != st.session_state.active_scenario:
        st.session_state.active_scenario = chosen_id
        st.session_state.sim_mode = "nominal"

    offline_mode = st.toggle(
        "Simulate Backhaul / Cloud Cut (Offline Mode)",
        value=False,
        help="Disconnects upstream SMO/Cloud links so only local SRAM fallback policies can run.",
    )

    st.divider()
    scenario = scenarios[chosen_id]
    st.markdown(f"**Nokia Stack:** {scenario['nokia_pillar']}")
    st.markdown(f"**Interfaces:** `{scenario['interface_spec']}`")
    st.markdown(f"**Target Node:** {scenario['node_label']}")

    if st.button("Save Reproducible Run JSON", key="btn_save"):
        out_dir = ROOT_DIR / "outputs"
        out_dir.mkdir(parents=True, exist_ok=True)
        bench_save = run_benchmark_episodes(scenario, offline_mode=offline_mode, n_episodes=200)
        out_file = out_dir / f"latest_run_{chosen_id}.json"
        out_file.write_text(
            json.dumps(
                {
                    "scenario_id": chosen_id,
                    "seed": scenario["seed"],
                    "offline_mode": offline_mode,
                    "sla_bounds": scenario["sla_bounds"],
                    "benchmark_200_episodes": bench_save,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        st.success(f"Saved {out_file.name}")

st.markdown(f"## {scenario['name']}")
st.markdown(
    f"**Node:** `{scenario['node_label']}` &nbsp;|&nbsp; "
    f"**Control Plane:** `{scenario['interface_spec']}` &nbsp;|&nbsp; "
    f"**Backhaul State:** {'`OFFLINE — Local SRAM Survivability`' if offline_mode else '`ONLINE — Full SMO + Digital Twin`'}"
)

btn_c1, btn_c2, btn_c3 = st.columns([2.2, 2.2, 1.4])
with btn_c1:
    if st.button(f"1. {scenario['event_button_label']}", key="btn_inject", width="stretch"):
        st.session_state.sim_mode = "fault"
        ts = datetime.now().strftime("%H:%M:%S")
        st.session_state.action_log.append(
            f"[{ts}] EVENT ({chosen_id}): {scenario['event_description']}"
        )
with btn_c2:
    approve_disabled = st.session_state.sim_mode != "fault"
    if st.button(
        "2. Approve & Apply Twin-Verified Fix",
        key="btn_approve",
        type="primary",
        disabled=approve_disabled,
        width="stretch",
    ):
        sim_preview = simulate_window(scenario, mode="fault", offline_mode=offline_mode)
        sel = sim_preview["selected"]
        st.session_state.sim_mode = "remediated"
        ts = datetime.now().strftime("%H:%M:%S")
        st.session_state.action_log.append(
            f"[{ts}] APPLIED ({sel.action_id}): P95 RTT={sel.p95_rtt_ms:.1f} ms, "
            f"P95 Loss={sel.p95_loss_pct:.2f}%, Offline={offline_mode}"
        )
with btn_c3:
    if st.button("Reset Baseline", key="btn_reset", width="stretch"):
        st.session_state.sim_mode = "nominal"

sim = simulate_window(scenario, mode=st.session_state.sim_mode, offline_mode=offline_mode)
samples = sim["samples"]
ewma_score = sim["ewma_score"]
threshold = sim["threshold"]
selected = sim["selected"]
bounds = scenario["sla_bounds"]

tail_slice = samples[-8:]
cur_p95_rtt = float(np.percentile(tail_slice[:, 0], 95))
cur_p95_loss = float(np.percentile(tail_slice[:, 1], 95))
cur_power = float(np.mean(tail_slice[:, 2]))
cur_aux = float(np.mean(tail_slice[:, 3]))

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric(
    "Window P95 RTT",
    f"{cur_p95_rtt:.1f} ms",
    delta=f"{cur_p95_rtt - scenario['baseline']['rtt_ms']:+.1f} ms vs base",
    delta_color="inverse",
)
k2.metric(
    "Window P95 Loss",
    f"{cur_p95_loss:.2f} %",
    delta=f"{cur_p95_loss - scenario['baseline']['loss_pct']:+.2f} % vs base",
    delta_color="inverse",
)
k3.metric(
    "Site Power Draw",
    f"{cur_power:.0f} W",
    delta=f"{cur_power - scenario['baseline']['power_w']:+.0f} W vs base",
    delta_color="inverse",
)
k4.metric(
    scenario["aux_label"],
    f"{cur_aux:.1f}",
    delta=f"{cur_aux - scenario['baseline']['aux_val']:+.1f} vs base",
)
k5.metric(
    "Fast-Loop CPU Time",
    f"{sim['fast_cpu_ms']:.2f} ms",
    delta="Zero LLM in fast path",
    delta_color="off",
)

ticks = list(range(1, len(samples) + 1))
ch_left, ch_right = st.columns(2)

with ch_left:
    fig_kpi = go.Figure()
    fig_kpi.add_trace(
        go.Scatter(
            x=ticks,
            y=samples[:, 0],
            mode="lines+markers",
            name="RTT Latency (ms)",
            line={"color": "#005D7B", "width": 2.5},
        )
    )
    fig_kpi.add_hline(
        y=bounds["max_p95_rtt_ms"],
        line_dash="dash",
        line_color="#C62828",
        annotation_text=f"SLA Ceiling ({bounds['max_p95_rtt_ms']:.0f} ms)",
    )
    fig_kpi.update_layout(
        title="Live Telemetry: Round-Trip Latency vs. SLA Ceiling",
        xaxis_title="Control Tick (100 ms / step)",
        yaxis_title="Latency (ms)",
        height=290,
        margin={"l": 20, "r": 20, "t": 40, "b": 25},
        template="plotly_white",
    )
    st.plotly_chart(fig_kpi, width="stretch")

with ch_right:
    fig_det = go.Figure()
    fig_det.add_trace(
        go.Scatter(
            x=ticks,
            y=ewma_score,
            mode="lines+markers",
            name="Mahalanobis EWMA s_t",
            line={"color": "#077E9E", "width": 2.5},
        )
    )
    fig_det.add_hline(
        y=threshold,
        line_dash="dash",
        line_color="#C62828",
        annotation_text=f"99.5% Chi-Square Threshold ({threshold:.2f})",
    )
    fig_det.update_layout(
        title="Fast-Loop Detector: Multivariate Mahalanobis Drift Score",
        xaxis_title="Control Tick (100 ms / step)",
        yaxis_title="EWMA Score s_t",
        height=290,
        margin={"l": 20, "r": 20, "t": 40, "b": 25},
        template="plotly_white",
    )
    st.plotly_chart(fig_det, width="stretch")

diag_col, twin_col = st.columns([1.05, 1.35])

with diag_col:
    st.markdown("### Fast-Loop State & Typed Control Payload")
    if st.session_state.sim_mode == "nominal":
        st.info("System Nominal: EWMA drift score stays below the 99.5% chi-square threshold.")
    elif st.session_state.sim_mode == "fault":
        st.error(f"Event Flagged: {scenario['event_description']}")
        st.markdown(
            f"**Selected Safe Candidate:** `{selected.label}`  \n"
            f"**Projected P95 RTT:** `{selected.p95_rtt_ms:.1f} ms` &nbsp;|&nbsp; "
            f"**Projected P95 Loss:** `{selected.p95_loss_pct:.2f}%`"
        )
    else:
        st.success(f"Verified Fix Active: `{selected.label}` restored SLA compliance.")

    st.caption("Typed Interface Payload (No raw unstructured CLI commands):")
    st.code(json.dumps(selected.payload_preview, indent=2), language="json")

with twin_col:
    st.markdown("### Digital Twin Counterfactual Check (M = 200 Rollouts)")
    rows = []
    for cand in sim["candidates"]:
        status_str = (
            "SELECTED (SAFE)"
            if cand.action_id == selected.action_id
            else ("SAFE BACKUP" if cand.passed else f"BLOCKED: {'; '.join(cand.rejection_reasons)}")
        )
        rows.append(
            {
                "Candidate Action": cand.label,
                "P95 RTT (ms)": f"{cand.p95_rtt_ms:.1f}",
                "P95 Loss (%)": f"{cand.p95_loss_pct:.2f}",
                "Power (W)": f"{cand.mean_power_w:.0f}",
                "Neighbor (dB)": f"{cand.neighbor_interference_db:.1f}",
                "Twin Verdict": status_str,
            }
        )
    st.table(rows)

bench = run_benchmark_episodes(scenario, offline_mode=offline_mode, n_episodes=200)
st.markdown("### Reproducible 200-Episode Simulation Summary (Slide 6 Numbers)")
b1, b2, b3 = st.columns(3)
b1.info(
    f"**P95 Latency Cut:** `{bench['fault_p95_rtt_ms']:.1f} ms` → "
    f"`{bench['rem_p95_rtt_ms']:.1f} ms` (**-{bench['rtt_reduction_pct']:.1f}%**)"
)
b2.info(
    f"**P95 Packet-Loss Cut:** `{bench['fault_p95_loss_pct']:.2f}%` → "
    f"`{bench['rem_p95_loss_pct']:.2f}%` (**-{bench['loss_reduction_pct']:.1f}%**)"
)
b3.info(
    f"**Mean Site Power Shift:** `{bench['fault_mean_power_w']:.0f} W` → "
    f"`{bench['rem_mean_power_w']:.0f} W` (**{-bench['power_delta_pct']:+.1f}%**)"
)

with st.expander("Timestamped Operator Action Log (EU AI Act Traceability)", expanded=False):
    if not st.session_state.action_log:
        st.caption("No events triggered in this session yet.")
    else:
        for entry in reversed(st.session_state.action_log):
            st.code(entry, language="text")
