import { useState, type ChangeEvent } from "react";
import { readJsonFile, verifyFile, verifyMessage } from "../../api/client";
import { CryptoFlowDiagram } from "../../components/CryptoFlowDiagram";
import { PayloadInput, type PayloadMode } from "../../components/PayloadInput";
import type {
  AlgorithmType,
  SignaturePackage,
  VerifyResult,
} from "../../types/signature";

const STORAGE_SIGNATURE = "cse465_latest_signature";

function isSignaturePackage(value: unknown): value is SignaturePackage {
  if (!value || typeof value !== "object") return false;
  const candidate = value as Record<string, unknown>;
  return (
    (candidate.algorithm === "ecdsa" || candidate.algorithm === "rsa") &&
    typeof candidate.message_hash === "string" &&
    typeof candidate.signature_hex === "string" &&
    typeof candidate.public_key_pem === "string" &&
    typeof candidate.fingerprint === "string" &&
    typeof candidate.timestamp === "string"
  );
}

function getSavedSignature(): { message: string; pkg: SignaturePackage } | null {
  const saved = sessionStorage.getItem(STORAGE_SIGNATURE);
  if (!saved) return null;
  try {
    const parsed: unknown = JSON.parse(saved);
    if (!parsed || typeof parsed !== "object") return null;
    const candidate = parsed as { message?: unknown; package?: unknown };
    if (!isSignaturePackage(candidate.package)) return null;
    return {
      message: typeof candidate.message === "string" ? candidate.message : "",
      pkg: candidate.package,
    };
  } catch {
    return null;
  }
}

/** Verify signed delivery receipt messages or files (Module 2 - Người 2). */
export function VerifyPage() {
  const [savedSignature] = useState(getSavedSignature);
  const [mode, setMode] = useState<PayloadMode>("text");
  const [textValue, setTextValue] = useState(savedSignature?.message ?? "");
  const [fileValue, setFileValue] = useState<File | null>(null);
  const [algorithm, setAlgorithm] = useState<AlgorithmType>(
    savedSignature?.pkg.algorithm ?? "ecdsa"
  );
  const [signatureHex, setSignatureHex] = useState(
    savedSignature?.pkg.signature_hex ?? ""
  );
  const [publicKeyPem, setPublicKeyPem] = useState(
    savedSignature?.pkg.public_key_pem ?? ""
  );
  const [expectedHash, setExpectedHash] = useState(
    savedSignature?.pkg.message_hash ?? ""
  );
  const [result, setResult] = useState<VerifyResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(
    savedSignature ? "Đã nạp chữ ký mới nhất trong phiên." : null
  );

  const applyPackage = (pkg: SignaturePackage) => {
    setAlgorithm(pkg.algorithm);
    setSignatureHex(pkg.signature_hex);
    setPublicKeyPem(pkg.public_key_pem);
    setExpectedHash(pkg.message_hash);
    setResult(null);
  };

  const handlePackageUpload = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    setError(null);
    setNotice(null);
    try {
      const parsed: unknown = await readJsonFile<unknown>(file);
      if (!isSignaturePackage(parsed)) {
        throw new Error("File không đúng định dạng .sig.json.");
      }
      applyPackage(parsed);
      setNotice("Đã nạp gói chữ ký (.sig.json).");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Không thể đọc gói chữ ký.");
    } finally {
      event.target.value = "";
    }
  };

  const handleVerify = async () => {
    setError(null);
    setNotice(null);
    setResult(null);
    if (!signatureHex.trim() || !publicKeyPem.trim()) {
      setError("Vui lòng nạp .sig.json hoặc nhập chữ ký và Public Key.");
      return;
    }
    if (mode === "text" && !textValue.trim()) {
      setError("Vui lòng nhập nội dung biên nhận cần xác minh.");
      return;
    }
    if (mode === "file" && !fileValue) {
      setError("Vui lòng chọn tệp biên nhận cần xác minh.");
      return;
    }

    setLoading(true);
    try {
      const verification =
        mode === "text"
          ? await verifyMessage(
              textValue,
              signatureHex,
              publicKeyPem,
              algorithm,
              expectedHash || undefined
            )
          : await verifyFile(
              fileValue as File,
              signatureHex,
              publicKeyPem,
              algorithm,
              expectedHash || undefined
            );
      setResult(verification);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Xác minh chữ ký thất bại.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="card stack">
      <div className="section-head">
        <div>
          <span className="role-badge">Vai trò: Hệ thống đối soát</span>
          <h2>3. Đối soát biên nhận giao hàng</h2>
          <p className="muted">
            Kiểm tra nội dung, SHA-256 và chữ ký bằng Public Key của khách hàng. Nội dung hoặc chữ
            ký bị thay đổi sẽ không được chấp nhận.
          </p>
        </div>
      </div>

      <div className="row-controls">
        <label className="field-inline">
          <span>Thuật toán:</span>
          <select
            value={algorithm}
            onChange={(event) => setAlgorithm(event.target.value as AlgorithmType)}
          >
            <option value="ecdsa">ECDSA (secp256k1)</option>
            <option value="rsa">RSA-2048 (PSS)</option>
          </select>
        </label>
        <label className="btn btn-sm file-btn">
          Nạp gói chữ ký .sig.json
          <input type="file" accept=".json,.sig.json" hidden onChange={handlePackageUpload} />
        </label>
      </div>

      <PayloadInput
        mode={mode}
        onModeChange={setMode}
        textValue={textValue}
        onTextChange={setTextValue}
        fileValue={fileValue}
        onFileChange={setFileValue}
        label="Biên nhận cần đối soát"
      />

      <div className="stack-sm">
        <label className="field-label" htmlFor="verify-signature">
          Chữ ký (Hex)
        </label>
        <textarea
          id="verify-signature"
          rows={3}
          value={signatureHex}
          onChange={(event) => setSignatureHex(event.target.value)}
          placeholder="Nạp từ .sig.json hoặc dán chữ ký Hex"
        />
      </div>

      <div className="stack-sm">
        <label className="field-label" htmlFor="verify-public-key">
          Public Key của khách hàng (PEM)
        </label>
        <textarea
          id="verify-public-key"
          rows={5}
          value={publicKeyPem}
          onChange={(event) => setPublicKeyPem(event.target.value)}
          placeholder="-----BEGIN PUBLIC KEY-----"
        />
      </div>

      <div className="stack-sm">
        <label className="field-label" htmlFor="verify-expected-hash">
          SHA-256 mong đợi (lấy từ .sig.json)
        </label>
        <input
          id="verify-expected-hash"
          type="text"
          value={expectedHash}
          onChange={(event) => setExpectedHash(event.target.value)}
          placeholder="64 ký tự hex; để trống nếu không có"
        />
      </div>

      <div>
        <button
          type="button"
          className="btn btn-primary"
          onClick={handleVerify}
          disabled={loading}
        >
          {loading ? "Đang đối soát..." : "Xác minh chữ ký"}
        </button>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {notice && <div className="alert alert-success">{notice}</div>}

      <CryptoFlowDiagram
        mode="verify"
        algorithm={result?.algorithm ?? algorithm}
        digestHex={result?.actual_hash || expectedHash}
        signaturePreview={signatureHex}
        status={result ? (result.is_valid ? "valid" : "failed") : "idle"}
        failureStage={result?.failure_stage}
      />

      {result && (
        <div className={`alert ${result.is_valid ? "alert-success" : "alert-error"}`}>
          <strong>{result.is_valid ? "Biên nhận hợp lệ" : "Xác minh thất bại"}</strong>
          <p>{result.detail}</p>
          <div className="kv-list">
            <div>
              <span>Giai đoạn lỗi:</span>
              <code>{result.failure_stage}</code>
            </div>
            <div>
              <span>SHA-256 thực tế:</span>
              <code className="break-all">{result.actual_hash || "(không có)"}</code>
            </div>
            <div>
              <span>SHA-256 mong đợi:</span>
              <code className="break-all">{result.expected_hash || "(không cung cấp)"}</code>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
