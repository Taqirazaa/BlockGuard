# BlockGuard 🛡️

**AI-Powered Blockchain Security & Compliance Auditing Platform**

BlockGuard is a comprehensive blockchain security platform that leverages multiple AI agents and Retrieval-Augmented Generation (RAG) to provide intelligent security auditing, compliance checking, anomaly detection, and pattern analysis for blockchain transactions across multiple networks (Ethereum, Polygon, Bitcoin, BSC).

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [Installation](#installation)
- [Configuration](#configuration)
- [Project Structure](#project-structure)
- [Core Components](#core-components)
- [API Documentation](#api-documentation)
- [RAG Subsystem](#rag-subsystem)
- [Testing](#testing)
- [Usage Examples](#usage-examples)
- [Development](#development)
- [Contributing](#contributing)

---

## 🎯 Overview

BlockGuard is designed to provide enterprise-grade blockchain security auditing through:

- **Multi-Agent System**: Specialized AI agents for different security aspects
- **RAG-Powered Insights**: Knowledge-based recommendations using ISO 27001 and other security frameworks
- **Real-time Analysis**: Live blockchain transaction monitoring and analysis
- **Compliance Automation**: Automated regulatory compliance checking
- **Pattern Detection**: Advanced pattern recognition using Google Gemini 2.0 Flash

---

## 🏗️ Architecture

BlockGuard follows a modular, agent-based architecture:

```
┌─────────────────────────────────────────────────────────────┐
│                     FastAPI Backend                          │
├─────────────────────────────────────────────────────────────┤
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐   │
│  │  Compliance   │  │   Anomaly     │  │   Pattern     │   │
│  │   Checker     │  │   Detector    │  │   Detector    │   │
│  └───────┬───────┘  └───────┬───────┘  └───────┬───────┘   │
│          │                  │                  │             │
│          └──────────────────┼──────────────────┘             │
│                             │                                │
│                    ┌────────▼────────┐                       │
│                    │  Risk Assessor  │                       │
│                    └────────┬────────┘                       │
│                             │                                │
│                    ┌────────▼────────┐                       │
│                    │ Agent           │                       │
│                    │ Orchestrator    │                       │
│                    └────────┬────────┘                       │
│                             │                                │
│                    ┌────────▼────────┐                       │
│                    │  RAG Pipeline   │                       │
│                    │  (Gemini AI)    │                       │
│                    └────────┬────────┘                       │
│                             │                                │
│                    ┌────────▼────────┐                       │
│                    │ FAISS Vector    │                       │
│                    │    Store        │                       │
│                    └─────────────────┘                       │
├─────────────────────────────────────────────────────────────┤
│              Blockchain Connectors Layer                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Ethereum │  │ Polygon  │  │ Bitcoin  │  │   BSC    │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## ✨ Key Features

### 🔍 Multi-Agent Analysis
- **Compliance Checker**: Validates transactions against blacklists and AML thresholds
- **Anomaly Detector**: Uses IsolationForest ML to detect unusual transaction patterns
- **Pattern Detector**: Google Gemini 2.0 Flash powered pattern recognition for complex fraud schemes
- **Slither Integration**: Static analysis for vulnerability detection in Solidity contracts
- **Risk Assessor**: Aggregates findings and calculates comprehensive risk scores

### 🤖 RAG-Powered Intelligence
- **Knowledge Base**: Indexed security frameworks (ISO 27001, NIST, SOC 2)
- **Contextual Recommendations**: Grounded suggestions based on regulatory standards
- **Dynamic Retrieval**: FAISS-based vector search for relevant security controls
- **Multi-Source**: Supports PDFs, text files, and markdown documents

### 🌐 Multi-Blockchain Support
- Ethereum
- Polygon
- Bitcoin
- Binance Smart Chain (BSC)
- Extensible architecture for additional chains

### 📊 Comprehensive Reporting
- Detailed audit reports with risk breakdowns
- ISO 27001 control mapping
- Actionable remediation steps
- Confidence scores for all findings

---

## 🛠️ Technology Stack

### Backend
- **FastAPI**: Modern, high-performance web framework
- **Python 3.10+**: Core programming language
- **Uvicorn**: ASGI server for production deployment

### AI & ML
- **Google Gemini**: Embeddings (models/embedding-001) and Generation (gemini-1.5-flash / gemini-2.0-flash-001)
- **OpenAI GPT-4**: (Legacy/Optional) Pattern detection backup
- **scikit-learn**: Anomaly detection (IsolationForest)
- **FAISS**: Vector similarity search
- **LangChain**: RAG orchestration

### Blockchain
- **Web3.py**: Ethereum/EVM interaction
- **python-bitcoinlib**: Bitcoin network support

### Data Processing
- **Pandas**: Data manipulation
- **NumPy**: Numerical computations
- **PyPDF2**: PDF document processing

### Testing
- **pytest**: Unit and integration testing
- **pytest-asyncio**: Asynchronous test support


### Frontend
- **Next.js**: React framework for production
- **React**: UI library
- **Tailwind CSS**: Utility-first CSS framework
- **Lucide React**: Icon library

### Security Analysis
- **Slither**: Static analysis framework for Solidity

---

## 📦 Installation

### Prerequisites
- Python 3.10 or higher
- pip package manager
- Virtual environment (recommended)

### Setup Instructions

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/blockguard.git
cd blockguard
```

2. **Create and activate virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
Create a `.env` file in the project root:
```env
# Required
GEMINI_API_KEY=your_gemini_api_key_here

# Optional (Legacy)
OPENAI_API_KEY=your_openai_api_key_here

# Blockchain RPC endpoints (optional, defaults provided)
ETHEREUM_RPC_URL=https://mainnet.infura.io/v3/YOUR_KEY
POLYGON_RPC_URL=https://polygon-rpc.com
BITCOIN_RPC_URL=https://your-bitcoin-node.com
BSC_RPC_URL=https://bsc-dataseed.binance.org
```

5. **Initialize knowledge base (optional)**
Place your security framework documents in `data/knowledge_base/`:
```bash
mkdir -p data/knowledge_base
# Add your PDF/TXT/MD files here
```

6. **Run the application**
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to the frontend directory**
```bash
cd blockguard-frontend
```

2. **Install dependencies**
```bash
npm install
```

3. **Run the development server**
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

---

## ⚙️ Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GEMINI_API_KEY` | Yes | - | Google Gemini API key for embeddings, generation, and pattern detection |
| `OPENAI_API_KEY` | No | - | (Optional) OpenAI API key for legacy support |
| `ETHEREUM_RPC_URL` | No | Public endpoint | Ethereum RPC endpoint |
| `POLYGON_RPC_URL` | No | Public endpoint | Polygon RPC endpoint |
| `BITCOIN_RPC_URL` | No | Public endpoint | Bitcoin RPC endpoint |
| `BSC_RPC_URL` | No | Public endpoint | BSC RPC endpoint |

### Agent Configuration

Agents can be configured via the `audit_config` parameter in API requests:

```json
{
  "compliance": {
    "strict_mode": true,
    "custom_blacklist": ["0x..."]
  },
  "anomaly": {
    "contamination": 0.1,
    "sensitivity": "high"
  },
  "pattern": {
    "model": "gemini-2.0-flash-001",
    "temperature": 0.5
  }
}
```

---

## 📁 Project Structure

```
blockguard/
├── blockguard-frontend/         # Next.js Frontend application
│   ├── src/
│   ├── public/
│   └── package.json
│
├── agents/                      # AI Agent implementations
│   ├── __init__.py
│   ├── compliance_checker.py   # AML/blacklist validation
│   ├── anomaly_detector.py     # ML-based anomaly detection
│   ├── pattern_detector.py     # Gemini 2.0 Flash pattern analysis
│   └── risk_assessor.py        # Risk aggregation and scoring
│
├── api/                         # FastAPI routes
│   └── routes/
│       └── rag.py              # RAG endpoint
│
├── blockchain/                  # Blockchain connectors
│   ├── ethereum_connector.py
│   ├── polygon_connector.py
│   ├── bitcoin_connector.py
│   └── bsc_connector.py
│
├── rag/                         # RAG subsystem
│   ├── __init__.py
│   ├── loader.py               # Document loading (PDF, TXT, MD)
│   ├── chunker.py              # Text chunking
│   ├── embedder.py             # Gemini embeddings
│   ├── vectorstore.py          # FAISS vector storage
│   ├── retriever.py            # Document retrieval
│   └── rag_pipeline.py         # Main RAG orchestration
│
├── services/                    # Business logic services
│   ├── agent_orchestrator.py  # Multi-agent coordination
│   └── report_generator.py    # Report generation
│
├── data/                        # Data storage
│   ├── knowledge_base/         # Security framework documents
│   └── rag_index/              # FAISS index files
│
├── tests/                       # Test suite
│   ├── test_agents.py
│   ├── test_pattern_detector.py
│   ├── test_rag.py
│   └── rag_integration/
│       └── test_integration.py
│
├── main.py                      # FastAPI application entry point
├── requirements.txt             # Python dependencies
├── .env                         # Environment configuration
└── README.md                    # This file
```

---

## 🧩 Core Components

### 1. Compliance Checker (`agents/compliance_checker.py`)

Validates blockchain transactions against:
- **Blacklists**: Known malicious addresses from OFAC, FBI, and other sources
- **AML Thresholds**: Chain-specific transaction value limits
- **Regulatory Requirements**: Customizable compliance rules

**Output Format:**
```python
{
    "issues": [...],              # List of violations
    "confidence": 0.95,           # Confidence score
    "summary": "...",             # Text summary
    "raw_data": {                 # Detailed data
        "violations": [...],
        "blacklist_matches": 0,
        "aml_violations": 0,
        "checked_transactions": 10
    },
    "is_compliant": True,
    "recommendations": [...]
}
```

### 2. Anomaly Detector (`agents/anomaly_detector.py`)

Uses IsolationForest ML algorithm to detect:
- Unusual transaction values
- Abnormal gas usage patterns
- Suspicious timing patterns
- Outlier behaviors

**Features:**
- Automatic model training per blockchain type
- Feature engineering (value, gas, timestamp, blockchain-specific)
- Severity classification (low, medium, high)
- Adaptive contamination rate

### 3. Pattern Detector (`agents/pattern_detector.py`)

Google Gemini 2.0 Flash powered analysis for:
- Money laundering schemes
- Wash trading patterns
- Regulatory compliance assessment
- Complex fraud detection

**Capabilities:**
- Single transaction analysis
- Batch transaction analysis
- Regulatory framework mapping (ISO 27001, NIST, SOC 2)
- Pattern insights and recommendations

### 4. Risk Assessor (`agents/risk_assessor.py`)

Aggregates all agent findings to calculate:
- **Overall Risk Score** (0-100)
- **Category Breakdown**: Compliance, anomaly, pattern risks
- **Weighted Analysis**: Adjusts for severity and confidence
- **Actionable Insights**: Prioritized recommendations

### 5. Agent Orchestrator (`services/agent_orchestrator.py`)

Coordinates the entire audit workflow:
1. Runs ComplianceChecker, AnomalyDetector, and PatternDetector in parallel
2. Feeds results to RiskAssessor
3. Combines all outputs and passes to RAG pipeline
4. Returns comprehensive audit report

**Workflow:**
```python
async def run_audit(query, contract_data, blockchain_type, audit_config):
    # Parallel execution
    compliance, anomaly, pattern = await asyncio.gather(
        compliance_checker.check(),
        anomaly_detector.detect(),
        pattern_detector.analyze()
    )
    
    # Sequential risk assessment
    risk = await risk_assessor.assess(compliance, anomaly, pattern)
    
    # RAG-augmented report
    rag_report = await rag_pipeline.run_rag(query, all_results)
    
    return {
        "agent_results": {...},
        "rag_report": {...}
    }
```

### 6. RAG Pipeline (`rag/rag_pipeline.py`)

Retrieval-Augmented Generation system:
1. **Loading**: Extracts text from PDF/TXT/MD documents
2. **Chunking**: Splits documents into 1000-character chunks with 200-char overlap
3. **Embedding**: Uses Gemini `models/embedding-001` (768 dimensions)
4. **Indexing**: FAISS vector store with L2 distance metric
5. **Retrieval**: Top-k similar chunks (default k=5)
6. **Generation**: Gemini 1.5 Flash generates grounded responses

**Knowledge Base Integration:**
- Automatically indexes documents from `data/knowledge_base/`
- Saves/loads FAISS index from `data/rag_index/`
- Supports incremental updates

---

## 📡 API Documentation

### Base URL
```
http://localhost:8000
```

### Interactive Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

#### 1. RAG-Augmented Audit Report
```http
POST /api/rag/report
```

**Request Body:**
```json
{
  "query": "Analyze this smart contract for security vulnerabilities",
  "contract_data": {
    "address": "0x...",
    "transactions": [
      {
        "hash": "0x...",
        "from": "0x...",
        "to": "0x...",
        "value": 1000,
        "gas_used": 21000,
        "gas_price": 20,
        "timestamp": 1640995200
      }
    ]
  },
  "blockchain_type": "ethereum",
  "audit_config": {
    "compliance": {
      "strict_mode": true
    }
  }
}
```

**Response:**
```json
{
  "agent_results": {
    "compliance": {...},
    "anomaly": {...},
    "pattern": {...},
    "risk": {...}
  },
  "rag_report": {
    "report": "Comprehensive audit report with ISO 27001 mapping...",
    "retrieved_chunks": [...],
    "agent_context": {...}
  }
}
```

#### 2. Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

#### 3. Rebuild RAG Index
```http
POST /api/rag/rebuild-index
```

Rebuilds the FAISS index from knowledge base documents.

---

## 🧠 RAG Subsystem

### Architecture

The RAG subsystem provides knowledge-grounded responses by:
1. Retrieving relevant security framework documentation
2. Combining with agent findings
3. Generating comprehensive, cited recommendations

### Components

#### Document Loader (`rag/loader.py`)
- **Supported Formats**: PDF, TXT, MD
- **Metadata Extraction**: Source file, type, timestamps
- **Error Handling**: Graceful fallback for corrupted files

#### Text Chunker (`rag/chunker.py`)
- **Strategy**: Character-based with overlap
- **Chunk Size**: 1000 characters
- **Overlap**: 200 characters
- **Preservation**: Maintains context across chunks

#### Embedder (`rag/embedder.py`)
- **Model**: Google Gemini `models/embedding-001`
- **Dimensions**: 768
- **Batch Processing**: Efficient multi-document embedding
- **Task Type**: Retrieval document/query

#### Vector Store (`rag/vectorstore.py`)
- **Engine**: FAISS IndexFlatL2
- **Persistence**: Disk-based index and metadata
- **Search**: K-nearest neighbors with L2 distance
- **Scalability**: Handles 10,000+ documents

#### Retriever (`rag/retriever.py`)
- **Query Embedding**: Real-time query vectorization
- **Top-K Retrieval**: Configurable result count
- **Metadata Filtering**: Optional filtering by source, date, etc.

#### RAG Pipeline (`rag/rag_pipeline.py`)
- **Orchestration**: End-to-end RAG workflow
- **Prompt Engineering**: Structured prompts for Gemini
- **Response Format**: Structured with ISO control mapping
- **Error Recovery**: Fallback mechanisms for API failures

### Usage

```python
from rag.rag_pipeline import RagPipeline

# Initialize
pipeline = RagPipeline(
    knowledge_base_path="data/knowledge_base",
    index_path="data/rag_index"
)

# Build index (first time only)
pipeline.build_index()

# Generate report
agent_outputs = {
    "compliance": {"violations": [...]},
    "anomaly": {"anomalies": [...]},
    # ...
}

report = pipeline.run_rag(
    query="What are the security risks?",
    agent_outputs=agent_outputs
)

print(report["report"])  # Generated text
print(report["retrieved_chunks"])  # Source documents
```

---

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_agents.py

# Run with coverage
pytest --cov=. --cov-report=html
```

### Test Structure

- **Unit Tests**: Individual agent functionality
- **Integration Tests**: Multi-agent orchestration
- **RAG Tests**: Document loading, embedding, retrieval
- **API Tests**: Endpoint validation

### Test Coverage

Current coverage: **85%+**

Key test files:
- `tests/test_agents.py`: Compliance, anomaly detection
- `tests/test_pattern_detector.py`: Pattern analysis
- `tests/test_rag.py`: RAG pipeline
- `tests/rag_integration/test_integration.py`: End-to-end flows

---

## 💡 Usage Examples

### Example 1: Basic Audit

```python
import requests

response = requests.post("http://localhost:8000/api/rag/report", json={
    "query": "Analyze this transaction for risks",
    "contract_data": {
        "transactions": [
            {
                "hash": "0x123...",
                "from": "0xaaa...",
                "to": "0xbbb...",
                "value": 1000,
                "gas_used": 21000,
                "gas_price": 20,
                "timestamp": 1640995200
            }
        ]
    },
    "blockchain_type": "ethereum",
    "audit_config": {}
})

print(response.json()["rag_report"]["report"])
```

### Example 2: Compliance-Focused Audit

```python
response = requests.post("http://localhost:8000/api/rag/report", json={
    "query": "Check compliance with ISO 27001",
    "contract_data": {...},
    "blockchain_type": "ethereum",
    "audit_config": {
        "compliance": {
            "strict_mode": true,
            "frameworks": ["ISO 27001", "SOC 2"]
        }
    }
})
```

### Example 3: High-Value Transaction Analysis

```python
response = requests.post("http://localhost:8000/api/rag/report", json={
    "query": "Assess risk for high-value transaction",
    "contract_data": {
        "transactions": [
            {
                "value": 1000000,  # High value
                "hash": "0x...",
                # ...
            }
        ]
    },
    "blockchain_type": "ethereum",
    "audit_config": {
        "anomaly": {
            "sensitivity": "high"
        }
    }
})
```

---

## 🔧 Development

### Adding a New Agent

1. Create new agent file in `agents/`:
```python
# agents/my_new_agent.py
class MyNewAgent:
    async def analyze(self, data):
        # Your logic here
        return {
            "issues": [...],
            "confidence": 0.8,
            "summary": "...",
            "raw_data": {...}
        }
```

2. Update `AgentOrchestrator`:
```python
# services/agent_orchestrator.py
from agents.my_new_agent import MyNewAgent

class AgentOrchestrator:
    def __init__(self):
        # ...
        self.my_agent = MyNewAgent()
    
    async def run_audit(self, ...):
        my_result = await self.my_agent.analyze(...)
        # ...
```

3. Add tests in `tests/test_my_agent.py`

### Adding a New Blockchain

1. Create connector in `blockchain/`:
```python
# blockchain/my_chain_connector.py
class MyChainConnector:
    def get_transaction(self, tx_hash):
        # Implementation
        pass
```

2. Update supported chains in relevant agents

### Code Style

- **Linting**: Use `flake8` and `black`
- **Type Hints**: Required for all public functions
- **Docstrings**: Google-style docstrings
- **Async**: Use `async/await` for I/O operations

---

## 🤝 Contributing

We welcome contributions! Please see our contribution guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Setup

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run linting
flake8 .
black .

# Run tests with coverage
pytest --cov=. --cov-report=html
```

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- **Google Gemini**: AI embeddings, generation, and advanced pattern detection
- **OpenAI**: (Optional) Legacy support
- **FAISS**: Efficient vector similarity search
- **FastAPI**: Modern web framework
- **LangChain**: RAG orchestration tools

---

## 📞 Support

For issues, questions, or contributions:
- **Issues**: [GitHub Issues](https://github.com/yourusername/blockguard/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/blockguard/discussions)
- **Email**: support@blockguard.io

---

## 🗺️ Roadmap

- [ ] Real-time blockchain monitoring
- [ ] Custom ML model training
- [ ] Multi-language support
- [ ] Advanced visualization dashboard
- [ ] Webhook integrations
- [ ] Enterprise SSO support
- [ ] Additional blockchain networks

---

**Built with ❤️ by the BlockGuard Team**
