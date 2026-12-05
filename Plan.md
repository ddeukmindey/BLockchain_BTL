# Kế hoạch triển khai Bài tập lớn CSE465 – Đề K

> **Môn học:** CSE465 – Chuỗi khối và Công nghệ Sổ cái phân tán  
> **Đề tài:** Đề K (Nhóm B – Trung bình, điểm tối đa: 9.5) – *Viết chương trình tạo chữ ký số và xác minh chữ ký*  
> **Thuật toán:** **ECDSA (`secp256k1`)** & **RSA-2048 (`PSS + SHA-256`)**  
> **Kiến trúc:** **Back-end (Python / FastAPI)** & **Front-end (TypeScript / React + Vite)**  
> **Phân công:** Chia **2 module dọc** cho 2 người code (mỗi người code cả Python BE lẫn TypeScript/React FE)  
> **Quy định quyển báo cáo:** Cấu trúc 4 phần, độ dài **không quá 40 trang**, **nộp bản cứng**.

---

## 1. Kiến trúc, Tự động hóa & Công nghệ

- **Back-end (Python):** FastAPI, Uvicorn, Pydantic, `cryptography`, `hashlib`, `pytest`, `httpx`.
- **Front-end (TypeScript):** React, Vite, REST API JSON client (`fetch`).
- **Tự động hóa:**
  - `scripts/setup.ps1`: Cài đặt tự động `backend/.venv` và `frontend/node_modules`.
  - `scripts/dev.ps1`: Khởi chạy song song FastAPI (`:8000`) và React Vite (`:5173`).
  - `scripts/check.ps1`: Chạy tự động `pytest`, `npx tsc --noEmit`, `npm run build`.
  - `scripts/demo_cli.py`: Chạy kịch bản tự động end-to-end và xuất số liệu báo cáo.
  - `.vscode/tasks.json` & `.github/workflows/ci.yml`: Tích hợp VS Code tasks và GitHub Actions CI.

---

## 2. Cấu trúc mã nguồn & Phân chia 2 Module dọc

```text
BTL_Blockchain/
├── .github/workflows/ci.yml          # CI chạy pytest + tsc + vite build
├── .vscode/tasks.json                # VS Code tasks (Setup, Dev, Check All)
├── scripts/
│   ├── setup.ps1                     # Cài đặt trọn gói BE + FE
│   ├── dev.ps1                       # Chạy song song BE + FE
│   ├── check.ps1                     # Kiểm thử BE + Typecheck/Build FE
│   └── demo_cli.py                   # Demo end-to-end không cần UI
├── backend/                          # [Python - FastAPI]
│   ├── core/
│   │   ├── crypto_utils.py           # [Chung] Registry ECDSA/RSA, SHA-256, Hex/B64
│   │   ├── models.py                 # [Chung] Pydantic schemas dùng chung
│   │   ├── key_manager.py            # [Module 1] Sinh cặp khóa & Key Fingerprint
│   │   ├── signer.py                 # [Module 1] Ký bytes/file & xuất .sig.json
│   │   ├── verifier.py               # [Module 2] Xác minh chữ ký & phân loại lỗi
│   │   └── tamper_simulator.py       # [Module 2] Mô phỏng 3 kịch bản giả mạo
│   ├── routers/
│   │   ├── sign_router.py            # [Module 1] /api/sign/*
│   │   └── verify_router.py          # [Module 2] /api/verify/*
│   ├── tests/
│   │   ├── test_contract_and_utils.py# [Chung] Test contract, registry, SHA-256, /api/health
│   │   ├── test_module1_sign.py      # [Module 1] Test sinh khóa & ký số
│   │   └── test_module2_verify.py    # [Module 2] Test xác minh & giả mạo
│   ├── sample_data/                  # contract.txt, transaction.json
│   ├── benchmark.py                  # [Module 1] Đo hiệu năng ECDSA vs RSA
│   ├── main.py                       # [Chung] FastAPI app & CORS
│   └── requirements.txt
└── frontend/                         # [TypeScript - React + Vite]
    └── src/
        ├── types/signature.ts        # [Chung] TypeScript interfaces khớp BE
        ├── api/client.ts             # [Chung] API client + helper tải/đọc file
        ├── components/
        │   ├── PayloadInput.tsx      # [Chung] Nhập văn bản / upload file dùng chung
        │   └── CryptoFlowDiagram.tsx # [Module 1] Sơ đồ luồng Băm → Ký / Xác minh
        ├── modules/
        │   ├── signing/              # [Module 1] KeyGenPage.tsx, SignPage.tsx
        │   └── verification/         # [Module 2] VerifyPage.tsx, AttackSimPage.tsx
        └── App.tsx                   # [Chung] Điều hướng 4 màn hình
```

### Phân công 2 người (Mỗi người code cả Python BE và TypeScript FE)
- **Người 1 – Module 1 (Quản lý Khóa & Tạo Chữ ký số):**
  - **BE:** `key_manager.py`, `signer.py`, `sign_router.py`, `benchmark.py`, `test_module1_sign.py`.
  - **FE:** `CryptoFlowDiagram.tsx`, `KeyGenPage.tsx`, `SignPage.tsx`.
- **Người 2 – Module 2 (Xác minh Chữ ký & Giả lập Tấn công):**
  - **BE:** `verifier.py`, `tamper_simulator.py`, `verify_router.py`, `test_module2_verify.py`.
  - **FE:** `VerifyPage.tsx`, `AttackSimPage.tsx`.

---

## 3. Cấu trúc 4 phần trong mục "Quyển"

### Phần 1: Đặt vấn đề
- **1.1. Bối cảnh:** Nhu cầu xác thực danh tính người gửi, đảm bảo toàn vẹn dữ liệu và chống chối bỏ (*non-repudiation*) trong giao dịch điện tử và Blockchain (ký giao dịch Bitcoin/Ethereum).
- **1.2. Bài toán:** Mã hóa đối xứng hay chỉ dùng hàm băm SHA-256 không chứng minh được ai là người tạo ra dữ liệu và không ngăn được việc kẻ tấn công sửa nội dung kèm mã băm mới.
- **1.3. Các vấn đề liên quan cần giải quyết:** Quản lý khóa công khai/bí mật, cơ chế *Hash-then-Sign* với SHA-256, lựa chọn giữa **ECDSA (`secp256k1`)** và **RSA-2048 (`PSS`)**, phát hiện giả mạo dữ liệu/chữ ký/khóa và trực quan hóa luồng xác minh.

### Phần 2: Cơ sở lý thuyết
- **2.1. Nội dung lý thuyết cốt lõi:**
  - Mật mã khóa công khai (*Asymmetric Cryptography*) và cặp khóa `(Private Key, Public Key)`.
  - Hàm băm mật mã SHA-256 (tính tất định, một chiều, hiệu ứng tuyết lở).
  - Thuật toán chữ ký số **ECDSA (`secp256k1`)** và **RSA-PSS**, quy trình tạo chữ ký và xác minh chữ ký.
- **2.2. Công nghệ và thư viện sử dụng:**
  - Back-end **Python**: FastAPI, Uvicorn, Pydantic, `cryptography`, `hashlib`, `pytest`, `httpx`.
  - Front-end **TypeScript**: React, Vite, Fetch API.
  - Tự động hóa: PowerShell scripts (`setup.ps1`, `dev.ps1`, `check.ps1`), `demo_cli.py`, VS Code tasks, GitHub Actions CI.

### Phần 3: Triển khai
- **3.1. Cấu trúc mã nguồn & Contract API:** Trình bày cây thư mục `backend/`, `frontend/`, `scripts/`, schema JSON dùng chung và tách biệt router `/api/sign/*` và `/api/verify/*`.
- **3.2. Phần mã chính:**
  - Lõi tối ưu theo *Registry Pattern* (`ALGORITHM_REGISTRY`) dùng chung cho ECDSA và RSA, gộp luồng bytes/file.
  - Code Module 1 (sinh khóa, ký văn bản/file, xuất `.sig.json`, vẽ sơ đồ `CryptoFlowDiagram`) và Module 2 (xác minh chữ ký, phân loại `failure_stage`, giả lập 3 kịch bản tấn công).
- **3.3. Kết quả:**
  - Ảnh chụp màn hình 4 giao diện React (Sinh khóa, Ký & xuất `.sig.json`, Xác minh chữ ký, Giả lập 3 kịch bản tấn công).
  - Bảng so sánh benchmark giữa **ECDSA (`secp256k1`)** và **RSA-2048** (thời gian sinh khóa, ký, xác minh, kích thước khóa và chữ ký) + kết quả chạy `scripts/check.ps1` và `scripts/demo_cli.py`.

### Phần 4: Kết luận
- **4.1. Giá trị thu được:** Hệ thống Client–Server hoàn chỉnh bằng 2 ngôn ngữ (Python + TypeScript), code tối ưu không trùng lặp, kiểm thử/chạy tự động bằng 1 lệnh và minh họa trực quan các tính chất *Toàn vẹn – Xác thực – Chống chối bỏ*.
- **4.2. Hạn chế hiện tại:** Khóa bí mật thao tác trực tiếp trên phiên web cục bộ chưa sử dụng lưu trữ phần cứng (HSM / Hardware Wallet); chưa có hạ tầng chứng thực khóa công khai (PKI / CA).
- **4.3. Khả năng mở rộng:** Hỗ trợ đa chữ ký (*Multi-signature / Schnorr*), sinh địa chỉ ví Ethereum/Bitcoin từ Public Key `secp256k1`, tích hợp xác minh chữ ký *on-chain* qua `ecrecover` trong Smart Contract Solidity.
