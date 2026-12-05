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

const STORAGE_KEY = "cse465_latest_keypair";

/** Digital signing page supporting text and file payloads (Module 1 - Người 1). */
export function SignPage() {
  const [algorithm, setAlgorithm] = useState<AlgorithmType>("ecdsa");
  const [mode, setMode] = useState<PayloadMode>("text");
  const [textValue, setTextValue] = useState<string>(
    "Hop dong chuyen giao tai san so - CSE465 De K"
  );
  const [fileValue, setFileValue] = useState<File | null>(null);
  const [privateKeyPem, setPrivateKeyPem] = useState<string>("");
  const [pkg, setPkg] = useState<SignaturePackage | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const handleLoadSessionKey = () => {
    setError(null);
    const saved = sessionStorage.getItem(STORAGE_KEY);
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

  const handleQuickGenKey = async () => {
    setError(null);
    try {
      const generated = await generateKeys(algorithm);
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify(generated));
      setPrivateKeyPem(generated.private_key_pem);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Không thể sinh khóa nhanh.");
    }
  };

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

  const handleSign = async () => {
    setError(null);
    if (!privateKeyPem.trim()) {
      setError("Vui lòng nhập hoặc nạp Private Key (PEM) trước khi ký.");
      return;
    }
    if (mode === "text" && !textValue.trim()) {
      setError("Vui lòng nhập nội dung văn bản cần ký.");
      return;
    }
    if (mode === "file" && !fileValue) {
      setError("Vui lòng chọn tệp tin cần ký.");
      return;
    }

    setLoading(true);
    try {
      const signed =
        mode === "text"
          ? await signMessage(textValue, privateKeyPem, algorithm)
          : await signFile(fileValue as File, privateKeyPem, algorithm);
      setPkg(signed);
    } catch (err) {
      setPkg(null);
      setError(err instanceof Error ? err.message : "Ký số thất bại.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="card stack">
      <div className="section-head">
        <div>
          <h2>2. Ký số dữ liệu (Digital Signing)</h2>
          <p className="muted">
            Băm dữ liệu bằng SHA-256, ký bằng Private Key và đóng gói thành tệp{" "}
            <code>.sig.json</code>.
          </p>
        </div>
      </div>

      <div className="row-controls">
        <label className="field-inline">
          <span>Thuật toán:</span>
          <select
            value={algorithm}
            onChange={(e) => setAlgorithm(e.target.value as AlgorithmType)}
          >
            <option value="ecdsa">ECDSA (secp256k1)</option>
            <option value="rsa">RSA-2048 (PSS)</option>
          </select>
        </label>

        <div className="btn-group">
          <button type="button" className="btn btn-sm" onClick={handleLoadSessionKey}>
            Nạp khóa từ Tab 1
          </button>
          <button type="button" className="btn btn-sm" onClick={handleQuickGenKey}>
            Sinh nhanh khóa {algorithm.toUpperCase()}
          </button>
        </div>
      </div>

      <PayloadInput
        mode={mode}
        onModeChange={setMode}
        textValue={textValue}
        onTextChange={setTextValue}
        fileValue={fileValue}
        onFileChange={setFileValue}
        label="Dữ liệu cần ký"
      />

      <div className="stack-sm">
        <div className="panel-head">
          <label className="field-label">Private Key (PEM)</label>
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
          {loading ? "Đang tạo chữ ký..." : "Tạo chữ ký số"}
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
            <strong>Gói chữ ký số đã tạo (Signature Package)</strong>
            <button
              type="button"
              className="btn btn-primary btn-sm"
              onClick={() =>
                downloadJsonFile(
                  `signature_${pkg.algorithm}_${pkg.fingerprint}.sig.json`,
                  pkg
                )
              }
            >
              Tải .sig.json
            </button>
          </div>
          <div className="kv-list">
            <div>
              <span>SHA-256 Digest:</span>
              <code>{pkg.message_hash}</code>
            </div>
            <div>
              <span>Key Fingerprint:</span>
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
