"""Unit tests and 5 acceptance test cases (TC1-TC5) for core/ (Người 1)."""

import pytest

from core import (
    MerkleNode,
    MerkleTree,
    ProofStep,
    Snapshot,
    TamperReport,
    chunk_bytes,
    chunk_file,
    detect_tamper,
    hash_leaf,
    hash_node,
    load_records,
    verify_proof,
)


def test_interface_contract_imports() -> None:
    """Verify that all shared Interface Contract symbols and dataclasses are importable."""
    node = MerkleNode(hash_value="abc", level=0, index=0)
    step = ProofStep(sibling_hash="def", position="right")
    snap = Snapshot(
        name="sample",
        root_hash="abc",
        chunk_size=4096,
        leaf_hashes=["abc"],
        levels=[["abc"]],
    )
    report = TamperReport(
        is_valid=True,
        expected_root="abc",
        actual_root="abc",
        modified_indices=[],
        added_count=0,
        removed_count=0,
        tampered_paths=[],
    )
    assert node.hash_value == "abc"
    assert step.position == "right"
    assert snap.chunk_size == 4096
    assert report.is_valid is True
    assert callable(hash_leaf)
    assert callable(hash_node)
    assert callable(chunk_bytes)
    assert callable(chunk_file)
    assert callable(load_records)
    assert callable(verify_proof)
    assert callable(detect_tamper)
    assert MerkleTree is not None


@pytest.mark.skip(reason="TODO (Bước 2 - Người 1): Triển khai TC1 khi hoàn thiện core/merkle_tree.py")
def test_tc1_build_tree_single_even_odd_and_empty() -> None:
    """TC1: Build tree with 1 leaf, even leaves (4), odd leaves (5), and empty input."""


@pytest.mark.skip(reason="TODO (Bước 2 - Người 1): Triển khai TC2 khi hoàn thiện generate_proof & verify_proof")
def test_tc2_generate_and_verify_valid_proof() -> None:
    """TC2: Generate and verify valid Merkle Proofs for all leaves in even and odd trees."""


@pytest.mark.skip(reason="TODO (Bước 2 - Người 1): Triển khai TC3 khi hoàn thiện verify_proof")
def test_tc3_verify_fails_on_tampered_leaf_or_proof() -> None:
    """TC3: Verification returns False when leaf data, sibling hash, or direction is tampered."""


@pytest.mark.skip(reason="TODO (Bước 2 - Người 1): Triển khai TC4 khi hoàn thiện detect_tamper")
def test_tc4_detect_tamper_modified_chunk_localization() -> None:
    """TC4: detect_tamper pinpoints modified chunk index k and tampered_paths."""


@pytest.mark.skip(reason="TODO (Bước 2 - Người 1): Triển khai TC5 khi hoàn thiện detect_tamper")
def test_tc5_detect_tamper_added_or_removed_chunks() -> None:
    """TC5: detect_tamper detects added_count or removed_count when chunks are inserted/deleted."""
