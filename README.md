# Công cụ Tạo & Xác minh Chữ ký số (CSE465 – Đề K)

Ứng dụng Client–Server minh họa quy trình tạo khóa, ký số và xác minh chữ ký theo 2 thuật toán **ECDSA (`secp256k1`)** kèm bộ giả lập 3 kịch bản tấn công.

- **Back-end:** Python (FastAPI, `cryptography`, `pytest`)
- **Front-end:** TypeScript (React + Vite)
- **Phân công 4 module (theo luồng nghiệp vụ):**
  - **Module 1 (Thân Đức Minh – 2351060467):** Quản lý danh tính & Sinh cặp khóa ECDSA `secp256k1` (`crypto_utils.py`, `key_manager.py`, `/api/sign/generate-keys`, `KeyGenPage`)
  - **Module 2 (Phạm Ngọc Minh Nam – 2351060471):** Chuẩn hóa biên nhận COD (Nonce) & Ký số (`signer.py`, `/api/sign/message|file`, `SignPage`, `CryptoFlowDiagram`)
  - **Module 3 (Lô Trà My – 2451060469):** Xác minh 2 tầng & Đối soát bằng chứng (`verifier.py`, `/api/verify/message|file`, `VerifyPage`, `models.py`)
  - **Module 4 (Hồ Đức Mạnh – 2351060464):** Giả lập 3 kịch bản Shipper lừa đảo & Kiểm thử hệ thống (`tamper_simulator.py`, `/api/verify/simulate-attack`, `AttackSimPage`, `pytest`, `demo_cli.py`)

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
