import { useState } from "react";
import { downloadTextFile, generateKeys } from "../../api/client";
import type { AlgorithmType, KeyPairInfo } from "../../types/signature";

const STORAGE_KEY = "cse465_latest_keypair";

/** Key generation page for ECDSA secp256k1 and RSA-2048 (Module 1 - Người 1). */
export function KeyGenPage() {
  const [algorithm, setAlgorithm] = useState<AlgorithmType>("ecdsa");
  const [keypair, setKeypair] = useState<KeyPairInfo | null>(() => {
    const saved = sessionStorage.getItem(STORAGE_KEY);
    if (!saved) return null;
    try {
      return JSON.parse(saved) as KeyPairInfo;
    } catch {
      return null;
    }
  });
  const [showPrivate, setShowPrivate] = useState<boolean>(false);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const handleGenerate = async () => {
    setLoading(true);
    setError(null);
    setNotice(null);
    try {
      const result = await generateKeys(algorithm);
      setKeypair(result);
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify(result));
      setNotice(`Đã sinh cặp khóa ${result.algorithm.toUpperCase()} (${result.key_bits} bit).`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Không thể sinh cặp khóa.");
    } finally {
      setLoading(false);
    }
  };

  const handleCopy = async (label: string, content: string) => {
    try {
      await navigator.clipboard.writeText(content);
      setNotice(`Đã sao chép ${label}.`);
    } catch {
      setError(`Trình duyệt không hỗ trợ sao chép ${label} tự động.`);
    }
  };

  return (
    <section className="card stack">
      <div className="section-head">
        <div>
          <h2>1. Tạo cặp khóa (Key Management)</h2>
          <p className="muted">
            Sinh cặp khóa bất đối xứng chuẩn PKCS#8 / SPKI PEM kèm Key Fingerprint.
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
            <option value="ecdsa">ECDSA (secp256k1 – 256 bit)</option>
            <option value="rsa">RSA-2048 (PSS + SHA-256)</option>
          </select>
        </label>

        <button
          type="button"
          className="btn btn-primary"
          onClick={handleGenerate}
          disabled={loading}
        >
          {loading ? "Đang sinh khóa..." : "Sinh cặp khóa mới"}
        </button>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {notice && <div className="alert alert-success">{notice}</div>}

      {keypair && (
        <div className="stack">
          <div className="meta-bar">
            <span>
              Thuật toán: <strong>{keypair.algorithm.toUpperCase()}</strong>
            </span>
            <span>
              Độ dài khóa: <strong>{keypair.key_bits} bit</strong>
            </span>
            <span>
              Fingerprint: <code>{keypair.fingerprint}</code>
            </span>
          </div>

          <div className="grid-2">
            <div className="panel">
              <div className="panel-head">
                <strong>Public Key (PEM)</strong>
                <div className="btn-group">
                  <button
                    type="button"
                    className="btn btn-sm"
                    onClick={() => handleCopy("Public Key", keypair.public_key_pem)}
                  >
                    Copy
                  </button>
                  <button
                    type="button"
                    className="btn btn-sm"
                    onClick={() =>
                      downloadTextFile(
                        `public_${keypair.algorithm}_${keypair.fingerprint}.pem`,
                        keypair.public_key_pem
                      )
                    }
                  >
                    Tải .pem
                  </button>
                </div>
              </div>
              <textarea rows={9} readOnly value={keypair.public_key_pem} />
            </div>

            <div className="panel">
              <div className="panel-head">
                <strong>Private Key (PEM)</strong>
                <div className="btn-group">
                  <button
                    type="button"
                    className="btn btn-sm"
                    onClick={() => setShowPrivate((prev) => !prev)}
                  >
                    {showPrivate ? "Ẩn" : "Hiện"}
                  </button>
                  <button
                    type="button"
                    className="btn btn-sm"
                    onClick={() => handleCopy("Private Key", keypair.private_key_pem)}
                  >
                    Copy
                  </button>
                  <button
                    type="button"
                    className="btn btn-sm"
                    onClick={() =>
                      downloadTextFile(
                        `private_${keypair.algorithm}_${keypair.fingerprint}.pem`,
                        keypair.private_key_pem
                      )
                    }
                  >
                    Tải .pem
                  </button>
                </div>
              </div>
              {showPrivate ? (
                <textarea rows={9} readOnly value={keypair.private_key_pem} />
              ) : (
                <div className="masked-box">
                  Private Key đang được ẩn để tránh lộ khóa bí mật. Bấm <strong>Hiện</strong> để
                  xem hoặc dùng nút <strong>Copy / Tải .pem</strong>.
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
