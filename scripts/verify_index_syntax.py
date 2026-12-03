"""
Verifies syntax of frontend/index.html and tests compilation using Babel.
"""

import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
TEST_BABEL = ROOT_DIR / "scripts" / "test_babel_compile.js"

def verify():
    print("Testing Babel compilation of frontend/index.html...")
    res = subprocess.run(["node", str(TEST_BABEL)], capture_output=True, text=True)
    print(res.stdout)
    if res.returncode != 0:
        print("[FAIL] Babel reported syntax errors:", res.stderr)
        sys.exit(1)
    else:
        print("[SUCCESS] frontend/index.html compiled cleanly with 0 syntax errors!")

if __name__ == "__main__":
    verify()
