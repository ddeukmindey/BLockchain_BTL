"""Performance benchmark comparing ECDSA (secp256k1) vs RSA-2048 (Module 1 - Người 1)."""

import argparse
import csv
import time
from pathlib import Path

from core.crypto_utils import decode_hex, get_algorithm_spec, load_public_key
from core.key_manager import generate_keypair
from core.models import AlgorithmType
from core.signer import sign_bytes


def run_benchmark(
    iterations: int = 30,
    payload_size: int = 4096,
    csv_output: str | None = None,
) -> list[dict[str, str | int | float]]:
    """Measure keygen, signing, verification latency, and signature size."""
    payload = b"CSE465-BENCHMARK-" * (payload_size // 17 + 1)
    payload = payload[:payload_size]
    algorithms: tuple[AlgorithmType, ...] = ("ecdsa", "rsa")
    rows: list[dict[str, str | int | float]] = []

    for algo in algorithms:
        spec = get_algorithm_spec(algo)

        # Measure key generation (RSA-2048 is slower, keep sample count bounded).
        keygen_runs = min(iterations, 10) if algo == "rsa" else iterations
        t0 = time.perf_counter()
        last_kp = generate_keypair(algo)
        for _ in range(keygen_runs - 1):
            last_kp = generate_keypair(algo)
        keygen_ms = ((time.perf_counter() - t0) / keygen_runs) * 1000.0

        # Measure signing
        t1 = time.perf_counter()
        last_pkg = sign_bytes(payload, last_kp.private_key_pem, algorithm=algo)
        for _ in range(iterations - 1):
            last_pkg = sign_bytes(payload, last_kp.private_key_pem, algorithm=algo)
        sign_ms = ((time.perf_counter() - t1) / iterations) * 1000.0

        # Measure verification using registry verify_fn
        pub_key = load_public_key(last_kp.public_key_pem, algo)
        sig_bytes = decode_hex(last_pkg.signature_hex)
        t2 = time.perf_counter()
        for _ in range(iterations):
            spec.verify_fn(pub_key, sig_bytes, payload)
        verify_ms = ((time.perf_counter() - t2) / iterations) * 1000.0

        rows.append(
            {
                "algorithm": algo.upper(),
                "key_bits": spec.key_bits,
                "public_key_pem_bytes": len(last_kp.public_key_pem.encode("utf-8")),
                "signature_bytes": len(sig_bytes),
                "keygen_ms": round(keygen_ms, 3),
                "sign_ms": round(sign_ms, 3),
                "verify_ms": round(verify_ms, 3),
            }
        )

    print(
        "| Thuật toán | Độ dài khóa (bit) | Public Key PEM (bytes) | Chữ ký (bytes) "
        "| Sinh khóa (ms) | Ký (ms) | Xác minh (ms) |"
    )
    print("|---|---:|---:|---:|---:|---:|---:|")
    for row in rows:
        print(
            f"| {row['algorithm']} | {row['key_bits']} | {row['public_key_pem_bytes']} "
            f"| {row['signature_bytes']} | {row['keygen_ms']:.3f} "
            f"| {row['sign_ms']:.3f} | {row['verify_ms']:.3f} |"
        )

    if csv_output:
        out_path = Path(csv_output)
        with out_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Benchmark ECDSA vs RSA-2048.")
    parser.add_argument("--iterations", type=int, default=30, help="Iterations per operation.")
    parser.add_argument("--csv", dest="csv_output", default=None, help="Export CSV path.")
    args = parser.parse_args()
    run_benchmark(iterations=args.iterations, csv_output=args.csv_output)
