import os

APP_NAME    = "CuteTodo ☕"
APP_VERSION = "1.0.0"
WINDOW_W    = 1100
WINDOW_H    = 740
MIN_W       = 800
MIN_H       = 560

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
DATA_DIR    = os.path.join(BASE_DIR, "data")
EXPORT_DIR  = os.path.join(BASE_DIR, "exports")

TASKS_FILE    = os.path.join(DATA_DIR, "tasks.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")

PRIORITIES  = ["High", "Medium", "Low"]
CATEGORIES  = ["Personal", "Work", "Health", "Study", "Creative", "Other"]

SIDEBAR_W   = 220
CARD_RADIUS = 14

# Ensure dirs exist
for d in [DATA_DIR, EXPORT_DIR,
          os.path.join(EXPORT_DIR, "pdf"),
          os.path.join(EXPORT_DIR, "csv")]:
    os.makedirs(d, exist_ok=True)
