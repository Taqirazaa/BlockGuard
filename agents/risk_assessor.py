"""
Risk Assessor Agent
Combines compliance and anomaly results into a comprehensive risk score
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)

class RiskAssessor:
    """Agent responsible for comprehensive risk assessment"""
    
    def __init__(self):
        self.risk_weights = {
            "compliance_violations": 0.4,
            "anomaly_severity": 0.3,
            "transaction_volume": 0.2,
            "temporal_factors": 0.1,
            "pattern_weight": 0.3 
        }
        
    async def assess_risk(
        self,
        compliance_results: Dict[str, Any],
        anomaly_results: Dict[str, Any],
        audit_config: Dict[str, Any],
        pattern_results: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Assess overall risk score based on compliance, anomaly, and pattern results
        """
        try:
            logger.info("Starting risk assessment")
            
            # Extract inputs
            contract_code = audit_config.get('contract_code')
            transactions = anomaly_results.get('total_transactions', 0)
            if not transactions and compliance_results:
                transactions = compliance_results.get('raw_data', {}).get('checked_transactions', 0)

            # 1. Calculate Component Risks
            # Note: We use .get() inside helpers to be safe, but the methods themselves are now guaranteed to exist
            compliance_risk = self._calculate_compliance_risk(compliance_results)
            anomaly_risk = self._calculate_anomaly_risk(anomaly_results)
            pattern_risk = self._calculate_pattern_risk(pattern_results) if pattern_results else 0.0
            
            # These two were missing/broken previously
            volume_risk = self._calculate_volume_risk(compliance_results, anomaly_results)
            temporal_risk = self._calculate_temporal_risk(anomaly_results)
            
            # --- AGGREGATE TOKEN USAGE ---
            total_tokens_used = 0
            def safe_get_tokens(results):
                if results and results.get("token_usage"):
                    return results["token_usage"].get("total_tokens", 0)
                return 0
            
            total_tokens_used += safe_get_tokens(compliance_results)
            total_tokens_used += safe_get_tokens(anomaly_results)
            total_tokens_used += safe_get_tokens(pattern_results)
            # -----------------------------
            
            # Apply weights
            weights = audit_config.get("risk_weights", self.risk_weights)

            # CRITICAL PATTERN OVERRIDE (Safety Mechanism)
            if pattern_risk >= 0.75:
                logger.warning("CRITICAL PATTERN OVERRIDE TRIGGERED")
                risk_score = 1.0
                overall_risk = "CRITICAL"
            else:
                # Calculate weighted score normally
                # Using 0.0 defaults for get() ensures no TypeError
                risk_score = (
                    compliance_risk * weights.get("compliance_violations", 0.4) +
                    anomaly_risk * weights.get("anomaly_severity", 0.3) +
                    pattern_risk * weights.get("pattern_weight", 0.3) +
                    volume_risk * weights.get("transaction_volume", 0.2) +
                    temporal_risk * weights.get("temporal_factors", 0.1)
                )
                risk_score = max(0.0, min(1.0, risk_score))
                
                # Determine Overall Risk Level
                if risk_score >= 0.80: overall_risk = "CRITICAL"
                elif risk_score >= 0.50: overall_risk = "HIGH"
                elif risk_score >= 0.20: overall_risk = "MEDIUM"
                elif risk_score >= 0.05: overall_risk = "LOW"
                else: overall_risk = "INFORMATIONAL"
            
            # Determine Compliance Status
            compliance_score = max(0, 100 - (risk_score * 100))
            if compliance_score >= 90: compliance_status = "COMPLIANT"
            elif compliance_score >= 70: compliance_status = "PARTIAL"
            else: compliance_status = "NON-COMPLIANT"
            
            # Generate Summary
            analysis_summary = f"Risk assessment completed with Score: {risk_score:.2f} ({overall_risk}). Compliance Status: {compliance_status}."

            logger.info(f"Risk assessment completed. Final score: {risk_score:.3f}")
            
            # Merge issues for display
            merged_issues = []
            if compliance_results.get("violations"):
                for v in compliance_results["violations"]:
                    merged_issues.append({"source": "compliance", "severity": v.get("severity", "unknown"), "description": v.get("description", "Compliance violation")})
            
            if anomaly_results.get("anomalies"):
                for a in anomaly_results["anomalies"]:
                    merged_issues.append({"source": "anomaly", "severity": a.get("severity", "unknown"), "description": f"Anomaly detected: {a.get('description', 'Unknown anomaly')}"})
            
            if pattern_results and pattern_results.get("patterns_detected"):
                for p in pattern_results["patterns_detected"]:
                    desc = p if isinstance(p, str) else p.get("description", str(p))
                    sev = p.get("severity", "HIGH") if isinstance(p, dict) else "HIGH"
                    merged_issues.append({"source": "pattern_detector", "severity": sev, "description": desc})

            return {
                "issues": merged_issues,
                "confidence": 0.9,
                "summary": analysis_summary,
                "analysis_summary": analysis_summary,
                "risk_score": risk_score * 100, 
                "overall_risk": overall_risk,
                "compliance_status": compliance_status,
                "compliance_score": compliance_score,
                "recommendations": [],
                "total_tokens_used": total_tokens_used,
                "raw_data": {
                    "risk_score_normalized": risk_score,
                    "breakdown": {
                        "compliance_risk": compliance_risk,
                        "anomaly_risk": anomaly_risk,
                        "pattern_risk": pattern_risk,
                        "volume_risk": volume_risk,
                        "temporal_risk": temporal_risk
                    }
                }
            }
            
        except Exception as e:
            logger.error(f"Error in risk assessment: {str(e)}", exc_info=True)
            return {
                "issues": [],
                "confidence": 0,
                "summary": f"Risk assessment failed: {str(e)}",
                "risk_score": 0,
                "overall_risk": "UNKNOWN",
                "error": str(e)
            }

    # --- HELPER METHODS ---

    def _calculate_compliance_risk(self, results: Dict[str, Any]) -> float:
        if not results: return 0.0
        if "compliance_score" in results:
            return (100 - results["compliance_score"]) / 100.0
        violations = results.get("violations", []) or results.get("issues", [])
        if not violations: return 0.0
        
        risk = 0.0
        for v in violations:
            sev = v.get("severity", "medium").lower()
            if sev == "critical": risk += 1.0
            elif sev == "high": risk += 0.5
            elif sev == "medium": risk += 0.2
            else: risk += 0.05
        return min(1.0, risk)

    def _calculate_anomaly_risk(self, results: Dict[str, Any]) -> float:
        if not results: return 0.0
        if results.get("is_anomaly") == True or results.get("is_anomaly") == -1:
            return 1.0
        anomalies = results.get("anomalies", [])
        if anomalies: return min(1.0, len(anomalies) * 0.3)
        return 0.0

    def _calculate_pattern_risk(self, results: Dict[str, Any]) -> float:
        if not results: return 0.0
        risk_map = {"CRITICAL": 1.0, "HIGH": 0.8, "MEDIUM": 0.5, "LOW": 0.2, "SAFE": 0.0}
        label = results.get("overall_risk", "SAFE").upper()
        if label in risk_map: return risk_map[label]
        patterns = results.get("patterns_detected", [])
        if patterns: return min(1.0, len(patterns) * 0.25)
        return 0.0

    # ✅ IMPLEMENTED: Volume Risk (Placeholder)
    def _calculate_volume_risk(self, compliance_res: Dict, anomaly_res: Dict) -> float:
        """
        Calculates risk based on unusually high volume.
        Currently returns 0.0 to prevent crash.
        Future Logic: Check if 'value' > 1000 ETH.
        """
        try:
            # Example placeholder logic:
            # val = compliance_res.get('raw_data', {}).get('max_value', 0)
            # if val > 1000: return 0.8
            return 0.0
        except:
            return 0.0

    # ✅ IMPLEMENTED: Temporal Risk (Placeholder)
    def _calculate_temporal_risk(self, anomaly_res: Dict) -> float:
        """
        Calculates risk based on time-based anomalies.
        Currently returns 0.0 to prevent crash.
        Future Logic: Check timestamp against known bot activity windows.
        """
        return 0.0