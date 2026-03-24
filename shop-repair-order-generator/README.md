# Shop Repair Order Generator

Small Python CLI for **Day 1** of the 30-day challenge: build a repair order (RO) from typed input and print or save a clean document.

## Setup (tomorrow morning)

From this folder:

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -U pip
# pip install -r requirements.txt   # when you add deps
python main.py preview
```

On Windows, if `python` is not found, try the launcher: `py -3 -m venv .venv` then `.venv\Scripts\activate` and `python main.py preview`.

## What “done” can mean (MVP)

1. **RO header** — shop name (constant or config), RO number, date, customer name, phone, vehicle (year/make/model or VIN stub), mileage.
2. **Line items**
   - **Labor**: description, hours, labor rate → line total.
   - **Parts**: description, quantity, unit price → line total.
3. **Totals** — subtotal labor, subtotal parts, optional tax %, grand total.
4. **Output** — readable plain text to the terminal **and** `repair_order_<ro#>_<date>.txt` (or JSON if you prefer machine-readable first).

Stretch: read defaults from a small `config.json`; validate numbers; duplicate last RO as template.

## Design notes

- **Stdlib first** keeps the project portable (`argparse`, `dataclasses`, `pathlib`, `json`).
- **Single module or tiny package** is enough: e.g. `models.py` (dataclasses) + `render.py` (format string) + `main.py` (CLI).
- **Input style**: interactive prompts (`input()`) are fastest to ship; flags like `--customer "..."` are nice for scripting later.

## Link to the dashboard

When you ship, paste the repo URL into **Day 1 → Repo URL** on the challenge dashboard and mark status **Done**.
