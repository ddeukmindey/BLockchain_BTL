"""Shared cryptographic primitives, algorithm registry, and encoding helpers."""

import base64
import hashlib
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa

from core.models import AlgorithmType


@dataclass(frozen=True)
class AlgorithmSpec:
    """Unified specification for asymmetric signature algorithms."""

    name: AlgorithmType
    key_bits: int
    key_type: type
    pub_type: type
    generate_key: Callable[[], Any]
    sign_fn: Callable[[Any, bytes], bytes]
    verify_fn: Callable[[Any, bytes, bytes], None]


def _rsa_pss_padding() -> padding.PSS:
    """Return standard RSA-PSS padding with SHA-256."""
    return padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH,
    )


ALGORITHM_REGISTRY: dict[AlgorithmType, AlgorithmSpec] = {
    "ecdsa": AlgorithmSpec(
        name="ecdsa",
        key_bits=256,
        key_type=ec.EllipticCurvePrivateKey,
        pub_type=ec.EllipticCurvePublicKey,
        generate_key=lambda: ec.generate_private_key(ec.SECP256K1()),
        sign_fn=lambda priv, data: priv.sign(data, ec.ECDSA(hashes.SHA256())),
        verify_fn=lambda pub, sig, data: pub.verify(sig, data, ec.ECDSA(hashes.SHA256())),
    ),
    "rsa": AlgorithmSpec(
        name="rsa",
        key_bits=2048,
        key_type=rsa.RSAPrivateKey,
        pub_type=rsa.RSAPublicKey,
        generate_key=lambda: rsa.generate_private_key(public_exponent=65537, key_size=2048),
        sign_fn=lambda priv, data: priv.sign(data, _rsa_pss_padding(), hashes.SHA256()),
        verify_fn=lambda pub, sig, data: pub.verify(sig, data, _rsa_pss_padding(), hashes.SHA256()),
    ),
}


def get_algorithm_spec(algorithm: AlgorithmType) -> AlgorithmSpec:
    """Look up an AlgorithmSpec by identifier or raise ValueError."""
    if algorithm not in ALGORITHM_REGISTRY:
        raise ValueError(f"Unsupported algorithm: {algorithm}")
    return ALGORITHM_REGISTRY[algorithm]


def sha256_hex(data: bytes) -> str:
    """Compute SHA-256 hex digest of raw bytes."""
    if not isinstance(data, bytes):
        raise TypeError("Input data must be bytes.")
    return hashlib.sha256(data).hexdigest()


def public_key_fingerprint(public_key_pem: str) -> str:
    """Compute a short deterministic fingerprint from a PEM public key."""
    return sha256_hex(public_key_pem.strip().encode("utf-8"))[:16]


def serialize_private_key_pem(private_key: Any) -> str:
    """Serialize a private key object to unencrypted PKCS8 PEM text."""
    return private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode("utf-8")


def serialize_public_key_pem(public_key: Any) -> str:
    """Serialize a public key object to SubjectPublicKeyInfo PEM text."""
    return public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")


def load_private_key(pem: str, algorithm: AlgorithmType) -> Any:
    """Load and type-check a PEM private key for the requested algorithm."""
    spec = get_algorithm_spec(algorithm)
    key = serialization.load_pem_private_key(pem.encode("utf-8"), password=None)
    if not isinstance(key, spec.key_type):
        raise ValueError(f"Provided private key does not match algorithm '{algorithm}'.")
    return key


def load_public_key(pem: str, algorithm: AlgorithmType) -> Any:
    """Load and type-check a PEM public key for the requested algorithm."""
    spec = get_algorithm_spec(algorithm)
    key = serialization.load_pem_public_key(pem.encode("utf-8"))
    if not isinstance(key, spec.pub_type):
        raise ValueError(f"Provided public key does not match algorithm '{algorithm}'.")
    return key


def b64_encode(data: bytes) -> str:
    """Encode raw bytes as a UTF-8 Base64 string."""
    return base64.b64encode(data).decode("ascii")


def decode_hex(hex_str: str) -> bytes:
    """Decode a hex string into raw bytes, raising ValueError if invalid."""
    return bytes.fromhex(hex_str.strip())


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat()
