import axios from "axios";

// Ensure the base URL exists
const BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';

if (!BASE_URL) {
  console.warn(
    "[API WARNING] NEXT_PUBLIC_API_BASE_URL is not defined. Using default: http://localhost:8000"
  );
}

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 300000, // 5 minutes for AI processing
});

export const apiService = {
  // ✅ Health Check
  async getHealth() {
    try {
      const response = await api.get("/health");
      return response.data;
    } catch (error: any) {
      console.error("Health check failed:", error.message);
      throw new Error("Health check failed. Is the backend running?");
    }
  },

  // ✅ Main Audit Endpoint
  async auditTransaction(txHash: string) {
    try {
      const formData = new FormData();
      formData.append('tx_hash', txHash);
      // Removed manual headers to fix boundary issue
      const response = await api.post("/audit/process", formData);
      return response.data;
    } catch (error: any) {
      console.error("Transaction audit failed:", error.message);
      throw error;
    }
  },

  // ✅ Legacy Stateless Upload
  async uploadContract(file: File) {
    try {
      const formData = new FormData();
      formData.append('contract_file', file);
      const response = await api.post("/audit/process", formData);
      return response.data;
    } catch (error: any) {
      throw error;
    }
  },

  // ✅ New Stateful Upload
  async uploadContractFile(file: File) {
    try {
      const formData = new FormData();
      formData.append('file', file);
      // Matches @app.post("/api/upload-contract")
      const response = await api.post("/api/upload-contract", formData);
      return response.data;
    } catch (error: any) {
      console.error("Upload failed:", error.message);
      throw error;
    }
  },

  // ✅ Delete Upload
  async deleteUploadedContract(uploadId: string) {
    try {
      const response = await api.delete(`/api/upload-contract/${uploadId}`);
      return response.data;
    } catch (error: any) {
      console.error("Delete failed:", error.message);
    }
  },

  // ✅ Audit Contract
  async auditContract(address: string, source?: string, uploadId?: string) {
    try {
      const formData = new FormData();
      if (address) formData.append('contract_address', address);
      if (source) formData.append('contract_source_code', source);
      if (uploadId) formData.append('upload_id', uploadId);

      const response = await api.post("/audit/process", formData);
      return response.data;
    } catch (error: any) {
      console.error("Contract audit failed:", error.message);
      throw error;
    }
  },

  // ✅ Manual JSON Audit
  async submitManualAudit(txJson: string) {
    try {
      const formData = new FormData();
      formData.append('tx_json', txJson);
      const response = await api.post("/audit/process", formData);
      return response.data;
    } catch (error: any) {
      console.error("Manual audit failed:", error.message);
      throw error;
    }
  },

  // ✅ Pattern Detection
  async detectPatterns(transactionData: any[], blockchainType: string = 'ethereum') {
    try {
      const response = await api.post("/audit/patterns", {
        transaction_data: transactionData,
        blockchain_type: blockchainType,
        audit_config: {}
      });
      return response.data;
    } catch (error: any) {
      console.error("Pattern detection failed:", error.message);
      throw error;
    }
  },

  // ✅ Regulatory Analysis (FIXED: Uses Query Params)
  async regulatoryAnalysis(
    transactionData: any[],
    framework: string = 'ISO 27001',
    jurisdiction: string = 'Global'
  ) {
    try {
      // 1. Prepare Body (The AuditRequest model)
      const body = {
        transaction_data: transactionData,
        blockchain_type: 'ethereum',
        audit_config: {}
      };

      // 2. Prepare Query Params (The standalone arguments)
      const params = new URLSearchParams();
      params.append('regulatory_framework', framework);
      params.append('jurisdiction', jurisdiction);

      // 3. Send Request: URL + Query Params, with JSON Body
      const response = await api.post(`/audit/regulatory?${params.toString()}`, body);
      return response.data;
    } catch (error: any) {
      console.error("Regulatory analysis failed:", error.message);
      throw error;
    }
  },

  // ✅ RAG Operations 
  async ragIndex(documents: string[]) {
    try {
      const response = await api.post("/rag/index", { documents });
      return response.data;
    } catch (error: any) {
      console.error("RAG indexing failed:", error.message);
      throw error;
    }
  },

  async generateRagReport(query: string, contract_data: any) {
    try {
      const response = await api.post("/api/rag/report", {
        query,
        contract_data: contract_data,
        blockchain_type: 'ethereum'
      });
      return response.data;
    } catch (error: any) {
      console.error("RAG report generation failed:", error.message);
      throw error;
    }
  },
};

export const {
  getHealth,
  auditTransaction,
  uploadContract,
  uploadContractFile,
  deleteUploadedContract,
  auditContract,
  submitManualAudit,
  detectPatterns,
  regulatoryAnalysis,
  ragIndex,
  generateRagReport,
} = apiService;

export default api;