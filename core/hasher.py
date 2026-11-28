"""Cryptographic hashing helpers with domain separation for Merkle Trees."""

import hashlib


def hash_leaf(data: bytes) -> str:
    """Compute SHA-256 hash of a leaf node with 0x00 domain separation prefix."""
    raise NotImplementedError("TODO (Người 1): Implement hash_leaf using SHA-256 and 0x00 prefix.")


def hash_node(left: str, right: str) -> str:
    """Compute SHA-256 hash of an internal node with 0x01 domain separation prefix."""
    raise NotImplementedError("TODO (Người 1): Implement hash_node using SHA-256 and 0x01 prefix.")
