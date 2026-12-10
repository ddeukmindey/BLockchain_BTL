import type { AlgorithmType, FailureStage } from "../types/signature";

export interface CryptoFlowDiagramProps {
  mode: "sign" | "verify";
  algorithm: AlgorithmType;
  digestHex?: string;
  signaturePreview?: string;
  status?: "idle" | "valid" | "failed";
  failureStage?: FailureStage;
}

/** Contract skeleton component (Module 1 - Người 1). */
export function CryptoFlowDiagram({
  mode,
  algorithm,
  status = "idle",
  failureStage = "none",
}: CryptoFlowDiagramProps) {
  return (
    <div className="card stub-box">
      <p>
        <strong>CryptoFlowDiagram</strong> ({mode.toUpperCase()} / {algorithm.toUpperCase()}) — trạng
        thái: <code>{status}</code>, failureStage: <code>{failureStage}</code>
      </p>
      <p className="muted">TODO (Module 1 - Người 1): Triển khai sơ đồ trực quan các bước Hash-then-Sign.</p>
    </div>
  );
}
