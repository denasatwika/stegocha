"""Mode demo untuk presentasi: build frontend, lalu satu server FastAPI di http://localhost:8000.

Cara menjalankan (dari root proyek, venv backend aktif):
    python run_demo.py
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FRONTEND = ROOT / "frontend"
BACKEND = ROOT / "backend"
PORT = 8000


def main() -> None:
    npm = "npm.cmd" if os.name == "nt" else "npm"
    if not (FRONTEND / "node_modules").is_dir():
        print("0/2 Memasang dependensi frontend…", flush=True)
        subprocess.run([npm, "ci"], cwd=FRONTEND, check=True)

    print("1/2 Build frontend…", flush=True)
    subprocess.run([npm, "run", "build"], cwd=FRONTEND, check=True)

    print(f"2/2 Buka http://localhost:{PORT}  (Ctrl+C untuk berhenti)", flush=True)
    try:
        subprocess.run([sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(PORT)], cwd=BACKEND)
    except KeyboardInterrupt:
        print("\nServer dihentikan.")


if __name__ == "__main__":
    main()