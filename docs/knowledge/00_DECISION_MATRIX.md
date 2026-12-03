# 00 — Universal Prompt Router & Sprint Runbook (Team Initial C)

**Event:** Nokia Student Network Challenge 2026 — AI Track (UEF Joensuu, Futura F101)  
**Window:** 04/12/2026, 10:00–14:30 (270 minutes)  
**Team Initial C:** Emanuele Nardone · Chivintar Amenty · Nikita Solonovich  

---

## 1. Ten-Minute Universal Prompt Router (10:00–10:10)

Tomorrow's prompt can target **any** Nokia business unit or **any** AI modality (not only radio control). Match the prompt by **(1) Input Data Type** and **(2) Domain Clues** to pick your primary archetype in under 10 minutes.

| # | Prompt Clues / Problem Statement | Input Modality | Nokia 2026 Portfolio Anchor | Core Solver (`< 5 s` CPU) | Built Where |
| :- | :--- | :--- | :--- | :--- | :--- |
| **1** | Cell outage, SLA breach, NOC tickets, RAN congestion, self-healing | Streaming KPI time series | AgenticOps + SMO / Near-RT RIC (`E2`/`A1`) | Mahalanobis EWMA + Monte Carlo Digital Twin | `configs/scenarios.json` (`twinguard`) |
| **2** | Drones, AMRs, campus/stadium vision, split edge vs. cloud delay | Frame metadata + link telemetry | AI-RAN (`anyRAN` + NVIDIA ARC) + `MXIE` | Deadline-constrained router + Twin check | `configs/scenarios.json` (`edgepulse`) |
| **3** | Programmable 5G, developer APIs, VIP/emergency slice, banking security | Natural-language intent + JSON | Network as Code (`CAMARA v1` + `MCP`) | Typed tool planner + SIM/geofence guard | `configs/scenarios.json` (`intentnet`) |
| **4** | Green 5G/6G, kWh/CO2 cut, camera-free room/campus occupancy | RF CSI / Doppler + traffic load | 3GPP `ISAC` + Zero-Emission RAN sleep | Presence detector + carrier micro-sleep | `configs/scenarios.json` (`ecowave`) |
| **5** | Storm fiber cut, optical + wireless, forestry/rural survivability | Optical dBm + RAN SINR | Nokia Optical (`Infinera`) + RAN `O1`/`E2` | Cross-layer fault isolator + SRAM fallback | `configs/scenarios.json` (`photon_nordic`) |
| **6** | AI data center fabric, GPU cluster congestion, IP/optical routing | Network topology graph + flows | `SR Linux` (YANG/gNMI) + `EDA` + `Infinera` | `networkx` + `scipy.optimize.milp` rerouter | `04_BROAD_PROBLEM_PLAYBOOK.md` (§1) |
| **7** | GPS jamming/spoofing, border/defense comms, tactical drone tracking | Multi-tower TOA/RSSI + links | `Nokia Defense` + `NestAI` + `ZaiNar` + `CEN` | Huber-weighted `least_squares` trilateration | `04_BROAD_PROBLEM_PLAYBOOK.md` (§2) |
| **8** | DDoS, botnet traffic, signaling storm, API abuse, NIS2 security | Packet/flow summaries + auth logs | `NetGuard` + `Deepfield` + `CAMARA` Fraud | Shannon flow entropy + `IsolationForest` | `04_BROAD_PROBLEM_PLAYBOOK.md` (§3) |
| **9** | R&D log root-cause, CI/CD test triage, 3GPP/YANG doc assistant | Raw text logs, tickets, or PDFs | `EDA` GenAI / Assurance Center / R&D AI | Log template clustering + cited TF-IDF/BM25 | `04_BROAD_PROBLEM_PLAYBOOK.md` (§4) |
| **10** | Factory/mine/port predictive maintenance, churn, hardware failure CSV | Tabular CSV / sensor features | `Nokia DAC` + `MX Industrial Edge (MXIE)` | `HistGradientBoosting` + cost-matrix threshold | `04_BROAD_PROBLEM_PLAYBOOK.md` (§5) |

---

## 2. Architecture Pattern Across ALL Ten Archetypes

Even if the topic is cybersecurity, logs, optical routing, or factory maintenance, **keep the same winning four-stage structure**:

```text
[1. Real or Parametric Data Stream] ──► [2. Fast Classical ML / Math Solver (< 10 ms)]
                                                        │
[4. Interactive UI + Action Log]    ◄── [3. Counterfactual Safety / Cost Check + Human Sign-Off]
```

Why this structure wins regardless of topic:
1. **Beats pure LLM wrappers:** Judges see real mathematical signal processing, optimization, or calibrated ML (`scipy`, `sklearn`, `networkx`).
2. **Prevents unsafe actions:** A deterministic check (Digital Twin, YANG validator, capacity constraint, or citation verifier) blocks bad outputs before execution.
3. **Runs 100% offline:** Zero external cloud dependency if venue Wi-Fi stalls at 14:00.

---

## 3. Control-Plane & Protocol Cheat Table (All Nokia Domains)

| Nokia Domain | Real Protocol / Interface | Timescale | Data Carried | Safe Action Format |
| :--- | :--- | :--- | :--- | :--- |
| **AI-RAN / PHY** | Internal L1 / `eCPRI` | `< 1–10 ms` | IQ symbols, CSI matrices, micro-Doppler | Beam weights, symbol muting |
| **Near-RT RAN** | O-RAN `E2` (`E2SM-KPM`, `E2SM-RC`) | `10 ms – 1 s` | Cell PRB, SINR, BLER, queue delay | Handover offset, slice PRB floor |
| **SMO / Cross-Domain** | O-RAN `O1` & `A1` | `1 s – 5 min` | Topology alarms, optical dBm, 15-min PM | `A1` policy JSON, electrical tilt |
| **Data Center / IP** | `gNMI` / `gRPC` + `YANG` (`SR Linux`) | `100 ms – 10 s` | Queue ECN/PFC drops, BGP state, transceiver temp | Transactionally validated YANG patch (`EDA`) |
| **Developer / Enterprise** | `CAMARA v1` HTTP + `MCP` above `NEF` | `100 ms – 5 s` | Reachability, verified location, SIM-swap flag | `QoD` session, geofence webhook |
| **Industrial OT Edge** | `OPC-UA` / `MQTT` on `MXIE` | `5 ms – 1 s` | Motor vibration, PLC state, local camera boxes | PLC speed cap, maintenance ticket |

---

## 4. Three-Person Sprint Schedule (270 Minutes)

| Time | Duration | Emanuele Nardone (Math, Solver & Architecture) | Chivintar Amenty (Streamlit Cockpit & Media) | Nikita Solonovich (Nokia Fit, Slides & Q&A) |
| :--- | :--- | :--- | :--- | :--- |
| **10:00–10:15** | 15 min | Run `/nokia-prompt-router`; pick Archetype `1–10`; lock objective & constraints. | Boot `streamlit run src/app.py`; adapt layout to chosen modality. | Map prompt terms to Nokia portfolio (`01_NOKIA_2026_STACK.md`) & rubric. |
| **10:15–10:35** | 20 min | Sketch 4-box diagram; ask Nokia mentors the 3 diagnostic questions below. | Wire interactive trigger, baseline vs. solver comparison, and offline switch. | Record mentor phrases verbatim; draft Slide 2 (Problem) & Slide 4 (Why Nokia). |
| **10:35–12:15** | 100 min | Implement solver (`src/simulator.py` or `/rapid-solver-recipes`); run `pytest`. | Build live charts, blocked-vs-approved candidate table, and JSON export. | Edit `Nokia_Pitch_Template_2026.pptx` Slides 1–7; prepare ROI/cost math. |
| **12:15–12:35** | 20 min | Run 60-second demo + Slide 4 past Nokia mentor (#2); fix flagged weak spots. | Capture high-DPI UI screenshots for Slide 5. | Draft prompt-specific Q&A answers using mentor pushback. |
| **12:35–13:15** | 40 min | **Stop code edits at 13:15.** Turn off Wi-Fi briefly to confirm offline run. | Run `/uef-pitch-sync` to update Slide 5/6 visuals; check `1920x1080` scaling. | Verify 100% number match across UI, JSON output, Slide 3, and Slide 6. |
| **13:15–13:55** | 40 min | Timed full rehearsals #1 and #2 (target `3m 50s`). | **13:40:** Record 30-second MP4 screen capture of full demo loop. | Timed rehearsal #3 + 90-second hostile Q&A drill. |
| **14:00–14:30** | 30 min | Present solver & safety check; answer ML, math, and protocol questions. | Drive live demo; switch to MP4 in `< 3 s` if projector or port stalls. | Deliver hook, impact, and close; answer buyer, regulatory, and product questions. |

---

## 5. Topic-Agnostic Mentor Questions (Futura F101)

### 10:25 AM Check #1 (Works for ANY Prompt)
1. ** Nokia Stack Placement:** *"For this problem, where would Nokia deploy the decision loop in production—inside RAN/SMO, on MX Industrial Edge, inside Event-Driven Automation, or above Network as Code?"*
2. **Hidden Operational Constraint:** *"What practical failure mode breaks naive AI prototypes on this topic—false-alarm fatigue, latency jitter, missing labels, or unsafe actuation?"*
3. **Success Metric:** *"Which single engineering metric matters most to Nokia customers here: P95 latency, false-positive rate, power saved, or mean time to isolate faults?"*

### 12:15 PM Check #2 (60-Second Stress Test)
1. Show Slide 4 and run one live trigger-to-resolution cycle in `src/app.py`.
2. Ask: *"If you sat on the 14:00 jury, what is the sharpest technical objection you would raise against this design?"*
