# AGENTS.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

A 30-day Python challenge tracker with two parts:

1. **Dashboard** — a static browser app (`index.html`, `app.js`, `styles.css`) that tracks progress across all 30 challenge days. No build step, no server, no dependencies. Open `index.html` directly in a browser or use VS Code Live Server.
2. **Per-day Python projects** — each challenge day lives in its own subdirectory (e.g. `shop-repair-order-generator/`). These are standalone Python CLI tools.

## Running the Dashboard

```
# No install needed — just open in a browser
start index.html        # Windows
open index.html         # macOS
xdg-open index.html     # Linux
```

There is no build, lint, or test tooling for the dashboard. It is vanilla HTML/CSS/JS with no bundler or framework.

## Python Sub-Projects

Each day's project is a self-contained Python CLI in its own directory with its own venv.

### Setup (using Day 1 as an example)

```
python -m venv shop-repair-order-generator/.venv
shop-repair-order-generator\.venv\Scripts\activate   # Windows
# source shop-repair-order-generator/.venv/bin/activate  # macOS/Linux
python -m pip install -U pip
pip install -r shop-repair-order-generator/requirements.txt
```

On Windows, if `python` is not found, use the launcher: `py -3` instead of `python`.

### Running

```
python shop-repair-order-generator/shoprepair.py      # Interactive CLI (Day 1 MVP)
python shop-repair-order-generator/main.py preview     # Placeholder/smoke test via argparse
```

## Architecture

### Dashboard (`app.js`)

- All state is a flat array of 30 day-objects stored in `localStorage` under key `python_challenge_dashboard_v1`.
- Each day-object has: `day`, `project`, `status` (`"not started"` | `"in progress"` | `"shipped"`), `hours`, `repoUrl`, `linkedinUrl`, `learned`.
- The `PROJECTS` array (hardcoded, 30 entries) is the single source of truth for day names. Imports are normalized against it — `day` and `project` fields are always overwritten from this array.
- Rendering is imperative: `renderTable()` rebuilds the `<tbody>` innerHTML on every state change; `renderSummary()` updates the metric cards and progress bar.
- Export/Import is JSON-based (`exportBackup` / `importBackupFile`). Import validates array length matches `PROJECTS.length` and sanitizes each entry via `normalizeImportedDay`.

### Python sub-projects (e.g. `shop-repair-order-generator/`)

- Stdlib-only by default (`dataclasses`, `pathlib`, `argparse`). External deps go in `requirements.txt` when needed.
- `shoprepair.py` is the interactive CLI entry point. `main.py` provides an argparse skeleton for future subcommands.
- Pricing logic uses constants at module level (`SEVERE_DAMAGE_LABOR_MULTIPLIER`, `EXPENSIVE_PART_SURCHARGE_PERCENT`, `METAL_PART_HANDLING_FEE`) — adjust these rather than hardcoding values in functions.
- `RepairOrder` subtotals and grand total are computed properties that call `labor_line_total()` / `part_line_total()` helper functions (which apply surcharges), not the `LaborLine.total` / `PartLine.total` base properties directly.
