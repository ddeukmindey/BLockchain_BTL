"""API routes for signature verification (Module 3) and attack simulation (Module 4) (/api/verify/*)."""

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from core.models import (
    AlgorithmType,
    AttackSimRequest,
    AttackSimulationResult,
    VerifyMessageRequest,
    VerifyResult,
)
from core.tamper_simulator import simulate_attack
from core.verifier import verify_bytes

router = APIRouter(prefix="/api/verify", tags=["Module 3 & 4 - Verification & Attack Sim"])


@router.post("/message", response_model=VerifyResult)
def api_verify_message(payload: VerifyMessageRequest) -> VerifyResult:
    """Verify a digital signature for a UTF-8 text message."""
    try:
        return verify_bytes(
            data=payload.message.encode("utf-8"),
            signature_hex=payload.signature_hex,
            public_key_pem=payload.public_key_pem,
            algorithm=payload.algorithm,
            expected_hash=payload.expected_hash,
        )
    except NotImplementedError as exc:
        raise HTTPException(status_code=501, detail=str(exc)) from exc
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/file", response_model=VerifyResult)
async def api_verify_file(
    file: UploadFile = File(...),
    signature_hex: str = Form(...),
    public_key_pem: str = Form(...),
    algorithm: AlgorithmType = Form("ecdsa"),
    expected_hash: str | None = Form(None),
) -> VerifyResult:
    """Verify a digital signature for an uploaded file."""
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded file cannot be empty.")
    try:
        return verify_bytes(
            data=data,
            signature_hex=signature_hex,
            public_key_pem=public_key_pem,
            algorithm=algorithm,
            expected_hash=expected_hash,
        )
    except NotImplementedError as exc:
        raise HTTPException(status_code=501, detail=str(exc)) from exc
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/simulate-attack", response_model=AttackSimulationResult)
def api_simulate_attack(payload: AttackSimRequest) -> AttackSimulationResult:
    """Simulate tampering with message, signature, or public key."""
    try:
        return simulate_attack(
            message=payload.message,
            package=payload.package,
            attack_type=payload.attack_type,
        )
    except NotImplementedError as exc:
        raise HTTPException(status_code=501, detail=str(exc)) from exc
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
