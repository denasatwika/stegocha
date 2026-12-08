"""Fungsi eksperimen batch. Satu sampel = satu cover x satu metode x satu rasio penyisipan."""

import csv
import statistics
import string
from pathlib import Path

import numpy as np

from app.analysis.quality import quality_report
from app.services.analysis_service import crypto_report, robustness_report, steganalysis_report
from app.services.embed_service import embed_message
from app.stego.image_io import load_channels
from app.stego.payload import capacity_bytes

METHODS = ("lsb", "lsbmr")
METHOD_LABELS = {"lsb": "LSB replacement", "lsbmr": "LSBMR (usulan)"}
ALPHABET = string.ascii_letters + string.digits

# Cermin dari frontend/src/lib/analysis.js. Ubah keduanya bersamaan.
CHI_SQUARE_THRESHOLD = 0.95
RS_THRESHOLD = 0.10

SUMMARY_METRICS = (
    "changes_per_bit", "mse", "psnr", "ssim", "chi_square_pvalue", "rs_estimate",
    "ber_jpeg_q95", "ber_noise_sigma_1", "ber_crop_10_persen",
)


def random_message(length: int, rng: np.random.Generator) -> str:
    indices = rng.integers(0, len(ALPHABET), size=length)
    return "".join(ALPHABET[i] for i in indices)


def evaluate(cover_png: bytes, cover_name: str, method: str, rate: float,
             keys: tuple[bytes, bytes], rng: np.random.Generator) -> dict:
    sk_r, pk_r = keys
    cover, _ = load_channels(cover_png)
    message = random_message(int(capacity_bytes(cover.size) * rate), rng)
    result = embed_message(cover_png, pk_r, message, method, rng)
    stego_png = result.stego_png
    stego, _ = load_channels(stego_png)

    row = {
        "cover": cover_name,
        "method": method,
        "rate": rate,
        "payload_bytes": result.payload_size,
        "changes_per_bit": int(np.count_nonzero(cover != stego)) / (result.payload_size * 8),
    }
    row.update(quality_report(cover_png, stego_png))
    row.update(steganalysis_report(stego_png))
    for item in robustness_report(stego_png, sk_r, method):
        row[f"ber_{item['attack']}"] = item["ber"]
        row[f"recovered_{item['attack']}"] = item["recovered"]
    scenarios = crypto_report(stego_png, sk_r, method)
    row["crypto_ok"] = all(s["status"] == s["expected"] for s in scenarios)
    return row


def is_detected(row: dict) -> bool:
    return row["chi_square_pvalue"] > CHI_SQUARE_THRESHOLD or row["rs_estimate"] >= RS_THRESHOLD


def summarize(rows: list[dict]) -> list[dict]:
    groups: dict[tuple[float, str], list[dict]] = {}
    for row in rows:
        groups.setdefault((row["rate"], row["method"]), []).append(row)

    summary = []
    for (rate, method) in sorted(groups, key=lambda key: (key[0], METHODS.index(key[1]))):
        items = groups[(rate, method)]
        entry = {"rate": rate, "method": method, "n": len(items)}
        for metric in SUMMARY_METRICS:
            values = [item[metric] for item in items]
            entry[f"{metric}_mean"] = statistics.fmean(values)
            entry[f"{metric}_std"] = statistics.stdev(values) if len(values) > 1 else 0.0
        entry["detected"] = sum(is_detected(item) for item in items)
        entry["crypto_ok"] = all(item["crypto_ok"] for item in items)
        summary.append(entry)
    return summary


def write_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _id(value: float, digits: int) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def _mean_std(entry: dict, metric: str, digits: int, scale: float = 1.0) -> str:
    mean = entry[f"{metric}_mean"] * scale
    std = entry[f"{metric}_std"] * scale
    return f"{_id(mean, digits)} ± {_id(std, digits)}"


def to_markdown(summary: list[dict]) -> str:
    header = (
        "| Rasio | Metode | Perubahan/bit | PSNR (dB) | SSIM | Estimasi RS | Terdeteksi "
        "| BER JPEG Q95 (%) | BER noise (%) | BER crop (%) | Kriptografi |"
    )
    lines = [header, "|" + "---|" * 11]
    for entry in summary:
        lines.append(
            f"| {entry['rate'] * 100:.0f}% | {METHOD_LABELS[entry['method']]} "
            f"| {_mean_std(entry, 'changes_per_bit', 3)} "
            f"| {_mean_std(entry, 'psnr', 2)} "
            f"| {_mean_std(entry, 'ssim', 4)} "
            f"| {_mean_std(entry, 'rs_estimate', 3)} "
            f"| {entry['detected']}/{entry['n']} "
            f"| {_mean_std(entry, 'ber_jpeg_q95', 1, 100)} "
            f"| {_mean_std(entry, 'ber_noise_sigma_1', 1, 100)} "
            f"| {_mean_std(entry, 'ber_crop_10_persen', 1, 100)} "
            f"| {'sesuai' if entry['crypto_ok'] else 'TIDAK sesuai'} |"
        )
    return "\n".join(lines) + "\n"