"""Keypair generation and fingerprint helpers (Module 1 - Người 1)."""

from core.crypto_utils import (
    get_algorithm_spec,
    public_key_fingerprint,
    serialize_private_key_pem,
    serialize_public_key_pem,
)
from core.models import AlgorithmType, KeyPairInfo


def generate_keypair(algorithm: AlgorithmType = "ecdsa") -> KeyPairInfo:
    """Generate an asymmetric keypair and return PEM strings with fingerprint."""
    spec = get_algorithm_spec(algorithm)
    private_key = spec.generate_key()
    public_key = private_key.public_key()

    private_pem = serialize_private_key_pem(private_key)
    public_pem = serialize_public_key_pem(public_key)

    return KeyPairInfo(
        algorithm=spec.name,
        public_key_pem=public_pem,
        private_key_pem=private_pem,
        fingerprint=public_key_fingerprint(public_pem),
        key_bits=spec.key_bits,
    )
