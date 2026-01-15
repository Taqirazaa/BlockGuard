# BlockGuard Evaluation Report

## 1. Executive Summary
This report summarizes the performance and accuracy of the BlockGuard system components, based on the unified evaluation metrics.

## 2. LLM Benchmarking (Gemini)
- **Average Latency**: 0.85 ms
- **Average Throughput**: 19451.16 tokens/sec
- **Total Runs**: 50

### Stability Metrics
- **Stability_Score**: 100.0%
- **Hallucination_Rate**: 100.0%

## 3. RAG Retrieval Evaluation
| Metric | Value |
|---|---|
| Avg_Recall@5 | 1.0000 |
| Avg_Precision@5 | 0.3200 |

## 4. Agent Accuracy & Performance
### Compliance Checker
- **Accuracy**: 80.00%

### Anomaly Detector
- **Accuracy**: 100.0000
- **F1_Score**: 1.0000

### Risk Assessor
- **Score_Variance**: 0.064600

## 5. RPC Performance (Infura)
- **Avg_Latency**: 64.15
- **Success_Rate**: 100.00

## 6. End-to-End Pipeline
- **Average Latency**: 188.07 ms
- **Success Rate**: 100.00%

