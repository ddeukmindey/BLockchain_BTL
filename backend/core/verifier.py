"""Digital signature verification and failure-stage classification (Module 2 - Người 2)."""

from core.models import AlgorithmType, VerifyResult


def verify_bytes(
    data: bytes,
    signature_hex: str,
    public_key_pem: str,
    algorithm: AlgorithmType = "ecdsa",
    expected_hash: str | None = None,
) -> VerifyResult:
    """Verify signature_hex over data using public_key_pem and classify any failure."""
    raise NotImplementedError("TODO (Module 2 - Người 2): Implement verify_bytes.")
