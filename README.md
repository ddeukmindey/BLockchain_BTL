# Công cụ Kiểm tra Tính toàn vẹn Dữ liệu bằng Merkle Tree (CSE465 – Đề M)

Ứng dụng minh họa xây dựng Merkle Tree (SHA-256 với domain separation), sinh/xác minh Merkle Proof theo cơ chế SPV ($O(\log n)$), trực quan hóa sơ đồ cây và khoanh vùng dữ liệu bị thay đổi.

## Cấu trúc dự án

- `core/` *(Người 1)*: Lõi băm SHA-256, chia chunk, dựng Merkle Tree, sinh/xác minh Merkle Proof, phát hiện & truy vết sai lệch.
- `ui/`, `app.py` *(Người 2)*: Giao diện Streamlit 4 tab và trực quan hóa sơ đồ cây Merkle.
- `tests/`: Bộ kiểm thử `pytest` (unit test lõi và integration test).
- `sample_data/`: Dữ liệu mẫu phục vụ thử nghiệm và demo.
- `benchmark.py`: Đo thời gian dựng cây và kích thước Merkle Proof.
- `Plan.md`: Kế hoạch phân công 2 người, Interface Contract và cấu trúc báo cáo 4 phần.

## Cài đặt môi trường trên Windows (VS Code + `.venv`)

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

## Chạy kiểm thử và ứng dụng

```powershell
# Chạy unit test & integration test
.venv\Scripts\pytest -v

# Khởi chạy giao diện Streamlit (4 tab)
.venv\Scripts\streamlit run app.py
```
