# Kế hoạch triển khai Bài tập lớn CSE465 – Đề M

> **Môn học:** CSE465 – Chuỗi khối và Công nghệ Sổ cái phân tán  
> **Đề tài:** Đề M (Nhóm B – Trung bình, điểm tối đa: 9.5) – *Xây dựng công cụ kiểm tra tính toàn vẹn dữ liệu bằng Merkle Tree*  
> **Phạm vi:** Phân chia code cho 2 thành viên và cấu trúc báo cáo (Quyển)

---

## 1. Kiến trúc & Công nghệ đề xuất

Để phần lõi thuật toán tách bạch với phần giao diện (thuận tiện cho việc bảo vệ và chấm điểm cá nhân cuối kỳ từng thành viên), công cụ nên thiết kế theo kiến trúc 2 tầng:

- **Ngôn ngữ & Lõi:** Python (`hashlib` cho SHA-256, `json`, `dataclasses`, `pytest` cho unit test).
- **Giao diện & Trực quan hóa:** Streamlit (hoặc FastAPI + Web UI) để vẽ cấu trúc cây Merkle, highlight đường dẫn proof và mô phỏng sửa đổi dữ liệu.
- **Định dạng trao đổi:** JSON (lưu Merkle Root, danh sách metadata của các khối dữ liệu và Merkle Proof).
- **Môi trường phát triển:** VS Code kết hợp môi trường ảo Python `.venv`.

---

## 2. Phân chia module code cho 2 người

### Người 1: Lõi Merkle Tree & Kiểm định toàn vẹn (`core/`)

Chịu trách nhiệm toàn bộ thuật toán mật mã, cấu trúc dữ liệu cây và kiểm tra sai lệch:

1. **Bộ tiền xử lý dữ liệu (`chunker`):**
   - Hỗ trợ đọc đầu vào nhiều dạng: file nhị phân (chia thành các chunk cố định, ví dụ 1KB/4KB), thư mục nhiều file, hoặc danh sách bản ghi/giao dịch (CSV/JSON).
2. **Xây dựng Merkle Tree (`merkle_tree`):**
   - Băm SHA-256 có phân tách miền (*domain separation*): prefix `0x00` cho nút lá và `0x01` cho nút trong để tránh lỗi *second-preimage attack*.
   - Xử lý trường hợp số nút ở một tầng là số lẻ (nhân đôi nút cuối hoặc áp dụng quy tắc đẩy lên nhất quán).
   - Xuất ra **Merkle Root** và cấu trúc cây đầy đủ để tầng giao diện sử dụng.
3. **Sinh & Xác minh bằng chứng (`merkle_proof`):**
   - Sinh **Merkle Proof** (danh sách các cặp `(hash, hướng trái/phải)`) cho một phần tử/chunk bất kỳ.
   - Hàm `verify_proof(leaf_data, proof, merkle_root)` chạy độc lập, không cần toàn bộ cây.
4. **Khoanh vùng sai lệch (`tamper_detector`):**
   - So sánh cây hiện tại với cây gốc (hoặc danh sách hash tầng lá/tầng trung gian) để chỉ ra chính xác vị trí chunk/file nào bị sửa, thêm hoặc xóa.
5. **Kiểm thử & Đo hiệu năng (`tests/`, `benchmark`):**
   - Unit test cho các trường hợp biên: 0 phần tử, 1 phần tử, số lá lẻ/chẵn, sửa 1 bit dữ liệu.
   - Script đo thời gian dựng cây và kích thước proof theo số lượng lá $N$.

### Người 2: Ứng dụng, Trực quan hóa & Mô phỏng (`app/` & `ui/`)

Chịu trách nhiệm đóng gói thành công cụ hoàn chỉnh cho người dùng cuối và xây dựng kịch bản minh họa:

1. **Giao diện người dùng (Web UI / Dashboard):**
   - Cho phép tải lên file, chọn thư mục, hoặc nhập/chỉnh sửa trực tiếp danh sách dữ liệu mẫu.
   - Chức năng tạo ảnh chụp toàn vẹn (*Snapshot*): lưu `root_hash`, cấu hình chia chunk và metadata ra file `.json`.
2. **Trực quan hóa Merkle Tree (`visualizer`):**
   - Vẽ sơ đồ cây phân tầng (Leaf → Internal Nodes → Root), hiển thị hash rút gọn và tooltip xem hash đầy đủ.
   - Khi kiểm tra một phần tử: highlight đường đi của **Merkle Proof** từ lá lên tới gốc.
   - Khi phát hiện giả mạo: tô màu cảnh báo các nhánh bị thay đổi hash dẫn từ nút lá lỗi lên đến Root.
3. **Công cụ kiểm tra & Giả lập sửa đổi (`tamper_simulator`):**
   - Chức năng kiểm tra toàn vẹn file/dữ liệu dựa trên Snapshot đã lưu.
   - Chức năng xác minh độc lập bằng Merkle Proof (nhập dữ liệu 1 phần tử + file Proof JSON + Merkle Root để kiểm chứng với độ phức tạp $O(\log n)$).
   - Nút mô phỏng tấn công: sửa 1 ký tự/1 byte trong dữ liệu đầu vào để quan sát hiệu ứng tuyết lở làm đổi Merkle Root và cách công cụ khoanh vùng lỗi.
4. **Tích hợp & Kiểm thử kịch bản (`integration_tests`):**
   - Kết nối UI với các module của Người 1 (gọi trực tiếp hoặc qua REST API) và chuẩn bị bộ dữ liệu mẫu + test kịch bản người dùng đầu-cuối.

---

## 3. Cấu trúc Quyển báo cáo (4 phần)

> **Quy định hình thức:** Độ dài **không quá 40 trang**, **nộp bản cứng**.

### Phần 1: Đặt vấn đề

#### 1.1. Bối cảnh
- Nhu cầu đảm bảo tính toàn vẹn dữ liệu trong lưu trữ đám mây, lưu trữ phân tán, truyền tải file dung lượng lớn qua mạng P2P và cấu trúc xác thực giao dịch trong Blockchain (Bitcoin, Ethereum).

#### 1.2. Bài toán
- Nếu chỉ dùng một mã hash duy nhất cho toàn bộ tập dữ liệu, khi có 1 byte bị lỗi hoặc bị sửa đổi, hệ thống không xác định được vị trí hỏng và buộc phải tải/đọc lại toàn bộ dữ liệu để kiểm tra từng phần tử.
- Đồng thời, không thể chứng minh một phần tử thuộc tập dữ liệu mà không cần tải cả tập dữ liệu với độ phức tạp $O(n)$.

#### 1.3. Các vấn đề liên quan cần giải quyết
1. **Xử lý lá lẻ & bảo mật hàm băm:** Chuẩn hóa cách ghép cặp khi số nút ở một tầng là số lẻ (nhân đôi nút cuối) và áp dụng *domain separation* (`0x00` cho nút lá, `0x01` cho nút trong) để chống va chạm và tấn công *second-preimage*.
2. **Truy vết sai lệch (*Tamper Localization*):** Đối chiếu cây/nhánh hash để khoanh vùng chính xác chỉ số chunk, file hoặc bản ghi bị sửa, thêm hoặc xóa thay vì chỉ báo sai toàn cục.
3. **Xác minh nhẹ SPV (*Simplified Payment Verification*):** Giảm chi phí xác minh thành viên từ $O(n)$ xuống $O(\log n)$ thông qua chuỗi Merkle Proof.
4. **Trực quan hóa cây:** Hiển thị trực quan các tầng của Merkle Tree, highlight đường dẫn Merkle Proof và đánh dấu màu cảnh báo các nhánh bị thay đổi khi có giả mạo.

---

### Phần 2: Cơ sở lý thuyết

#### 2.1. Nội dung lý thuyết cốt lõi
- **Hàm băm mật mã SHA-256:** Tính chất tất định, tính một chiều (*pre-image resistance*), chống va chạm (*collision resistance*) và hiệu ứng tuyết lở (*avalanche effect*).
- **Cấu trúc dữ liệu Merkle Tree:** Nút lá (*leaf node*), nút trong (*internal node*), gốc Merkle (*Merkle Root*), cách xử lý số lượng lá lẻ.
- **Cơ chế Merkle Proof & SPV:**
  - *Merkle Proof (Audit Path)* gồm các mã băm nút anh em và vị trí ghép (`left`/`right`) dọc đường đi từ lá lên gốc.
  - Thuật toán xác minh một phần tử thuộc tập dữ liệu với độ phức tạp thời gian và không gian $O(\log n)$.
  - Liên hệ thực tiễn: cơ chế **SPV (*Simplified Payment Verification*)** trong Blockchain cho phép nút nhẹ chỉ lưu Merkle Root vẫn xác minh được giao dịch.

#### 2.2. Công nghệ và thư viện sử dụng
- **Môi trường phát triển:** **VS Code** kết hợp môi trường ảo **Python `.venv`**.
- **Thư viện chuẩn Python:** `hashlib` (SHA-256), `json` (lưu/xuất Snapshot và Proof), `dataclasses` (định nghĩa các cấu trúc dữ liệu `MerkleNode`, `ProofStep`, `Snapshot`, `TamperReport`).
- **Framework giao diện & trực quan hóa:** **Streamlit** (kèm thành phần vẽ sơ đồ cây Graphviz / SVG / HTML; có thể mở rộng REST API với FastAPI nếu cần).
- **Kiểm thử & đo hiệu năng:** **pytest** (unit test & integration test) và `time`/`timeit` (benchmark).

---

### Phần 3: Triển khai (Kế hoạch code cho 2 người)

#### 3.1. Cấu trúc mã nguồn (`BTL_Blockchain/`)

Phân tách rõ tầng lõi (`core/`) và tầng ứng dụng/giao diện (`ui/`, `app.py`), cùng mô tả JSON schema cho Tree, Snapshot và Proof:

```text
BTL_Blockchain/
├── .venv/                     # Môi trường ảo Python
├── core/                      # [Người 1] Lõi Merkle Tree & Kiểm định toàn vẹn
│   ├── __init__.py
│   ├── models.py              # Dataclasses: MerkleNode, ProofStep, TamperReport, Snapshot
│   ├── hasher.py              # SHA-256 với domain separation (0x00 leaf, 0x01 node)
│   ├── chunker.py             # Đọc & chia chunk file / thư mục / danh sách bản ghi
│   ├── merkle_tree.py         # Dựng cây, xuất root, sinh & xác minh Merkle Proof
│   └── tamper_detector.py     # So sánh cây / snapshot & truy vết phần tử sai lệch
├── ui/                        # [Người 2] Giao diện Streamlit & Trực quan hóa (4 tab)
│   ├── __init__.py
│   ├── visualizer.py          # Vẽ cây Merkle & highlight đường dẫn Proof / Tamper
│   ├── tab_build.py           # Tab 1: Nhập liệu, dựng cây & xuất Snapshot JSON
│   ├── tab_visualize.py       # Tab 2: Trực quan hóa cấu trúc Merkle Tree
│   ├── tab_verify.py          # Tab 3: Xác minh Merkle Proof độc lập (SPV)
│   └── tab_tamper.py          # Tab 4: Giả lập sửa đổi & Truy vết sai lệch
├── tests/                     # Bộ kiểm thử pytest
│   ├── test_merkle_core.py    # [Người 1] Unit test lõi & 5 kịch bản kiểm thử
│   └── test_integration.py    # [Người 2] Integration test UI / Snapshot / Proof JSON
├── sample_data/               # Dữ liệu mẫu phục vụ demo & kiểm thử
├── app.py                     # [Người 2] Entry point ứng dụng Streamlit (4 tab)
├── benchmark.py               # [Người 1] Đo thời gian dựng cây & kích thước proof
├── requirements.txt           # streamlit, pytest, graphviz
├── Plan.md                    # Tài liệu kế hoạch dự án
└── README.md                  # Hướng dẫn cài đặt và chạy chương trình
```

#### 3.2. Phân công công việc cho 2 người & Interface Contract

- **Tách file sở hữu:**
  - **Người 1:** Sở hữu thư mục `core/`, `tests/test_merkle_core.py`, `benchmark.py`.
  - **Người 2:** Sở hữu `app.py`, thư mục `ui/`, `sample_data/`, `tests/test_integration.py`, `README.md`.
- **Chốt chữ ký hàm public & cấu trúc dữ liệu (`core/models.py`, `core/*.py`):**

```python
# core/models.py
@dataclass
class MerkleNode:
    hash_value: str
    level: int
    index: int
    left_hash: str | None = None
    right_hash: str | None = None
    is_duplicate: bool = False

@dataclass
class ProofStep:
    sibling_hash: str
    position: str  # "left" hoặc "right"

@dataclass
class Snapshot:
    name: str
    root_hash: str
    chunk_size: int
    leaf_hashes: list[str]
    levels: list[list[str]]  # Hash từ tầng lá (index 0) lên tầng root (index -1)

@dataclass
class TamperReport:
    is_valid: bool
    expected_root: str
    actual_root: str
    modified_indices: list[int]
    added_count: int
    removed_count: int
    tampered_paths: list[tuple[int, int]]  # Danh sách (level, index) cần tô đỏ trên cây
```

```python
# core/chunker.py
def chunk_bytes(data: bytes, chunk_size: int = 4096) -> list[bytes]: ...
def chunk_file(file_path: str, chunk_size: int = 4096) -> list[bytes]: ...
def load_records(records: list[str]) -> list[bytes]: ...

# core/merkle_tree.py
class MerkleTree:
    def __init__(self, chunks: list[bytes]) -> None: ...
    def get_root(self) -> str: ...
    def get_levels(self) -> list[list[MerkleNode]]: ...
    def generate_proof(self, leaf_index: int) -> list[ProofStep]: ...
    def export_snapshot(self, name: str, chunk_size: int = 4096) -> Snapshot: ...

def verify_proof(leaf_data: bytes, proof: list[ProofStep], root_hash: str) -> bool: ...

# core/tamper_detector.py
def detect_tamper(snapshot: Snapshot, current_chunks: list[bytes]) -> TamperReport: ...
```

- **Lộ trình 3 bước trên VS Code:**
  1. **Bước 1 – Thiết lập môi trường & khóa Contract:** Mở thư mục `BTL_Blockchain/` trong VS Code, tạo `.venv` (`python -m venv .venv`), chọn Python Interpreter `.venv`, cài `requirements.txt` (`streamlit`, `pytest`) và tạo khung `core/models.py` cùng các chữ ký hàm public.
  2. **Bước 2 – Code song song theo Contract:** Người 1 hoàn thiện các module trong `core/` và bộ test `pytest`; Người 2 hoàn thiện giao diện 4 tab trong `ui/` và `app.py` (dùng dữ liệu mẫu/mock theo `models.py` nếu lõi chưa xong hoàn toàn).
  3. **Bước 3 – Ghép nối & chạy kiểm thử trên VS Code:** Kết nối trực tiếp `app.py` với `core/`, chạy `pytest -v` và `streamlit run app.py` trên terminal VS Code để nghiệm thu và xuất số liệu từ `benchmark.py`.

#### 3.3. Phần mã chính (Core Logic)
- **Người 1 – Lõi thuật toán (`core/`):**
  1. **Dựng cây (`hasher.py`, `merkle_tree.py`):**
     - `hash_leaf(data: bytes)`: tính `sha256(b"\x00" + data).hexdigest()`.
     - `hash_node(left: str, right: str)`: tính `sha256(b"\x01" + bytes.fromhex(left) + bytes.fromhex(right)).hexdigest()`.
     - Duyệt từng tầng từ lá lên gốc; nếu số nút ở một tầng lẻ (và $> 1$), nhân đôi nút cuối (`is_duplicate=True`) trước khi ghép cặp.
  2. **Sinh & xác minh Merkle Proof (`merkle_tree.py`):**
     - `generate_proof(leaf_index)`: tại mỗi tầng từ lá lên sát gốc, lấy nút anh em tại `index ^ 1`, ghi nhận `ProofStep(sibling_hash, "right" | "left")` và cập nhật `index //= 2`.
     - `verify_proof(leaf_data, proof, root_hash)`: băm `leaf_data` thành hash lá, lặp qua từng `ProofStep` ghép trái/phải qua `hash_node` và đối chiếu kết quả cuối với `root_hash`.
  3. **Truy vết phần tử bị sửa (`tamper_detector.py`):**
     - Dựng cây từ `current_chunks`, so sánh `actual_root` với `snapshot.root_hash`; nếu khác nhau thì duyệt từ gốc xuống các nhánh có hash sai lệch và đối chiếu tầng lá để trả về `modified_indices`, `added_count`, `removed_count`, `tampered_paths`.
- **Người 2 – Giao diện Streamlit 4 tab (`app.py`, `ui/`):**
  1. **Tab 1 – Tạo cây & Snapshot (`tab_build.py`):** Tải file/thư mục hoặc nhập danh sách bản ghi, chọn `chunk_size`, dựng cây, hiển thị Merkle Root và tải về `snapshot.json`.
  2. **Tab 2 – Trực quan hóa Merkle Tree (`tab_visualize.py` + `visualizer.py`):** Vẽ cây phân tầng với mã hash rút gọn, chọn một lá để highlight đường đi Merkle Proof và tải về `proof.json`.
  3. **Tab 3 – Xác minh SPV độc lập (`tab_verify.py`):** Nhập dữ liệu 1 phần tử + `proof.json` + `root_hash` để kiểm chứng với độ phức tạp $O(\log n)$, hiển thị từng bước băm trung gian.
  4. **Tab 4 – Giả lập sửa đổi & Truy vết sai lệch (`tab_tamper.py`):** Nạp `snapshot.json` và dữ liệu kiểm tra (hoặc bấm sửa thử 1 byte/1 bản ghi) để hiển thị danh sách chunk lỗi và tô đỏ nhánh sai lệch trên cây.

#### 3.4. Kết quả dự kiến & Kịch bản nghiệm thu
- **5 test case kiểm thử (`tests/test_merkle_core.py`):**
  1. **TC1 – Dựng cây với số lá đa dạng:** Kiểm tra với 1 lá, số lá chẵn (4 lá), số lá lẻ (5 lá – có nhân đôi nút cuối) và kiểm tra xử lý lỗi khi đầu vào rỗng.
  2. **TC2 – Sinh và xác minh Merkle Proof hợp lệ:** Sinh proof cho mọi `leaf_index` từ $0$ đến $N-1$ (cả $N$ chẵn và lẻ), xác nhận `verify_proof(...) == True` và độ dài proof bằng $\lceil \log_2 N \rceil$.
  3. **TC3 – Xác minh thất bại khi dữ liệu hoặc Proof sai:** Sửa 1 ký tự trong `leaf_data`, đảo vị trí `left`/`right`, hoặc sửa 1 byte trong `sibling_hash` → `verify_proof(...)` phải trả về `False`.
  4. **TC4 – Truy vết chính xác phần tử bị sửa đổi:** Sửa nội dung tại chunk số $k$ (giữ nguyên tổng số chunk) → `detect_tamper` trả về `is_valid == False`, `modified_indices == [k]` và `tampered_paths` chứa đúng đường đi từ gốc tới lá $k$.
  5. **TC5 – Phát hiện sai lệch khi thêm hoặc xóa phần tử:** Thêm mới hoặc cắt bớt phần tử khỏi dữ liệu gốc → `detect_tamper` trả về `is_valid == False` và ghi nhận đúng `added_count` / `removed_count` cùng các vị trí bị ảnh hưởng.
- **Minh họa kết quả & Benchmark đưa vào Quyển:**
  - Ảnh chụp màn hình công cụ chạy thực tế trên các kịch bản: (1) Tạo cây và Merkle Root từ dữ liệu gốc; (2) Xác minh Merkle Proof thành công cho một phần tử; (3) Sửa đổi dữ liệu và công cụ khoanh vùng chính xác phần tử bị thay đổi (đầy đủ cả 4 tab).
  - Bảng thống kê kết quả benchmark (thời gian tạo cây, độ sâu cây, kích thước Merkle Proof và thời gian verify khi tăng số lượng lá $N$ từ $10^2$ đến $10^5$).

---

## 4. Kết luận

### 4.1. Giá trị thu được
- Hoàn thiện công cụ kiểm tra tính toàn vẹn dữ liệu trực quan bằng **Merkle Tree**, phân tách rõ lõi thuật toán mật mã (`core/`) và giao diện tương tác (`ui/`, `app.py`).
- Chứng minh được hiệu quả xác minh cục bộ theo cơ chế SPV ($O(\log n)$) và khả năng định vị chính xác phần dữ liệu bị giả mạo so với phương pháp băm tuyến tính truyền thống.

### 4.2. Hạn chế hiện tại
- Cây hiện tại xây dựng trên dữ liệu tĩnh trong bộ nhớ (RAM) và lưu Snapshot dưới dạng file JSON; khi thay đổi 1 phần tử hoặc chèn/xóa ở đầu/giữa tập dữ liệu, cần dựng lại các nhánh liên quan hoặc toàn bộ cây.
- Giao diện trực quan hóa toàn bộ cây chỉ hiển thị tối ưu với số lượng nút lá vừa phải; khi $N$ quá lớn (hàng triệu phần tử), việc lưu toàn bộ cây JSON và vẽ full sơ đồ sẽ tốn bộ nhớ.

### 4.3. Khả năng mở rộng
- Hỗ trợ cập nhật cây động (*Dynamic / Incremental / Sparse Merkle Tree*) để thêm/sửa/xóa phần tử hiệu quả hơn.
- Lưu trữ cấu trúc cây trên cơ sở dữ liệu hoặc IPFS để xử lý tập dữ liệu kích thước lớn.
- Mở rộng sang *Merkle Patricia Trie* (như Ethereum) hoặc xuất smart contract Solidity để xác minh Merkle Proof trực tiếp *on-chain*.
