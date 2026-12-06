"""Endpoint enkripsi + penyisipan. Layar Figma: 02 · Embed Pesan."""

import base64
from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.analysis.quality import quality_report
from app.crypto.keys import from_hex
from app.schemas import EmbedResponse, Method, QualityMetrics
from app.services.embed_service import embed_message

router = APIRouter(prefix="/api/embed", tags=["embed"])


@router.post("", response_model=EmbedResponse)
def embed(
    cover: Annotated[UploadFile, File()],
    public_key: Annotated[str, Form()],
    message: Annotated[str, Form()],
    method: Annotated[Method, Form()] = "lsbmr",
) -> EmbedResponse:
    cover_bytes = cover.file.read()
    try:
        pk_r = from_hex(public_key)
        result = embed_message(cover_bytes, pk_r, message, method)
        metrics = quality_report(cover_bytes, result.stego_png)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from None

    return EmbedResponse(
        stego_png=base64.b64encode(result.stego_png).decode("ascii"),
        payload_size=result.payload_size,
        capacity=result.capacity,
        metrics=QualityMetrics(**metrics),
    )