# BlockGuard Audit Methodology

## 1. Overview

BlockGuard employs a **Multi-Agent Hybrid Analysis** approach to blockchain security. Unlike traditional static analysis tools, BlockGuard combines deterministic rule-based checks, statistical anomaly detection, and semantic AI analysis to provide a holistic security assessment.

This methodology ensures that we detect not only known vulnerabilities (e.g., reentrancy) but also complex logic flaws, regulatory compliance gaps, and suspicious behavioral patterns.

---

## 2. The Five-Phase Audit Process

Our audit pipeline executes in five distinct phases:

### Phase 1: Static & Regulatory Validation (ComplianceChecker)
**Type:** Deterministic / Rule-Based
**Goal:** Ensure strict adherence to regulatory standards and basic security checks.

- Checks transaction parties against **OFAC/SDN sanctions lists**.
- Validates **AML (Anti-Money Laundering)** thresholds based on USD value.
- Enforces specific **blacklist/whitelist** policies defined in the audit config.
- **Outcome:** A binary Compliant/Non-Compliant status + list of specific violations.

### Phase 2: Statistical Anomaly Detection (AnomalyDetector)
**Type:** Machine Learning (Unsupervised)
**Algorithm:** Isolation Forest
**Goal:** Identify behavioral outliers that deviate from network norms.

- Analyzes numerical features: Value, Gas Price, Gas Limit, Frequency.
- Trains distinct models for different blockchains (Ethereum, Polygon, BSC).
- **Outcome:** An anomaly score (-1 to 1) and severity classification (Low, Medium, High).

### Phase 3: Semantic Pattern Recognition (PatternDetector)
**Type:** Generative AI
**Model:** Google Gemini 2.0 Flash
**Goal:** Detect complex fraud patterns, logic errors, and "soft" risks.

- Analyzes transaction graphs and contract source code (if provided).
- Detects patterns such as:
    - **Wash Trading**: Circular movement of funds.
    - **Structuring**: Breaking large transactions to evade AML reporting.
    - **Logic Bugs**: Reentrancy, Unchecked Return Values, Access Control flaws.
- **Outcome:** List of detected patterns with confidence scores and qualitative descriptions.

### Phase 4: Risk Aggregation (RiskAssessor)
**Type:** Weighted Scoring Algorithm
**Goal:** Synthesize a single, unified Risk Score (0-100).

The final risk score is calculated using a weighted average of individual agent findings:

$$
\text{Total Risk} = W_c \cdot C + W_a \cdot A + W_p \cdot P
$$

Where:
- $C$ is Compliance Risk (0 or 100)
- $A$ is Anomaly Risk (normalized 0-100)
- $P$ is Pattern Risk (normalized 0-100)
- Weights ($W$) are configurable (Default: Compliance=0.4, Pattern=0.4, Anomaly=0.2).

### Phase 5: Knowledge Contextualization (RAG Pipeline)
**Type:** Retrieval-Augmented Generation
**Goal:** Ground findings in authoritative security standards.

- Retrieves relevant clauses from **ISO 27001**, **SOC 2**, **NIST**, and **GDPR** docs stored in the Knowledge Base.
- Uses Gemini 2.0 Flash to generate the final report, citing specific controls for every finding.
- **Outcome:** A human-readable audit report with actionable remediation steps mapped to industry standards.

---

## 3. Risk Classification

The final Risk Score (0-100) is mapped to four qualitative levels:

| Score Range | Risk Level | Description | Recommended Action |
|-------------|------------|-------------|--------------------|
| **0 - 29** | **LOW** | Routine transactions; no significant issues. | Standard monitoring. |
| **30 - 69** | **MEDIUM** | Minor anomalies or potential "soft" risks. | Enhanced monitoring required. |
| **70 - 89** | **HIGH** | Significant anomalies or single compliance failure. | Immediate manual review; hold transaction if possible. |
| **90 - 100** | **CRITICAL** | Confirmed blocklisted entity or major exploit pattern. | **BLOCK TRANSACTION IMMEDIATELY.** |

---

## 4. "Zero-Volatility" Protocol

To ensure reliability in professional settings, BlockGuard enforces a **Zero-Volatility Protocol** for AI generation:

1.  **Strict Context**: The AI is strictly forbidden from hallucinating vulnerabilities. It must only report what the previous agents (Compliance, Anomaly, Pattern) have explicitly found.
2.  **Citations**: Every recommendation must cite a specific section of a standard (e.g., "ISO 27001 A.12.6.1").
3.  **Fallback**: If the AI model fails or is unreachable, the system falls back to a deterministic template report to ensure business continuity.

---

## 5. Confidence Scoring

Each finding is assigned a confidence score:

- **1.0 (Certain)**: Database matches (Blacklists).
- **0.8 - 0.9 (High)**: Strong statistical outliers or clear code vulnerabilities.
- **0.5 - 0.7 (Medium)**: Behavioral patterns that may have legitimate explanations (e.g., high frequency trading).
- **< 0.5 (Low)**: Heuristic warnings; useful for context but should not trigger blocking actions alone.
