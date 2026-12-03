# Live Solver API & Custom Dataset Schemas (`src/solvers.py`)

All five non-RAN solvers are implemented and tested in [src/solvers.py](../../../../src/solvers.py) and return the shared `SolverRun` contract rendered by [src/app.py](../../../../src/app.py).

## 1. Shared Output Contract (`SolverRun`)

To add a custom 11th archetype or adapt an existing solver, return a `SolverRun` dataclass:
- `kpis`: 4 `KpiCard(label, value, delta, delta_color)` items (the 5th CPU-time card is added automatically).
- `left_chart` / `right_chart`: dictionary with `kind` in `("line", "bar", "scatter2d")`, `title`, `x_label`, `y_label`, data arrays, and optional `threshold` or `vline`.
- `candidates`: tuple of `CandidateCheck` items (at least one `passed=False` unsafe option and at least one `local_fallback=True` offline option).
- `summary_cards` & `benchmark_metrics`: exact numbers for Slide 6 and `outputs/latest_run_<id>.json`.

## 2. Archetype Function Map & Uploaded File Formats

| Archetype ID | Core Math Function in `src/solvers.py` | Optional Uploaded File Schema |
| :--- | :--- | :--- |
| `1–5` (`configs/scenarios.json`) | `simulate_window` + `evaluate_digital_twin` (`src/simulator.py`) | Any `.csv` with `>= 6` rows and `>= 2` numeric sensor columns (calibrates on initial slice) |
| `dc_routing` (Archetype 6) | `solve_min_congestion_routing(graph, source, target, demand_gbps, max_util_ceiling=0.80)` | `.csv` with columns `source,target,capacity_gbps,latency_ms` |
| `gnss_defense` (Archetype 7) | `localize_gnss_denied(anchors_xy, measured_ranges_m, range_sigma_m, reported_gnss_xy)` | `.csv` with columns `anchor_x,anchor_y,measured_range_m` |
| `cyber_ddos` (Archetype 8) | `shannon_entropy_norm(counts)` + `score_security_flows(train_x, live_x, seed)` | Any `.csv` with `>= 3` numeric flow-feature columns |
| `log_copilot` (Archetype 9) | `cluster_log_templates(lines)` + `trace_root_cause_node(dep_graph, alarmed)` + `retrieve_cited_spans(chunks, query)` | Raw `.log` / `.txt` alarm files or `.pdf` / `.md` technical manuals |
| `tabular_maint` (Archetype 10) | `evaluate_tabular_cost_model(df, target_col, group_col, cost_fn, cost_fp, seed)` | Any `.csv` with `>= 30` rows (select target, group column, and FN/FP Euro costs in sidebar) |
