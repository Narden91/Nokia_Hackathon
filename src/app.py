"""LaminarFlow control and optimization cockpit for Team Initial C."""

from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path
import sys
from typing import Any

import plotly.graph_objects as go
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.simulator import load_config  # noqa: E402
from src.solvers import load_csv_bytes, run_archetype  # noqa: E402

st.set_page_config(
    page_title="LaminarFlow — Team Initial C",
    layout="wide",
)


@st.cache_data(max_entries=4)
def get_cached_config() -> dict[str, Any]:
    return load_config()


@st.cache_data(max_entries=8)
def parse_uploaded_csv(raw_bytes: bytes):
    return load_csv_bytes(raw_bytes)


def build_plotly_figure(spec: dict[str, Any], accent: str = "#005D7B") -> go.Figure:
    fig = go.Figure()
    kind = spec["kind"]

    if kind == "line":
        fig.add_trace(
            go.Scatter(
                x=spec["x"],
                y=spec["y"],
                mode="lines+markers",
                line={"color": accent, "width": 2.5},
                name=spec["y_label"],
            )
        )
    elif kind == "bar":
        fig.add_trace(
            go.Bar(
                x=spec["x"],
                y=spec["y"],
                marker_color=accent,
                name=spec["y_label"],
            )
        )
    elif kind == "scatter2d":
        for grp in spec["groups"]:
            fig.add_trace(
                go.Scatter(
                    x=grp["x"],
                    y=grp["y"],
                    mode="markers",
                    name=grp["name"],
                    marker={
                        "color": grp["color"],
                        "size": grp["size"],
                        "symbol": grp["symbol"],
                    },
                )
            )

    if "threshold" in spec:
        fig.add_hline(
            y=spec["threshold"],
            line_dash="dash",
            line_color="#C62828",
            annotation_text=spec.get("threshold_label", ""),
        )
    if "vline" in spec:
        fig.add_vline(
            x=spec["vline"],
            line_dash="dash",
            line_color="#146C43",
            annotation_text=spec.get("vline_label", ""),
        )

    fig.update_layout(
        title=spec["title"],
        xaxis_title=spec["x_label"],
        yaxis_title=spec["y_label"],
        height=295,
        margin={"l": 20, "r": 20, "t": 42, "b": 25},
        template="plotly_white",
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.01, "x": 0.0},
    )
    return fig


cfg = get_cached_config()
scenarios_cfg = cfg["scenarios"]
team_info = cfg["team"]
chosen_id = "dc_routing"

if "sim_mode" not in st.session_state:
    st.session_state.sim_mode = "nominal"
if "action_log" not in st.session_state:
    st.session_state.action_log = []

uploaded_df = None

with st.sidebar:
    st.markdown("### Team Initial C — LaminarFlow")
    st.caption(
        f"{', '.join(team_info['members'])}\n\n"
        f"{team_info['affiliation']} · {team_info['date']}"
    )
    st.divider()

    offline_mode = st.toggle(
        "Simulate backhaul / cloud cut (offline mode)",
        value=False,
        help="Disconnects upstream controllers so only local edge fallback policies can execute.",
    )

    uploaded_file = st.file_uploader(
        "Optional topology CSV (.csv)",
        type=["csv"],
        help="Upload a custom topology CSV (source, target, capacity_gbps, latency_ms) to override the built-in seeded graph.",
    )
    if uploaded_file is not None:
        uploaded_df = parse_uploaded_csv(uploaded_file.getvalue())
        st.caption(f"Loaded `{uploaded_file.name}` ({len(uploaded_df)} rows, {uploaded_df.shape[1]} cols)")

# Pre-evaluate LaminarFlow once before action buttons so button states and logs stay consistent
preview_run = run_archetype(
    archetype_id=chosen_id,
    scenarios_cfg=scenarios_cfg,
    mode=st.session_state.sim_mode,
    offline_mode=offline_mode,
    uploaded_df=uploaded_df,
)

btn_c1, btn_c2, btn_c3 = st.columns([2.2, 2.2, 1.4])
state_changed = False

with btn_c1:
    if st.button(f"1. {preview_run.event_button_label}", key="btn_inject", width="stretch"):
        st.session_state.sim_mode = "fault"
        state_changed = True
        ts = datetime.now().strftime("%H:%M:%S")
        st.session_state.action_log.append(
            f"[{ts}] EVENT ({chosen_id}): {preview_run.event_description}"
        )
with btn_c2:
    approve_disabled = st.session_state.sim_mode != "fault"
    if st.button(
        "2. Approve & Apply Verified Fix",
        key="btn_approve",
        type="primary",
        disabled=approve_disabled,
        width="stretch",
    ):
        sel = preview_run.selected
        st.session_state.sim_mode = "remediated"
        state_changed = True
        ts = datetime.now().strftime("%H:%M:%S")
        metrics_inline = ", ".join(f"{k}={v}" for k, v in sel.metrics.items())
        st.session_state.action_log.append(
            f"[{ts}] APPLIED ({sel.action_id}): {metrics_inline}, Offline={offline_mode}"
        )
with btn_c3:
    if st.button("Reset Baseline", key="btn_reset", width="stretch"):
        st.session_state.sim_mode = "nominal"
        state_changed = True

run = (
    run_archetype(
        archetype_id=chosen_id,
        scenarios_cfg=scenarios_cfg,
        mode=st.session_state.sim_mode,
        offline_mode=offline_mode,
        uploaded_df=uploaded_df,
    )
    if state_changed
    else preview_run
)

with st.sidebar:
    st.divider()
    st.markdown(f"**Nokia Stack:** {run.nokia_pillar}")
    st.markdown(f"**Interfaces:** `{run.interface_spec}`")
    st.markdown(f"**Target Node:** {run.node_label}")

    if st.button("Save Reproducible Run JSON", key="btn_save", width="stretch"):
        out_dir = ROOT_DIR / "outputs"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / f"latest_run_{chosen_id}.json"
        out_file.write_text(
            json.dumps(
                {
                    "archetype_id": chosen_id,
                    "seed": run.seed,
                    "mode": st.session_state.sim_mode,
                    "offline_mode": offline_mode,
                    "selected_action_id": run.selected.action_id,
                    "selected_payload": run.selected.payload_preview,
                    "benchmark_metrics": run.benchmark_metrics,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        st.success(f"Saved {out_file.name}")

st.markdown(f"## {run.name}")
st.markdown(
    f"**Node:** `{run.node_label}` &nbsp;|&nbsp; "
    f"**Control Plane:** `{run.interface_spec}` &nbsp;|&nbsp; "
    f"**Backhaul State:** {'`OFFLINE — Local Survivability Policy`' if offline_mode else '`ONLINE — Full Controller + Safety Verifier`'}"
)

metric_cols = st.columns(5)
for col, kpi in zip(metric_cols[:4], run.kpis):
    with col:
        with st.container(border=True):
            st.metric(kpi.label, kpi.value, delta=kpi.delta, delta_color=kpi.delta_color)
with metric_cols[4]:
    with st.container(border=True):
        st.metric(
            "Fast-Loop CPU Time",
            f"{run.fast_cpu_ms:.2f} ms",
            delta="Zero LLM in fast path",
            delta_color="off",
        )

ch_left, ch_right = st.columns(2)
with ch_left:
    st.plotly_chart(build_plotly_figure(run.left_chart, accent="#005D7B"), width="stretch")
with ch_right:
    st.plotly_chart(build_plotly_figure(run.right_chart, accent="#077E9E"), width="stretch")

diag_col, twin_col = st.columns([1.05, 1.35])

with diag_col:
    st.markdown("### Fast-Loop State & Typed Control Payload")
    if st.session_state.sim_mode == "nominal":
        st.info(f"System Nominal: {run.status_note}")
    elif st.session_state.sim_mode == "fault":
        st.error(f"Event Flagged: {run.event_description}")
        metrics_preview = " · ".join(f"**{k}:** `{v}`" for k, v in run.selected.metrics.items())
        st.markdown(f"**Selected Safe Candidate:** `{run.selected.label}`  \n{metrics_preview}")
    else:
        st.success(f"Verified Fix Active: `{run.selected.label}` restored operational bounds.")

    st.caption("Typed Interface Payload (No raw unstructured CLI commands):")
    st.code(json.dumps(run.selected.payload_preview, indent=2), language="json")

with twin_col:
    st.markdown("### Counterfactual Safety Verifier")
    rows = []
    for cand in run.candidates:
        verdict = (
            "SELECTED (SAFE)"
            if cand.action_id == run.selected.action_id
            else ("SAFE BACKUP" if cand.passed else f"BLOCKED: {'; '.join(cand.rejection_reasons)}")
        )
        row_dict: dict[str, str] = {"Candidate Action": cand.label}
        row_dict.update(cand.metrics)
        row_dict["Verifier Verdict"] = verdict
        rows.append(row_dict)
    st.table(rows)

st.markdown("### Reproducible Live Demo Summary")
s_cols = st.columns(len(run.summary_cards))
for s_col, (hdr, val) in zip(s_cols, run.summary_cards):
    s_col.info(f"**{hdr}:** {val}")

if run.detail_rows:
    with st.expander(run.detail_title, expanded=False):
        st.table(run.detail_rows)

with st.expander("Timestamped Operator Action Log (EU AI Act Traceability)", expanded=False):
    if not st.session_state.action_log:
        st.caption("No events triggered in this session yet.")
    else:
        for entry in reversed(st.session_state.action_log):
            st.code(entry, language="text")
