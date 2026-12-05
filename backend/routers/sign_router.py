"""Module 1 API routes: key generation and digital signing (/api/sign/*)."""

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from core.key_manager import generate_keypair
from core.models import (
    AlgorithmType,
    KeyGenRequest,
    KeyPairInfo,
    SignaturePackage,
    SignMessageRequest,
)
from core.signer import sign_bytes

router = APIRouter(prefix="/api/sign", tags=["Module 1 - Signing"])


@router.post("/generate-keys", response_model=KeyPairInfo)
def api_generate_keys(payload: KeyGenRequest) -> KeyPairInfo:
    """Generate a new ECDSA or RSA keypair."""
    try:
        return generate_keypair(payload.algorithm)
    except NotImplementedError as exc:
        raise HTTPException(status_code=501, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/message", response_model=SignaturePackage)
def api_sign_message(payload: SignMessageRequest) -> SignaturePackage:
    """Sign a UTF-8 text message using the provided private key."""
    try:
        return sign_bytes(
            data=payload.message.encode("utf-8"),
            private_key_pem=payload.private_key_pem,
            algorithm=payload.algorithm,
        )
    except NotImplementedError as exc:
        raise HTTPException(status_code=501, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/file", response_model=SignaturePackage)
async def api_sign_file(
    file: UploadFile = File(...),
    private_key_pem: str = Form(...),
    algorithm: AlgorithmType = Form("ecdsa"),
) -> SignaturePackage:
    """Sign an uploaded binary/text file using the provided private key."""
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded file cannot be empty.")
    try:
        return sign_bytes(
            data=data,
            private_key_pem=private_key_pem,
            algorithm=algorithm,
        )
    except NotImplementedError as exc:
        raise HTTPException(status_code=501, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
