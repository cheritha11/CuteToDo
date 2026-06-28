# ☕ CuteTodo

A cozy, aesthetic task manager built with **Flet** (Python).  
Paper-style cards · warm coffee palette · smooth animations · CSV & PDF export.

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
python main.py
```

---

## Project Structure

```
CuteTodo/
├── main.py               ← Entry point + full UI (Flet)
├── config.py             ← Window size, paths, constants
├── requirements.txt
│
├── models/
│   └── task.py           ← Task dataclass
│
├── core/
│   ├── task_manager.py   ← Add / delete / filter / stats
│   ├── storage.py        ← JSON load & save
│   └── export.py         ← CSV + PDF export
│
├── themes/
│   └── colors.py         ← Full colour palette
│
├── data/
│   ├── tasks.json        ← Auto-created on first run
│   └── settings.json
│
└── exports/
    ├── csv/
    └── pdf/
```

---

## Features

| Feature | Details |
|---|---|
| **Paper cards** | Rounded, shadowed cards with priority dot & category chip |
| **Animated check** | Bounce-out scale animation on check/uncheck |
| **Add / Edit dialog** | Floating paper modal with title, category, priority, due date, note |
| **Delete confirm** | Confirmation dialog before permanent delete |
| **Filters** | All · Pending · Done · Overdue · per-Category |
| **Search** | Live search across title and note fields |
| **Stats banner** | Total / Done / Pending / Overdue + animated progress bar |
| **CSV export** | One-click export to `exports/csv/` |
| **PDF export** | Styled table PDF to `exports/pdf/` (needs reportlab) |
| **Auto-save** | Every change is persisted to `data/tasks.json` |

---

## Colour Palette

| Name | Hex |
|---|---|
| Background | `#D8C3AE` |
| Dark Brown | `#5D4037` |
| Paper | `#F7EFE5` |
| Coffee Brown | `#8D5A44` |
| Shadow | `#BFA58D` |

---

## Package as Desktop App

```bash
# Windows / macOS / Linux executable
pip install pyinstaller
flet pack main.py --name CuteTodo --icon assets/icons/icon.ico
```

## Deploy as Web App

```bash
flet run --web --port 8080 main.py
```

---

## Dependencies

- **flet** ≥ 0.21 — UI framework (Flutter-powered Python)
- **reportlab** ≥ 4.0 — PDF export (optional, app works without it)
