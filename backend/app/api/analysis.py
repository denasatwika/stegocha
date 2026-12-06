"""Endpoint analisis dan pengujian. Layar Figma: 04 · Analisis & Pengujian."""

from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.analysis.quality import quality_report
from app.crypto.keys import from_hex
from app.schemas import (
    CryptoResponse,
    Method,
    QualityMetrics,
    RobustnessResponse,
    SteganalysisResponse,
)
from app.services.analysis_service import crypto_report, robustness_report, steganalysis_report

router = APIRouter(prefix="/api/analysis", tags=["analysis"])

StegoFile = Annotated[UploadFile, File()]
SecretKey = Annotated[str, Form()]
MethodField = Annotated[Method, Form()]


def _bad_request(error: ValueError) -> HTTPException:
    return HTTPException(status_code=400, detail=str(error))


@router.post("/quality", response_model=QualityMetrics)
def quality(cover: Annotated[UploadFile, File()], stego: StegoFile) -> QualityMetrics:
    try:
        return QualityMetrics(**quality_report(cover.file.read(), stego.file.read()))
    except ValueError as error:
        raise _bad_request(error) from None


@router.post("/steganalysis", response_model=SteganalysisResponse)
def steganalysis(stego: StegoFile) -> SteganalysisResponse:
    try:
        return SteganalysisResponse(**steganalysis_report(stego.file.read()))
    except ValueError as error:
        raise _bad_request(error) from None


@router.post("/robustness", response_model=RobustnessResponse)
def robustness(stego: StegoFile, secret_key: SecretKey,
               method: MethodField = "lsbmr") -> RobustnessResponse:
    try:
        results = robustness_report(stego.file.read(), from_hex(secret_key), method)
    except ValueError as error:
        raise _bad_request(error) from None
    return RobustnessResponse(results=results)


@router.post("/crypto", response_model=CryptoResponse)
def crypto(stego: StegoFile, secret_key: SecretKey,
           method: MethodField = "lsbmr") -> CryptoResponse:
    try:
        results = crypto_report(stego.file.read(), from_hex(secret_key), method)
    except ValueError as error:
        raise _bad_request(error) from None
    return CryptoResponse(results=results)