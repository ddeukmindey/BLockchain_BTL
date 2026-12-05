/** Shared REST API client and browser file helpers. */

import type {
  AlgorithmType,
  AttackSimulationResult,
  AttackType,
  HealthResponse,
  KeyPairInfo,
  SignaturePackage,
  VerifyResult,
} from "../types/signature";

const API_BASE = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

async function parseResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let message = `HTTP ${res.status}`;
    try {
      const errBody = (await res.json()) as { detail?: string };
      if (errBody.detail) {
        message = errBody.detail;
      }
    } catch {
      // Fallback to HTTP status text when body is not JSON.
    }
    throw new Error(message);
  }
  return (await res.json()) as T;
}

export async function checkHealth(): Promise<HealthResponse> {
  const res = await fetch(`${API_BASE}/api/health`);
  return parseResponse<HealthResponse>(res);
}

// --- Module 1 API calls (/api/sign/*) ---

export async function generateKeys(algorithm: AlgorithmType): Promise<KeyPairInfo> {
  const res = await fetch(`${API_BASE}/api/sign/generate-keys`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ algorithm }),
  });
  return parseResponse<KeyPairInfo>(res);
}

export async function signMessage(
  message: string,
  privateKeyPem: string,
  algorithm: AlgorithmType
): Promise<SignaturePackage> {
  const res = await fetch(`${API_BASE}/api/sign/message`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message,
      private_key_pem: privateKeyPem,
      algorithm,
    }),
  });
  return parseResponse<SignaturePackage>(res);
}

export async function signFile(
  file: File,
  privateKeyPem: string,
  algorithm: AlgorithmType
): Promise<SignaturePackage> {
  const form = new FormData();
  form.append("file", file);
  form.append("private_key_pem", privateKeyPem);
  form.append("algorithm", algorithm);

  const res = await fetch(`${API_BASE}/api/sign/file`, {
    method: "POST",
    body: form,
  });
  return parseResponse<SignaturePackage>(res);
}

// --- Module 2 API calls (/api/verify/*) ---

export async function verifyMessage(
  message: string,
  signatureHex: string,
  publicKeyPem: string,
  algorithm: AlgorithmType,
  expectedHash?: string
): Promise<VerifyResult> {
  const res = await fetch(`${API_BASE}/api/verify/message`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message,
      signature_hex: signatureHex,
      public_key_pem: publicKeyPem,
      algorithm,
      expected_hash: expectedHash ?? null,
    }),
  });
  return parseResponse<VerifyResult>(res);
}

export async function verifyFile(
  file: File,
  signatureHex: string,
  publicKeyPem: string,
  algorithm: AlgorithmType,
  expectedHash?: string
): Promise<VerifyResult> {
  const form = new FormData();
  form.append("file", file);
  form.append("signature_hex", signatureHex);
  form.append("public_key_pem", publicKeyPem);
  form.append("algorithm", algorithm);
  if (expectedHash) {
    form.append("expected_hash", expectedHash);
  }

  const res = await fetch(`${API_BASE}/api/verify/file`, {
    method: "POST",
    body: form,
  });
  return parseResponse<VerifyResult>(res);
}

export async function simulateAttack(
  message: string,
  pkg: SignaturePackage,
  attackType: AttackType
): Promise<AttackSimulationResult> {
  const res = await fetch(`${API_BASE}/api/verify/simulate-attack`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message,
      package: pkg,
      attack_type: attackType,
    }),
  });
  return parseResponse<AttackSimulationResult>(res);
}

// --- Shared browser file helpers ---

export function downloadTextFile(filename: string, content: string, mime = "text/plain"): void {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}

export function downloadJsonFile(filename: string, data: unknown): void {
  downloadTextFile(filename, JSON.stringify(data, null, 2), "application/json");
}

export function readFileAsText(file: File): Promise<string> {
  return file.text();
}

export async function readJsonFile<T>(file: File): Promise<T> {
  const raw = await file.text();
  return JSON.parse(raw) as T;
}
