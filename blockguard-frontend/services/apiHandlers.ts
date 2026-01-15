import { apiService } from "./api";

// 1. Export individual async functions
export async function handleHealthCheck() {
  return apiService.getHealth();
}

export async function handleTransactionAudit(txHash: string) {
  return apiService.auditTransaction(txHash);
}

export async function handleContractUpload(file: File) {
  return apiService.uploadContract(file);
}

export async function handleManualAudit(txJson: string) {
  return apiService.submitManualAudit(txJson);
}

export async function handlePatternDetection(transactionData: any[]) {
  return apiService.detectPatterns(transactionData);
}

export async function handleRegulatoryAnalysis(transactionData: any[], framework?: string, jurisdiction?: string) {
  return apiService.regulatoryAnalysis(transactionData, framework, jurisdiction);
}

export async function handleRagIndex(documents: string[]) {
  return apiService.ragIndex(documents);
}

export async function handleRagGenerate(query: string) {
  return apiService.ragGenerate(query);
}

export async function handleContractAudit(address: string, source?: string) {
  return apiService.auditContract(address, source);
}

// Handlers for the main page cards
export async function handleComplianceCheck(address?: string, source?: string) {
  if (address || source) {
    const result = await apiService.auditContract(address || "", source);
    return result.compliance || "No compliance data returned";
  }
  return apiService.detectPatterns([
    { from: "0xSampleAddress", to: "0xTargetAddress", value: 100, gas: 21000 }
  ]);
}

export async function handleAnomalyDetection(address?: string, source?: string) {
  if (address || source) {
    const result = await apiService.auditContract(address || "", source);
    return result.anomaly || "No anomaly data returned";
  }
  return apiService.detectPatterns([
    { from: "0xSampleAddress", to: "0xTargetAddress", value: 100, gas: 21000 }
  ]);
}

export async function handleRiskAssessment(address?: string, source?: string) {
  if (address || source) {
    const result = await apiService.auditContract(address || "", source);
    return result.risk || "No risk data returned";
  }
  return apiService.regulatoryAnalysis(
    [{ from: "0xSampleAddress", to: "0xTargetAddress", value: 100, gas: 21000 }],
    "ISO 27001",
    "Global"
  );
}

// 2. Export the API_ACTIONS object
export const API_ACTIONS = {
  health: handleHealthCheck,
  transaction: handleTransactionAudit,
  contract: handleContractUpload,
  contractAudit: handleContractAudit,
  manual: handleManualAudit,
  patterns: handlePatternDetection,
  regulatory: handleRegulatoryAnalysis,
  ragIndex: handleRagIndex,
  ragGenerate: handleRagGenerate,
  compliance: handleComplianceCheck,
  anomaly: handleAnomalyDetection,
  risk: handleRiskAssessment,
};

export type ApiActionKey = keyof typeof API_ACTIONS;