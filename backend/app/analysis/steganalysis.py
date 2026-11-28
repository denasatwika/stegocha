"""Security: ketahanan terhadap steganalisis."""

import numpy as np


def chi_square_pvalue(channels: np.ndarray) -> float:
    """Chi-square attack (Westfeld & Pfitzmann) pada histogram pasangan (2k, 2k+1).

    p-value mendekati 1 berarti pasangan seimbang, indikasi LSB replacement.
    """
    raise NotImplementedError  # Tahap 10


def rs_estimate(image: np.ndarray) -> float:
    """RS analysis (Fridrich dkk.): estimasi rasio penyisipan dalam [0, 1]."""
    raise NotImplementedError  # Tahap 10
