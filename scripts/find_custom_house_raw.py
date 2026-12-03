import json
import glob

print("Searching for Custom House geometry in data/...")
for path in glob.glob("data/**/*.json", recursive=True):
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        if "610966" in content or "Teach an Chustaim" in content:
            print(f"Found in {path}")
    except Exception:
        pass

