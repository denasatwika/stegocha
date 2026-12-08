"""Eksperimen batch untuk tabel laporan (Tahap 13).

Menjalankan modul backend secara langsung (tanpa server HTTP) untuk setiap cover di
experiments/datasets/, kedua metode (LSB dan LSBMR), dan beberapa rasio penyisipan.
Hasil ditulis ke experiments/results/: raw.csv, summary.csv, dan summary.md.

Cara menjalankan (dari root proyek, dengan venv backend aktif):
    python experiments/run_all.py
"""

import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.crypto.keys import generate_keypair  # noqa: E402
from bench import METHODS, evaluate, summarize, to_markdown, write_csv  # noqa: E402

DATASET_DIR = ROOT / "experiments" / "datasets"
RESULTS_DIR = ROOT / "experiments" / "results"

EMBEDDING_RATES = (0.10, 0.50, 1.00)
SEED = 2026


def main() -> None:
    covers = sorted(DATASET_DIR.glob("*.png"))
    if not covers:
        raise SystemExit("Belum ada cover. Jalankan: python experiments/prepare_datasets.py")

    rng = np.random.default_rng(SEED)
    keys = generate_keypair()
    total = len(covers) * len(EMBEDDING_RATES) * len(METHODS)
    rows = []
    started = time.perf_counter()

    for cover_path in covers:
        cover_png = cover_path.read_bytes()
        for rate in EMBEDDING_RATES:
            for method in METHODS:
                print(f"[{len(rows) + 1:>2}/{total}] {cover_path.name} · {method} · {rate:.0%}", flush=True)
                rows.append(evaluate(cover_png, cover_path.name, method, rate, keys, rng))

    summary = summarize(rows)
    write_csv(rows, RESULTS_DIR / "raw.csv")
    write_csv(summary, RESULTS_DIR / "summary.csv")
    (RESULTS_DIR / "summary.md").write_text(to_markdown(summary), encoding="utf-8")

    print(f"\nSelesai dalam {time.perf_counter() - started:.0f} detik.\n")
    print(to_markdown(summary))


if __name__ == "__main__":
    main()