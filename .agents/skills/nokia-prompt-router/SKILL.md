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

Read these three files before proposing an architecture:
1. [05_CHALLENGE_BRIEF_2026.md](../../../docs/knowledge/05_CHALLENGE_BRIEF_2026.md) — Official `04.12.2026` agenda (`10:00–12:30`), AI & Defense tracks, 5 Slide-12 deliverables, and 4-slide template.
2. [00_DECISION_MATRIX.md](../../../docs/knowledge/00_DECISION_MATRIX.md) — 10-archetype Track A/B selector and compressed `10:00–12:30` schedule.
3. [01_NOKIA_2026_STACK.md](../../../docs/knowledge/01_NOKIA_2026_STACK.md) — Verified 2026 Nokia products, Finland hubs (`Espoo/Oulu/Tampere`), and interfaces.

If the prompt is **not** about mobile radio (RAN), also read:
4. [04_BROAD_PROBLEM_PLAYBOOK.md](../../../docs/knowledge/04_BROAD_PROBLEM_PLAYBOOK.md) — Non-RAN math and solver recipes.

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
1. **Track + Recommended Archetype + Simpler Backup Option** (explicitly proving why AI/math beats static rules).
2. **Exact Solver + Safety Check Equation** (using only installed packages; activate `rapid-solver-recipes` next).
3. **Five Slide-12 Commercial Blocks:** `IDEA` (market need), `WHAT` (product), `HOW` (building blocks + Nokia Finland hub), `HOW MUCH` (market, price, costs), and `TO WHOM` (customers, channel, partners).
4. **Three `10:35` Mentor Questions** tailored to the chosen track and Nokia business unit.
5. **Three-Person Compressed Sprint Split (`10:30–12:25`, Lunch Included):**
   - **Emanuele Nardone:** Core solver tuning, static-baseline proof, `pytest` check (code stop at `11:35`).
   - **Chivintar Amenty:** Streamlit interactive cockpit (`developing-with-streamlit`), offline check, 30 s backup MP4.
   - **Nikita Solonovich:** Nokia 4-slide pitch (`Title` + `Project Slides 1–3`), unit economics (`HOW MUCH` / `TO WHOM`), Nokia Finland partners, and 3-min Q&A cards.
