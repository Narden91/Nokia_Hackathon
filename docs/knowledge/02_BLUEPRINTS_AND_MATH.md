# 02 — Unified Two-Timescale Architecture & Five Scenarios

All five scenarios share **one code structure** in `src/simulator.py` and `configs/scenarios.json`. At 10:10 AM, select the matching scenario, adjust three parameters in `configs/scenarios.json`, and your math, charts, twin check, and metrics stay consistent.

---

## 1. Shared Mathematical Core

```text
[ Telemetry / Sensor Stream x_t ]
          │
          ▼  (Fast Loop: < 10–50 ms, zero LLM, CPU/RIC)
[ Statistical Detector: Mahalanobis Score z_t + EWMA Filter ]
          │
          ├── Normal (z_t < τ) ──► Keep nominal / energy-saving state
          │
          ▼  Drift / Event (z_t ≥ τ)
[ Candidate Policy Generator (Deterministic Solver or MCP Tool Planner) ]
          │
          ▼  (Slow Loop: 0.5–5 s, SMO / MEC / NaC)
[ Digital Twin Counterfactual Rollout: N=200 Monte Carlo Draws ]
  Checks hard constraints:
    1. SLA Latency:   P95(L_post) ≤ L_max
    2. Packet Loss:   P95(PER_post) ≤ PER_max
    3. Neighbor/Power: Interference ΔI ≤ ΔI_max, Power P ≤ P_max
          │
          ├── Violates bound ──► Block action + keep deterministic safe fallback
          └── Passes bounds  ──► Operator 1-Click Sign-Off (or bounded auto-apply) ──► Action Log
```

### Fast Detector Equations (Implemented in `src/simulator.py`)
Given baseline mean $\mu \in \mathbb{R}^d$ and regularized covariance $\Sigma \in \mathbb{R}^{d \times d}$ estimated on nominal calibration ticks:
$$
d_M(x_t) = \sqrt{(x_t - \mu)^\top \Sigma^{-1} (x_t - \mu)}, \qquad s_t = \alpha \, d_M(x_t) + (1 - \alpha) s_{t-1}
$$
with smoothing weight $\alpha = 0.35$ and threshold $\tau$ set at the $99.5\%$ quantile of $\chi_d$ (`scipy.stats.chi2.ppf(0.995, df=d)`). False-alarm rate under Gaussian baseline is bounded at $0.5\%$ without hand-tuned magic numbers.

### Digital Twin Counterfactual Check
For each candidate action $u \in \mathcal{U}$, the twin simulates $M = 200$ post-action trajectories under parameter uncertainty $\epsilon_m \sim \mathcal{N}(0, \Sigma_{\text{env}})$ and accepts $u$ only if:
$$
\hat{Q}_{0.95}\!\left(L(u, \epsilon)\right) \le L_{\text{SLA}}, \qquad \hat{Q}_{0.95}\!\left(\text{PER}(u, \epsilon)\right) \le \text{PER}_{\text{SLA}}, \qquad C_{\text{neighbor}}(u) \le C_{\max}
$$
Among valid candidates $u \in \mathcal{U}_{\text{safe}}$, the solver selects $u^\star = \arg\min_{u \in \mathcal{U}_{\text{safe}}} J(u)$ where $J(u)$ weights normalized latency, packet loss, and power draw.

---

## 2. Scenario Specifications

### Scenario 1: `twinguard` — Self-Healing RAN SLA Assurance
- **Best for:** Network reliability, AIOps/AgenticOps, enterprise private 5G SLAs, NOC automation.
- **Physical Fault Modeled:** Co-channel interference + flash-crowd PRB surge on sector `JOE-F101` (`PRB` jumps from `48%` to `96%`, `SINR` drops from `18.5 dB` to `4.2 dB`, `RTT` rises from `13.5 ms` to `118 ms`).
- **Candidate Actions Tested in Twin:**
  1. `aggressive_power_boost` (`+6 dB` TX power) -> **Rejected by Twin** (causes `+4.8 dB` neighbor-cell interference violation on `JOE-CARELICUM`).
  2. `balanced_tilt_handover` (`-2.0°` electrical downtilt + `+3 dB` handover offset + `25%` URLLC PRB floor) -> **Accepted by Twin** (restores P95 RTT `< 18 ms`, zero neighbor breach).
  3. `conservative_rate_cap` (throttles best-effort video) -> Valid fallback, higher throughput penalty.
- **Why Judges Like Showing a Rejected Action:** Showing the Digital Twin *block* a naive power boost proves your safety check actually works.

### Scenario 2: `edgepulse` — AI-RAN Physical AI Workload Router
- **Best for:** Robotics, drones, campus/city computer vision, 5G/6G edge vs. cloud routing.
- **Physical Event Modeled:** Autonomous campus robot / inspection drone enters high-obstacle corridor while uplink `SINR` fluctuates (`8–20 dB`) and central cloud RTT spikes (`95–145 ms`). Safe braking at `2.0 m/s` requires perception-to-actuation RTT $\le 35\text{ ms}$.
- **Candidate Targets Tested in Twin:**
  1. `central_cloud` (Frankfurt hyperscaler: `118 ms` RTT, `22 Mbps` raw video uplink, fails braking deadline).
  2. `airan_edge` (Local Nokia AI-RAN ARC node: `16.5 ms` P95 RTT, `2.4 Mbps` compressed feature/metadata uplink, raw video stays on-site).
  3. `on_device_tiny` (Robot MCU fallback when RF `SINR < 3 dB`: `24 ms` RTT, lower recall, zero uplink).

### Scenario 3: `intentnet` — Natural-Language to CAMARA v1 + MCP Controller
- **Best for:** Developer platforms, emergency response, B2B programmable networks, anti-fraud/security.
- **Physical Event Modeled:** Emergency medical drone corridor or live broadcast requests guaranteed `25 Mbps` uplink and `< 20 ms` jitter across Joensuu while a spoofed GPS / swapped SIM client attempts unauthorized command injection.
- **Candidate Actions Tested in Twin:**
  1. `unverified_slice_grant` -> **Rejected by Security Check** (`POST /sim-swap/v1/check` flags SIM swap `4 hours` ago or `POST /location-verification/v1/verify` fails geofence).
  2. `verified_camara_qod` -> Verifies SIM integrity + geofence first, reserves `QOS_E` slice via `POST /quality-on-demand/v1/sessions` after twin confirms cell PRB headroom (`< 82%` post-allocation).

### Scenario 4: `ecowave` — ISAC Camera-Free Presence & Radio Micro-Sleep
- **Best for:** Green telecoms, energy/carbon reduction, privacy-preserving smart campuses/hospitals/eldercare.
- **Physical Event Modeled:** Evening transition in UEF Futura building (`21:00–06:00`). Active UE traffic drops near zero, leaving two secondary capacity carriers (`3.5 GHz` 64T64R PAs) burning `620 W` idle power, interrupted by an unannounced night security patrol / worker entry (carrying no active phone stream).
- **Candidate Actions Tested in Twin:**
  1. `blind_deep_sleep` (shuts secondary carriers for 5 min ignoring CSI) -> **Rejected by Twin** (`420 ms` wake delay drops initial emergency packets on human entry).
  2. `isac_guarded_carrier_sleep` -> Keeps `700/800 MHz` umbrella layer + periodic CSI Doppler sensing (`14 W` compute); sleeps secondary `3.5 GHz` PAs (`840 W -> 310 W`), waking in `12 ms` when CSI variance crosses $\tau$.

### Scenario 5: `photon_nordic` *(Joensuu Wildcard)* — Optical + RAN Fault Isolation & Rural Survivability
- **Best for:** Resilience, critical infrastructure, photonics/optical transport, forestry/rural North Karelia.
- **Physical Event Modeled:** Heavy wet-snow micro-bend / partial fiber cut on regional backhaul drops optical RX power from `-9.0 dBm` to `-23.5 dBm`, causing packet loss across three rural RAN cells serving autonomous forestry machinery.
- **Candidate Actions Tested in Twin:**
  1. `ran_only_retilt` (naive RAN agent misdiagnoses packet loss as radio interference and tilts antennas) -> **Rejected by Cross-Layer Graph Check** (radio `SINR` is healthy at `17.8 dB`; optical `O1` counter shows `OSNR` drop).
  2. `optical_reroute_and_sram_slice` -> Reroutes protection wavelength + switches disconnected cell into local SRAM survivability mode, reserving scarce backup microwave/NTN capacity (`15 Mbps`) strictly for machine safety telemetry (`RTT < 28 ms`).

---

## 3. Rapid Customization Steps Tomorrow (10:15 AM)

1. Open `configs/scenarios.json` and edit `display_name`, `location_label`, and baseline/fault numbers if the prompt gives specific numbers.
2. Run `pytest tests/test_simulator.py -q --tb=short -x` (takes `< 1.5 s`) to verify every safety inequality and metric still holds.
3. Launch `streamlit run src/app.py` and select your scenario in the sidebar (or lock `DEFAULT_SCENARIO` in `src/app.py` to hide other scenarios during the final pitch).
