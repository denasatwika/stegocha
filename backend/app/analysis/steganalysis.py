"""Security: ketahanan terhadap steganalisis."""

import numpy as np
from scipy.stats import chi2

MASK = np.array([0, 1, 1, 0])  # balik dua piksel tengah dari grup 4 piksel


def chi_square_pvalue(channels: np.ndarray) -> float:
    if channels.dtype != np.uint8:
        raise ValueError(f"kanal harus bertipe uint8, diterima {channels.dtype}")

    histogram = np.bincount(channels.reshape(-1), minlength=256).astype(np.float64)
    even, odd = histogram[0::2], histogram[1::2]
    expected = (even + odd) / 2
    used = expected > 0

    degrees_of_freedom = int(used.sum()) - 1
    if degrees_of_freedom < 1:
        raise ValueError("histogram terlalu sempit untuk uji chi-square")

    statistic = np.sum((even[used] - expected[used]) ** 2 / expected[used])
    return float(chi2.sf(statistic, degrees_of_freedom))


def _flip(values: np.ndarray, direction: int) -> np.ndarray:
    """F1: 0<->1, 2<->3, ...   F-1: -1<->0, 1<->2, ...   F0: identitas."""
    if direction == 1:
        return values ^ 1
    if direction == -1:
        return ((values + 1) ^ 1) - 1
    return values


def _smoothness(groups: np.ndarray) -> np.ndarray:
    return np.abs(np.diff(groups, axis=1)).sum(axis=1)


def _regular_singular(plane: np.ndarray, mask: np.ndarray) -> tuple[float, float]:
    width = plane.shape[1] - plane.shape[1] % len(mask)
    groups = plane[:, :width].reshape(-1, len(mask))
    flipped = np.column_stack([_flip(groups[:, j], m) for j, m in enumerate(mask)])
    before, after = _smoothness(groups), _smoothness(flipped)
    return float(np.mean(after > before)), float(np.mean(after < before))


def _estimate_plane(plane: np.ndarray) -> float:
    r_m, s_m = _regular_singular(plane, MASK)
    r_nm, s_nm = _regular_singular(plane, -MASK)
    r_m1, s_m1 = _regular_singular(plane ^ 1, MASK)
    r_nm1, s_nm1 = _regular_singular(plane ^ 1, -MASK)

    d0, d1 = r_m - s_m, r_m1 - s_m1
    dn0, dn1 = r_nm - s_nm, r_nm1 - s_nm1
    a = 2 * (d1 + d0)
    b = dn0 - dn1 - d1 - 3 * d0
    c = d0 - dn0

    if abs(a) < 1e-12:
        z = -c / b if b != 0 else 0.0
    else:
        discriminant = b * b - 4 * a * c
        if discriminant < 0:
            return 0.0
        root = np.sqrt(discriminant)
        z = min(((-b + root) / (2 * a), (-b - root) / (2 * a)), key=abs)
    return z / (z - 0.5)


def rs_estimate(image: np.ndarray) -> float:
    if image.ndim != 3 or image.shape[2] != 3:
        raise ValueError(f"RS analysis membutuhkan citra (H, W, 3), diterima {image.shape}")
    planes = image.astype(np.int64)
    estimates = [_estimate_plane(planes[:, :, c]) for c in range(3)]
    return float(np.clip(np.mean(estimates), 0.0, 1.0))