"""Menyalin citra uji natural bebas hak cipta dari scikit-image ke experiments/datasets/.

Cara menjalankan (dari root proyek, venv backend aktif):
    python experiments/prepare_datasets.py
"""

from pathlib import Path

from PIL import Image
from skimage import data

DATASET_DIR = Path(__file__).resolve().parent / "datasets"

# Hanya citra yang aslinya lossless. Citra asal JPEG (rocket, retina, hubble)
# membawa artefak kompresi yang mengganggu steganalisis.
COVERS = {
    "astronaut": data.astronaut,
    "chelsea": data.chelsea,
    "coffee": data.coffee,
    "immunohistochemistry": data.immunohistochemistry,
}


def main() -> None:
    DATASET_DIR.mkdir(exist_ok=True)
    for name, load in COVERS.items():
        path = DATASET_DIR / f"{name}.png"
        Image.fromarray(load()).save(path)
        print(f"ditulis {path.relative_to(DATASET_DIR.parents[1])}")


if __name__ == "__main__":
    main()