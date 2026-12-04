"""Build a clean, template-free 4-slide (5-minute) pitch deck for LaminarFlow.

Reads live Phase 1 solver outputs from src.solvers.run_dc_routing_archetype,
generates three 300-DPI matplotlib figures, and builds a fresh 16:9 PPTX
without loading any external PowerPoint template.
"""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as patches  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.shapes import MSO_SHAPE  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.solvers import run_dc_routing_archetype  # noqa: E402

ASSET_DIR = ROOT_DIR / "docs" / "presentation" / "assets" / "laminarflow_4slide"
OUTPUT_PPTX = ROOT_DIR / "docs" / "presentation" / "LaminarFlow_Pitch_4Slide.pptx"

# Swiss / Bauhaus high-contrast palette (no template)
HEX_INK = "#0F172A"
HEX_BODY = "#334155"
HEX_MUTED = "#64748B"
HEX_COBALT = "#0052CC"
HEX_COBALT_TINT = "#EFF6FF"
HEX_CRIMSON = "#DC2626"
HEX_CRIMSON_TINT = "#FEF2F2"
HEX_EMERALD = "#059669"
HEX_EMERALD_TINT = "#ECFDF5"
HEX_AMBER = "#D97706"
HEX_AMBER_TINT = "#FFFBEB"
HEX_SURFACE = "#F8FAFC"
HEX_BORDER = "#E2E8F0"
HEX_WHITE = "#FFFFFF"

C_INK = RGBColor(0x0F, 0x17, 0x2A)
C_BODY = RGBColor(0x33, 0x41, 0x55)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_COBALT = RGBColor(0x00, 0x52, 0xCC)
C_COBALT_TINT = RGBColor(0xEF, 0xF6, 0xFF)
C_CRIMSON = RGBColor(0xDC, 0x26, 0x26)
C_CRIMSON_TINT = RGBColor(0xFE, 0xF2, 0xF2)
C_EMERALD = RGBColor(0x05, 0x96, 0x69)
C_EMERALD_TINT = RGBColor(0xEC, 0xFD, 0xF5)
C_AMBER = RGBColor(0xD9, 0x77, 0x06)
C_AMBER_TINT = RGBColor(0xFF, 0xFB, 0xEB)
C_SURFACE = RGBColor(0xF8, 0xFA, 0xFC)
C_BORDER = RGBColor(0xE2, 0xE8, 0xF0)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT_UI = "Segoe UI"
FONT_MONO = "Consolas"


def fetch_live_phase1_metrics() -> dict[str, dict[str, float | str]]:
    """Run live Phase 1 solver in fault mode (online EDA LP and offline WCMP)."""
    online = run_dc_routing_archetype(mode="fault", offline_mode=False)
    offline = run_dc_routing_archetype(mode="fault", offline_mode=True)

    by_id_online = {c.action_id: c for c in online.candidates}
    naive = by_id_online["naive_ospf_single_path"]
    lp_cand = by_id_online["eda_lp_multipath_split"]
    wcmp_cand = offline.selected

    def parse_num(raw: str) -> float:
        return float(raw.split()[0].replace("%", "").strip())

    naive_load = parse_num(naive.metrics["Peak Load"])
    lp_load = parse_num(lp_cand.metrics["Peak Load"])
    wcmp_load = parse_num(wcmp_cand.metrics["Peak Load"])

    naive_lat = parse_num(naive.metrics["Mean Latency"])
    lp_lat = parse_num(lp_cand.metrics["Mean Latency"])
    wcmp_lat = parse_num(wcmp_cand.metrics["Mean Latency"])

    pfc_drops = next(k.value for k in online.kpis if k.label == "PFC Pause Drops")
    load_cut_pct = online.benchmark_metrics["load_reduction_pct"]
    speedup_x = naive_lat / lp_lat

    return {
        "naive": {
            "load": naive_load,
            "lat": naive_lat,
            "drops": pfc_drops,
        },
        "lp": {
            "load": lp_load,
            "lat": lp_lat,
            "cpu_ms": round(online.fast_cpu_ms, 2),
            "cut_pct": round(load_cut_pct, 1),
            "speedup_x": round(speedup_x, 1),
        },
        "wcmp": {
            "load": wcmp_load,
            "lat": wcmp_lat,
            "cpu_ms": round(offline.fast_cpu_ms, 2),
        },
    }


def make_fig_s1_bottleneck_shift(out_path: Path) -> None:
    """Slide 1 diagram: Siloed Bottleneck Migration vs. LaminarFlow Coordinated Flow."""
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Arial"]

    fig, ax = plt.subplots(figsize=(6.3, 5.15), dpi=300)
    fig.patch.set_facecolor(HEX_WHITE)
    ax.set_facecolor(HEX_WHITE)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.6)
    ax.axis("off")

    # Left panel: Conventional Siloed Stack
    left_panel = patches.FancyBboxPatch(
        (0.25, 0.35),
        4.35,
        7.85,
        boxstyle="round,pad=0.06,rounding_size=0.18",
        facecolor=HEX_CRIMSON_TINT,
        edgecolor="#FECACA",
        linewidth=1.2,
    )
    ax.add_patch(left_panel)
    ax.text(
        2.42,
        7.78,
        "CONVENTIONAL (SILOED)",
        ha="center",
        va="center",
        fontsize=10.5,
        fontweight="bold",
        color=HEX_CRIMSON,
    )
    ax.text(
        2.42,
        7.40,
        "Each layer optimizes locally",
        ha="center",
        va="center",
        fontsize=8.3,
        color=HEX_BODY,
    )

    silo_boxes = [
        (5.95, "1. Network (Static ECMP)", "Burst collisions & PFC drops [2][3]"),
        (4.35, "2. Cluster Scheduler", "Blind to GPU heat & HBM3 drift [1]"),
        (2.75, "3. Silicon Execution", "Stalls & restarts waste watts [1][4]"),
    ]
    for y_box, title, sub in silo_boxes:
        box = patches.FancyBboxPatch(
            (0.55, y_box),
            3.75,
            1.02,
            boxstyle="round,pad=0.04,rounding_size=0.12",
            facecolor=HEX_WHITE,
            edgecolor=HEX_CRIMSON,
            linewidth=1.15,
        )
        ax.add_patch(box)
        ax.text(2.42, y_box + 0.66, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color=HEX_INK)
        ax.text(2.42, y_box + 0.28, sub, ha="center", va="center", fontsize=7.6, color=HEX_BODY)

    for y_top, y_bot, lbl in [(5.92, 5.42, "Jam shifts down"), (4.32, 3.82, "Crashes ripple")]:
        ax.annotate(
            "",
            xy=(2.42, y_bot),
            xytext=(2.42, y_top),
            arrowprops={"arrowstyle": "-|>", "color": HEX_CRIMSON, "lw": 1.8},
        )
        ax.text(2.55, (y_top + y_bot) / 2, lbl, ha="left", va="center", fontsize=7.2, color=HEX_CRIMSON, fontweight="bold")

    # Outcome pill left
    out_l = patches.FancyBboxPatch(
        (0.55, 0.72),
        3.75,
        1.35,
        boxstyle="round,pad=0.04,rounding_size=0.12",
        facecolor="#FEE2E2",
        edgecolor=HEX_CRIMSON,
        linewidth=1.2,
    )
    ax.add_patch(out_l)
    ax.text(2.42, 1.62, "RESULT: HIDDEN WASTE", ha="center", va="center", fontsize=8.8, fontweight="bold", color=HEX_CRIMSON)
    ax.text(2.42, 1.15, "High GPU busyness masks\nstalls, restarts & water loss", ha="center", va="center", fontsize=7.8, color=HEX_INK)

    # Right panel: LaminarFlow Coordinated Loop
    right_panel = patches.FancyBboxPatch(
        (5.40, 0.35),
        4.35,
        7.85,
        boxstyle="round,pad=0.06,rounding_size=0.18",
        facecolor=HEX_COBALT_TINT,
        edgecolor="#BFDBFE",
        linewidth=1.2,
    )
    ax.add_patch(right_panel)
    ax.text(
        7.58,
        7.78,
        "LAMINARFLOW (COORDINATED)",
        ha="center",
        va="center",
        fontsize=10.5,
        fontweight="bold",
        color=HEX_COBALT,
    )
    ax.text(
        7.58,
        7.40,
        "Joint plan across all 4 scales",
        ha="center",
        va="center",
        fontsize=8.3,
        color=HEX_BODY,
    )

    lf_boxes = [
        (5.95, "1. Adaptive Fabric + Optics", "Predictive multi-path split [2][6]"),
        (4.35, "2. SoH-Aware Placement", "Heavy jobs on cool, high-SoH GPUs [1]"),
        (2.75, "3. Silicon SM Isolation", "CUDA Green Contexts split [11]"),
    ]
    for y_box, title, sub in lf_boxes:
        box = patches.FancyBboxPatch(
            (5.70, y_box),
            3.75,
            1.02,
            boxstyle="round,pad=0.04,rounding_size=0.12",
            facecolor=HEX_WHITE,
            edgecolor=HEX_COBALT,
            linewidth=1.15,
        )
        ax.add_patch(box)
        ax.text(7.58, y_box + 0.66, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color=HEX_INK)
        ax.text(7.58, y_box + 0.28, sub, ha="center", va="center", fontsize=7.6, color=HEX_BODY)

    for y_top, y_bot in [(5.92, 5.42), (4.32, 3.82)]:
        ax.annotate(
            "",
            xy=(7.58, y_bot),
            xytext=(7.58, y_top),
            arrowprops={"arrowstyle": "<->", "color": HEX_COBALT, "lw": 1.6},
        )

    # Feedback spine on far right of right panel
    ax.annotate(
        "",
        xy=(9.52, 6.46),
        xytext=(9.52, 3.26),
        arrowprops={"arrowstyle": "<->", "color": HEX_EMERALD, "lw": 1.8, "connectionstyle": "arc3,rad=0.22"},
    )
    ax.text(
        9.60,
        4.86,
        r"Max $\eta_{\mathrm{LF}}$",
        ha="center",
        va="center",
        rotation=90,
        fontsize=8.0,
        fontweight="bold",
        color=HEX_EMERALD,
    )

    # Outcome pill right
    out_r = patches.FancyBboxPatch(
        (5.70, 0.72),
        3.75,
        1.35,
        boxstyle="round,pad=0.04,rounding_size=0.12",
        facecolor=HEX_EMERALD_TINT,
        edgecolor=HEX_EMERALD,
        linewidth=1.2,
    )
    ax.add_patch(out_r)
    ax.text(7.58, 1.62, "RESULT: SMOOTH GOODPUT", ha="center", va="center", fontsize=8.8, fontweight="bold", color=HEX_EMERALD)
    ax.text(7.58, 1.15, "More completed work per watt,\nfewer crashes & lower water draw", ha="center", va="center", fontsize=7.8, color=HEX_INK)

    fig.tight_layout(pad=0.15)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor=HEX_WHITE)
    plt.close(fig)


def make_fig_s2_4scales(out_path: Path) -> None:
    """Slide 2 diagram: 4 Coupled Scales + Predictive Bottleneck Migration + Safety Twin."""
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Arial"]

    fig, ax = plt.subplots(figsize=(6.2, 5.15), dpi=300)
    fig.patch.set_facecolor(HEX_WHITE)
    ax.set_facecolor(HEX_WHITE)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.6)
    ax.axis("off")

    scales = [
        (6.75, "SCALE 1 · GEOGRAPHY & ENERGY", "Async/batch shift to cool, low-water hydro hubs [4][8]", HEX_COBALT, HEX_COBALT_TINT),
        (5.05, "SCALE 2 · OPTICAL & RoCEv2 FABRIC", "Multi-path LP routing + OSNR-aware protection [2][3][6]", HEX_COBALT, HEX_COBALT_TINT),
        (3.35, "SCALE 3 · CLUSTER & HARDWARE SoH", "Place critical runs on cool, high-SoH GPUs via DCGM [1][11]", HEX_COBALT, HEX_COBALT_TINT),
        (1.65, "SCALE 4 · SILICON SM PARTITIONS", "Isolate urgent comms & compute via CUDA Green Contexts [11]", HEX_COBALT, HEX_COBALT_TINT),
    ]

    for y, title, body, edge_c, fill_c in scales:
        card = patches.FancyBboxPatch(
            (0.25, y),
            6.15,
            1.28,
            boxstyle="round,pad=0.04,rounding_size=0.14",
            facecolor=fill_c,
            edgecolor=edge_c,
            linewidth=1.2,
        )
        ax.add_patch(card)
        ax.text(0.50, y + 0.88, title, ha="left", va="center", fontsize=8.6, fontweight="bold", color=edge_c)
        ax.text(0.50, y + 0.40, body, ha="left", va="center", fontsize=7.9, color=HEX_INK)

    # Vertical coupling arrows between scales
    for y_top, y_bot in [(6.70, 6.38), (5.00, 4.68), (3.30, 2.98)]:
        ax.annotate(
            "",
            xy=(3.32, y_bot),
            xytext=(3.32, y_top),
            arrowprops={"arrowstyle": "<->", "color": HEX_COBALT, "lw": 1.6},
        )

    # Right control spine: Predictive Bottleneck Migration + Safety Twin
    spine = patches.FancyBboxPatch(
        (6.85, 1.65),
        2.90,
        6.38,
        boxstyle="round,pad=0.06,rounding_size=0.16",
        facecolor=HEX_SURFACE,
        edgecolor=HEX_INK,
        linewidth=1.4,
    )
    ax.add_patch(spine)

    ax.text(8.30, 7.55, "PREDICTIVE\nBOTTLENECK\nMIGRATION", ha="center", va="center", fontsize=9.2, fontweight="bold", color=HEX_INK)
    ax.text(
        8.30,
        6.25,
        "Forecasts where the\nnext jam moves\nBEFORE clearing\nthe current one",
        ha="center",
        va="center",
        fontsize=7.8,
        color=HEX_BODY,
    )

    obj_box = patches.FancyBboxPatch(
        (7.10, 4.45),
        2.40,
        1.05,
        boxstyle="round,pad=0.04,rounding_size=0.12",
        facecolor=HEX_WHITE,
        edgecolor=HEX_COBALT,
        linewidth=1.1,
    )
    ax.add_patch(obj_box)
    ax.text(8.30, 5.14, r"Joint Objective: max $\eta_{\mathrm{LF}}$", ha="center", va="center", fontsize=8.0, fontweight="bold", color=HEX_COBALT)
    ax.text(8.30, 4.72, "SLA · SoH · Carbon · Water", ha="center", va="center", fontsize=7.2, color=HEX_BODY)

    twin_box = patches.FancyBboxPatch(
        (7.10, 1.92),
        2.40,
        2.05,
        boxstyle="round,pad=0.04,rounding_size=0.12",
        facecolor=HEX_EMERALD_TINT,
        edgecolor=HEX_EMERALD,
        linewidth=1.3,
    )
    ax.add_patch(twin_box)
    ax.text(8.30, 3.58, "SAFETY TWIN", ha="center", va="center", fontsize=8.8, fontweight="bold", color=HEX_EMERALD)
    ax.text(
        8.30,
        2.72,
        "Checks every joint plan\nbefore live deploy.\nBlocks unsafe routes.\nLocal fallback stays live.",
        ha="center",
        va="center",
        fontsize=7.4,
        color=HEX_INK,
    )

    # Arrows from each scale into the control spine
    for y_mid in [7.39, 5.69, 3.99, 2.29]:
        ax.annotate(
            "",
            xy=(6.82, y_mid),
            xytext=(6.43, y_mid),
            arrowprops={"arrowstyle": "<->", "color": HEX_INK, "lw": 1.3},
        )

    # Bottom status banner
    footer_bar = patches.FancyBboxPatch(
        (0.25, 0.35),
        9.50,
        0.90,
        boxstyle="round,pad=0.04,rounding_size=0.12",
        facecolor=HEX_SURFACE,
        edgecolor=HEX_BORDER,
        linewidth=1.0,
    )
    ax.add_patch(footer_bar)
    ax.text(
        5.00,
        0.80,
        "Status: Scale 2 (Fabric LP + Twin) runs live today in src/app.py  |  Scales 1, 3, 4 = Phase 2–4 Roadmap",
        ha="center",
        va="center",
        fontsize=7.9,
        fontweight="bold",
        color=HEX_BODY,
    )

    fig.tight_layout(pad=0.15)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor=HEX_WHITE)
    plt.close(fig)


def make_fig_s3_phase1_proof(metrics: dict[str, dict[str, float | str]], out_path: Path) -> None:
    """Slide 3 live benchmark bars from src/solvers.py (fault mode)."""
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Arial"]

    labels = [
        "LaminarFlow EDA LP\n(Online, Verified)",
        "SR Linux WCMP\n(Offline Fallback)",
        "Naive Single-Path OSPF\n(Blocked by Twin)",
    ]
    loads = [metrics["lp"]["load"], metrics["wcmp"]["load"], metrics["naive"]["load"]]
    lats = [metrics["lp"]["lat"], metrics["wcmp"]["lat"], metrics["naive"]["lat"]]
    colors = [HEX_EMERALD, HEX_COBALT, HEX_CRIMSON]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.75, 5.05), dpi=300, gridspec_kw={"hspace": 0.48})
    fig.patch.set_facecolor(HEX_WHITE)

    y_pos = [2, 1, 0]

    # Top subplot: Peak Link Load (%)
    ax1.set_facecolor(HEX_WHITE)
    bars1 = ax1.barh(y_pos, loads, height=0.54, color=colors, edgecolor="none")
    ax1.axvline(80.0, color=HEX_AMBER, linestyle="--", linewidth=1.6)
    ax1.text(82.0, 2.38, "80% SLA Ceiling", color=HEX_AMBER, fontsize=8.3, fontweight="bold", va="center")
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(labels, fontsize=8.6, color=HEX_INK, fontweight="bold")
    ax1.set_xlim(0, 175)
    ax1.set_title(
        "Peak Link Load During 155 Gbps AllReduce Burst + OSNR Drop (%)",
        loc="left",
        fontsize=9.8,
        fontweight="bold",
        color=HEX_INK,
        pad=10,
    )
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.spines["left"].set_color(HEX_BORDER)
    ax1.spines["bottom"].set_color(HEX_BORDER)
    ax1.tick_params(axis="x", labelsize=8.2, colors=HEX_MUTED)
    ax1.grid(axis="x", color="#F1F5F9", linewidth=0.8)
    ax1.set_axisbelow(True)

    load_notes = [
        f"{loads[0]:.1f}%  (-{metrics['lp']['cut_pct']:.1f}%)",
        f"{loads[1]:.1f}%  (Safe)",
        f"{loads[2]:.1f}%  (REJECTED)",
    ]
    for bar, txt, col in zip(bars1, load_notes, colors):
        ax1.text(
            bar.get_width() + 2.5,
            bar.get_y() + bar.get_height() / 2,
            txt,
            va="center",
            ha="left",
            fontsize=8.6,
            fontweight="bold",
            color=col,
        )

    # Bottom subplot: Mean Fabric Flow Delay (ms)
    ax2.set_facecolor(HEX_WHITE)
    bars2 = ax2.barh(y_pos, lats, height=0.54, color=colors, edgecolor="none")
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels, fontsize=8.6, color=HEX_INK, fontweight="bold")
    ax2.set_xlim(0, 22.8)
    ax2.set_title(
        "Mean Fabric Flow Delay Under Fault Load (ms)",
        loc="left",
        fontsize=9.8,
        fontweight="bold",
        color=HEX_INK,
        pad=10,
    )
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.spines["left"].set_color(HEX_BORDER)
    ax2.spines["bottom"].set_color(HEX_BORDER)
    ax2.tick_params(axis="x", labelsize=8.2, colors=HEX_MUTED)
    ax2.grid(axis="x", color="#F1F5F9", linewidth=0.8)
    ax2.set_axisbelow(True)

    lat_notes = [
        f"{lats[0]:.2f} ms  ({metrics['lp']['speedup_x']:.1f}x faster · {metrics['lp']['cpu_ms']:.1f} ms CPU)",
        f"{lats[1]:.2f} ms  (0 blackholes)",
        f"{lats[2]:.1f} ms  ({metrics['naive']['drops']} PFC drops)",
    ]
    for bar, txt, col in zip(bars2, lat_notes, colors):
        ax2.text(
            bar.get_width() + 0.40,
            bar.get_y() + bar.get_height() / 2,
            txt,
            va="center",
            ha="left",
            fontsize=8.4,
            fontweight="bold",
            color=col,
        )

    fig.subplots_adjust(left=0.29, right=0.98, top=0.92, bottom=0.08, hspace=0.48)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor=HEX_WHITE)
    plt.close(fig)


def add_rect(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    fill_color: RGBColor,
    line_color: RGBColor | None = None,
    line_pt: float = 0.75,
):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.shadow.inherit = False
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(line_pt)
    return shape


def add_textbox(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    margin: tuple[float, float, float, float] = (0.04, 0.04, 0.02, 0.02),
    anchor: MSO_ANCHOR = MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(margin[0])
    tf.margin_right = Inches(margin[1])
    tf.margin_top = Inches(margin[2])
    tf.margin_bottom = Inches(margin[3])
    return tf


def add_para(
    tf,
    text: str,
    *,
    first: bool = False,
    font: str = FONT_UI,
    size: float = 11.5,
    color: RGBColor = C_BODY,
    bold: bool = False,
    italic: bool = False,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    space_after: float = 4,
    line_spacing: float = 1.15,
):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space_after)
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = italic
    return p


def add_mixed_para(
    tf,
    segments: list[tuple[str, bool, RGBColor | None]],
    *,
    first: bool = False,
    font: str = FONT_UI,
    size: float = 11.0,
    default_color: RGBColor = C_BODY,
    space_after: float = 4,
    line_spacing: float = 1.15,
):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.space_after = Pt(space_after)
    p.line_spacing = line_spacing
    for text, is_bold, col in segments:
        run = p.add_run()
        run.text = text
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = is_bold
        run.font.color.rgb = col if col is not None else default_color
    return p


def add_slide_chrome(
    prs: Presentation,
    slide_num: int,
    total_slides: int,
    eyebrow_left: str,
    eyebrow_right: str,
    thesis: str,
    footer_left: str,
    accent: RGBColor = C_COBALT,
):
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # White background rectangle for consistent rendering
    add_rect(slide, 0.0, 0.0, 13.333, 7.5, C_WHITE)

    # Eyebrow row
    tf_el = add_textbox(slide, 0.65, 0.22, 7.2, 0.24, margin=(0.0, 0.0, 0.0, 0.0))
    add_para(tf_el, eyebrow_left, first=True, font=FONT_MONO, size=9.5, color=accent, bold=True, space_after=0)

    tf_er = add_textbox(slide, 7.85, 0.22, 4.95, 0.24, margin=(0.0, 0.0, 0.0, 0.0))
    add_para(tf_er, eyebrow_right, first=True, font=FONT_MONO, size=9.0, color=C_MUTED, align=PP_ALIGN.RIGHT, space_after=0)

    # Vertical accent bar + declarative thesis headline
    add_rect(slide, 0.45, 0.50, 0.08, 0.78, accent)
    tf_title = add_textbox(slide, 0.65, 0.46, 12.15, 0.88, margin=(0.0, 0.0, 0.0, 0.0), anchor=MSO_ANCHOR.MIDDLE)
    add_para(tf_title, thesis, first=True, font=FONT_UI, size=20.5, color=C_INK, bold=True, space_after=0, line_spacing=1.08)

    # Top divider
    add_rect(slide, 0.65, 1.40, 12.15, 0.015, C_BORDER)

    # Bottom divider & footer
    add_rect(slide, 0.65, 7.02, 12.15, 0.015, C_BORDER)
    tf_fl = add_textbox(slide, 0.65, 7.08, 11.2, 0.30, margin=(0.0, 0.0, 0.0, 0.0))
    add_para(tf_fl, footer_left, first=True, font=FONT_MONO, size=8.0, color=C_MUTED, space_after=0)

    tf_fr = add_textbox(slide, 11.9, 7.08, 0.90, 0.30, margin=(0.0, 0.0, 0.0, 0.0))
    add_para(tf_fr, f"{slide_num} / {total_slides}", first=True, font=FONT_MONO, size=8.5, color=C_MUTED, bold=True, align=PP_ALIGN.RIGHT, space_after=0)

    return slide


def set_notes(slide, text: str) -> None:
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = text


def build_deck() -> Path:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_PPTX.parent.mkdir(parents=True, exist_ok=True)

    metrics = fetch_live_phase1_metrics()

    fig_s1 = ASSET_DIR / "fig_s1_bottleneck_shift.png"
    fig_s2 = ASSET_DIR / "fig_s2_4scales.png"
    fig_s3 = ASSET_DIR / "fig_s3_phase1_proof.png"

    make_fig_s1_bottleneck_shift(fig_s1)
    make_fig_s2_4scales(fig_s2)
    make_fig_s3_phase1_proof(metrics, fig_s3)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # =========================================================================
    # SLIDE 1 — PROBLEM, THESIS & CORE METRIC
    # =========================================================================
    s1 = add_slide_chrome(
        prs,
        1,
        4,
        eyebrow_left="01 / PROBLEM & THESIS · LAMINARFLOW — FROM FIBER TO SILICON",
        eyebrow_right="Team Initial C · E. Nardone · C. Amenty · N. Solonovich · 04/12/2026",
        thesis="Siloed AI control shifts bottlenecks instead of removing them—wasting compute, power, and water.",
        footer_left="Sources: [1] Meta Llama 3 (arXiv:2407.21783) · [2] Meta SIGCOMM '24 · [3] MegaScale NSDI '24 · [4] Li et al. (arXiv:2304.03271) · [5] LBNL U.S. DC Report (2024)",
    )

    # Left column: 2 peer-reviewed stat cards
    add_rect(s1, 0.65, 1.58, 2.75, 1.55, C_CRIMSON_TINT, C_BORDER)
    add_rect(s1, 0.65, 1.58, 0.06, 1.55, C_CRIMSON)
    tf_st1 = add_textbox(s1, 0.80, 1.66, 2.50, 1.40)
    add_para(tf_st1, "58.7%", first=True, font=FONT_UI, size=27, color=C_CRIMSON, bold=True, space_after=2, line_spacing=1.0)
    add_para(tf_st1, "of 419 unexpected Llama 3 stops traced to GPU & HBM3 faults (78% hardware-linked across 16,384 H100s) [1]", font=FONT_UI, size=9.8, color=C_INK, space_after=0, line_spacing=1.15)

    add_rect(s1, 3.55, 1.58, 2.75, 1.55, C_SURFACE, C_BORDER)
    add_rect(s1, 3.55, 1.58, 0.06, 1.55, C_COBALT)
    tf_st2 = add_textbox(s1, 3.70, 1.66, 2.50, 1.40)
    add_para(tf_st2, "176 TWh / 66B L", first=True, font=FONT_UI, size=22, color=C_COBALT, bold=True, space_after=4, line_spacing=1.05)
    add_para(tf_st2, "2023 U.S. DC electricity (4.4% grid, rising to 325–580 TWh by 2028) and direct cooling water (~700k L GPT-3) [4][5]", font=FONT_UI, size=9.8, color=C_INK, space_after=0, line_spacing=1.15)

    # Sharp evidence bullets
    tf_b1 = add_textbox(s1, 0.65, 3.30, 5.65, 1.90)
    add_mixed_para(
        tf_b1,
        [
            ("Why isolated fixes fail: ", True, C_INK),
            ("Static ECMP collides on bursty RoCEv2 flows [2]. Optical decay drops packets [3]. Unmonitored thermal and ECC drift crashes long jobs [1].", False, C_BODY),
        ],
        first=True,
        size=11.0,
        space_after=8,
        line_spacing=1.2,
    )
    add_mixed_para(
        tf_b1,
        [
            ("Wrong objective: ", True, C_INK),
            ("Raw GPU busyness counts stalled wait loops and rolled-back crashes as progress. Clusters need useful completed work per watt.", False, C_BODY),
        ],
        size=11.0,
        space_after=0,
        line_spacing=1.2,
    )

    # Equation card
    add_rect(s1, 0.65, 5.28, 5.65, 1.48, C_COBALT_TINT, C_COBALT, line_pt=1.0)
    add_rect(s1, 0.65, 5.28, 0.08, 1.48, C_COBALT)
    tf_eq = add_textbox(s1, 0.85, 5.38, 5.38, 1.30)
    add_para(tf_eq, "UNIVERSAL OBJECTIVE — LAMINARFLOW GOODPUT EFFICIENCY", first=True, font=FONT_MONO, size=8.6, color=C_COBALT, bold=True, space_after=6)
    add_para(tf_eq, "η_LF  =  Useful Completed Work  /  Total Energy Consumed", font=FONT_UI, size=11.8, color=C_INK, bold=True, space_after=6)
    add_para(tf_eq, "Maximized under SLA latency, GPU State-of-Health (SoH), cost, carbon, and cooling-water bounds. Nokia is our first industrial launchpad.", font=FONT_UI, size=9.8, color=C_BODY, space_after=0, line_spacing=1.16)

    # Right diagram
    s1.shapes.add_picture(str(fig_s1), Inches(6.52), Inches(1.56), width=Inches(6.28))

    set_notes(
        s1,
        "[0:00–1:05 | Nikita] Hi, we are Team Initial C. Every AI cluster hides wasted computation, power, and cooling water between its fiber links and its silicon cores. "
        "Peer-reviewed telemetry from Meta's 16,384-GPU Llama 3 run shows 78% of unexpected interruptions were hardware-linked, with 58.7% traced to GPU and HBM3 faults. "
        "Meanwhile, U.S. data centers already burn 176 terawatt-hours and 66 billion liters of direct cooling water each year. "
        "Why? Because clusters manage network links, job schedulers, and GPU cores in silos. Clearing one jam pushes the bottleneck downstream. "
        "LaminarFlow replaces raw GPU busyness with Goodput Efficiency—useful completed work per watt—across four coupled scales.",
    )

    # =========================================================================
    # SLIDE 2 — ARCHITECTURE, NOVELTY & SCIENTIFIC BOUNDARIES
    # =========================================================================
    s2 = add_slide_chrome(
        prs,
        2,
        4,
        eyebrow_left="02 / ARCHITECTURE & SCIENTIFIC BOUNDARIES",
        eyebrow_right="LAMINARFLOW · PREDICTIVE BOTTLENECK MIGRATION",
        thesis="LaminarFlow predicts where a jam will move next—coordinating geography, optics, cluster health, and silicon.",
        footer_left="Sources: [1] Meta '24 · [2] SIGCOMM '24 · [3] NSDI '24 · [4] Li '23 · [6] Nokia EDA · [8] CSC LUMI · [9] CASSINI NSDI '24 · [10] Crux SIGCOMM '24 · [11] NVIDIA",
    )

    # Left: 4-scale architecture diagram
    s2.shapes.add_picture(str(fig_s2), Inches(0.65), Inches(1.58), width=Inches(6.20))

    # Right top: Prior Art vs LaminarFlow table
    tf_tbl_hdr = add_textbox(s2, 7.05, 1.56, 5.75, 0.26, margin=(0.0, 0.0, 0.0, 0.0))
    add_para(tf_tbl_hdr, "HOW LAMINARFLOW DIFFERS FROM PRIOR RESEARCH", first=True, font=FONT_MONO, size=8.8, color=C_COBALT, bold=True, space_after=0)

    tbl_shape = s2.shapes.add_table(4, 3, Inches(7.05), Inches(1.86), Inches(5.75), Inches(2.15))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(1.25)
    tbl.columns[1].width = Inches(2.20)
    tbl.columns[2].width = Inches(2.30)

    rows_data = [
        ("System", "What It Coordinates", "Reliability, Silicon & Energy", True),
        ("CASSINI [9]", "Time-shifts ML iterations across links", "Assumes healthy GPUs & flat power/water", False),
        ("Crux [10]", "GPU-intensity flow scheduling", "No silicon SM split, SoH, or water bounds", False),
        ("LaminarFlow", "Fabric + SoH + SMs + Geography", "Covers SoH, SMs, water & safety twin", False),
    ]
    for r_idx, (c0, c1, c2, is_hdr) in enumerate(rows_data):
        is_lf = c0 == "LaminarFlow"
        bg = C_INK if is_hdr else (C_COBALT_TINT if is_lf else (C_WHITE if r_idx % 2 == 1 else C_SURFACE))
        fg = C_WHITE if is_hdr else (C_COBALT if is_lf else C_INK)
        for c_idx, val in enumerate((c0, c1, c2)):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            tf_c = cell.text_frame
            tf_c.word_wrap = True
            add_para(
                tf_c,
                val,
                first=True,
                font=FONT_UI,
                size=9.2 if not is_hdr else 9.0,
                color=fg if (is_hdr or c_idx == 0 or is_lf) else C_BODY,
                bold=(is_hdr or c_idx == 0 or is_lf),
                space_after=0,
                line_spacing=1.1,
            )

    # Right bottom: Explicit Engineering Boundaries Card (Scientific Critical Thinking)
    add_rect(s2, 7.05, 4.20, 5.75, 2.58, C_AMBER_TINT, C_AMBER, line_pt=0.9)
    add_rect(s2, 7.05, 4.20, 0.08, 2.58, C_AMBER)
    tf_bnd = add_textbox(s2, 7.25, 4.28, 5.45, 2.44)
    add_para(tf_bnd, "EXPLICIT PHYSICAL & ENGINEERING BOUNDARIES", first=True, font=FONT_MONO, size=8.8, color=C_AMBER, bold=True, space_after=6)
    add_mixed_para(
        tf_bnd,
        [
            ("Silicon partition scope [11]: ", True, C_INK),
            ("CUDA Green Contexts split SMs and queues, not L2 cache, memory controllers, or NVLink/PCIe. Cluster and fabric layers must still track shared contention.", False, C_BODY),
        ],
        size=9.8,
        space_after=6,
        line_spacing=1.15,
    )
    add_mixed_para(
        tf_bnd,
        [
            ("Health telemetry scope [1][11]: ", True, C_INK),
            ("DCGM SoH catches gradual thermal and ECC creep, not abrupt power-supply failure.", False, C_BODY),
        ],
        size=9.8,
        space_after=6,
        line_spacing=1.15,
    )
    add_mixed_para(
        tf_bnd,
        [
            ("Speed-of-light limit: ", True, C_INK),
            ("Fiber latency (~5 ms per 1,000 km) keeps synchronous training within < 100 km rings. Geographic routing targets async training, inference, and batch jobs.", False, C_BODY),
        ],
        size=9.8,
        space_after=0,
        line_spacing=1.15,
    )

    set_notes(
        s2,
        "[1:05–2:20 | Emanuele] Research systems like CASSINI and Crux schedule network timing and flow intensity, yet they assume healthy chips and flat energy costs. "
        "LaminarFlow introduces Predictive Bottleneck Migration. Before clearing a link jam, it predicts where the load moves across four scales: "
        "regional energy and water, optical and RoCEv2 routing, DCGM State-of-Health placement, and CUDA Green Contexts SM partitioning—inside a deterministic safety twin. "
        "We also respect three explicit engineering limits: Green Contexts isolate SMs rather than L2 cache or NVLink, DCGM tracks gradual wear rather than sudden PSU faults, "
        "and fiber propagation delay limits geographic shifting to async training, inference, and batch jobs.",
    )

    # =========================================================================
    # SLIDE 3 — LIVE PROOF (PHASE 1 NOKIA) & EVIDENCE AUDIT
    # =========================================================================
    lp_load = metrics["lp"]["load"]
    naive_load = metrics["naive"]["load"]
    cut_pct = metrics["lp"]["cut_pct"]
    lp_ms = metrics["lp"]["cpu_ms"]
    lp_lat = metrics["lp"]["lat"]
    naive_lat = metrics["naive"]["lat"]
    wcmp_load = metrics["wcmp"]["load"]

    s3 = add_slide_chrome(
        prs,
        3,
        4,
        eyebrow_left="03 / LIVE PROOF (PHASE 1) & EVIDENCE AUDIT",
        eyebrow_right="NOKIA LAUNCHPAD · VENDOR-NEUTRAL DESIGN",
        thesis=f"Phase 1 runs live today on a Nokia fabric model—cutting peak load {cut_pct:.1f}% in {lp_ms:.1f} ms with zero drops.",
        footer_left="Sources: [2] Meta SIGCOMM '24 · [3] MegaScale NSDI '24 · [6] Nokia Infinera & EDA (2025) · [11] NVIDIA DCGM · Numbers computed live from src/solvers.py (fault mode)",
        accent=C_EMERALD,
    )

    # Left: Live matplotlib benchmark chart
    s3.shapes.add_picture(str(fig_s3), Inches(0.65), Inches(1.58), width=Inches(6.75))

    # Right card 1: Measured Today
    add_rect(s3, 7.60, 1.58, 5.20, 1.92, C_EMERALD_TINT, C_EMERALD, line_pt=0.9)
    add_rect(s3, 7.60, 1.58, 0.08, 1.92, C_EMERALD)
    tf_c1 = add_textbox(s3, 7.80, 1.66, 4.90, 1.78)
    add_para(tf_c1, "MEASURED TODAY — SIMULATED PHASE 1 PoC (src/app.py)", first=True, font=FONT_MONO, size=8.6, color=C_EMERALD, bold=True, space_after=5)
    add_mixed_para(
        tf_c1,
        [
            ("Nokia Entry Stack [6]: ", True, C_INK),
            ("SR Linux switches, Infinera 800G optics ($2.3B, Feb 2025), and Nokia EDA pre-deployment twin.", False, C_BODY),
        ],
        size=10.0,
        space_after=5,
        line_spacing=1.15,
    )
    add_mixed_para(
        tf_c1,
        [
            ("Live Fault Solve: ", True, C_INK),
            (f"Blocks {naive_load:.1f}% single-path route ({naive_lat:.1f} ms, {metrics['naive']['drops']} drops). Verifies {lp_load:.1f}% LP split ({lp_lat:.2f} ms) and keeps {wcmp_load:.1f}% local WCMP fallback.", False, C_BODY),
        ],
        size=10.0,
        space_after=0,
        line_spacing=1.15,
    )

    # Right card 2: Honest Gap / Next Experiment
    add_rect(s3, 7.60, 3.66, 5.20, 1.56, C_AMBER_TINT, C_AMBER, line_pt=0.9)
    add_rect(s3, 7.60, 3.66, 0.08, 1.56, C_AMBER)
    tf_c2 = add_textbox(s3, 7.80, 3.74, 4.90, 1.42)
    add_para(tf_c2, "NOT YET PROVEN — PHASE 2 CONTROLLED TEST", first=True, font=FONT_MONO, size=8.6, color=C_AMBER, bold=True, space_after=5)
    add_mixed_para(
        tf_c2,
        [
            ("Evidence Boundary: ", True, C_INK),
            ("Full cross-layer η_LF gain over siloed optimizers is not yet measured on live GPU hardware. Phase 2 tests coordinated fabric LP + DCGM SoH in Slurm/K8s against independent baselines.", False, C_BODY),
        ],
        size=9.9,
        space_after=0,
        line_spacing=1.15,
    )

    # Right card 3: Live Demo Choreography
    add_rect(s3, 7.60, 5.38, 5.20, 1.40, C_COBALT_TINT, C_COBALT, line_pt=0.9)
    add_rect(s3, 7.60, 5.38, 0.08, 1.40, C_COBALT)
    tf_c3 = add_textbox(s3, 7.80, 5.46, 4.90, 1.26)
    add_para(tf_c3, "LIVE DEMO SEQUENCE (60 s IN src/app.py)", first=True, font=FONT_MONO, size=8.6, color=C_COBALT, bold=True, space_after=5)
    add_para(
        tf_c3,
        f"1. Inject 155 Gbps AllReduce burst + OSNR drop.\n2. Twin blocks red {naive_load:.1f}% OSPF path and picks {lp_load:.1f}% LP split.\n3. Toggle Offline Mode ON to verify {wcmp_load:.1f}% local WCMP safety.",
        font=FONT_UI,
        size=9.8,
        color=C_INK,
        space_after=0,
        line_spacing=1.22,
    )

    set_notes(
        s3,
        f"[2:20–3:55 | Emanuele 35 s + Chivintar 60 s Live Demo] Nokia is our first industrial launchpad, not our boundary. "
        f"Today Phase 1 runs live on our Nokia SR Linux, Infinera 800G, and EDA digital-twin model. "
        f"When a 155 gigabit AllReduce burst hits alongside an optical OSNR drop, our twin blocks the {naive_load:.1f}% naive path and verifies a {lp_load:.1f}% multi-path split in {lp_ms:.1f} milliseconds—cutting flow delay more than three-fold with zero drops. "
        f"To be scientifically honest: full end-to-end goodput gains across DCGM and Green Contexts remain our Phase 2 controlled experiment. Chivintar will now show Phase 1 live.",
    )

    # =========================================================================
    # SLIDE 4 — IMPACT, ECONOMICS, ROADMAP & REFERENCES
    # =========================================================================
    s4 = add_slide_chrome(
        prs,
        4,
        4,
        eyebrow_left="04 / IMPACT, ECONOMICS, ROADMAP & REFERENCES",
        eyebrow_right="FROM FINLAND PILOT TO $100B+ MARKET",
        thesis="Software-only control recovers ~€1M/yr and up to 2M L water per 1,024-GPU site—starting with Nokia in Finland.",
        footer_left="Team Initial C · Nokia AI Challenge 2026 · UEF Joensuu · All references [1]–[11] verified in ledger above",
    )

    # Top row: 3 equal cards (y=1.55, h=1.82)
    top_cards = [
        (
            0.65,
            "ENERGY & WATER (DERIVED [4][5][8])",
            C_EMERALD,
            C_EMERALD_TINT,
            [
                ("1 MW (1,024-GPU) site (1.5 L/kWh WUE): ", "cutting 10–15% wasted stall/restart power saves 0.88–1.31 GWh/yr and 1.3–2.0M L/yr freshwater."),
                ("Nordic hydro shift: ", "moving async/batch jobs to CSC LUMI cuts direct cooling water 50–90%."),
            ],
        ),
        (
            4.80,
            "UNIT ECONOMICS (ILLUSTRATIVE)",
            C_COBALT,
            C_COBALT_TINT,
            [
                ("Zero new hardware: ", "runs on existing mgmt CPUs (< 15 W). SaaS €50–€120/GPU/yr (€50k–€120k/yr per 1,024-GPU site)."),
                ("ROI & Pilot: ", "5% recovered compute (~€1M/yr) yields > 8x ROI. 6-month Phase 2 pilot: €150k–€250k."),
            ],
        ),
        (
            8.95,
            "MARKET & LAUNCHPAD [6][7][8]",
            C_INK,
            C_SURFACE,
            [
                ("$100B+ switch wave [7]: ", "AI back-end switch sales passed front-end in 2Q 2026, passing $100B by 2030."),
                ("Finland Entry: ", "Nokia EDA + Tampere Greenest DC + UEF Joensuu + CSC LUMI -> Hyperscalers, Telecoms, HPC."),
            ],
        ),
    ]
    for cx, ctitle, c_acc, c_bg, items in top_cards:
        add_rect(s4, cx, 1.54, 3.85, 1.84, c_bg, C_BORDER)
        add_rect(s4, cx, 1.54, 0.07, 1.84, c_acc)
        tf_tc = add_textbox(s4, cx + 0.16, 1.60, 3.60, 1.72)
        add_para(tf_tc, ctitle, first=True, font=FONT_MONO, size=8.4, color=c_acc, bold=True, space_after=5)
        for idx, (lead, body) in enumerate(items):
            add_mixed_para(
                tf_tc,
                [(lead, True, C_INK), (body, False, C_BODY)],
                size=9.3,
                space_after=4 if idx == 0 else 0,
                line_spacing=1.14,
            )

    # Middle strip: 4-phase roadmap (y=3.48, h=0.62)
    phases = [
        ("P1 · LIVE PoC", "Nokia Fabric LP + EDA Twin", C_EMERALD, C_EMERALD_TINT),
        ("P2 · NEXT (6 MO)", "DCGM SoH + Slurm/K8s A/B", C_COBALT, C_COBALT_TINT),
        ("P3 · SILICON", "CUDA Green Contexts SM Split", C_INK, C_SURFACE),
        ("P4 · GLOBAL", "Multi-Region Energy & Water", C_INK, C_SURFACE),
    ]
    for idx, (p_tag, p_desc, p_col, p_bg) in enumerate(phases):
        px = 0.65 + idx * 3.12
        add_rect(s4, px, 3.48, 2.79, 0.62, p_bg, p_col, line_pt=0.9)
        tf_p = add_textbox(s4, px + 0.10, 3.52, 2.59, 0.54)
        add_para(tf_p, p_tag, first=True, font=FONT_MONO, size=8.2, color=p_col, bold=True, space_after=1)
        add_para(tf_p, p_desc, font=FONT_UI, size=9.1, color=C_INK, bold=True, space_after=0)
        if idx < 3:
            tf_arr = add_textbox(s4, px + 2.80, 3.60, 0.30, 0.36, margin=(0.0, 0.0, 0.0, 0.0))
            add_para(tf_arr, "→", first=True, font=FONT_UI, size=14, color=C_MUTED, bold=True, align=PP_ALIGN.CENTER, space_after=0)

    # Bottom Reference Ledger (y=4.22, h=2.34)
    add_rect(s4, 0.65, 4.22, 12.15, 2.34, C_SURFACE, C_BORDER)
    tf_rh = add_textbox(s4, 0.80, 4.28, 11.85, 0.24, margin=(0.0, 0.0, 0.0, 0.0))
    add_para(tf_rh, "COMPLETE REFERENCES (CITED ACROSS SLIDES 1–4)", first=True, font=FONT_MONO, size=8.2, color=C_COBALT, bold=True, space_after=0)

    refs_left = [
        "[1] Grattafiori et al. (Meta AI, 2024). The Llama 3 Herd of Models. arXiv:2407.21783.",
        "[2] Gangidi et al. (Meta, 2024). RDMA over Ethernet at Meta Scale. ACM SIGCOMM '24 (doi:10.1145/3651890.3672233).",
        "[3] Jiang et al. (ByteDance, 2024). MegaScale: >10k-GPU Training. USENIX NSDI '24 (arXiv:2402.15627).",
        "[4] Li et al. (UC Riverside, 2023). Secret Water Footprint of AI Models. arXiv:2304.03271.",
        "[5] Shehabi et al. (LBNL / U.S. DOE, Dec 2024). U.S. Data Center Energy Usage Report (eta.lbl.gov).",
        "[6] Nokia Corp. (Feb 2025) & EDA Docs. Infinera $2.3B 800G Acquisition; SR Linux & EDA (eda.dev).",
    ]
    refs_right = [
        "[7] Dell'Oro Group (2025–2026). AI Back-End Switch Market Forecast ($100B+ by 2030, delloro.com).",
        "[8] CSC Finland. LUMI Supercomputer Sustainability (Kajaani, 100% Hydro, lumi-supercomputer.eu).",
        "[9] Rajasekaran et al. (MIT & UT Austin, 2024). CASSINI Job Scheduling. USENIX NSDI '24.",
        "[10] Cao et al. (Alibaba Cloud, 2024). Crux: GPU-Efficient Scheduling. ACM SIGCOMM '24 (doi:10.1145/3651890.3672239).",
        "[11] NVIDIA Corp. (2024–2026). CUDA Green Contexts Programming Guide & DCGM Docs (docs.nvidia.com).",
    ]

    tf_rl = add_textbox(s4, 0.80, 4.54, 5.88, 1.96, margin=(0.0, 0.0, 0.0, 0.0))
    for i, ref in enumerate(refs_left):
        add_para(tf_rl, ref, first=(i == 0), font=FONT_UI, size=7.7, color=C_BODY, space_after=2.2, line_spacing=1.08)

    tf_rr = add_textbox(s4, 6.82, 4.54, 5.86, 1.96, margin=(0.0, 0.0, 0.0, 0.0))
    for i, ref in enumerate(refs_right):
        add_para(tf_rr, ref, first=(i == 0), font=FONT_UI, size=7.7, color=C_BODY, space_after=2.2, line_spacing=1.08)

    # Closing Charge line
    tf_close = add_textbox(s4, 0.65, 6.64, 12.15, 0.30, margin=(0.0, 0.0, 0.0, 0.0))
    add_para(
        tf_close,
        "More completed compute. Less energy and water. Longer silicon life. — Make every bit, every core, and every watt count.",
        first=True,
        font=FONT_UI,
        size=10.8,
        color=C_COBALT,
        bold=True,
        align=PP_ALIGN.CENTER,
        space_after=0,
    )

    set_notes(
        s4,
        "[3:55–4:50 | Nikita] LaminarFlow needs zero new hardware—it runs on existing management CPUs under 15 watts. "
        "On a 1,024-GPU evaporative site, recovering 5% of stalled compute returns roughly one million euros per year while saving 1.3 to 2.0 million liters of freshwater, "
        "inside an AI back-end switch market passing 100 billion dollars by 2030. "
        "We launch inside Nokia EDA with Tampere, UEF Joensuu, and CSC LUMI in Kajaani, then run our Phase 2 A/B experiment pairing fabric routing with DCGM State-of-Health "
        "before scaling to hyperscalers, telecoms, and green clouds. Make every bit, every core, and every watt count. Thank you.",
    )

    prs.save(str(OUTPUT_PPTX))
    print(f"Built template-free 4-slide pitch deck: {OUTPUT_PPTX}")
    print(f"Live Phase 1 metrics: {metrics}")
    return OUTPUT_PPTX


if __name__ == "__main__":
    build_deck()
