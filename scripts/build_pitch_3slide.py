"""Build the 3-slide Nokia Student Network Challenge pitch template.

The slide questions come from pages 14-16 of docs/4_12_2026_Challenge.pdf.
Design and helpers come from build_pitch_deck.py, so both decks share the UEF masters.
"""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import sys

from pptx import Presentation

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_pitch_deck import (  # noqa: E402
    C_ALERT,
    C_ALERT_BG,
    C_CARD,
    C_MUTED,
    C_OK,
    C_OK_BG,
    C_UEF_DEEP,
    OUTPUT_PPTX as SOURCE_PPTX,
    ROOT_DIR,
    add_card,
    add_content_chrome,
    clear_all_slides,
    set_speaker_notes,
)
from src.simulator import load_config, run_benchmark_episodes  # noqa: E402

OUTPUT_3SLIDE = ROOT_DIR / "docs" / "presentation" / "Nokia_Pitch_3Slide_2026.pptx"

# Card geometry copied from slide 2 of the 10-slide deck.
CARD_X = (1.65, 5.32, 8.99)
CARD_Y, CARD_W, CARD_H = 2.68, 3.36, 2.88


def build(scenario_id: str = "twinguard") -> Path:
    cfg = load_config()
    team = cfg["team"]
    # Slide numbers must equal code output, so the benchmark runs here (seeded in the config).
    bench = run_benchmark_episodes(cfg["scenarios"][scenario_id], offline_mode=False, n_episodes=200)

    date_str = team["date"]
    footer_str = f"Team {team['name']} · UEF Joensuu"
    members = ", ".join(team["members"])

    prs = Presentation(str(SOURCE_PPTX))
    notes_proto = deepcopy(prs.slides[0].notes_slide.notes_placeholder._element)
    clear_all_slides(prs)

    def cards(slide, specs):
        for x, (head, body, foot, bg, accent) in zip(CARD_X, specs):
            add_card(slide, x, CARD_Y, CARD_W, CARD_H, head, body, foot, bg_color=bg, accent_color=accent)

    # Slide 1 = PDF page 14.
    s1 = add_content_chrome(
        prs, 1,
        title="Cloud delay and unchecked automation trap live radio operations",
        section="1 · How did we come to this idea – what problem is there to be solved?",
        lead="Mission-critical 5G links fail when control arrives 100 ms late or breaks neighbor cells.",
        takeaway="Live radio control needs millisecond local detection and pre-verified execution.",
        date_str=date_str, footer_str=footer_str,
        source_note=f"Team {team['name']}: {members} · {team['affiliation']}",
    )
    cards(s1, [
        ("Static threshold alarms",
         "Single-counter rules miss correlated SINR + PRB drift and flood NOC teams with false alerts.",
         "15–40 min manual NOC triage", C_CARD, C_MUTED),
        ("Central cloud AI",
         "Backhauling dense telemetry adds 80–150 ms RTT and saturates regional transport links.",
         "Misses < 50 ms edge window", C_ALERT_BG, C_ALERT),
        ("Unchecked AI actuation",
         "A generative model that pushes raw power or tilt edits to live radios risks cascading drops.",
         "Unsafe for critical RAN", C_ALERT_BG, C_ALERT),
    ])
    set_speaker_notes(s1, "[0:00-1:30] Who we are, where the idea came from, and the three limits operators hit today.", notes_proto)

    # Slide 2 = PDF page 15.
    s2 = add_content_chrome(
        prs, 2,
        title="TwinGuard detects drift at the edge and tests every fix in a digital twin",
        section="2 · What is our idea about – who are our customers and how will they pay us?",
        lead="Edge detection in < 2 ms; a 200-rollout twin blocks unsafe fixes before they go live.",
        takeaway=(f"In 200 seeded episodes the verified fix cut P95 RTT from {bench['fault_p95_rtt_ms']:.1f} ms "
                  f"to {bench['rem_p95_rtt_ms']:.1f} ms (-{bench['rtt_reduction_pct']:.1f}%)."),
        date_str=date_str, footer_str=footer_str,
    )
    cards(s2, [
        ("What it is",
         "Mahalanobis + EWMA detector on cell counters, plus Monte Carlo twin checks of each candidate action.",
         "Zero LLM calls in the fast path", C_OK_BG, C_OK),
        ("Who our customers are",
         "Mobile operators' NOC teams and owners of private 5G sites: campuses, ports, forestry.",
         "Users: NOC engineers", C_CARD, C_UEF_DEEP),
        ("How they pay us",
         "FILL: pricing model (per site, per cell or per month), price, and our cost to serve one site.",
         "FILL: market size", C_CARD, C_MUTED),
    ])
    set_speaker_notes(s2, "[1:30-3:00] Explain the product, the buyer, the user, and the revenue model. Demo if time allows.", notes_proto)

    # Slide 3 = PDF page 16.
    s3 = add_content_chrome(
        prs, 3,
        title="From sprint simulator to Nokia Open Lab pilot in 60 days",
        section="3 · How do we make our idea alive – partners, technology, resources?",
        lead="Our prototype runs on seeded telemetry; live Nokia interfaces come next.",
        takeaway="Weeks 1–2: replay O1/E2 logs · Days 15–60: package as RIC xApp · Months 3–6: site pilots.",
        date_str=date_str, footer_str=footer_str,
    )
    cards(s3, [
        ("Partners",
         "Nokia Open Lab for testing, Network as Code (CAMARA) for slice hooks, private 5G site owners for pilots.",
         "FILL: first pilot partner", C_CARD, C_UEF_DEEP),
        ("Technology",
         "O-RAN E2/O1 counters in, typed E2SM-RC / A1 actions out; Python prototype with local offline fallback.",
         "Runs on < 5 W edge CPU", C_OK_BG, C_OK),
        ("Resources",
         "Three-person team today. FILL: people, compute and budget needed for the 60-day pilot.",
         "FILL: budget", C_CARD, C_MUTED),
    ])
    set_speaker_notes(s3, "[3:00-4:00] Partners, technology and resources, then the 60-day roadmap and the ask.", notes_proto)

    prs.save(str(OUTPUT_3SLIDE))
    return OUTPUT_3SLIDE


if __name__ == "__main__":
    print(build())
