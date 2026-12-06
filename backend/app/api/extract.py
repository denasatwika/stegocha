"""Endpoint ekstraksi + dekripsi. Layar Figma: 03 · Extract Pesan."""

from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.crypto.aead import AuthenticationError
from app.crypto.keys import from_hex
from app.schemas import ExtractResponse, Method
from app.services.extract_service import extract_message

router = APIRouter(prefix="/api/extract", tags=["extract"])


@router.post("", response_model=ExtractResponse)
def extract(
    stego: Annotated[UploadFile, File()],
    secret_key: Annotated[str, Form()],
    method: Annotated[Method, Form()] = "lsbmr",
) -> ExtractResponse:
    try:
        sk_r = from_hex(secret_key)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from None

    try:
        message = extract_message(stego.file.read(), sk_r, method)
    except AuthenticationError:
        return ExtractResponse(status="rejected", reason="authentication_failed")
    except ValueError:
        return ExtractResponse(status="rejected", reason="invalid_stego")
    return ExtractResponse(status="accepted", message=message)