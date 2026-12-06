"""Run an end-to-end keygen, signing, verification, and attack demo."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from core.crypto_utils import get_algorithm_spec
from core.key_manager import generate_keypair
from core.models import AlgorithmType, AttackType
from core.signer import sign_bytes
from core.tamper_simulator import simulate_attack
from core.verifier import verify_bytes

ATTACK_TYPES: tuple[AttackType, ...] = (
    "tamper_message",
    "forge_signature",
    "wrong_public_key",
)
SAMPLE_RECEIPT = BACKEND_DIR / "sample_data" / "delivery_receipt.txt"


def run_demo(payload: bytes, algorithms: tuple[AlgorithmType, ...]) -> dict[str, Any]:
    """Run signing, verification, and all attack simulations for each algorithm."""
    message = payload.decode("utf-8")
    results: list[dict[str, Any]] = []

    for algorithm in algorithms:
        keypair = generate_keypair(algorithm)
        package = sign_bytes(payload, keypair.private_key_pem, algorithm)
        verification = verify_bytes(
            data=payload,
            signature_hex=package.signature_hex,
            public_key_pem=package.public_key_pem,
            algorithm=algorithm,
            expected_hash=package.message_hash,
        )
        attacks = {
            attack_type: simulate_attack(message, package, attack_type)
            for attack_type in ATTACK_TYPES
        }

        results.append(
            {
                "algorithm": algorithm,
                "key_bits": get_algorithm_spec(algorithm).key_bits,
                "fingerprint": package.fingerprint,
                "message_hash": package.message_hash,
                "signature_bytes": len(bytes.fromhex(package.signature_hex)),
                "verification": {
                    "is_valid": verification.is_valid,
                    "failure_stage": verification.failure_stage,
                },
                "attacks": {
                    attack_type: {
                        "original_valid": result.original_valid,
                        "attacked_valid": result.attacked_valid,
                        "failure_stage": result.verify_result.failure_stage,
                    }
                    for attack_type, result in attacks.items()
                },
            }
        )

    return {
        "payload_file": SAMPLE_RECEIPT.name,
        "payload_bytes": len(payload),
        "results": results,
    }


def main() -> None:
    """Run the demo and print or save a JSON report."""
    parser = argparse.ArgumentParser(
        description="Run key generation, signing, verification, and attack simulations."
    )
    parser.add_argument(
        "--algorithm",
        choices=("both", "ecdsa", "rsa"),
        default="both",
        help="Algorithm to demo (default: both).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional path to save the JSON report.",
    )
    args = parser.parse_args()

    payload = SAMPLE_RECEIPT.read_bytes()
    algorithms: tuple[AlgorithmType, ...] = (
        ("ecdsa", "rsa")
        if args.algorithm == "both"
        else (args.algorithm,)
    )
    report = run_demo(payload, algorithms)
    report_json = json.dumps(report, indent=2, ensure_ascii=False)

    if args.output:
        args.output.write_text(report_json + "\n", encoding="utf-8")
        print(f"Demo report saved to {args.output}")
    else:
        print(report_json)


if __name__ == "__main__":
    main()
