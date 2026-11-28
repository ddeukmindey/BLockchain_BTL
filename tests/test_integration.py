"""End-to-end integration tests for Snapshot JSON, Proof JSON, and UI flows (Người 2)."""

import pytest

from ui.tab_build import render_tab_build
from ui.tab_tamper import render_tab_tamper
from ui.tab_verify import render_tab_verify
from ui.tab_visualize import render_tab_visualize
from ui.visualizer import render_merkle_graph


def test_ui_module_exports() -> None:
    """Verify that UI entry points and visualizer helpers are importable."""
    assert callable(render_tab_build)
    assert callable(render_tab_visualize)
    assert callable(render_tab_verify)
    assert callable(render_tab_tamper)
    assert callable(render_merkle_graph)


@pytest.mark.skip(reason="TODO (Bước 3 - Người 2): Triển khai integration test sau khi ghép UI và core")
def test_end_to_end_snapshot_and_proof_json_roundtrip() -> None:
    """Verify full workflow: chunk sample_data -> export Snapshot/Proof JSON -> verify & tamper check."""
