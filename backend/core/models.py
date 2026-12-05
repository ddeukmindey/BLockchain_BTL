"""Shared Pydantic schemas (API & Module Contract) for Backend and Frontend."""

from typing import Literal

from pydantic import BaseModel, Field

AlgorithmType = Literal["ecdsa", "rsa"]
FailureStage = Literal[
    "none",
    "hash_mismatch",
    "invalid_signature",
    "wrong_key",
    "malformed_input",
]
AttackType = Literal["tamper_message", "forge_signature", "wrong_public_key"]


class KeyGenRequest(BaseModel):
    """Request payload for asymmetric keypair generation."""

    algorithm: AlgorithmType = "ecdsa"


class KeyPairInfo(BaseModel):
    """Generated asymmetric keypair metadata and PEM strings."""

    algorithm: AlgorithmType
    public_key_pem: str
    private_key_pem: str
    fingerprint: str
    key_bits: int


class SignMessageRequest(BaseModel):
    """Request payload for signing a UTF-8 text message."""

    message: str = Field(..., min_length=1)
    private_key_pem: str = Field(..., min_length=1)
    algorithm: AlgorithmType = "ecdsa"


class SignaturePackage(BaseModel):
    """Standardized signed payload package (.sig.json)."""

    algorithm: AlgorithmType
    message_hash: str
    signature_hex: str
    signature_b64: str
    public_key_pem: str
    fingerprint: str
    timestamp: str


class VerifyMessageRequest(BaseModel):
    """Request payload for verifying a UTF-8 message against a signature."""

    message: str = Field(..., min_length=1)
    signature_hex: str = Field(..., min_length=1)
    public_key_pem: str = Field(..., min_length=1)
    algorithm: AlgorithmType = "ecdsa"
    expected_hash: str | None = None


class VerifyResult(BaseModel):
    """Detailed verification result with hash comparison and failure stage."""

    is_valid: bool
    algorithm: AlgorithmType
    expected_hash: str | None = None
    actual_hash: str
    failure_stage: FailureStage
    detail: str


class AttackSimRequest(BaseModel):
    """Request payload for simulating an integrity/authenticity attack."""

    message: str = Field(..., min_length=1)
    package: SignaturePackage
    attack_type: AttackType


class AttackSimulationResult(BaseModel):
    """Comparison of verification status before and after a simulated attack."""

    attack_type: AttackType
    original_valid: bool
    attacked_valid: bool
    verify_result: VerifyResult
    mutated_preview: str
