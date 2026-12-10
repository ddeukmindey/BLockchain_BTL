"""Các hàm mật mã nền tảng dùng chung, bảng cấu hình thuật toán và hàm mã hóa/giải mã."""

import base64
import hashlib
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

from core.models import AlgorithmType


@dataclass(frozen=True)
class AlgorithmSpec:
    """Đặc tả chuẩn hóa cho thuật toán chữ ký số bất đối xứng ECDSA."""

    name: AlgorithmType
    key_bits: int
    key_type: type
    pub_type: type
    generate_key: Callable[[], Any]
    sign_fn: Callable[[Any, bytes], bytes]
    verify_fn: Callable[[Any, bytes, bytes], None]


# Bảng cấu hình thuật toán dùng chung cho luồng tạo khóa, ký và xác minh (ECDSA secp256k1)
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
}


def get_algorithm_spec(algorithm: AlgorithmType) -> AlgorithmSpec:
    """Tra cứu cấu hình thuật toán ('ecdsa'), báo ValueError nếu không hợp lệ."""
    if algorithm not in ALGORITHM_REGISTRY:
        raise ValueError(f"Unsupported algorithm: {algorithm}")
    return ALGORITHM_REGISTRY[algorithm]


def sha256_hex(data: bytes) -> str:
    """Tính mã băm SHA-256 của dữ liệu bytes và trả về chuỗi hex 64 ký tự."""
    if not isinstance(data, bytes):
        raise TypeError("Input data must be bytes.")
    return hashlib.sha256(data).hexdigest()


def public_key_fingerprint(public_key_pem: str) -> str:
    """Tạo mã định danh ngắn (16 ký tự đầu của SHA-256) từ Public Key dạng PEM."""
    return sha256_hex(public_key_pem.strip().encode("utf-8"))[:16]


def serialize_private_key_pem(private_key: Any) -> str:
    """Xuất đối tượng Private Key sang chuỗi PEM chuẩn PKCS#8 (không mã hóa mật khẩu)."""
    return private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode("utf-8")


def serialize_public_key_pem(public_key: Any) -> str:
    """Xuất đối tượng Public Key sang chuỗi PEM chuẩn SubjectPublicKeyInfo (SPKI)."""
    return public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")


def load_private_key(pem: str, algorithm: AlgorithmType) -> Any:
    """Đọc chuỗi PEM thành Private Key và kiểm tra đúng loại khóa của thuật toán yêu cầu."""
    spec = get_algorithm_spec(algorithm)
    key = serialization.load_pem_private_key(pem.encode("utf-8"), password=None)
    if not isinstance(key, spec.key_type):
        raise ValueError(f"Provided private key does not match algorithm '{algorithm}'.")
    return key


def load_public_key(pem: str, algorithm: AlgorithmType) -> Any:
    """Đọc chuỗi PEM thành Public Key và kiểm tra đúng loại khóa của thuật toán yêu cầu."""
    spec = get_algorithm_spec(algorithm)
    key = serialization.load_pem_public_key(pem.encode("utf-8"))
    if not isinstance(key, spec.pub_type):
        raise ValueError(f"Provided public key does not match algorithm '{algorithm}'.")
    return key


def b64_encode(data: bytes) -> str:
    """Mã hóa dữ liệu bytes sang chuỗi Base64 (ASCII)."""
    return base64.b64encode(data).decode("ascii")


def decode_hex(hex_str: str) -> bytes:
    """Giải mã chuỗi hex thành dữ liệu bytes; báo ValueError nếu sai định dạng hex."""
    return bytes.fromhex(hex_str.strip())


def utc_now_iso() -> str:
    """Lấy thời gian UTC hiện tại theo chuẩn ISO-8601 để gắn vào gói chữ ký."""
    return datetime.now(timezone.utc).isoformat()
