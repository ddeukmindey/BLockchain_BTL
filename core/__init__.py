"""Public exports for the Merkle Tree core package."""

from core.chunker import chunk_bytes, chunk_file, load_records
from core.hasher import hash_leaf, hash_node
from core.merkle_tree import MerkleTree, verify_proof
from core.models import MerkleNode, ProofStep, Snapshot, TamperReport
from core.tamper_detector import detect_tamper

__all__ = [
    "MerkleNode",
    "ProofStep",
    "Snapshot",
    "TamperReport",
    "MerkleTree",
    "hash_leaf",
    "hash_node",
    "chunk_bytes",
    "chunk_file",
    "load_records",
    "verify_proof",
    "detect_tamper",
]
