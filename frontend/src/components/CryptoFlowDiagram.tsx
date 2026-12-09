import type { AlgorithmType, FailureStage } from "../types/signature";

export interface CryptoFlowDiagramProps {
  mode: "sign" | "verify";
  algorithm: AlgorithmType;
  digestHex?: string;
  signaturePreview?: string;
  status?: "idle" | "valid" | "failed";
  failureStage?: FailureStage;
}

interface FlowStepItem {
  id: string;
  title: string;
  detail: string;
  state: "neutral" | "ok" | "error";
}

/** Rút gọn chuỗi hex dài để hiển thị gọn trên sơ đồ (giữ nguyên chuỗi gốc ở tooltip). */
function shortenHex(value?: string, head = 12, tail = 10): string {
  if (!value) return "Chưa có dữ liệu";
  if (value.length <= head + tail + 3) return value;
  return `${value.slice(0, head)}...${value.slice(-tail)}`;
}

/** Sơ đồ trực quan 4 bước cho luồng ký nhận và đối soát biên nhận giao hàng. */
export function CryptoFlowDiagram({
  mode,
  algorithm: _algorithm,
  digestHex,
  signaturePreview,
  status = "idle",
  failureStage = "none",
}: CryptoFlowDiagramProps) {
  const algoLabel = "ECDSA (secp256k1)";

  // Xác định màu trạng thái của bước băm SHA-256
  const digestState: FlowStepItem["state"] =
    status === "idle"
      ? "neutral"
      : failureStage === "hash_mismatch"
        ? "error"
        : "ok";

  // Xác định màu trạng thái của bước xử lý khóa (Private Key khi ký / Public Key khi đối soát)
  const keyState: FlowStepItem["state"] =
    status === "idle"
      ? "neutral"
      : failureStage === "wrong_key"
        ? "error"
        : failureStage === "hash_mismatch"
          ? "neutral"
          : "ok";

  // Xác định màu trạng thái của bước kết quả cuối cùng
  const finalState: FlowStepItem["state"] =
    status === "idle"
      ? "neutral"
      : status === "valid"
        ? "ok"
        : "error";

  const steps: FlowStepItem[] = [
    {
      id: "payload",
      title: mode === "sign" ? "1. Biên nhận đơn hàng" : "1. Biên nhận cần đối soát",
      detail: mode === "sign" ? "Mã đơn + Hàng + COD + Nonce" : "Dữ liệu đơn do Shipper nộp",
      state: status === "idle" ? "neutral" : "ok",
    },
    {
      id: "digest",
      title: "2. Vân tay SHA-256",
      detail: shortenHex(digestHex),
      state: digestState,
    },
    {
      id: "key",
      title: mode === "sign" ? "3. Ký bằng Private Key Khách" : "3. Đối chiếu Public Key Khách",
      detail: algoLabel,
      state: keyState,
    },
    {
      id: "result",
      title: mode === "sign" ? "4. Chữ ký riêng đơn này" : "4. Kết quả đối soát",
      detail:
        mode === "sign"
          ? shortenHex(signaturePreview)
          : status === "valid"
            ? "Hợp lệ (Đúng khách nhận)"
            : status === "failed"
              ? `Cảnh báo giả mạo (${failureStage})`
              : "Chờ đối soát",
      state: finalState,
    },
  ];

  return (
    <div className="flow-wrapper" aria-label="Sơ đồ luồng xác thực biên nhận">
      <div className="flow-grid">
        {steps.map((step, idx) => (
          <div key={step.id} className="flow-cell">
            <div className={`flow-box ${step.state}`}>
              <span className="flow-title">{step.title}</span>
              <code
                className="flow-detail"
                title={
                  step.id === "digest"
                    ? digestHex
                    : step.id === "result" && mode === "sign"
                      ? signaturePreview
                      : step.detail
                }
              >
                {step.detail}
              </code>
            </div>
            {idx < steps.length - 1 && <span className="flow-arrow">→</span>}
          </div>
        ))}
      </div>
    </div>
  );
}
