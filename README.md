# Công cụ Tạo & Xác minh Chữ ký số (CSE465 – Đề K)

Ứng dụng Client–Server minh họa quy trình tạo khóa, ký số và xác minh chữ ký theo 2 thuật toán **ECDSA (`secp256k1`)** và **RSA-2048 (`PSS + SHA-256`)**, kèm bộ giả lập 3 kịch bản tấn công.

- **Back-end:** Python (FastAPI, `cryptography`, `pytest`)
- **Front-end:** TypeScript (React + Vite)
- **Phân công 2 module dọc:**
  - **Module 1 (Người 1):** Quản lý khóa & Tạo chữ ký số (`/api/sign/*`, `CryptoFlowDiagram`, `KeyGenPage`, `SignPage`)
  - **Module 2 (Người 2):** Xác minh chữ ký & Giả lập tấn công (`/api/verify/*`, `VerifyPage`, `AttackSimPage`)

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
