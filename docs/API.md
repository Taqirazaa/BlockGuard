# BlockGuard API Documentation

## Overview

BlockGuard provides a comprehensive RESTful API for blockchain security auditing and compliance checking.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication for local development. For production deployments, implement API key authentication or OAuth2.

## Interactive Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Endpoints

### 1. RAG-Augmented Audit Report

**Endpoint:** `POST /api/rag/report`

**Description:** Generates a comprehensive audit report using all agents (Compliance, Anomaly, Pattern, Risk) and enhances it with RAG-based security framework knowledge.

**Request Body:**
```json
{
  "query": string,              // User query for the audit
  "contract_data": {
    "address": string,          // Optional contract address
    "transactions": [           // REQUIRED if contract_source is missing
      {
        "hash": string,
        "from": string,
        "to": string,
        "value": number,
        "gas_used": number,
        "gas_price": number,
        "timestamp": number,
        "input_data": string,   // Optional input data
        "contract_source": string // Optional contract source (can be here or in input_data)
      }
    ]
  },
  "blockchain_type": string,    // "ethereum", "polygon", "bitcoin", "bsc"
  "audit_config": {             // Optional configuration
      "contract_code": string,  // Optional: Explicit contract source override
      "risk_weights": object    // Optional: Custom risk weights
  }
}
```

**Response:**
```json
{
  "agent_results": {
    "ComplianceChecker": {
      "issues": [...],          // List of generic issues
      "findings": [...],        // Alias for issues
      "violations": [...],      // Specific compliance violations
      "confidence": number,     // 0-1
      "summary": string,
      "raw_data": {...},
      "is_compliant": boolean,
      "recommendations": [...]
    },
    "AnomalyDetector": {
      "issues": [...],
      "confidence": number,
      "summary": string,
      "raw_data": {...},
      "anomalies": [...],
      "is_anomalous": boolean
    },
    "PatternDetector": {
      "issues": [...],
      "findings": [...],
      "confidence": number,
      "summary": string,
      "raw_data": {...},
      "patterns_detected": [...],
      "overall_risk": "LOW" | "MEDIUM" | "HIGH" | "CRITICAL",
      "compliance_status": "COMPLIANT" | "PARTIAL" | "NON-COMPLIANT",
      "recommendations": [...]
    },
    "RiskAssessor": {
      "issues": [],             // Usually empty for aggregator
      "confidence": number,
      "summary": string,
      "raw_data": {
          "risk_score_normalized": number, // 0-1
          "breakdown": {...}
      },
      "risk_score": number,     // 0-100
      "overall_risk": "LOW" | "MEDIUM" | "HIGH" | "CRITICAL",
      "compliance_status": "COMPLIANT" | "PARTIAL" | "NON-COMPLIANT",
      "recommendations": [...]
    }
  },
  "rag_report": {
    "report": string,             // Generated audit report with ISO control mapping
    "retrieved_chunks": [...],    // Relevant security framework chunks
    "agent_context": {...}        // Agent outputs used in generation
  }
}
```

**Example Request:**
```bash
curl -X POST "http://localhost:8000/api/rag/report" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Analyze this smart contract for security vulnerabilities",
    "contract_data": {
      "address": "0x1234567890123456789012345678901234567890",
      "transactions": [
        {
          "hash": "0xabc...",
          "from": "0x111...",
          "to": "0x222...",
          "value": 1000,
          "gas_used": 21000,
          "gas_price": 20,
          "timestamp": 1640995200
        }
      ]
    },
    "blockchain_type": "ethereum",
    "audit_config": {}
  }'
```

```

```

### 2. Unified Audit Process

**Endpoint:** `POST /audit/process`

**Description:** Main entry point for auditing. Supports various input methods (source code, contract address, transaction hash, file upload) and handles orchestrating the entire audit process.

**Request Body** (multipart/form-data):
- `contract_file`: (Optional) Upload `.sol` file directly
- `contract_source_code`: (Optional) Paste source code string
- `contract_address`: (Optional) Address to fetch code from
- `tx_hash`: (Optional) Transaction hash to analyze
- `upload_id`: (Optional) ID from previous `/api/upload-contract`
- `tx_json`: (Optional) JSON string of transaction data

**Response:**
```json
{
  "source": "uploaded_file",
  "audit_id": "uuid",
  "risk_score": 75,
  "compliance": {...},
  "anomaly": {...},
  "pattern": {...},
  "risk": {...},
  "report_content": "Full markdown report...",
  "token_usage": {...}
}
```

### 3. Contract Upload

**Endpoint:** `POST /api/upload-contract`

**Description:** Uploads a Solidity contract file for temporary storage and auditing. Returns an `upload_id` to be used in `/audit/process`.

**Request Body:**
- `file`: The `.sol` file to upload (multipart/form-data).

**Response:**
```json
{
  "upload_id": "uuid-string",
  "filename": "contract.sol",
  "size": 1024,
  "content": "contract source code...",
  "preview": "first 500 chars...",
  "message": "Upload successful. Use upload_id in /audit/process."
}
```

### 4. Detect Patterns

**Endpoint:** `POST /audit/patterns`

**Description:** Performs specialized pattern detection on transaction data using Google Gemini 2.0 Flash.

**Request Body:**
```json
{
  "transaction_data": [...],
  "blockchain_type": "ethereum",
  "audit_config": {}
}
```

**Response:**
```json
{
  "audit_id": "uuid-string",
  "patterns_detected": [...],
  "overall_risk": "LOW" | "MEDIUM" | "HIGH" | "CRITICAL"
}
```

### 5. Regulatory Analysis

**Endpoint:** `POST /audit/regulatory`

**Description:** Performs focused regulatory compliance analysis (e.g., ISO 27001).

**Query Parameters:**
- `regulatory_framework`: (default: "ISO 27001")
- `jurisdiction`: (default: "Global")

**Request Body:**
```json
{
  "transaction_data": [...],
  "blockchain_type": "ethereum",
  "audit_config": {}
}
```

**Response:**
```json
{
  "audit_id": "uuid-string",
  "regulatory_framework": "ISO 27001",
  "jurisdiction": "Global",
  "compliance_status": "COMPLIANT" | "PARTIAL" | "NON-COMPLIANT",
  "compliance_score": 85,
  "violations": [...],
  "recommendations": [...]
}
```

### 6. Health Check

**Endpoint:** `GET /health`

**Description:** Check API health status.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### 7. Rebuild RAG Index

**Endpoint:** `POST /api/rag/rebuild-index`

**Description:** Rebuilds the FAISS vector index from documents in the knowledge base.

**Response:**
```json
{
  "status": "success",
  "message": "Index rebuilt successfully",
  "documents_indexed": 42,
  "chunks_created": 350
}
```

### 8. Get RAG Index Status

**Endpoint:** `GET /api/rag/index-status`

**Description:** Get current status of the RAG index.

**Response:**
```json
{
  "index_exists": true,
  "total_vectors": 350,
  "last_updated": "2024-01-01T00:00:00Z",
  "knowledge_base_path": "data/knowledge_base",
  "index_path": "data/rag_index"
}
```

## Error Responses

All endpoints return standard HTTP status codes:

- `200 OK`: Successful request
- `400 Bad Request`: Invalid request parameters
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

**Error Response Format:**
```json
{
  "error": string,
  "detail": string,
  "status_code": number
}
```

## Rate Limiting

Currently no rate limiting is implemented. For production, consider implementing:
- Per-IP rate limiting
- Per-API-key rate limiting
- Request throttling

## Pagination

For endpoints returning large datasets, pagination can be implemented using:
- `limit`: Number of items per page (default: 50, max: 100)
- `offset`: Number of items to skip

Example:
```
GET /api/transactions?limit=50&offset=100
```

## Filtering

Supported filter parameters vary by endpoint. Common filters:
- `blockchain_type`: Filter by blockchain
- `start_date`: Start date for time range
- `end_date`: End date for time range
- `min_risk`: Minimum risk score
- `status`: Compliance status

Example:
```
GET /api/audits?blockchain_type=ethereum&min_risk=0.7
```

## Webhooks

(Future feature) Register webhooks for real-time notifications:
- Transaction alerts
- Compliance violations
- Anomaly detections

## Best Practices

1. **Batch Requests**: For multiple transactions, send them in a single request
2. **Caching**: Cache frequently accessed data
3. **Error Handling**: Implement retry logic with exponential backoff
4. **Timeouts**: Set appropriate request timeouts (recommended: 30s)
5. **Validation**: Validate input data before sending requests

## SDK Support

Official SDKs coming soon:
- Python SDK
- JavaScript/TypeScript SDK
- Go SDK

## Code Examples

### Python

```python
import requests

def audit_transaction(tx_data):
    response = requests.post(
        "http://localhost:8000/api/rag/report",
        json={
            "query": "Analyze for security risks",
            "contract_data": {"transactions": [tx_data]},
            "blockchain_type": "ethereum",
            "audit_config": {}
        },
        timeout=30
    )
    return response.json()

# Usage
tx = {
    "hash": "0x...",
    "from": "0x...",
    "to": "0x...",
    "value": 1000,
    "gas_used": 21000,
    "gas_price": 20,
    "timestamp": 1640995200
}

result = audit_transaction(tx)
print(result["rag_report"]["report"])
```

### JavaScript

```javascript
async function auditTransaction(txData) {
  const response = await fetch('http://localhost:8000/api/rag/report', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      query: 'Analyze for security risks',
      contract_data: { transactions: [txData] },
      blockchain_type: 'ethereum',
      audit_config: {}
    })
  });
  
  return await response.json();
}

// Usage
const tx = {
  hash: '0x...',
  from: '0x...',
  to: '0x...',
  value: 1000,
  gas_used: 21000,
  gas_price: 20,
  timestamp: 1640995200
};

const result = await auditTransaction(tx);
console.log(result.rag_report.report);
```

### cURL

```bash
# Basic audit
curl -X POST "http://localhost:8000/api/rag/report" \
  -H "Content-Type: application/json" \
  -d @request.json

# Health check
curl "http://localhost:8000/health"

# Rebuild index
curl -X POST "http://localhost:8000/api/rag/rebuild-index"
```

## Changelog

### v1.0.0 (Current)
- Initial release
- RAG-augmented audit reports
- Multi-agent analysis
- Support for Ethereum, Polygon, Bitcoin, BSC

## Support

For API support and questions:
- Documentation: http://localhost:8000/docs
- Issues: GitHub Issues
- Email: api-support@blockguard.io
