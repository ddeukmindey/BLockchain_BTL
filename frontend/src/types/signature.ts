/** Shared TypeScript interfaces matching backend/core/models.py. */

export type AlgorithmType = "ecdsa" | "rsa";

export type FailureStage =
  | "none"
  | "hash_mismatch"
  | "invalid_signature"
  | "wrong_key"
  | "malformed_input";

export type AttackType = "tamper_message" | "forge_signature" | "wrong_public_key";

export interface HealthResponse {
  status: string;
  algorithms: AlgorithmType[];
}

export interface KeyPairInfo {
  algorithm: AlgorithmType;
  public_key_pem: string;
  private_key_pem: string;
  fingerprint: string;
  key_bits: number;
}

export interface SignaturePackage {
  algorithm: AlgorithmType;
  message_hash: string;
  signature_hex: string;
  signature_b64: string;
  public_key_pem: string;
  fingerprint: string;
  timestamp: string;
}

export interface VerifyResult {
  is_valid: boolean;
  algorithm: AlgorithmType;
  expected_hash: string | null;
  actual_hash: string;
  failure_stage: FailureStage;
  detail: string;
}

export interface AttackSimulationResult {
  attack_type: AttackType;
  original_valid: boolean;
  attacked_valid: boolean;
  verify_result: VerifyResult;
  mutated_preview: string;
}
