# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app (debug mode, no auto-reloader to avoid double cache init)
python app.py
```

App runs at `http://127.0.0.1:5000`.

## Architecture

Single-page Flask dashboard for Brazilian stocks (B3).

**Data flow:**
1. `data.py` — fetches OHLCV history and metrics from [brapi.dev](https://brapi.dev) API for each ticker in `TICKERS`. Returns a list of dicts with a `history` DataFrame plus computed metrics (MA20/50/200, variations, 52w range, logo URL).
2. `app.py` — caches `get_all_stocks()` for 5 minutes via `flask-caching`. Converts each stock's DataFrame into a Plotly candlestick JSON figure via `build_figure()`. Passes `stocks` (metrics) and `charts` (Plotly JSON) to the template.
3. `templates/index.html` — renders one card + one Plotly chart per stock. Chart divs have class `plotly-chart` so the theme toggle script can find them via `querySelectorAll`.
4. `templates/base.html` — Bootstrap 5 dark layout, Plotly CDN, theme toggle button. Theme (dark/light) is persisted in `localStorage` and applied on load via `applyTheme()`, which also calls `Plotly.relayout` on all `.plotly-chart` divs to update colors.

**Adding a new ticker:** add it to the `TICKERS` dict in `data.py` — no other changes needed.

**Theme system:** CSS class `light-mode` on `<body>` + Bootstrap `data-bs-theme="light"` on `<html>` control the light theme. Chart colors are updated client-side via `Plotly.relayout` in `base.html`.

## GitHub

Repository: https://github.com/Zomparelli/ProjetoClaudeCode

**Auto-push:** a `post-commit` git hook pushes to `origin/main` automatically after every commit. No manual `git push` needed.

**Workflow for updates:**
```bash
git add <files>
git commit -m "description of change"
# push happens automatically via .git/hooks/post-commit
```

**Requirements:**
- GitHub CLI (`gh`) installed and authenticated (`gh auth status`)
- Remote `origin` points to `https://github.com/Zomparelli/ProjetoClaudeCode.git`

**Whenever making changes to the project, always commit and let the hook push to GitHub.**
