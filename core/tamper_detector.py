"""Tamper detection and localization against a saved Merkle Snapshot."""

from core.models import Snapshot, TamperReport


def detect_tamper(snapshot: Snapshot, current_chunks: list[bytes]) -> TamperReport:
    """Compare current_chunks against snapshot and locate modified/added/removed items."""
    raise NotImplementedError("TODO (Người 1): Implement detect_tamper.")
