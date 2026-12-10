"""Module 2 (Người 2) unit & API tests for signature verification and attack simulation."""

import pytest


@pytest.mark.skip(reason="TODO (Giai đoạn 3 - Người 2): Triển khai test xác minh chữ ký hợp lệ & sai lệch")
def test_verify_valid_and_invalid_signatures() -> None:
    """Verify /api/verify/message and /api/verify/file classify failure stages accurately."""


@pytest.mark.skip(reason="TODO (Giai đoạn 3 - Người 2): Triển khai test 3 kịch bản giả lập tấn công")
def test_simulate_all_three_attacks() -> None:
    """Verify tamper_message, forge_signature, and wrong_public_key all fail verification."""
