# Công cụ Tạo & Xác minh Chữ ký số (CSE465 – Đề K)

Ứng dụng Client–Server minh họa quy trình tạo khóa, ký số và xác minh chữ ký theo 2 thuật toán **ECDSA (`secp256k1`)** và **RSA-2048 (`PSS + SHA-256`)**, kèm bộ giả lập 3 kịch bản tấn công.

- **Back-end:** Python (FastAPI, `cryptography`, `pytest`)
- **Front-end:** TypeScript (React + Vite)
- **Phân công 4 module:**
  - **Module 1 (Thân Đức Minh – 2351060467):** Quản lý khóa & Tạo chữ ký số Backend (`/api/sign/*`, `key_manager.py`, `signer.py`, `crypto_utils.py`)
  - **Module 2 (Phạm Ngọc Minh Nam – 2351060471):** Giao diện Tạo khóa & Ký biên nhận COD (`KeyGenPage`, `SignPage`, `CryptoFlowDiagram`, `PayloadInput`)
  - **Module 3 (Lô Trà My – 2451060469):** Xác minh chữ ký & Giả lập Shipper gian lận Backend (`/api/verify/*`, `verifier.py`, `tamper_simulator.py`, `models.py`)
  - **Module 4 (Hồ Đức Mạnh – 2351060464):** Giao diện Đối soát, Kiểm thử & Tích hợp (`VerifyPage`, `AttackSimPage`, `pytest`, `demo_cli.py`)

## Chạy nhanh bằng Script Tự động hóa (Windows PowerShell)

```powershell
# 1. Cài đặt môi trường BE (.venv) và FE (node_modules)
.\scripts\setup.ps1

# 2. Chạy song song Back-end (:8000) và Front-end (:5173)
.\scripts\dev.ps1

# 3. Chạy toàn bộ kiểm thử (pytest + tsc + vite build)
.\scripts\check.ps1

# 4. Chạy demo end-to-end ECDSA và RSA, in báo cáo JSON
.\backend\.venv\Scripts\python.exe .\scripts\demo_cli.py

# Tùy chọn: chỉ chạy một thuật toán hoặc lưu báo cáo ra file
.\backend\.venv\Scripts\python.exe .\scripts\demo_cli.py --algorithm ecdsa --output .\demo-report.json
```
