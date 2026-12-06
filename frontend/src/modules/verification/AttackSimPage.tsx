import { useState, type ChangeEvent } from "react";
import { readJsonFile, simulateAttack } from "../../api/client";
import type {
  AttackSimulationResult,
  AttackType,
  SignaturePackage,
} from "../../types/signature";

const STORAGE_SIGNATURE = "cse465_latest_signature";

const ATTACK_OPTIONS: { value: AttackType; label: string; description: string }[] = [
  {
    value: "tamper_message",
    label: "Sửa nội dung biên nhận",
    description: "Thay đổi nội dung đã ký nhưng giữ nguyên chữ ký và khóa.",
  },
  {
    value: "forge_signature",
    label: "Giả mạo chữ ký",
    description: "Thay đổi chữ ký Hex nhưng giữ nguyên biên nhận và khóa.",
  },
  {
    value: "wrong_public_key",
    label: "Dùng sai Public Key",
    description: "Thử xác minh bằng một Public Key khác.",
  },
];

function isSignaturePackage(value: unknown): value is SignaturePackage {
  if (!value || typeof value !== "object") return false;
  const candidate = value as Record<string, unknown>;
  return (
    (candidate.algorithm === "ecdsa" || candidate.algorithm === "rsa") &&
    typeof candidate.message_hash === "string" &&
    typeof candidate.signature_hex === "string" &&
    typeof candidate.signature_b64 === "string" &&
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

/** Demonstrate how changing a signed receipt causes verification to fail. */
export function AttackSimPage() {
  const [savedSignature] = useState(getSavedSignature);
  const [message, setMessage] = useState(savedSignature?.message ?? "");
  const [signaturePackage, setSignaturePackage] = useState<SignaturePackage | null>(
    savedSignature?.pkg ?? null
  );
  const [attackType, setAttackType] = useState<AttackType>("tamper_message");
  const [result, setResult] = useState<AttackSimulationResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(
    savedSignature ? "Đã nạp gói chữ ký mới nhất trong phiên." : null
  );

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
      setSignaturePackage(parsed);
      setResult(null);
      setNotice("Đã nạp gói chữ ký. Nhập đúng nội dung đã ký để bắt đầu giả lập.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Không thể đọc gói chữ ký.");
    } finally {
      event.target.value = "";
    }
  };

  const handleSimulate = async () => {
    setError(null);
    setNotice(null);
    setResult(null);
    if (!signaturePackage) {
      setError("Vui lòng nạp gói chữ ký từ phiên hoặc chọn file .sig.json.");
      return;
    }
    if (!message.trim()) {
      setError("Vui lòng nhập chính xác nội dung đã được ký.");
      return;
    }

    setLoading(true);
    try {
      const simulation = await simulateAttack(message, signaturePackage, attackType);
      setResult(simulation);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Không thể mô phỏng kịch bản tấn công.");
    } finally {
      setLoading(false);
    }
  };

  const selectedAttack = ATTACK_OPTIONS.find((option) => option.value === attackType);

  return (
    <section className="card stack">
      <div className="section-head">
        <div>
          <span className="role-badge">Vai trò: Hệ thống kiểm thử an toàn</span>
          <h2>4. Giả lập Shipper giả</h2>
          <p className="muted">
            Thử thay đổi biên nhận, chữ ký hoặc Public Key. Mô phỏng chỉ xử lý dữ liệu cục bộ của
            bài tập và không gửi yêu cầu ra bên ngoài.
          </p>
        </div>
      </div>

      <div className="row-controls">
        <div>
          <strong>Thuật toán gói chữ ký: </strong>
          <code>{signaturePackage?.algorithm.toUpperCase() ?? "Chưa nạp"}</code>
        </div>
        <label className="btn btn-sm file-btn">
          Nạp gói chữ ký .sig.json
          <input type="file" accept=".json,.sig.json" hidden onChange={handlePackageUpload} />
        </label>
      </div>

      <label className="stack-sm">
        <span className="field-label">Nội dung gốc đã ký</span>
        <textarea
          rows={7}
          value={message}
          onChange={(event) => {
            setMessage(event.target.value);
            setResult(null);
          }}
          placeholder="Dán chính xác nội dung biên nhận đã ký ở Tab 2"
        />
      </label>

      <div className="stack-sm">
        <span className="field-label">Kịch bản tấn công</span>
        <div className="grid-2">
          {ATTACK_OPTIONS.map((option) => (
            <label className="panel stack-sm" key={option.value}>
              <span>
                <input
                  type="radio"
                  name="attack-type"
                  value={option.value}
                  checked={attackType === option.value}
                  onChange={() => {
                    setAttackType(option.value);
                    setResult(null);
                  }}
                />{" "}
                <strong>{option.label}</strong>
              </span>
              <span className="muted">{option.description}</span>
            </label>
          ))}
        </div>
        {selectedAttack && <p className="muted">{selectedAttack.description}</p>}
      </div>

      <div>
        <button
          type="button"
          className="btn btn-primary"
          onClick={handleSimulate}
          disabled={loading}
        >
          {loading ? "Đang mô phỏng..." : "Chạy mô phỏng tấn công"}
        </button>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {notice && <div className="alert alert-success">{notice}</div>}

      {result && (
        <div className="stack">
          <div className="grid-2">
            <div className={`alert ${result.original_valid ? "alert-success" : "alert-error"}`}>
              <strong>Trước tấn công</strong>
              <p>{result.original_valid ? "Chữ ký gốc hợp lệ." : "Chữ ký gốc không hợp lệ."}</p>
            </div>
            <div
              className={`alert ${
                result.original_valid && result.attacked_valid
                  ? "alert-success"
                  : "alert-error"
              }`}
            >
              <strong>Sau tấn công</strong>
              <p>
                {!result.original_valid
                  ? "Không thể mô phỏng vì chữ ký gốc không hợp lệ."
                  : result.attacked_valid
                    ? "Chữ ký vẫn hợp lệ."
                    : "Tấn công đã bị phát hiện."}
              </p>
            </div>
          </div>

          <div className="panel stack-sm">
            <strong>Kết quả xác minh sau tấn công: {result.verify_result.failure_stage}</strong>
            <p>{result.verify_result.detail}</p>
            <div className="kv-list">
              <div>
                <span>SHA-256 thực tế:</span>
                <code className="break-all">{result.verify_result.actual_hash || "(không có)"}</code>
              </div>
              <div>
                <span>SHA-256 mong đợi:</span>
                <code className="break-all">
                  {result.verify_result.expected_hash || "(không cung cấp)"}
                </code>
              </div>
              <div>
                <span>Dữ liệu bị thay đổi / Public Key thử nghiệm:</span>
                <code className="break-all">{result.mutated_preview}</code>
              </div>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
