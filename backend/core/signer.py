"""Bộ hàm tạo chữ ký số cho dữ liệu bytes/tệp tin (Module 1 - Người 1)."""

from core.crypto_utils import (
    b64_encode,
    get_algorithm_spec,
    load_private_key,
    public_key_fingerprint,
    serialize_public_key_pem,
    sha256_hex,
    utc_now_iso,
)
from core.models import AlgorithmType, SignaturePackage


def sign_bytes(
    data: bytes,
    private_key_pem: str,
    algorithm: AlgorithmType = "ecdsa",
) -> SignaturePackage:
    """Băm dữ liệu bằng SHA-256, ký bằng Private Key và đóng gói thành SignaturePackage."""
    if not isinstance(data, bytes):
        raise TypeError("Payload data must be bytes.")
    if not data:
        raise ValueError("Payload data cannot be empty.")

    # Kiểm tra thuật toán và nạp Private Key từ chuỗi PEM
    spec = get_algorithm_spec(algorithm)
    try:
        private_key = load_private_key(private_key_pem, spec.name)
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Invalid private key PEM format.") from exc

    # Tính mã băm SHA-256 của dữ liệu gốc và thực hiện ký số
    message_hash = sha256_hex(data)
    signature = spec.sign_fn(private_key, data)

    # Trích xuất Public Key tương ứng để đính kèm vào gói chữ ký phục vụ đối soát
    public_pem = serialize_public_key_pem(private_key.public_key())

    return SignaturePackage(
        algorithm=spec.name,
        message_hash=message_hash,
        signature_hex=signature.hex(),
        signature_b64=b64_encode(signature),
        public_key_pem=public_pem,
        fingerprint=public_key_fingerprint(public_pem),
        timestamp=utc_now_iso(),
    )
