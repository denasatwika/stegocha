"""Eksperimen batch untuk tabel laporan (Tahap 13).

Menjalankan modul backend secara langsung (tanpa server HTTP) untuk setiap cover di
experiments/datasets/, kedua metode (LSB dan LSBMR), dan beberapa rasio penyisipan.
Hasil ditulis ke experiments/results/ sebagai CSV.

Cara menjalankan (dari root proyek, dengan venv backend aktif):
    python experiments/run_all.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

DATASET_DIR = ROOT / "experiments" / "datasets"
RESULTS_DIR = ROOT / "experiments" / "results"

METHODS = ("lsb", "lsbmr")
EMBEDDING_RATES = (0.10, 0.50, 1.00)


def main() -> None:
    # TODO (Tahap 13):
    #   for cover in DATASET_DIR.glob("*.png"):
    #       for method in METHODS:
    #           for rate in EMBEDDING_RATES:
    #               embed pesan acak sepanjang rate x kapasitas
    #               catat MSE, PSNR, SSIM, p-value chi-square, estimasi RS
    #               jalankan serangan (JPEG Q95, noise, crop) lalu catat BER
    #   tulis ke RESULTS_DIR / "results.csv"
    raise NotImplementedError


if __name__ == "__main__":
    main()
