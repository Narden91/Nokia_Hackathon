---
name: developing-with-streamlit
description: "Use for creating, editing, styling, caching, and testing Streamlit 1.63+ dashboards in src/app.py."
---

# Developing with Streamlit (Lean Hackathon Bundle)

## Key Streamlit 1.63 Rules

- Never use deprecated `use_container_width`; pass `width="stretch"` or `width="content"`.
- Configure colors via [.streamlit/config.toml](../../../.streamlit/config.toml) instead of raw HTML/CSS blocks.
- Use `st.container(border=True)` for KPI and group cards.
- Wrap file loading and benchmark computation in `@st.cache_data(max_entries=...)`.
- Keep business and math logic in `src/simulator.py` and `src/solvers.py`, leaving `src/app.py` as a clean view layer.
- Test UI behavior headlessly via `streamlit.testing.v1.AppTest`.

## Focused Reference Map

All paths below live in `references/` next to this `SKILL.md`:

| Need | Reference File |
| :--- | :--- |
| Core patterns, caching, forms, fragments, state | `references/best-practices.md` |
| Fast reruns, `@st.cache_data`, `@st.fragment` | `references/performance.md` |
| KPI cards, metrics, dashboard grids | `references/dashboards.md` |
| Columns, containers, expanders, sidebar | `references/layouts.md` |
| Tables (`st.dataframe`, `st.table`) and charts | `references/data-display.md` |
| Selectboxes, segmented controls, pills, toggles | `references/selection-widgets.md` |
| `st.session_state`, callbacks, query params | `references/session-state.md` |
| Visual hierarchy, Material icons, spacing | `references/design.md` |
| `.streamlit/config.toml` colors and fonts | `references/theme.md` |
| Markdown badges, colored text, LaTeX | `references/markdown.md` |
| Separating UI from solver modules | `references/code-organization.md` |
| Public `st.*` signatures and `streamlit docs` CLI | `references/api-reference.md` |
| CLI flags (`streamlit run`) | `references/cli.md` |
| Headless `AppTest` checks | `references/testing.md` |
