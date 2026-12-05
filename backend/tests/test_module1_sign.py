"""Module 1 (Người 1) unit & API tests for key generation and digital signing."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from core.crypto_utils import decode_hex, get_algorithm_spec, load_public_key, sha256_hex
from core.key_manager import generate_keypair
from core.signer import sign_bytes
from main import app

client = TestClient(app)


@pytest.mark.parametrize(
    ("algorithm", "expected_bits"),
    [("ecdsa", 256), ("rsa", 2048)],
)
def test_generate_keypair_ecdsa_and_rsa(algorithm: str, expected_bits: int) -> None:
    """Verify key generation returns valid PEM keys, bit length, and 16-char fingerprint."""
    kp = generate_keypair(algorithm)  # type: ignore[arg-type]
    assert kp.algorithm == algorithm
    assert kp.key_bits == expected_bits
    assert "BEGIN PRIVATE KEY" in kp.private_key_pem
    assert "BEGIN PUBLIC KEY" in kp.public_key_pem
    assert len(kp.fingerprint) == 16

    resp = client.post("/api/sign/generate-keys", json={"algorithm": algorithm})
    assert resp.status_code == 200
    body = resp.json()
    assert body["algorithm"] == algorithm
    assert body["key_bits"] == expected_bits
    assert len(body["fingerprint"]) == 16


@pytest.mark.parametrize("algorithm", ["ecdsa", "rsa"])
def test_sign_bytes_and_api_routes(algorithm: str) -> None:
    """Verify sign_bytes, /api/sign/message, and /api/sign/file produce verifiable signatures."""
    kp = generate_keypair(algorithm)  # type: ignore[arg-type]
    spec = get_algorithm_spec(kp.algorithm)
    pub = load_public_key(kp.public_key_pem, kp.algorithm)

    # 1. Direct sign_bytes check
    payload = b"CSE465 digital signature module 1 test"
    pkg = sign_bytes(payload, kp.private_key_pem, algorithm=kp.algorithm)
    assert pkg.message_hash == sha256_hex(payload)
    assert pkg.fingerprint == kp.fingerprint
    spec.verify_fn(pub, decode_hex(pkg.signature_hex), payload)

    # 2. Text signing endpoint
    msg_resp = client.post(
        "/api/sign/message",
        json={
            "message": "Giao dich chuyen 25.5 ETH",
            "private_key_pem": kp.private_key_pem,
            "algorithm": algorithm,
        },
    )
    assert msg_resp.status_code == 200
    msg_pkg = msg_resp.json()
    assert msg_pkg["message_hash"] == sha256_hex("Giao dich chuyen 25.5 ETH".encode("utf-8"))
    spec.verify_fn(pub, decode_hex(msg_pkg["signature_hex"]), "Giao dich chuyen 25.5 ETH".encode("utf-8"))

    # 3. File upload signing endpoint using sample_data/contract.txt
    contract_bytes = Path("sample_data/contract.txt").read_bytes()
    file_resp = client.post(
        "/api/sign/file",
        files={"file": ("contract.txt", contract_bytes, "text/plain")},
        data={"private_key_pem": kp.private_key_pem, "algorithm": algorithm},
    )
    assert file_resp.status_code == 200
    file_pkg = file_resp.json()
    assert file_pkg["message_hash"] == sha256_hex(contract_bytes)
    spec.verify_fn(pub, decode_hex(file_pkg["signature_hex"]), contract_bytes)


def test_sign_validation_errors() -> None:
    """Verify invalid private keys, empty payloads, and mismatched algorithms fail cleanly."""
    ecdsa_kp = generate_keypair("ecdsa")
    rsa_kp = generate_keypair("rsa")

    with pytest.raises(ValueError):
        sign_bytes(b"", ecdsa_kp.private_key_pem, "ecdsa")

    with pytest.raises(ValueError):
        sign_bytes(b"hello", "not-a-valid-pem", "ecdsa")

    # Using RSA key with ECDSA algorithm must return HTTP 400
    bad_resp = client.post(
        "/api/sign/message",
        json={
            "message": "hello",
            "private_key_pem": rsa_kp.private_key_pem,
            "algorithm": "ecdsa",
        },
    )
    assert bad_resp.status_code == 400

    empty_file_resp = client.post(
        "/api/sign/file",
        files={"file": ("empty.txt", b"", "text/plain")},
        data={"private_key_pem": ecdsa_kp.private_key_pem, "algorithm": "ecdsa"},
    )
    assert empty_file_resp.status_code == 400
