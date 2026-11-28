"""Streamlit entry point for the CSE465 Merkle Tree Integrity Tool."""

import streamlit as st

from ui.tab_build import render_tab_build
from ui.tab_tamper import render_tab_tamper
from ui.tab_verify import render_tab_verify
from ui.tab_visualize import render_tab_visualize


def main() -> None:
    """Configure page layout and render the 4-tab application."""
    st.set_page_config(
        page_title="Merkle Tree Integrity Tool - CSE465",
        layout="wide",
    )
    st.title("Công cụ Kiểm tra Tính toàn vẹn Dữ liệu bằng Merkle Tree")
    st.caption("Bài tập lớn CSE465 – Đề M")

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "1. Tạo cây & Snapshot",
            "2. Trực quan hóa cây",
            "3. Xác minh SPV",
            "4. Giả lập & Truy vết",
        ]
    )

    with tab1:
        render_tab_build()
    with tab2:
        render_tab_visualize()
    with tab3:
        render_tab_verify()
    with tab4:
        render_tab_tamper()


if __name__ == "__main__":
    main()
