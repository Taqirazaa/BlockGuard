# BlockGuard Architecture Documentation

## System Overview

BlockGuard is a multi-agent AI system designed for comprehensive blockchain security auditing. The architecture follows a modular, scalable design pattern with clear separation of concerns.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                          Client Layer                                │
│                     (Next.js Frontend)                               │
│  (Web Frontend, Mobile Apps, CLI Tools, Third-party Integrations)   │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       API Gateway Layer                              │
│                         (FastAPI)                                    │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐   │
│  │   /audit   │  │   /rag     │  │  /health   │  │   /admin   │   │
│  └────────────┘  └────────────┘  └────────────┘  └────────────┘   │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    Service Orchestration Layer                       │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │              Agent Orchestrator                               │  │
│  │  • Coordinates multi-agent workflow                           │  │
│  │  • Manages parallel/sequential execution                      │  │
│  │  • Aggregates results                                         │  │
│  └──────────────────────┬────────────────────────────────────────┘  │
│                         │                                            │
│           ┌─────────────┼─────────────┬─────────────┐              │
│           │             │             │             │              │
│           ▼             ▼             ▼             ▼              │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐     │
│  │ Compliance │ │  Anomaly   │ │  Pattern   │ │    Risk    │     │
│  │  Checker   │ │  Detector  │ │  Detector  │ │  Assessor  │     │
│  └────────────┘ └────────────┘ └────────────┘ └────────────┘     │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    Knowledge & AI Layer                              │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    RAG Pipeline                               │  │
│  │                                                               │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │  │
│  │  │  Loader  │→ │ Chunker  │→ │ Embedder │→ │  Vector  │    │  │
│  │  │          │  │          │  │          │  │  Store   │    │  │
│  │  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │  │
│  │                                      ↓                        │  │
│  │                              ┌──────────────┐                │  │
│  │                              │  Retriever   │                │  │
│  │                              └──────┬───────┘                │  │
│  │                                     ↓                         │  │
│  │                              ┌──────────────┐                │  │
│  │                              │  Generator   │                │  │
│  │                              │(Gemini Flash)│                │  │
│  │                              └──────────────┘                │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │              Machine Learning Models                          │  │
│  │  • IsolationForest (Anomaly Detection)                        │  │
│  │  • StandardScaler (Feature Normalization)                     │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │              Static Analysis Engine                           │  │
│  │  • Slither (Vulnerability Detection)                          │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │              External AI APIs                                 │  │
│  │  • Google Gemini (Embeddings & Generation)                    │  │
│  │  • Google Gemini 2.0 Flash (Pattern Analysis)                 │  │
│  └──────────────────────────────────────────────────────────────┘  │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    Blockchain Connector Layer                        │
│                                                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │   Ethereum   │  │    Polygon   │  │    Bitcoin   │             │
│  │  Connector   │  │   Connector  │  │   Connector  │             │
│  └──────────────┘  └──────────────┘  └──────────────┘             │
│                                                                      │
│  ┌──────────────┐                                                   │
│  │     BSC      │                                                   │
│  │  Connector   │                                                   │
│  └──────────────┘                                                   │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      Data & Storage Layer                            │
│                                                                      │
│  ┌──────────────────────┐  ┌──────────────────────┐                │
│  │  Knowledge Base      │  │   FAISS Vector DB    │                │
│  │  (PDF/TXT/MD docs)   │  │  (Embeddings Index)  │                │
│  └──────────────────────┘  └──────────────────────┘                │
│                                                                      │
│  ┌──────────────────────┐  ┌──────────────────────┐                │
│  │  Blacklists DB       │  │   Cache Layer        │                │
│  │  (JSON/CSV)          │  │   (Redis/Memory)     │                │
│  └──────────────────────┘  └──────────────────────┘                │
└─────────────────────────────────────────────────────────────────────┘
```

## Core Components

### 0. Static Analysis Engine
- **Purpose**: Detect known vulnerabilities in Solidity code
- **Technology**: Slither
- **Capabilities**:
  - Reentrancy detection
  - Unchecked external calls
  - Logic flaws
- **Integration**: Runs before AI analysis to filter common bugs

### 1. Agent System

#### Agent Interface
All agents implement a standard interface for consistency:

```python
class Agent(ABC):
    @abstractmethod
    async def analyze(self, data: Any, config: Dict) -> AgentResult:
        """
        Returns:
            {
                "issues": List[Issue],
                "confidence": float,
                "summary": str,
                "raw_data": Dict
            }
        """
        pass
```

#### Compliance Checker
- **Purpose**: Regulatory and rule-based validation
- **Technology**: Rule-based system
- **Data Sources**: 
  - OFAC blacklists
  - FBI known addresses
  - Custom blacklists
  - AML threshold configurations
- **Output**: Violations, compliance status, recommendations

#### Anomaly Detector
- **Purpose**: Statistical outlier detection
- **Technology**: IsolationForest ML algorithm
- **Features**:
  - Automatic model training per blockchain
  - Feature engineering (value, gas, timing)
  - Adaptive contamination rate
- **Output**: Anomalies with severity scores

#### Pattern Detector
- **Purpose**: Complex pattern recognition
- **Technology**: Google Gemini 2.0 Flash
- **Capabilities**:
  - Money laundering detection
  - Wash trading identification
  - Regulatory compliance mapping (ISO, GDPR, etc.)
  - Logic vulnerability detection (Reentrancy, etc.)
- **Output**: Patterns, findings, risk level, compliance status

#### Risk Assessor
- **Purpose**: Aggregate risk calculation
- **Technology**: Weighted scoring algorithm (Compliance, Anomaly, Pattern, Volume, Temporal)
- **Inputs**: All agent outputs
- **Output**: Overall risk score (0-100), risk level (LOW/MEDIUM/HIGH/CRITICAL), compliance status, breakdown

### 2. RAG Pipeline

#### Document Processing Flow
```
PDF/TXT/MD → Loader → Chunker → Embedder → Vector Store
                                              ↓
User Query → Query Embedder → Retriever ← Vector Store
                                ↓
                          Top-K Chunks
                                ↓
                Agent Context + Retrieved Chunks → Gemini Generator → Report
```

#### Component Details

**Loader**
- Supports PDF (PyPDF2), TXT, MD
- Extracts metadata (source, type, timestamps)
- Error handling for corrupted files

**Chunker**
- Strategy: Character-based with overlap
- Chunk size: 1000 chars
- Overlap: 200 chars
- Preserves context across boundaries

**Embedder**
- Model: Gemini models/embedding-001
- Dimensions: 768
- Batch processing for efficiency
- Task types: retrieval_document, retrieval_query

**Vector Store**
- Engine: FAISS IndexFlatL2
- Metric: L2 (Euclidean) distance
- Persistence: index.faiss + metadata.db (SQLite)
- Scalability: 10K+ documents

**Retriever**
- K-nearest neighbors search
- Configurable k (default: 5)
- Returns chunks with metadata

**Generator**
- Model: Gemini 1.5 Flash
- Prompt engineering for structured output
- ISO 27001 control mapping
- Remediation suggestions

### 3. Service Layer

#### Agent Orchestrator
```python
class AgentOrchestrator:
    async def run_audit(self, query, contract_data, blockchain_type, config):
        # Phase 1: Parallel agent execution
        results = await asyncio.gather(
            self.compliance_checker.check_compliance(...),
            self.anomaly_detector.detect_anomalies(...),
            self.pattern_detector.detect_patterns(...)
        )
        
        # Phase 2: Risk assessment
        risk_result = await self.risk_assessor.assess_risk(...)
        
        # Phase 3: RAG enhancement
        rag_report = await self.rag_pipeline.run_rag(query, all_results)
        
        return {
            "agent_results": {...},
            "rag_report": {...}
        }
```

**Execution Strategy:**
- Parallel: Compliance, Anomaly, Pattern (independent)
- Sequential: Risk Assessment (depends on above)
- Final: RAG enhancement (synthesizes all)

#### Report Generator
- Formats agent outputs
- Generates executive summaries
- Provides actionable recommendations
- Creates compliance reports

### 4. API Layer

**FastAPI Application**
- Async request handling
- Automatic OpenAPI documentation
- Request validation with Pydantic
- Error handling middleware
- CORS support

**Endpoints:**
- `/api/rag/report`: Main audit endpoint
- `/health`: Health check
- `/api/rag/rebuild-index`: Index management
- `/docs`: Swagger UI
- `/redoc`: ReDoc

## Data Flow

### 1. Audit Request Flow
```
User Request
    ↓
API Gateway (FastAPI)
    ↓
Input Validation (Pydantic)
    ↓
Agent Orchestrator
    ↓
┌───────────┬───────────┬───────────┐
│Compliance │ Anomaly   │ Pattern   │ (Parallel)
└─────┬─────┴─────┬─────┴─────┬─────┘
      └───────────┴───────────┘
                   ↓
             Risk Assessor
                   ↓
             RAG Pipeline
                   ↓
        Knowledge Retrieval (FAISS)
                   ↓
        Report Generation (Gemini)
                   ↓
            JSON Response
```

### 2. RAG Index Building Flow
```
Knowledge Base Directory
    ↓
Load Documents (PDF/TXT/MD)
    ↓
Extract Text & Metadata
    ↓
Chunk Documents (1000 chars, 200 overlap)
    ↓
Generate Embeddings (Gemini batch)
    ↓
Build FAISS Index (IndexFlatL2)
    ↓
Save Index + Metadata
    ↓
Ready for Queries
```

## Scalability Considerations

### Horizontal Scaling
- **Stateless API**: Can run multiple instances
- **Load Balancing**: Nginx/HAProxy for distribution
- **Caching**: Redis for frequent queries
- **Queue System**: Celery for async processing

### Vertical Scaling
- **GPU Acceleration**: For ML models
- **Memory Optimization**: Batch processing
- **Connection Pooling**: Database connections

### Performance Optimization
1. **Caching Strategy**
   - Agent results (15 min TTL)
   - RAG embeddings (permanent)
   - Blockchain data (5 min TTL)

2. **Batching**
   - Embed multiple documents together
   - Process transactions in batches
   - Aggregate API calls

3. **Async Processing**
   - Non-blocking I/O
   - Parallel agent execution
   - Concurrent blockchain queries

## Security Architecture

### API Security
- API key authentication (production)
- Rate limiting
- Input validation
- SQL injection prevention
- XSS protection

### Data Security
- Encrypted storage for sensitive data
- Secure API key management
- HTTPS only in production
- Regular security audits

### AI Security
- Prompt injection prevention
- Output validation
- Model versioning
- Fallback mechanisms

## Monitoring & Observability

### Metrics
- Request latency
- Agent execution time
- RAG query performance
- Error rates
- Cache hit rates

### Logging
- Structured logging (JSON)
- Log levels: DEBUG, INFO, WARNING, ERROR
- Request/response logging
- Agent decision logging

### Alerting
- High error rates
- Slow response times
- Agent failures
- API quota limits

## Deployment Architecture

### Development
```
Local Machine
    ↓
Python 3.10 + venv
    ↓
Uvicorn (reload mode)
    ↓
http://localhost:8000
```

### Production
```
Load Balancer (Nginx)
    ↓
┌──────────┬──────────┬──────────┐
│ API      │ API      │ API      │ (Multiple instances)
│ Instance │ Instance │ Instance │
└────┬─────┴────┬─────┴────┬─────┘
     └──────────┴──────────┘
              ↓
         Redis Cache
              ↓
       FAISS Vector DB
              ↓
       Document Storage
```

### Container Deployment (Docker)
```dockerfile
# Docker Compose Stack
services:
  api:
    build: .
    replicas: 3
    
  redis:
    image: redis:alpine
    
  nginx:
    image: nginx:alpine
    depends_on:
      - api
```

## Extension Points

### Adding New Agents
1. Implement `Agent` interface
2. Register in `AgentOrchestrator`
3. Add to execution flow
4. Update API response schema

### Adding New Blockchains
1. Create connector in `blockchain/`
2. Implement standard interface
3. Add to supported types
4. Update agent configurations

### Adding New Knowledge Sources
1. Add loader for new format
2. Update chunking strategy if needed
3. Rebuild index
4. No code changes required

## Technology Stack Summary

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | Next.js, React, Tailwind | Web Interface |
| API | FastAPI | High-performance async web framework |
| Security | Slither | Static Analysis for Solidity |
| AI/ML | Gemini 1.5/2.0, scikit-learn | Embeddings, generation, pattern detection, anomaly detection |
| Vector DB | FAISS | Fast similarity search |
| Blockchain | Web3.py, python-bitcoinlib | Chain interaction |
| Storage | Filesystem, FAISS, SQLite | Documents, embeddings, metadata |
| Testing | pytest | Unit and integration tests |
| Deployment | Uvicorn, Docker | ASGI server and containers |

## Future Enhancements

1. **Real-time Processing**: WebSocket support for live monitoring
2. **Advanced ML**: Custom models for blockchain-specific patterns
3. **Multi-tenancy**: Organization and user management
4. **Analytics Dashboard**: Visualization and reporting UI
5. **Workflow Automation**: Scheduled audits and alerts
6. **API Gateway**: Kong or AWS API Gateway integration
7. **Microservices**: Split agents into separate services
