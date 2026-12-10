"""Digital signature verification and failure-stage classification (Module 2 - Người 2)."""

from cryptography.exceptions import InvalidSignature

from core.crypto_utils import (
    decode_hex,
    get_algorithm_spec,
    load_public_key,
    sha256_hex,
)
from core.models import AlgorithmType, VerifyResult


def verify_bytes(
    data: bytes,
    signature_hex: str,
    public_key_pem: str,
    algorithm: AlgorithmType = "ecdsa",
    expected_hash: str | None = None,
) -> VerifyResult:
    """Verify signature_hex over data using public_key_pem and classify any failure."""
    if not isinstance(data, bytes):
        raise TypeError("Payload data must be bytes.")
    if not data:
        return VerifyResult(
            is_valid=False,
            algorithm=algorithm,
            expected_hash=expected_hash,
            actual_hash="",
            failure_stage="malformed_input",
            detail="Payload data cannot be empty.",
        )
    if not signature_hex or not signature_hex.strip():
        return VerifyResult(
            is_valid=False,
            algorithm=algorithm,
            expected_hash=expected_hash,
            actual_hash=sha256_hex(data),
            failure_stage="malformed_input",
            detail="Signature hex cannot be empty.",
        )
    if not public_key_pem or not public_key_pem.strip():
        return VerifyResult(
            is_valid=False,
            algorithm=algorithm,
            expected_hash=expected_hash,
            actual_hash=sha256_hex(data),
            failure_stage="malformed_input",
            detail="Public key PEM cannot be empty.",
        )

    actual_hash = sha256_hex(data)
    if expected_hash is not None:
        normalized_expected = expected_hash.strip().lower()
        if len(normalized_expected) != 64:
            return VerifyResult(
                is_valid=False,
                algorithm=algorithm,
                expected_hash=normalized_expected,
                actual_hash=actual_hash,
                failure_stage="malformed_input",
                detail="Expected hash must be a 64-character SHA-256 hex digest.",
            )
        try:
            bytes.fromhex(normalized_expected)
        except ValueError:
            return VerifyResult(
                is_valid=False,
                algorithm=algorithm,
                expected_hash=normalized_expected,
                actual_hash=actual_hash,
                failure_stage="malformed_input",
                detail="Expected hash contains invalid hexadecimal characters.",
            )
        if normalized_expected != actual_hash:
            return VerifyResult(
                is_valid=False,
                algorithm=algorithm,
                expected_hash=normalized_expected,
                actual_hash=actual_hash,
                failure_stage="hash_mismatch",
                detail="Payload SHA-256 digest does not match the expected hash.",
            )

    try:
        spec = get_algorithm_spec(algorithm)
        public_key = load_public_key(public_key_pem, spec.name)
    except ValueError as exc:
        return VerifyResult(
            is_valid=False,
            algorithm=algorithm,
            expected_hash=expected_hash,
            actual_hash=actual_hash,
            failure_stage="malformed_input",
            detail=f"Invalid public key PEM or algorithm mismatch: {exc}",
        )

    try:
        signature = decode_hex(signature_hex)
        if not signature:
            raise ValueError("Signature is empty.")
    except ValueError as exc:
        return VerifyResult(
            is_valid=False,
            algorithm=algorithm,
            expected_hash=expected_hash,
            actual_hash=actual_hash,
            failure_stage="malformed_input",
            detail=f"Invalid signature hex: {exc}",
        )

    try:
        spec.verify_fn(public_key, signature, data)
    except InvalidSignature:
        return VerifyResult(
            is_valid=False,
            algorithm=algorithm,
            expected_hash=expected_hash,
            actual_hash=actual_hash,
            failure_stage="invalid_signature",
            detail="Cryptographic signature verification failed.",
        )

    return VerifyResult(
        is_valid=True,
        algorithm=algorithm,
        expected_hash=expected_hash,
        actual_hash=actual_hash,
        failure_stage="none",
        detail="Signature is valid.",
    )
