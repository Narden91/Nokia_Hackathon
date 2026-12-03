---
name: nokia-prompt-router
description: >-
  Use this skill at hackathon kickoff or whenever the user shares a challenge prompt,
  brainstorms candidate ideas, or asks how to adapt Team Initial C's repo to a new topic.
  Maps any unknown problem across all 6 Nokia 2026 business units and 10 AI archetypes,
  designs the safety check, writes 3 mentor questions, and splits work for 3 teammates.
---

# Nokia Hackathon Prompt Router (Team Initial C)

Convert an unknown hackathon prompt into a locked technical plan in under 10 minutes.

## Step 1 — Load Local Context First

Read these two files before proposing an architecture:
1. [00_DECISION_MATRIX.md](../../../docs/knowledge/00_DECISION_MATRIX.md) — 10-archetype selector and 270-minute schedule.
2. [01_NOKIA_2026_STACK.md](../../../docs/knowledge/01_NOKIA_2026_STACK.md) — Verified 2026 Nokia products and interfaces.

If the prompt is **not** about mobile radio (RAN), also read:
3. [04_BROAD_PROBLEM_PLAYBOOK.md](../../../docs/knowledge/04_BROAD_PROBLEM_PLAYBOOK.md) — Non-RAN math and solver recipes.

## Step 2 — Classify Along Two Orthogonal Axes

State both classifications explicitly:
1. **Data / Task Modality:**
   - Streaming KPI / sensor time series (`twinguard`, `edgepulse`, `ecowave`, `photon_nordic`)
   - Network / routing / dependency graph (`Archetype 6: DC/Optical LP`)
   - Multi-station range / spatial / GNSS-jammed tracks (`Archetype 7: RF Trilateration`)
   - Flow / auth / fraud security events (`Archetype 8: Entropy + IsolationForest`)
   - Unstructured logs, tickets, or technical PDFs (`Archetype 9: Log Templates + Cited TF-IDF`)
   - Tabular CSV / equipment degradation (`Archetype 10: Cost-Calibrated HistGradientBoosting`)
   - Natural-language intent to network APIs (`intentnet: CAMARA v1 + MCP`)
2. **Matching Nokia 2026 Business Unit:**
   - **Autonomous Networks:** `SMO`, `MantaRay`, `Near-RT RIC`, `AgenticOps` (`O-RAN E2`, `A1`, `O1`)
   - **AI-RAN & Physical AI:** `anyRAN` + NVIDIA `ARC`
   - **Data Center & Optical:** `SR Linux` (`YANG`/`gNMI`), `Event-Driven Automation (EDA)`, `Infinera` 800G optics
   - **Defense & Critical Comms:** `Nokia Defense` + `NestAI` (`NestOS`), `Cognitive Edge Nodes`, `ZaiNar`, `ISAC`
   - **Cyber & Programmable APIs:** `NetGuard`, `Deepfield`, `Network as Code` (`CAMARA v1` + `MCP`)
   - **Industrial OT Edge:** `Nokia DAC`, `MX Industrial Edge (MXIE)` (`OPC-UA`, `MQTT`)

## Step 3 — Enforce the Four-Stage Winning Structure

Every proposed design must preserve four stages:
1. **Input Stream / Loader:** Real challenge dataset if supplied, or a seeded parametric generator (`np.random.default_rng`).
2. **Fast Core Solver (`< 50 ms` on CPU):** Classical math, graph optimization, or calibrated ML—never a bare cloud LLM prompt in a real-time loop.
3. **Deterministic Safety / Quality Check:** Digital twin rollout, capacity ceiling, YANG schema validator, subnet whitelist, or mandatory `[Source#Line]` citation threshold that **visibly blocks at least one bad candidate**.
4. **Offline Survivability:** Full demo continues with zero external network calls when `Offline Mode = ON`.

## Step 4 — Required Output Format

Return a compact 1-page action brief containing:
1. **Recommended Archetype + Simpler Backup Option** (with concrete pros/trade-offs).
2. **Exact Solver + Safety Check Equation** (using only installed packages; activate `rapid-solver-recipes` next).
3. **Three 10:25 AM Futura F101 Mentor Questions** customized to the prompt's Nokia business unit.
4. **Three-Person Sprint Split (10:30–13:15):**
   - **Emanuele Nardone:** Core solver math, safety check, `pytest` verification.
   - **Chivintar Amenty:** Streamlit interactive cockpit (`developing-with-streamlit`), charts, 13:40 MP4 backup.
   - **Nikita Solonovich:** Nokia stack mapping, `Nokia_Pitch_Template_2026.pptx` (`uef-pitch-sync`), ROI & Q&A cards.
