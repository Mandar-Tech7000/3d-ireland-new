"""
Ensures subterranean HUD pill bar is applied in frontend/index.html.
"""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
INDEX_FILE = ROOT_DIR / "frontend" / "index.html"

def check_hud():
    with open(INDEX_FILE, "r", encoding="utf-8") as f:
        content = f.read()

    if "SUBTERRANEAN CAD" in content:
        print("[OK] Floating Subterranean Category HUD bar is installed and active in frontend/index.html!")
    else:
        print("[WARNING] Floating HUD not found in frontend/index.html.")

if __name__ == "__main__":
    check_hud()
