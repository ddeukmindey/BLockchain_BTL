"""Merkle Tree construction, Merkle Proof generation, and SPV verification."""

from core.models import MerkleNode, ProofStep, Snapshot


class MerkleTree:
    """Binary Merkle Tree supporting odd-leaf handling and audit proofs."""

    def __init__(self, chunks: list[bytes]) -> None:
        """Initialize and build the Merkle Tree from a non-empty list of byte chunks."""
        raise NotImplementedError("TODO (Người 1): Implement MerkleTree.__init__.")

    def get_root(self) -> str:
        """Return the Merkle Root hex digest."""
        raise NotImplementedError("TODO (Người 1): Implement MerkleTree.get_root.")

    def get_levels(self) -> list[list[MerkleNode]]:
        """Return all tree levels from leaves (index 0) to root (index -1)."""
        raise NotImplementedError("TODO (Người 1): Implement MerkleTree.get_levels.")

    def generate_proof(self, leaf_index: int) -> list[ProofStep]:
        """Generate the Merkle Proof (audit path) for the given leaf index."""
        raise NotImplementedError("TODO (Người 1): Implement MerkleTree.generate_proof.")

    def export_snapshot(self, name: str, chunk_size: int = 4096) -> Snapshot:
        """Export the tree metadata and level hashes as a Snapshot."""
        raise NotImplementedError("TODO (Người 1): Implement MerkleTree.export_snapshot.")


def verify_proof(leaf_data: bytes, proof: list[ProofStep], root_hash: str) -> bool:
    """Verify independently that leaf_data belongs to the tree with root_hash."""
    raise NotImplementedError("TODO (Người 1): Implement verify_proof.")
