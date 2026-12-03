# 03 — Four-Minute Pitch Script, Pre-Pitch Check & Judge Q&A

**Team Initial C:** Emanuele Nardone · Chivintar Amenty · Nikita Solonovich  
**Target Pitch Length:** `3 min 50 sec` (`230 seconds`), leaving full time for judge Q&A.  
**Slide File:** `docs/presentation/Nokia_Pitch_Template_2026.pptx` (built on UEF Slide Masters).

---

## 1. Timed Slide-by-Slide Script (3-Speaker Split)

### Slide 1 — Title & Hook (`0:00–0:20`, 20 s — Nikita)
- **Visual:** UEF title slide with `NOKIA AI CHALLENGE 2026` badge, project name, Team Initial C, and core thesis question.
- **Spoken:** *"When a mission-critical 5G link degrades—whether for factory robots, campus operations, or rural infrastructure—cloud AI is 100 milliseconds too slow, while blind automation risks breaking neighbor cells. Good afternoon, we are Team Initial C from UEF Joensuu, and we built **[Project Name]**: a two-timescale edge control loop that detects faults in milliseconds and verifies every fix inside a digital twin before touching live radios."*

### Slide 2 — The Problem & Why Cloud-Only AI Fails (`0:20–0:55`, 35 s — Nikita)
- **Visual:** Declarative title + 3 comparison cards (`Static Rules`, `Central Cloud LLM`, `Unchecked Automation`).
- **Spoken:** *"Operators today face three hard physical limits. First, static threshold alarms fire too late or flood teams with false positives during normal traffic bursts. Second, shipping high-rate radio or video streams to a distant cloud adds 80 to 150 milliseconds of round-trip delay and wastes backhaul capacity. Third, letting an unverified AI model push raw parameter edits directly to a base station risks cascading outages."*

### Slide 3 — Our Solution: Two-Timescale Verified Autonomy (`0:55–1:30`, 35 s — Emanuele)
- **Visual:** Two-speed split (`Fast Edge Loop < 20 ms` + `Slow Digital-Twin Loop ~2 s`) + 1 rejected vs. 1 approved candidate card.
- **Spoken:** *"We solve the speed-versus-safety conflict by splitting timescales, matching Nokia's AgenticOps and AI-RAN design. On the fast path, a lightweight Mahalanobis detector runs locally in milliseconds with zero LLM overhead. On the supervisory path, our planner tests multiple candidate actions inside a parametric digital twin—automatically blocking unsafe power boosts that hurt neighbor cells and surfacing only verified fixes."*

### Slide 4 — System Architecture & Why the Network Matters (`1:30–2:15`, 45 s — Emanuele)
- **Visual:** Four-box horizontal control sequence with exact telecom interfaces (`E2SM-KPM` / `O1` / `CAMARA v1 + MCP`) and bottom takeaway.
- **Spoken:** *"Slide 4 shows why this belongs inside Nokia's network stack rather than an external web app. Stage 1 reads live radio and transport counters—over O-RAN E2 and O1 internally, or CAMARA v1 APIs via Nokia Network as Code for external applications. Stage 2 scores drift locally at the AI-RAN edge. Stage 3 runs 200 Monte Carlo rollouts in our digital twin against hard latency, loss, and neighbor-interference bounds. Stage 4 executes only bounded, logged parameters—dropping cleanly to a local deterministic rule if upstream connectivity fails."*

### Slide 5 — Live Prototype Demo (`2:15–3:15`, 60 s — Chivintar)
- **Visual:** Live switch to `streamlit run src/app.py` (with high-DPI screenshot + 30-s MP4 embedded/ready as instant fallback).
- **Spoken:**
  1. *"Here is our live cockpit running on Joensuu node F101. Baseline P95 latency sits at 14 milliseconds."*
  2. *(Click **1. Trigger Network Event**)* *"We inject a sudden fault. Watch the Mahalanobis score cross the 99.5% chi-square threshold in under 5 milliseconds on local CPU."*
  3. *(Point to **Digital Twin Candidate Table**)* *"Notice what happens next: the twin tests three candidate fixes. It explicitly **blocks** an aggressive +6 dB power boost because our twin predicts a neighbor-cell interference breach, and selects the balanced tilt-and-slice action."*
  4. *(Click **2. Approve & Apply Verified Action**)* *"With one operator click—or bounded auto-apply—P95 latency recovers to baseline, every check writes to the action log, and toggling **Offline Backhaul Cut** confirms local deterministic survivability."*

### Slide 6 — Measured Simulation Impact & Safety Bounds (`3:15–3:40`, 25 s — Nikita)
- **Visual:** Verified before/after table from 200 seeded simulation episodes + Privacy & EU AI Act compliance box.
- **Spoken:** *"Across 200 seeded simulation runs, our verified policy cuts P95 fault latency by over 80 percent while blocking 100 percent of neighbor-violating actions—consuming under 15 watts of edge CPU budget and reading zero subscriber payload or IMSI data."*

### Slide 7 — Next Steps with Nokia (`3:40–3:55`, 15 s — Nikita)
- **Visual:** Turquoise UEF closing layout with 3 concrete pilot steps (`Week 2`, `Month 2`, `Month 6`).
- **Spoken:** *"Next, we can replay recorded 3GPP/O-RAN traces in a Nokia testbed within two weeks, package the fast detector as a containerized xApp or NaC MCP service in sixty days, and test on private wireless hardware. We are Team Initial C—thank you, and we welcome your toughest questions."*

---

## 2. Ten-Point Pre-Pitch Check (Run at 13:30 Sharp)

- [ ] **Number match:** Every latency, packet-loss, and power number on Slides 3, 5, and 6 matches `src/app.py` output exactly.
- [ ] **Arithmetic check:** Percentage reductions follow $(v_{\text{before}} - v_{\text{after}}) / v_{\text{before}} \times 100\%$ with right sign and units.
- [ ] **Interface check:** `E2`/`A1`/`O1` (internal RAN/SMO) are not confused with `CAMARA v1` (external Network as Code).
- [ ] **Rejected candidate visible:** Demo clearly shows at least one unsafe candidate *blocked* by the Digital Twin.
- [ ] **Offline toggle tested:** App runs with Wi-Fi turned off (`Offline Mode = ON`) with zero external API timeouts.
- [ ] **Backup MP4 recorded:** `docs/presentation/demo_backup.mp4` (30 s, `1920x1080`) opens in one click.
- [ ] **Font & slide check:** Open `Nokia_Pitch_Template_2026.pptx` full-screen (`F5`) and verify zero clipped lines on Slides 1–10.
- [ ] **Timer check:** Full spoken run finishes between `3:45` and `4:00`.
- [ ] **Speaker handoff:** Each speaker transition (`Nikita -> Emanuele -> Chivintar -> Nikita`) takes `< 2 seconds`.
- [ ] **Appendix ready:** Slides 8, 9, and 10 sit right after Slide 7 for instant jump during Q&A.

---

## 3. Top 10 Hostile Judge Questions & Defensible Answers

### Q1 (To Emanuele): *"Why can't this just run in AWS or Azure instead of Nokia's edge?"*
**Answer:** *"Two hard constraints stop cloud-only execution: control-loop delay and backhaul economics. Round-trip transport to a regional cloud adds 40 to 150 ms, which misses the 10-to-50 ms window needed for Near-RT RAN control or robotic safety braking. In addition, Nokia exposes baseband and slice hooks—via O-RAN E2 internally and Network as Code CAMARA v1 externally—that a standalone cloud web app cannot actuate."* *(Jump to Slide 8 if needed.)*

### Q2 (To Emanuele): *"How do you stop an LLM from hallucinating dangerous commands onto live base stations?"*
**Answer:** *"Three structural barriers: first, no LLM ever touches the sub-50 ms fast loop or raw CLI commands. Second, our planner outputs only strongly-typed parameter tuples from a finite action set. Third, every candidate runs through our digital twin check—if P95 post-action latency, packet loss, or neighbor interference exceeds hard thresholds, the state machine blocks the action and keeps a conservative deterministic rule."* *(Jump to Slide 9 if needed.)*

### Q3 (To Emanuele): *"Are your Slide 6 numbers from real base stations or simulated data?"*
**Answer:** *"Simulated—and we state that explicitly. In a 4.5-hour sprint, we built a reproducible parametric simulator seeded across 500 episodes using standard 3GPP TR 38.901 log-normal shadowing, SINR-to-throughput link curves, and queueing delay formulas, while measuring real wall-clock execution time of our Python detector (`< 2 ms` per tick). Step one of our pilot plan is replaying historical Nokia O1/E2 PM logs against the exact same twin."*

### Q4 (To Chivintar): *"What happens if backhaul connectivity or venue Wi-Fi drops right in the middle of an incident?"*
**Answer:** *"Edge survivability is built into the loop. Because the Mahalanobis detector and conservative fallback table reside locally in edge memory with zero cloud dependency, severing upstream backhaul simply pauses slow-loop policy updates while local bounded control continues uninterrupted—we can toggle that live in the cockpit right now."*

### Q5 (To Nikita): *"How do you comply with GDPR, ePrivacy, and the EU AI Act?"*
**Answer:** *"On GDPR and ePrivacy: our fast loop reads cell-aggregate physical counters—PRB load, SINR, BLER, optical dBm, or anonymous RF Doppler variance—never user packet payloads, phone numbers, or IMSI identifiers. For camera-based Physical AI, video frames stay inside the local AI-RAN edge premise. On the EU AI Act (critical infrastructure annex): every twin simulation logs its confidence quantile, rejected alternatives, and human approval timestamp."*

### Q6 (To Emanuele): *"What is the actual ML/math under the hood—is this just an `if/else` rule or an API wrapper?"*
**Answer:** *"The fast detector computes regularized Mahalanobis distance with an EWMA filter calibrated to the analytical 99.5% chi-square quantile, catching correlated multi-KPI drift (for instance, simultaneous PRB rise and SINR drop) earlier than single-metric thresholds. The twin solves a chance-constrained selection problem over 200 Monte Carlo rollouts, minimizing a weighted latency-loss-power objective subject to 95th-percentile SLA bounds."*

### Q7 (To Emanuele): *"What is the compute and watt budget of your AI at the cell site?"*
**Answer:** *"Adding a 300-watt GPU just to save 200 watts of radio power would fail basic physics. Our fast detector uses matrix-vector operations in under 5 watts of existing CPU/RIC headroom (`< 2 ms` per step). Heavy graph or LLM reasoning runs only on confirmed events at the regional SMO, giving a strongly net-positive energy balance whenever secondary carriers enter micro-sleep."* *(Jump to Slide 10 if needed.)*

### Q8 (To Nikita): *"Who is the paying customer, and how does Nokia monetize this?"*
**Answer:** *"Primary buyer: industrial private-wireless operators—ports, mines, forestry terminals, smart campuses, and hospitals—where a 10-minute connectivity outage stops physical operations. Secondary buyer: Tier-1 mobile operators monetizing guaranteed SLA slices through Nokia's Network as Code marketplace via per-node software licensing plus per-session QoD API revenue."*

### Q9 (To Emanuele): *"How does this scale to 10,000 cells without creating a signaling storm?"*
**Answer:** *"The fast loop is strictly cell-local ($O(d^2)$ per cell with $d \le 6$ metrics), so 10,000 cells run 10,000 independent detectors with zero raw-telemetry backhaul flood. Only sparse event summaries (`< 1 KB` JSON) cross the O1/A1 interface when drift exceeds threshold, and neighbor coordination restricts coupling to immediate 1-hop adjacency in the cell topology graph."*

### Q10 (To Nikita): *"Why distinguish ZaiNar from ISAC—aren't both radio sensing?"*
**Answer:** *"No: ZaiNar on Cloud AI-RAN locates **connected devices** with sub-meter accuracy using multi-station RF phase timing without GPS or handset changes. ISAC uses OFDM reflections and micro-Doppler shifts to detect **unconnected passive objects**—like an unauthorized drone or a person entering a dark hazard zone without a phone. Knowing which one solves the customer's threat model avoids deploying the wrong radio stack."*
