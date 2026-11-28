"""Tab 3: Independent SPV Merkle Proof verification."""

import streamlit as st


def render_tab_verify() -> None:
    """Render Tab 3 for verifying a single leaf against proof.json and root_hash."""
    st.subheader("3. Xác minh Merkle Proof (SPV)")
    st.info("Khung giao diện Tab 3 — Người 2 sẽ triển khai xác minh độc lập O(log n).")
