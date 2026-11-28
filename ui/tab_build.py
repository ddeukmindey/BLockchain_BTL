"""Tab 1: Input data, build Merkle Tree, and export Snapshot JSON."""

import streamlit as st


def render_tab_build() -> None:
    """Render Tab 1 for uploading data, building the tree, and exporting Snapshot."""
    st.subheader("1. Tạo Merkle Tree & Snapshot")
    st.info("Khung giao diện Tab 1 — Người 2 sẽ triển khai nhập liệu, dựng cây và xuất snapshot.json.")
