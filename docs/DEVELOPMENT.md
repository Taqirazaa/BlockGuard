# BlockGuard Developer Guide

## Getting Started

This guide will help you get started with developing for BlockGuard.

## Prerequisites

- Python 3.10 or higher
- Node.js 18+ and npm
- Git
- Basic understanding of:
  - FastAPI
  - Async/await in Python
  - Machine Learning concepts
  - Blockchain fundamentals

## Development Environment Setup

### 1. Clone and Install

```bash
# Clone repository
git clone https://github.com/yourusername/blockguard.git
cd blockguard

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt
```

### 2. Frontend Setup

```bash
cd blockguard-frontend
npm install
npm run dev
# Frontend runs at localhost:3000
```

### 3. Environment Configuration

Create `.env` file:
```env
GEMINI_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here  # Optional

# Development settings
DEBUG=True
LOG_LEVEL=DEBUG
```

### 3. Initialize Knowledge Base

```bash
mkdir -p data/knowledge_base
# Add your security framework documents
# Example: ISO 27001 PDFs, compliance guides, etc.
```

### 4. Run Development Server

```bash
uvicorn main:app --reload --log-level debug
```

Access at: http://localhost:8000

## Project Structure Explained

```
blockguard/
│
├── blockguard-frontend/       # Next.js Frontend
│   ├── src/
│   ├── public/
│   └── package.json
│
├── agents/                    # AI Agent implementations
│   ├── __init__.py
│   ├── compliance_checker.py # Rule-based compliance
│   ├── anomaly_detector.py   # ML-based anomaly detection
│   ├── pattern_detector.py   # Gemini 2.0 Flash pattern analysis
│   └── risk_assessor.py      # Risk score aggregation
│
├── api/                       # API layer
│   └── routes/
│       └── rag.py            # RAG endpoints
│
├── blockchain/                # Blockchain connectors
│   ├── ethereum_connector.py
│   ├── polygon_connector.py
│   ├── bitcoin_connector.py
│   └── bsc_connector.py
│
├── rag/                       # RAG subsystem
│   ├── loader.py             # Document loading
│   ├── chunker.py            # Text chunking
│   ├── embedder.py           # Embeddings
│   ├── vectorstore.py        # FAISS operations
│   ├── retriever.py          # Document retrieval
│   └── rag_pipeline.py       # RAG orchestration
│
├── services/                  # Business logic
│   ├── agent_orchestrator.py # Agent coordination
│   └── report_generator.py   # Report formatting
│
├── tests/                     # Test suite
│   ├── test_agents.py
│   ├── test_pattern_detector.py
│   ├── test_rag.py
│   └── rag_integration/
│
├── data/                      # Data directory
│   ├── knowledge_base/       # Documents for RAG
│   └── rag_index/            # FAISS index
│
├── main.py                    # FastAPI app
├── requirements.txt           # Dependencies
└── README.md                  # Documentation
```

## Code Style Guide

### Python Style

We follow PEP 8 with some modifications:

```python
# Use type hints
async def analyze_transaction(
    tx_data: Dict[str, Any],
    blockchain: str
) -> Dict[str, Any]:
    """
    Analyze a blockchain transaction.
    
    Args:
        tx_data: Transaction data dictionary
        blockchain: Blockchain type
        
    Returns:
        Analysis results with issues and confidence
    """
    pass

# Use async where appropriate
async def fetch_data():
    result = await some_async_call()
    return result

# Use descriptive variable names
transaction_hash = "0x..."  # Good
tx_h = "0x..."             # Bad

# Document complex logic
# Calculate weighted risk score based on agent confidences
# Formula: sum(score_i * confidence_i) / sum(confidence_i)
weighted_score = sum(s * c for s, c in scores) / sum(confidences)
```

### Formatting

```bash
# Format with Black
black .

# Check linting
flake8 .

# Type checking
mypy .
```

### Docstring Format

Use Google-style docstrings:

```python
def calculate_risk(
    compliance_result: Dict,
    anomaly_result: Dict,
    pattern_result: Dict
) -> float:
    """
    Calculate overall risk score from agent results.
    
    This function aggregates findings from all agents and computes
    a weighted risk score between 0 and 100.
    
    Args:
        compliance_result: Output from ComplianceChecker
        anomaly_result: Output from AnomalyDetector
        pattern_result: Output from PatternDetector
        
    Returns:
        Risk score between 0 (safe) and 100 (critical)
        
    Raises:
        ValueError: If results are invalid or missing required fields
        
    Example:
        >>> risk = calculate_risk(
        ...     compliance={"issues": [], "confidence": 0.9},
        ...     anomaly={"anomalies": [{"severity": "high"}]},
        ...     pattern={"risk_level": "MEDIUM"}
        ... )
        >>> print(risk)
        65.5
    """
    pass
```

## Creating a New Agent

### Step 1: Define Agent Class

Create `agents/my_agent.py`:

```python
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)

class MyAgent:
    """
    Description of what your agent does.
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize the agent.
        
        Args:
            config: Optional configuration dictionary
        """
        self.config = config or {}
        # Initialize any models or resources
        
    async def analyze(
        self,
        data: List[Dict[str, Any]],
        blockchain_type: str,
        context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Analyze the provided data.
        
        Args:
            data: Input data to analyze
            blockchain_type: Type of blockchain
            context: Optional context information
            
        Returns:
            Standardized agent output:
            {
                "issues": List of detected issues,
                "confidence": Confidence score (0-1),
                "summary": Text summary,
                "raw_data": Detailed results
            }
        """
        try:
            logger.info(f"Starting analysis for {len(data)} items")
            
            # Your analysis logic here
            issues = self._detect_issues(data)
            
            return {
                "issues": issues,
                "findings": issues, # Alias
                "confidence": self._calculate_confidence(issues),
                "summary": self._generate_summary(issues),
                "recommendations": ["Generated recommendation 1"],
                "raw_data": {
                    "total_analyzed": len(data),
                    "issues_found": len(issues),
                    # Additional details
                }
            }
            
        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            raise
            
    def _detect_issues(self, data: List[Dict]) -> List[Dict]:
        """Internal method for issue detection."""
        issues = []
        # Your detection logic
        return issues
        
    def _calculate_confidence(self, issues: List) -> float:
        """Calculate confidence score."""
        # Your confidence calculation
        return 0.85
        
    def _generate_summary(self, issues: List) -> str:
        """Generate text summary."""
        return f"Found {len(issues)} issues"
```

### Step 2: Add Tests

Create `tests/test_my_agent.py`:

```python
import pytest
from agents.my_agent import MyAgent

class TestMyAgent:
    @pytest.fixture
    def agent(self):
        return MyAgent()
        
    @pytest.fixture
    def sample_data(self):
        return [
            {"id": 1, "value": 100},
            {"id": 2, "value": 200}
        ]
        
    @pytest.mark.asyncio
    async def test_analyze_basic(self, agent, sample_data):
        result = await agent.analyze(
            sample_data,
            "ethereum",
            {}
        )
        
        assert "issues" in result
        assert "confidence" in result
        assert "summary" in result
        assert "raw_data" in result
        assert 0 <= result["confidence"] <= 1
```

### Step 3: Integrate into Orchestrator

Update `services/agent_orchestrator.py`:

```python
from agents.my_agent import MyAgent

class AgentOrchestrator:
    def __init__(self):
        # ... existing agents ...
        self.my_agent = MyAgent()
        
    async def run_audit(self, ...):
        # Add to parallel execution if independent
        my_result, compliance_result, ... = await asyncio.gather(
            self.my_agent.analyze(...),
            self.compliance_checker.check_compliance(...),
            # ...
        )
        
        # Or sequential if it depends on others
        my_result = await self.my_agent.analyze(
            data,
            context={"previous_results": compliance_result}
        )
```

## Working with the RAG System

### Adding New Document Types

1. **Update Loader** (`rag/loader.py`):

```python
def load_documents(directory: str) -> List[Dict[str, Any]]:
    # ... existing code ...
    
    # Add new format
    elif file_ext == ".docx":
        content = load_docx(file_path)
        docs.append({
            "content": content,
            "metadata": {
                "source": file_path,
                "type": "docx",
                "loaded_at": datetime.now().isoformat()
            }
        })
```

2. **Install Dependencies**:

```bash
pip install python-docx
```

3. **Test**:

```python
from rag.loader import load_documents

docs = load_documents("data/knowledge_base")
print(f"Loaded {len(docs)} documents")
```

### Customizing Chunking Strategy

Edit `rag/chunker.py`:

```python
def chunk_documents(
    documents: List[Dict],
    chunk_size: int = 1000,
    overlap: int = 200,
    strategy: str = "character"  # New parameter
) -> List[Dict]:
    """
    Chunk documents with configurable strategy.
    
    Args:
        strategy: "character", "sentence", or "paragraph"
    """
    if strategy == "sentence":
        return chunk_by_sentence(documents)
    elif strategy == "paragraph":
        return chunk_by_paragraph(documents)
    else:
        return chunk_by_character(documents, chunk_size, overlap)
```

### Tuning RAG Performance

```python
# In rag/rag_pipeline.py

class RagPipeline:
    def __init__(
        self,
        knowledge_base_path: str = "data/knowledge_base",
        index_path: str = "data/rag_index",
        embedding_model: str = "models/embedding-001",
        generation_model: str = "gemini-1.5-flash",
        top_k: int = 5,  # Number of chunks to retrieve
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ):
        # Configuration...
```

## Testing Guidelines

### Unit Tests

Test individual components in isolation:

```python
@pytest.mark.asyncio
async def test_compliance_checker_basic():
    checker = ComplianceChecker()
    
    result = await checker.check_compliance(
        transactions=[{"from": "0x123", "value": 100}],
        blockchain_type="ethereum",
        config={}
    )
    
    assert result["is_compliant"] is True
    assert len(result["issues"]) == 0
```

### Integration Tests

Test multiple components together:

```python
@pytest.mark.asyncio
async def test_full_audit_workflow():
    orchestrator = AgentOrchestrator()
    
    result = await orchestrator.run_audit(
        query="Analyze for risks",
        contract_data={"transactions": [...]},
        blockchain_type="ethereum",
        audit_config={}
    )
    
    assert "agent_results" in result
    assert "rag_report" in result
```

### Running Tests

```bash
# All tests
pytest

# Specific file
pytest tests/test_agents.py

# Specific test
pytest tests/test_agents.py::TestComplianceChecker::test_basic

# With coverage
pytest --cov=. --cov-report=html

# Verbose
pytest -v -s
```

### Mocking External APIs

```python
from unittest.mock import MagicMock, patch

@pytest.mark.asyncio
async def test_pattern_detector_with_mock():
    with patch('agents.pattern_detector.genai.GenerativeModel') as mock_model_cls:
        # Setup mock
        mock_model = MagicMock()
        mock_response = MagicMock()
        # Mocking the JSON response text
        mock_response.text = '{"patterns": []}'
        mock_model.generate_content.return_value = mock_response
        mock_model_cls.return_value = mock_model
        
        # Test
        detector = PatternDetector(api_key="test")
        # Ensure we mock the internal helper if needed or the model call directly
        # For this example, assuming direct model usage or mocking the helper:
        with patch('agents.pattern_detector.call_gemini_with_robust_parsing') as mock_call:
             mock_call.return_value = ({"patterns": []}, {"total_tokens": 100})
             
             result = await detector.detect_patterns([{"hash": "0x..."}], "ethereum", {})
        
        assert "patterns_detected" in result
```

## Debugging

### Logging

```python
import logging

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# In your code
logger.debug("Processing transaction: %s", tx_hash)
logger.info("Analysis complete")
logger.warning("Low confidence: %f", confidence)
logger.error("Failed to process: %s", error)
```

### Interactive Debugging

```python
# Add breakpoint
import pdb; pdb.set_trace()

# Or use built-in breakpoint()
breakpoint()
```

### API Debugging

```bash
# Test endpoint with curl
curl -X POST http://localhost:8000/api/rag/report \
  -H "Content-Type: application/json" \
  -d @test_request.json

# View logs
tail -f logs/app.log

# Interactive API testing
http://localhost:8000/docs
```

## Performance Optimization

### Profiling

```python
import cProfile
import pstats

def profile_function():
    profiler = cProfile.Profile()
    profiler.enable()
    
    # Your code here
    result = some_expensive_function()
    
    profiler.disable()
    stats = pstats.Stats(profiler)
    stats.sort_stats('cumulative')
    stats.print_stats(10)
```

### Async Best Practices

```python
# Good: Parallel execution
results = await asyncio.gather(
    agent1.analyze(),
    agent2.analyze(),
    agent3.analyze()
)

# Bad: Sequential when could be parallel
result1 = await agent1.analyze()
result2 = await agent2.analyze()
result3 = await agent3.analyze()

# Good: Use async context managers
async with some_resource() as resource:
    await resource.do_work()

# Good: Proper error handling
try:
    result = await risky_operation()
except SpecificError as e:
    logger.error(f"Operation failed: {e}")
    # Handle gracefully
```

## Common Issues and Solutions

### Issue: GEMINI_API_KEY not found

**Solution:**
```bash
# Ensure .env file exists
cat .env | grep GEMINI_API_KEY

# Or set in terminal
export GEMINI_API_KEY=your_key_here
```

### Issue: FAISS index not building

**Solution:**
```python
# Check knowledge base
import os
kb_path = "data/knowledge_base"
files = os.listdir(kb_path)
print(f"Files in knowledge base: {files}")

# Rebuild index
from rag.rag_pipeline import RagPipeline
pipeline = RagPipeline()
pipeline.build_index()
```

### Issue: Tests failing with async errors

**Solution:**
```python
# Ensure pytest-asyncio is installed
pip install pytest-asyncio

# Mark tests properly
@pytest.mark.asyncio
async def test_async_function():
    result = await my_async_function()
    assert result is not None
```

## Contributing Workflow

1. **Create Feature Branch**
```bash
git checkout -b feature/my-new-feature
```

2. **Make Changes**
```bash
# Edit files
# Add tests
# Update documentation
```

3. **Run Tests**
```bash
pytest
black .
flake8 .
```

4. **Commit**
```bash
git add .
git commit -m "Add new feature: description"
```

5. **Push and Create PR**
```bash
git push origin feature/my-new-feature
# Create pull request on GitHub
```

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [pytest Documentation](https://docs.pytest.org/)
- [Google Gemini API](https://ai.google.dev/)
- [FAISS Documentation](https://github.com/facebookresearch/faiss)
- [Web3.py Documentation](https://web3py.readthedocs.io/)

## Getting Help

- **GitHub Issues**: Report bugs or request features
- **Discussions**: Ask questions and share ideas
- **Email**: dev-support@blockguard.io
