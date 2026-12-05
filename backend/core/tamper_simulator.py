"""Attack simulation helpers for digital signatures (Module 2 - Người 2)."""

from core.models import AttackSimulationResult, AttackType, SignaturePackage


def simulate_attack(
    message: str,
    package: SignaturePackage,
    attack_type: AttackType,
) -> AttackSimulationResult:
    """Simulate tamper_message, forge_signature, or wrong_public_key against a valid package."""
    raise NotImplementedError("TODO (Module 2 - Người 2): Implement simulate_attack.")
