"""Bộ hàm sinh cặp khóa bất đối xứng và mã định danh khóa (Module 1 - Người 1)."""

from core.crypto_utils import (
    get_algorithm_spec,
    public_key_fingerprint,
    serialize_private_key_pem,
    serialize_public_key_pem,
)
from core.models import AlgorithmType, KeyPairInfo


def generate_keypair(algorithm: AlgorithmType = "ecdsa") -> KeyPairInfo:
    """Sinh cặp khóa (Private Key, Public Key) theo thuật toán chọn và trả về PEM kèm Fingerprint."""
    # Lấy hàm sinh khóa và số bit tương ứng từ bảng ALGORITHM_REGISTRY
    spec = get_algorithm_spec(algorithm)
    private_key = spec.generate_key()
    public_key = private_key.public_key()

    # Chuyển đổi cặp khóa sang định dạng văn bản PEM để gửi qua API / lưu file
    private_pem = serialize_private_key_pem(private_key)
    public_pem = serialize_public_key_pem(public_key)

    return KeyPairInfo(
        algorithm=spec.name,
        public_key_pem=public_pem,
        private_key_pem=private_pem,
        fingerprint=public_key_fingerprint(public_pem),
        key_bits=spec.key_bits,
    )
