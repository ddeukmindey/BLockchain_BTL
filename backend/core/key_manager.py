"""Keypair generation and fingerprint helpers (Module 1 - Người 1)."""

from core.models import AlgorithmType, KeyPairInfo


def generate_keypair(algorithm: AlgorithmType = "ecdsa") -> KeyPairInfo:
    """Generate an asymmetric keypair and return PEM strings with fingerprint."""
    raise NotImplementedError("TODO (Module 1 - Người 1): Implement generate_keypair.")
