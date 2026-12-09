import { useState, type ChangeEvent } from "react";
import {
  downloadJsonFile,
  generateKeys,
  readFileAsText,
  signFile,
  signMessage,
} from "../../api/client";
import { CryptoFlowDiagram } from "../../components/CryptoFlowDiagram";
import { PayloadInput, type PayloadMode } from "../../components/PayloadInput";
import type { AlgorithmType, KeyPairInfo, SignaturePackage } from "../../types/signature";

const STORAGE_KEYPAIR = "cse465_latest_keypair";
const STORAGE_SIGNATURE = "cse465_latest_signature";

/** Sinh chuỗi Nonce ngẫu nhiên 4 bytes (8 ký tự hex) dùng 1 lần cho mỗi đơn hàng. */
function randomNonce(): string {
  const bytes = new Uint8Array(4);
  crypto.getRandomValues(bytes);
  return Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
}

/** Định dạng thông tin đơn hàng COD thành chuỗi biên nhận chuẩn trước khi ký. */
function formatReceipt(orderId: string, itemName: string, codAmount: string, nonce: string): string {
  return [
    `MA DON HANG: ${orderId}`,
    `SAN PHAM: ${itemName}`,
    `TIEN THU HO (COD): ${codAmount}`,
    `NONCE (1 LAN): ${nonce}`,
    `XAC NHAN: Da kiem tra va nhan hang tan tay.`,
  ].join("\n");
}

/** Trang ký xác nhận biên nhận giao hàng theo cơ chế 1 đơn - 1 chữ ký (Module 1 - Người 1). */
export function SignPage() {
  const [algorithm, setAlgorithm] = useState<AlgorithmType>("ecdsa");
  const [orderId, setOrderId] = useState<string>("DH-2026-001");
  const [itemName, setItemName] = useState<string>("Giay the thao XYZ (Size 42)");
  const [codAmount, setCodAmount] = useState<string>("350.000 VND");
  const [nonce, setNonce] = useState<string>(() => randomNonce());

  const [mode, setMode] = useState<PayloadMode>("text");
  const [textValue, setTextValue] = useState<string>(() =>
    formatReceipt("DH-2026-001", "Giay the thao XYZ (Size 42)", "350.000 VND", nonce)
  );
  const [fileValue, setFileValue] = useState<File | null>(null);
  const [privateKeyPem, setPrivateKeyPem] = useState<string>("");
  const [pkg, setPkg] = useState<SignaturePackage | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  /** Đồng bộ các ô nhập nhanh đơn COD vào vùng nội dung biên nhận sẽ ký. */
  const syncReceiptText = (
    nextOrderId: string,
    nextItem: string,
    nextCod: string,
    nextNonce: string
  ) => {
    setMode("text");
    setTextValue(formatReceipt(nextOrderId, nextItem, nextCod, nextNonce));
  };

  /** Nạp Private Key và thuật toán vừa sinh từ Tab 1 thông qua sessionStorage. */
  const handleLoadSessionKey = () => {
    setError(null);
    const saved = sessionStorage.getItem(STORAGE_KEYPAIR);
    if (!saved) {
      setError("Chưa có cặp khóa nào trong phiên. Hãy tạo ở Tab 1 hoặc bấm Sinh khóa nhanh.");
      return;
    }
    try {
      const parsed = JSON.parse(saved) as KeyPairInfo;
      setAlgorithm(parsed.algorithm);
      setPrivateKeyPem(parsed.private_key_pem);
    } catch {
      setError("Không đọc được khóa đã lưu trong phiên.");
    }
  };

  /** Gọi API sinh nhanh cặp khóa mới ngay tại Tab 2 để thử nghiệm nhanh. */
  const handleQuickGenKey = async () => {
    setError(null);
    try {
      const generated = await generateKeys(algorithm);
      sessionStorage.setItem(STORAGE_KEYPAIR, JSON.stringify(generated));
      setPrivateKeyPem(generated.private_key_pem);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Không thể sinh khóa nhanh.");
    }
  };

  /** Đọc nội dung Private Key từ tệp .pem người dùng chọn trên máy. */
  const handlePemUpload = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    setError(null);
    try {
      const pemText = await readFileAsText(file);
      setPrivateKeyPem(pemText);
    } catch {
      setError("Không thể đọc file .pem.");
    }
  };

  /** Kiểm tra đầu vào và gọi API ký văn bản hoặc ký tệp tin, sau đó lưu gói .sig.json vào phiên. */
  const handleSign = async () => {
    setError(null);
    if (!privateKeyPem.trim()) {
      setError("Vui lòng nhập hoặc nạp Private Key của Khách hàng trước khi ký.");
      return;
    }
    if (mode === "text" && !textValue.trim()) {
      setError("Vui lòng nhập nội dung biên nhận cần ký.");
      return;
    }
    if (mode === "file" && !fileValue) {
      setError("Vui lòng chọn tệp biên nhận cần ký.");
      return;
    }

    setLoading(true);
    try {
      const signed =
        mode === "text"
          ? await signMessage(textValue, privateKeyPem, algorithm)
          : await signFile(fileValue as File, privateKeyPem, algorithm);
      setPkg(signed);
      sessionStorage.setItem(
        STORAGE_SIGNATURE,
        JSON.stringify({
          message: mode === "text" ? textValue : "",
          package: signed,
        })
      );
    } catch (err) {
      setPkg(null);
      setError(err instanceof Error ? err.message : "Ký xác nhận đơn hàng thất bại.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="card stack">
      <div className="section-head">
        <div>
          <span className="role-badge">Vai trò: Khách hàng (Chỉ ký khi nhận hàng tận tay)</span>
          <h2>2. Ký xác nhận Biên nhận Giao hàng COD</h2>
          <p className="muted">
            Mỗi mã đơn hàng + Nonce tạo ra 1 chữ ký duy nhất. Shipper không thể dùng lại chữ ký này
            cho đơn sau hoặc sửa số tiền COD.
          </p>
        </div>
      </div>

      <div className="row-controls">
        <label className="field-inline">
          <span>Thuật toán:</span>
          <input
            type="text"
            readOnly
            value="ECDSA (secp256k1)"
          />
        </label>

        <div className="btn-group">
          <button type="button" className="btn btn-sm" onClick={handleLoadSessionKey}>
            Nạp khóa Khách từ Tab 1
          </button>
          <button type="button" className="btn btn-sm" onClick={handleQuickGenKey}>
            Sinh nhanh khóa {algorithm.toUpperCase()}
          </button>
        </div>
      </div>

      <div className="receipt-builder stack-sm">
        <div className="panel-head">
          <strong>Tạo nhanh Biên nhận Đơn hàng COD (1 Mã đơn – 1 Nonce)</strong>
          <button
            type="button"
            className="btn btn-sm"
            onClick={() => syncReceiptText(orderId, itemName, codAmount, nonce)}
          >
            Cập nhật biên nhận
          </button>
        </div>

        <div className="receipt-grid">
          <label className="field-col">
            <span>Mã đơn hàng</span>
            <input
              type="text"
              value={orderId}
              onChange={(e) => {
                setOrderId(e.target.value);
                syncReceiptText(e.target.value, itemName, codAmount, nonce);
              }}
            />
          </label>

          <label className="field-col">
            <span>Tên hàng hóa</span>
            <input
              type="text"
              value={itemName}
              onChange={(e) => {
                setItemName(e.target.value);
                syncReceiptText(orderId, e.target.value, codAmount, nonce);
              }}
            />
          </label>

          <label className="field-col">
            <span>Tiền thu hộ (COD)</span>
            <input
              type="text"
              value={codAmount}
              onChange={(e) => {
                setCodAmount(e.target.value);
                syncReceiptText(orderId, itemName, e.target.value, nonce);
              }}
            />
          </label>

          <label className="field-col">
            <span>Nonce (dùng 1 lần)</span>
            <div className="nonce-row">
              <input
                type="text"
                value={nonce}
                onChange={(e) => {
                  setNonce(e.target.value);
                  syncReceiptText(orderId, itemName, codAmount, e.target.value);
                }}
              />
              <button
                type="button"
                className="btn btn-sm"
                onClick={() => {
                  const next = randomNonce();
                  setNonce(next);
                  syncReceiptText(orderId, itemName, codAmount, next);
                }}
              >
                Mới
              </button>
            </div>
          </label>
        </div>
      </div>

      <PayloadInput
        mode={mode}
        onModeChange={setMode}
        textValue={textValue}
        onTextChange={setTextValue}
        fileValue={fileValue}
        onFileChange={setFileValue}
        label="Nội dung biên nhận giao hàng sẽ ký"
      />

      <div className="stack-sm">
        <div className="panel-head">
          <label className="field-label">Private Key của Khách hàng (PEM)</label>
          <label className="btn btn-sm file-btn">
            Nạp từ file .pem
            <input type="file" accept=".pem,.txt" hidden onChange={handlePemUpload} />
          </label>
        </div>
        <textarea
          rows={5}
          value={privateKeyPem}
          onChange={(e) => setPrivateKeyPem(e.target.value)}
          placeholder="-----BEGIN PRIVATE KEY-----&#10;...&#10;-----END PRIVATE KEY-----"
        />
      </div>

      <div>
        <button
          type="button"
          className="btn btn-primary"
          onClick={handleSign}
          disabled={loading}
        >
          {loading ? "Đang tạo chữ ký..." : "Ký xác nhận đã nhận hàng"}
        </button>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      <CryptoFlowDiagram
        mode="sign"
        algorithm={pkg?.algorithm ?? algorithm}
        digestHex={pkg?.message_hash}
        signaturePreview={pkg?.signature_hex}
        status={pkg ? "valid" : "idle"}
      />

      {pkg && (
        <div className="panel stack-sm">
          <div className="panel-head">
            <strong>Chứng từ chữ ký đơn hàng (.sig.json)</strong>
            <button
              type="button"
              className="btn btn-primary btn-sm"
              onClick={() =>
                downloadJsonFile(`receipt_${orderId}_${pkg.fingerprint}.sig.json`, pkg)
              }
            >
              Tải .sig.json
            </button>
          </div>
          <div className="kv-list">
            <div>
              <span>SHA-256 Digest (vân tay đơn hàng):</span>
              <code>{pkg.message_hash}</code>
            </div>
            <div>
              <span>Mã định danh Khách (Fingerprint):</span>
              <code>{pkg.fingerprint}</code>
            </div>
            <div>
              <span>Signature (Hex):</span>
              <code className="break-all">{pkg.signature_hex}</code>
            </div>
            <div>
              <span>Signature (Base64):</span>
              <code className="break-all">{pkg.signature_b64}</code>
            </div>
            <div>
              <span>Timestamp (UTC):</span>
              <code>{pkg.timestamp}</code>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
