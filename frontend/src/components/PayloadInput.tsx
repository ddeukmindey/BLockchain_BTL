import type { ChangeEvent } from "react";

export type PayloadMode = "text" | "file";

interface PayloadInputProps {
  mode: PayloadMode;
  onModeChange: (mode: PayloadMode) => void;
  textValue: string;
  onTextChange: (value: string) => void;
  fileValue: File | null;
  onFileChange: (file: File | null) => void;
  label?: string;
}

/** Shared reusable input component supporting both UTF-8 text and file upload. */
export function PayloadInput({
  mode,
  onModeChange,
  textValue,
  onTextChange,
  fileValue,
  onFileChange,
  label = "Dữ liệu đầu vào",
}: PayloadInputProps) {
  const handleFileSelect = (event: ChangeEvent<HTMLInputElement>) => {
    const selected = event.target.files?.[0] ?? null;
    onFileChange(selected);
  };

  return (
    <div className="payload-input">
      <div className="payload-header">
        <label className="field-label">{label}</label>
        <div className="mode-toggle">
          <button
            type="button"
            className={mode === "text" ? "btn-tab active" : "btn-tab"}
            onClick={() => onModeChange("text")}
          >
            Văn bản
          </button>
          <button
            type="button"
            className={mode === "file" ? "btn-tab active" : "btn-tab"}
            onClick={() => onModeChange("file")}
          >
            Tệp tin
          </button>
        </div>
      </div>

      {mode === "text" ? (
        <textarea
          rows={5}
          value={textValue}
          onChange={(e) => onTextChange(e.target.value)}
          placeholder="Nhập nội dung văn bản hoặc JSON cần ký / xác minh..."
        />
      ) : (
        <div className="file-box">
          <input type="file" onChange={handleFileSelect} />
          {fileValue && (
            <p className="muted">
              Đã chọn: <strong>{fileValue.name}</strong> ({fileValue.size} bytes)
            </p>
          )}
        </div>
      )}
    </div>
  );
}
