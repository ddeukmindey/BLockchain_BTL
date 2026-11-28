"""Merkle Tree diagram rendering and path highlighting helpers."""

from core.models import MerkleNode


def render_merkle_graph(
    levels: list[list[MerkleNode]],
    highlight_proof: set[tuple[int, int]] | None = None,
    highlight_tamper: set[tuple[int, int]] | None = None,
) -> None:
    """Render the hierarchical Merkle Tree in Streamlit with optional path highlights."""
    raise NotImplementedError("TODO (Người 2): Implement render_merkle_graph.")
