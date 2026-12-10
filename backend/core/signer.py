"""Digital signature creation for bytes/files (Module 1 - Người 1)."""

from core.models import AlgorithmType, SignaturePackage


def sign_bytes(
    data: bytes,
    private_key_pem: str,
    algorithm: AlgorithmType = "ecdsa",
) -> SignaturePackage:
    """Hash data with SHA-256, sign with private_key_pem, and return SignaturePackage."""
    raise NotImplementedError("TODO (Module 1 - Người 1): Implement sign_bytes.")
