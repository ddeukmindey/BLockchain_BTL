"""Contract, shared crypto_utils registry, and FastAPI foundation tests."""

import pytest
from fastapi.testclient import TestClient

from core.crypto_utils import (
    ALGORITHM_REGISTRY,
    b64_encode,
    decode_hex,
    get_algorithm_spec,
    load_private_key,
    load_public_key,
    public_key_fingerprint,
    serialize_private_key_pem,
    serialize_public_key_pem,
    sha256_hex,
)
from core.models import (
    AttackSimulationResult,
    KeyPairInfo,
    SignaturePackage,
    VerifyResult,
)
from main import app


def test_health_endpoint_and_contract_routes() -> None:
    """Verify FastAPI app mounts health, Module 1, and Module 2 contract routes."""
    client = TestClient(app)
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert set(body["algorithms"]) == {"ecdsa", "rsa"}

    route_paths = set(app.openapi()["paths"].keys())
    assert "/api/health" in route_paths
    assert "/api/sign/generate-keys" in route_paths
    assert "/api/sign/message" in route_paths
    assert "/api/sign/file" in route_paths
    assert "/api/verify/message" in route_paths
    assert "/api/verify/file" in route_paths
    assert "/api/verify/simulate-attack" in route_paths


@pytest.mark.parametrize("algorithm", ["ecdsa", "rsa"])
def test_algorithm_registry_roundtrip(algorithm: str) -> None:
    """Verify shared ALGORITHM_REGISTRY keygen, PEM roundtrip, sign, and verify primitives."""
    spec = get_algorithm_spec(algorithm)  # type: ignore[arg-type]
    priv = spec.generate_key()
    pub = priv.public_key()

    priv_pem = serialize_private_key_pem(priv)
    pub_pem = serialize_public_key_pem(pub)
    loaded_priv = load_private_key(priv_pem, spec.name)
    loaded_pub = load_public_key(pub_pem, spec.name)

    payload = b"CSE465 digital signature contract test"
    sig = spec.sign_fn(loaded_priv, payload)
    spec.verify_fn(loaded_pub, sig, payload)

    fp = public_key_fingerprint(pub_pem)
    assert len(fp) == 16
    assert len(ALGORITHM_REGISTRY) == 2


def test_sha256_encoding_and_model_contracts() -> None:
    """Verify hashing, hex/base64 helpers, and Pydantic contract models."""
    digest = sha256_hex(b"hello")
    assert len(digest) == 64
    assert sha256_hex(b"hello") == digest
    assert sha256_hex(b"hello!") != digest

    raw = decode_hex("deadbeef")
    assert raw == b"\xde\xad\xbe\xef"
    assert b64_encode(raw) == "3q2+7w=="

    with pytest.raises(ValueError):
        get_algorithm_spec("unknown")  # type: ignore[arg-type]

    kp = KeyPairInfo(
        algorithm="ecdsa",
        public_key_pem="PUB",
        private_key_pem="PRIV",
        fingerprint="0123456789abcdef",
        key_bits=256,
    )
    pkg = SignaturePackage(
        algorithm="ecdsa",
        message_hash=digest,
        signature_hex="aa",
        signature_b64="qg==",
        public_key_pem="PUB",
        fingerprint=kp.fingerprint,
        timestamp="2026-12-05T00:00:00Z",
    )
    vr = VerifyResult(
        is_valid=True,
        algorithm="ecdsa",
        expected_hash=digest,
        actual_hash=digest,
        failure_stage="none",
        detail="OK",
    )
    sim = AttackSimulationResult(
        attack_type="tamper_message",
        original_valid=True,
        attacked_valid=False,
        verify_result=vr,
        mutated_preview="hello!",
    )
    assert sim.attacked_valid is False
    assert pkg.algorithm == "ecdsa"
