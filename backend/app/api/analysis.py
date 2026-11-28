"""Endpoint analisis dan pengujian. Layar Figma: 04 · Analisis & Pengujian."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/analysis", tags=["analysis"])

# TODO (Tahap 11):
#   POST /api/analysis/quality      cover + stego        -> MSE, PSNR, SSIM
#   POST /api/analysis/steganalysis stego                -> p-value chi-square, estimasi RS
#   POST /api/analysis/robustness   stego + sk_R         -> BER & status pulih per serangan
#   POST /api/analysis/crypto       stego + sk_R         -> hasil skenario kunci salah,
#                                                           bit flip, header diubah, replay
