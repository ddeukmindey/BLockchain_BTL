"""Attack simulation helpers for digital signatures (Module 2 - Người 2)."""

from core.crypto_utils import (
    get_algorithm_spec,
    serialize_public_key_pem,
)
from core.models import AttackSimulationResult, AttackType, SignaturePackage
from core.verifier import verify_bytes


def simulate_attack(
    message: str,
    package: SignaturePackage,
    attack_type: AttackType,
) -> AttackSimulationResult:
    """Simulate tamper_message, forge_signature, or wrong_public_key against a valid package."""
    if not isinstance(message, str) or not message:
        raise ValueError("Message cannot be empty.")
    if not package.signature_hex or not package.public_key_pem:
        raise ValueError("Signature package is malformed.")

    original = verify_bytes(
        data=message.encode("utf-8"),
        signature_hex=package.signature_hex,
        public_key_pem=package.public_key_pem,
        algorithm=package.algorithm,
        expected_hash=package.message_hash,
    )
    if not original.is_valid:
        return AttackSimulationResult(
            attack_type=attack_type,
            original_valid=False,
            attacked_valid=False,
            verify_result=original,
            mutated_preview="Gói chữ ký gốc không hợp lệ.",
        )

    if attack_type == "tamper_message":
        mutated_message = f"{message}\n[TAMPERED] COD_AMOUNT=999999"
        attacked = verify_bytes(
            data=mutated_message.encode("utf-8"),
            signature_hex=package.signature_hex,
            public_key_pem=package.public_key_pem,
            algorithm=package.algorithm,
            expected_hash=package.message_hash,
        )
        mutated_preview = mutated_message
    elif attack_type == "forge_signature":
        raw_signature = bytes.fromhex(package.signature_hex)
        if not raw_signature:
            raise ValueError("Signature package contains an empty signature.")
        mutated_signature = bytearray(raw_signature)
        mutated_signature[0] ^= 0x01
        mutated_hex = mutated_signature.hex()

        attacked = verify_bytes(
            data=message.encode("utf-8"),
            signature_hex=mutated_hex,
            public_key_pem=package.public_key_pem,
            algorithm=package.algorithm,
            expected_hash=package.message_hash,
        )
        mutated_preview = mutated_hex
    elif attack_type == "wrong_public_key":
        spec = get_algorithm_spec(package.algorithm)
        wrong_private_key = spec.generate_key()
        wrong_public_key_pem = serialize_public_key_pem(wrong_private_key.public_key())

        attacked = verify_bytes(
            data=message.encode("utf-8"),
            signature_hex=package.signature_hex,
            public_key_pem=wrong_public_key_pem,
            algorithm=package.algorithm,
            expected_hash=package.message_hash,
        )
        attacked = attacked.model_copy(
            update={
                "failure_stage": "wrong_key",
                "detail": "Signature was verified with an untrusted or mismatched public key.",
            }
        )
        mutated_preview = wrong_public_key_pem
    else:
        raise ValueError(f"Unsupported attack type: {attack_type}")

    return AttackSimulationResult(
        attack_type=attack_type,
        original_valid=True,
        attacked_valid=attacked.is_valid,
        verify_result=attacked,
        mutated_preview=mutated_preview,
    )
