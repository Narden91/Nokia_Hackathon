---
name: uef-pitch-sync
description: >-
  Use this skill when updating Team Initial C's pitch slides, rebuilding
  Nokia_Pitch_Template_2026.pptx, adding screenshots/charts, or preparing final
  judge Q&A defense. Enforces UEF slide master coordinates, code-to-slide number
  parity, native Presenter View speaker notes, and writing-style rules.
---

# UEF Pitch Deck Synchronizer (Team Initial C)

Keep [Nokia_Pitch_Template_2026.pptx](../../../docs/presentation/Nokia_Pitch_Template_2026.pptx) synchronized with live code outputs in [scripts/build_pitch_deck.py](../../../scripts/build_pitch_deck.py).

## 1. UEF Slide Master Geometry Rules (Never Violate)

[Nokia_Pitch_Template_2026.pptx](../../../docs/presentation/Nokia_Pitch_Template_2026.pptx) (`13.333" x 7.5"`) carries UEF branding on the left margin of content layouts:
- **Slide 1 (`prs.slide_masters[0].slide_layouts[0]` — Title Slide 1):** Place text at `left = 1.05"`, `width <= 11.20"`. Include Team Initial C (`Emanuele Nardone, Chivintar Amenty, Nikita Solonovich`) and `04/12/2026`.
- **Slides 2–6 & 8–10 (`prs.slide_masters[1].slide_layouts[3]` — Title only):**
  - **Hard left margin:** Every content shape must have `left >= 1.65"` and `left + width <= 12.38"` so nothing collides with the UEF left margin graphic.
  - **Vertical zones:** Declarative title (`y = 0.52"`), section kicker (`y = 1.38"`), lead sentence (`y = 1.78"`), cards/tables/figures (`y = 2.58"..5.74"`), takeaway (`y = 6.10"`), footer placeholders (`y = 6.80"`).
- **Slide 7 (`prs.slide_masters[2].slide_layouts[2]` — Turquoise Layout):** Top header (`y = 0.82"..1.68"`) and bottom bar (`y = 6.25"..6.68"`) sit over turquoise fill—always set font color to `#FFFFFF` there and `#111111` / `#005D7B` in the middle white band (`y = 1.94"..5.60"`).
- **Native Speaker Notes:** `UEF_Seminar_2.pptx` has an empty `notes_master` placeholder list; always preserve `notes_proto = deepcopy(prs.slides[0].notes_slide.notes_placeholder._element)` before clearing slides so Presenter View renders speaker notes cleanly.

## 2. Zero-Drift Number Parity Protocol

1. Never type invented percentages or decimals into slide strings.
2. Import your active solver function inside `scripts/build_pitch_deck.py` (or read `outputs/latest_run_*.json`) and format Slide 3, Slide 5, and Slide 6 numbers directly from computed variables.
3. Check percentage math: `(before - after) / before * 100.0`. State sample/episode count (`N = 200 seeded runs` or held-out test split size) in the Slide 6 lead line.
4. On Slide 4, state explicitly **why Nokia's network/edge/fabric stack beats a standalone cloud web app** for the chosen archetype.

## 3. Mandatory Verification Before Finishing

Run these two checks after every edit to `scripts/build_pitch_deck.py`:
1. Rebuild deck: `python scripts/build_pitch_deck.py`
2. Verify bounds, notes, and style rules (zero overlaps, `left >= 1.60"` on Master 1 slides, speaker notes present on Slides 1–7, and zero banned words from `C:/Users/emanu/.claude/docs/writing-style.md`).
