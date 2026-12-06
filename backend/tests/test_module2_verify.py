"""Module 2 (Người 2) unit & API tests for signature verification and attack simulation."""

import pytest
from fastapi.testclient import TestClient

from core.crypto_utils import (
    get_algorithm_spec,
    serialize_public_key_pem,
    sha256_hex,
)
from core.models import SignaturePackage
from core.tamper_simulator import simulate_attack
from core.verifier import verify_bytes
from main import app


@pytest.mark.parametrize("algorithm", ["ecdsa", "rsa"])
def test_verify_bytes_valid_and_invalid(algorithm: str) -> None:
    spec = get_algorithm_spec(algorithm)  # type: ignore[arg-type]
    private_key = spec.generate_key()
    public_key_pem = serialize_public_key_pem(private_key.public_key())
    payload = b"CSE465 verification test"
    signature = spec.sign_fn(private_key, payload)

    valid = verify_bytes(
        payload,
        signature.hex(),
        public_key_pem,
        algorithm=algorithm,  # type: ignore[arg-type]
    )
    assert valid.is_valid is True
    assert valid.failure_stage == "none"
    assert valid.actual_hash == sha256_hex(payload)

    tampered = verify_bytes(
        payload + b" changed",
        signature.hex(),
        public_key_pem,
        algorithm=algorithm,  # type: ignore[arg-type]
    )
    assert tampered.is_valid is False
    assert tampered.failure_stage == "invalid_signature"

    wrong_hash = verify_bytes(
        payload,
        signature.hex(),
        public_key_pem,
        algorithm=algorithm,  # type: ignore[arg-type]
        expected_hash="0" * 64,
    )
    assert wrong_hash.is_valid is False
    assert wrong_hash.failure_stage == "hash_mismatch"

    malformed = verify_bytes(
        payload,
        "not-hex",
        public_key_pem,
        algorithm=algorithm,  # type: ignore[arg-type]
    )
    assert malformed.is_valid is False
    assert malformed.failure_stage == "malformed_input"


@pytest.mark.parametrize("algorithm", ["ecdsa", "rsa"])
def test_verify_message_api(algorithm: str) -> None:
    spec = get_algorithm_spec(algorithm)  # type: ignore[arg-type]
    private_key = spec.generate_key()
    public_key_pem = serialize_public_key_pem(private_key.public_key())
    payload = "Biên nhận giao hàng COD"
    signature = spec.sign_fn(private_key, payload.encode("utf-8"))

    client = TestClient(app)
    response = client.post(
        "/api/verify/message",
        json={
            "message": payload,
            "signature_hex": signature.hex(),
            "public_key_pem": public_key_pem,
            "algorithm": algorithm,
        },
    )
    assert response.status_code == 200
    assert response.json()["is_valid"] is True


@pytest.mark.parametrize("algorithm", ["ecdsa", "rsa"])
def test_verify_file_api(algorithm: str) -> None:
    spec = get_algorithm_spec(algorithm)  # type: ignore[arg-type]
    private_key = spec.generate_key()
    public_key_pem = serialize_public_key_pem(private_key.public_key())
    payload = b"COD delivery receipt binary content"
    signature = spec.sign_fn(private_key, payload)

    client = TestClient(app)
    response = client.post(
        "/api/verify/file",
        data={
            "signature_hex": signature.hex(),
            "public_key_pem": public_key_pem,
            "algorithm": algorithm,
        },
        files={"file": ("receipt.txt", payload, "text/plain")},
    )
    assert response.status_code == 200
    assert response.json()["is_valid"] is True
    assert response.json()["failure_stage"] == "none"


@pytest.mark.parametrize("algorithm", ["ecdsa", "rsa"])
def test_simulate_attack_api(algorithm: str) -> None:
    spec = get_algorithm_spec(algorithm)  # type: ignore[arg-type]
    private_key = spec.generate_key()
    public_key_pem = serialize_public_key_pem(private_key.public_key())
    message = "MA DON HANG: DH-2026-API"
    signature = spec.sign_fn(private_key, message.encode("utf-8"))
    package = SignaturePackage(
        algorithm=algorithm,  # type: ignore[arg-type]
        message_hash=sha256_hex(message.encode("utf-8")),
        signature_hex=signature.hex(),
        signature_b64="",
        public_key_pem=public_key_pem,
        fingerprint="0123456789abcdef",
        timestamp="2026-12-06T00:00:00Z",
    )

    client = TestClient(app)
    for attack_type in ("tamper_message", "forge_signature", "wrong_public_key"):
        response = client.post(
            "/api/verify/simulate-attack",
            json={
                "message": message,
                "package": package.model_dump(),
                "attack_type": attack_type,
            },
        )
        assert response.status_code == 200
        body = response.json()
        assert body["original_valid"] is True
        assert body["attacked_valid"] is False


@pytest.mark.parametrize("algorithm", ["ecdsa", "rsa"])
@pytest.mark.parametrize(
    "attack_type",
    ["tamper_message", "forge_signature", "wrong_public_key"],
)
def test_simulate_three_attacks(algorithm: str, attack_type: str) -> None:
    spec = get_algorithm_spec(algorithm)  # type: ignore[arg-type]
    private_key = spec.generate_key()
    public_key_pem = serialize_public_key_pem(private_key.public_key())
    message = "MA DON HANG: DH-2026-001\nTIEN THU HO: 350.000 VND"
    signature = spec.sign_fn(private_key, message.encode("utf-8"))

    package = SignaturePackage(
        algorithm=algorithm,  # type: ignore[arg-type]
        message_hash=sha256_hex(message.encode("utf-8")),
        signature_hex=signature.hex(),
        signature_b64="",
        public_key_pem=public_key_pem,
        fingerprint="0123456789abcdef",
        timestamp="2026-12-06T00:00:00Z",
    )

    result = simulate_attack(
        message=message,
        package=package,
        attack_type=attack_type,  # type: ignore[arg-type]
    )

    assert result.original_valid is True
    assert result.attacked_valid is False
    assert result.mutated_preview
    assert result.verify_result.failure_stage != "none"


@pytest.mark.skip(reason="TODO (Giai đoạn 3 - Người 2): Triển khai test xác minh chữ ký hợp lệ & sai lệch")
def test_verify_valid_and_invalid_signatures() -> None:
    """Verify /api/verify/message and /api/verify/file classify failure stages accurately."""


@pytest.mark.skip(reason="TODO (Giai đoạn 3 - Người 2): Triển khai test 3 kịch bản giả lập tấn công")
def test_simulate_all_three_attacks() -> None:
    """Verify tamper_message, forge_signature, and wrong_public_key all fail verification."""
