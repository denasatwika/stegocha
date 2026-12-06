"""Model Pydantic untuk request/response API."""

from typing import Literal

from pydantic import BaseModel

Method = Literal["lsbmr", "lsb"]


class KeyPairResponse(BaseModel):
    public_key: str   # hex 64 karakter
    secret_key: str   # hex 64 karakter


class QualityMetrics(BaseModel):
    mse: float
    psnr: float | None  # None = citra identik (PSNR tak hingga)
    ssim: float


class EmbedResponse(BaseModel):
    stego_png: str      # PNG dalam base64
    payload_size: int
    capacity: int
    metrics: QualityMetrics


class ExtractResponse(BaseModel):
    status: Literal["accepted", "rejected"]
    message: str | None = None
    reason: Literal["authentication_failed", "invalid_stego"] | None = None

class SteganalysisResponse(BaseModel):
    chi_square_pvalue: float
    rs_estimate: float


class AttackResult(BaseModel):
    attack: str
    ber: float
    recovered: bool


class RobustnessResponse(BaseModel):
    results: list[AttackResult]


class CryptoScenario(BaseModel):
    scenario: str
    status: Literal["accepted", "rejected"]
    expected: Literal["accepted", "rejected"]


class CryptoResponse(BaseModel):
    results: list[CryptoScenario]