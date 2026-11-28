"""Shared data models (Interface Contract) for Merkle Tree core and UI."""

from dataclasses import dataclass


@dataclass
class MerkleNode:
    """Represents a single node in a Merkle Tree level."""

    hash_value: str
    level: int
    index: int
    left_hash: str | None = None
    right_hash: str | None = None
    is_duplicate: bool = False


@dataclass
class ProofStep:
    """Represents one sibling step in a Merkle audit path."""

    sibling_hash: str
    position: str  # "left" or "right"


@dataclass
class Snapshot:
    """Serializable integrity snapshot of a dataset's Merkle Tree."""

    name: str
    root_hash: str
    chunk_size: int
    leaf_hashes: list[str]
    levels: list[list[str]]  # Hashes from leaf level (0) up to root level (-1)


@dataclass
class TamperReport:
    """Result of comparing current data chunks against a saved Snapshot."""

    is_valid: bool
    expected_root: str
    actual_root: str
    modified_indices: list[int]
    added_count: int
    removed_count: int
    tampered_paths: list[tuple[int, int]]  # (level, index) coordinates to highlight
