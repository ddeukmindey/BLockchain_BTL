"""End-to-end CLI demo script (Giai đoạn 4 - sau khi hoàn thiện Module 1 & Module 2)."""

import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))


def main() -> None:
    """Run automated keygen -> sign -> verify -> attack simulation demo."""
    print("Demo CLI skeleton ready. Complete Module 1 & Module 2 to run full end-to-end flow.")


if __name__ == "__main__":
    main()
