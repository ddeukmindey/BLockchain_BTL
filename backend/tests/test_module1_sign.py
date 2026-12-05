"""Module 1 (Người 1) unit & API tests for key generation and digital signing."""

import pytest


@pytest.mark.skip(reason="TODO (Giai đoạn 3 - Người 1): Triển khai test sinh khóa ECDSA/RSA & fingerprint")
def test_generate_keypair_ecdsa_and_rsa() -> None:
    """Verify key generation returns valid PEM keys and 16-char fingerprint."""


@pytest.mark.skip(reason="TODO (Giai đoạn 3 - Người 1): Triển khai test ký văn bản & file")
def test_sign_message_and_file_routes() -> None:
    """Verify /api/sign/message and /api/sign/file return valid SignaturePackage."""
