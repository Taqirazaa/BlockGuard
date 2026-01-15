"""
Report Generator Agent
Generates comprehensive audit reports using AI-powered summarization
"""

import asyncio
from typing import Dict, List, Any, Optional

import logging
import os
from datetime import datetime
from utils.model_manager import get_model, safe_generate

logger = logging.getLogger(__name__)

class ReportGenerator:
    """Agent responsible for generating comprehensive audit reports"""
    
    def __init__(self):
        # Implementation Note: DB initialization is now lazy/async-safe
        self.db_path = os.path.join("data", "audit_reports.db")
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            try:
                # Use 'lite' tier for report generation (gemini-2.5-flash-lite)
                self.model = get_model("lite")
                logger.info("✅ ReportGenerator initialized with LITE tier model")
            except Exception as e:
                logger.warning(f"ReportGenerator initialization failed: {str(e)}")
                self.model = None
        else:
            logger.warning("ReportGenerator: No GEMINI_API_KEY found")
            self.model = None

    def _init_db_sync(self):
        """Initialize SQLite database for reports (synchronous)"""
        try:
            import sqlite3
            os.makedirs("data", exist_ok=True)
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS reports (
                    audit_id TEXT PRIMARY KEY,
                    timestamp TEXT,
                    risk_score REAL,
                    risk_level TEXT,
                    report_content TEXT,
                    metadata_json TEXT
                )
            """)
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"DB Init failed: {e}")

    async def _init_db_async(self):
        """Async wrapper for DB initialization"""
        await asyncio.to_thread(self._init_db_sync)

    def _save_to_db_sync(self, audit_id, risk_score, risk_level, content):
        """Save report to database (synchronous)"""
        try:
            import sqlite3
            import json
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            timestamp = datetime.now().isoformat()
            cursor.execute("""
                INSERT OR REPLACE INTO reports (audit_id, timestamp, risk_score, risk_level, report_content, metadata_json)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (audit_id, timestamp, risk_score, risk_level, content, json.dumps({"engine": "persistent_v1"})))
            conn.commit()
            conn.close()
            logger.info(f"Report {audit_id} persisted to {self.db_path}")
        except Exception as e:
            logger.error(f"DB Save failed: {e}")

    async def _save_to_db_async(self, audit_id, risk_score, risk_level, content):
        """Async wrapper for saving report to database"""
        await asyncio.to_thread(self._save_to_db_sync, audit_id, risk_score, risk_level, content)

    async def generate_report(
        self,
        audit_id: str,
        compliance_results: Dict[str, Any],
        anomaly_results: Dict[str, Any],
        risk_score: float,
        audit_config: Dict[str, Any],
        rag_context: List[Dict[str, Any]] = [],
        pattern_results: Dict[str, Any] = {}
    ) -> Dict[str, Any]:
        """
        Generate comprehensive audit report with RAG and persistence
        """
        try:
            logger.info(f"Generating persistent audit report for {audit_id}")
            
            # Ensure DB is initialized (lazy init)
            await self._init_db_async()
            
            # Determine risk level
            risk_level = self._determine_risk_level(risk_score)
            if pattern_results.get("overall_risk") == "CRITICAL" or risk_score >= 0.75: # Enforce sync
                 risk_level = "CRITICAL"
            
            # 1. Pre-calculate summaries for Token Efficiency
            exec_summary = await self._generate_executive_summary(compliance_results, anomaly_results, risk_score)
            key_findings = await self._generate_key_findings(compliance_results, anomaly_results, risk_score)
            recommendations = await self._generate_recommendations(compliance_results, anomaly_results, risk_score)
            tech_details = await self._generate_technical_details(compliance_results, anomaly_results, audit_config)
            
            # 2. Construct Prompt with Pre-calculated summaries
            prompt = self._construct_prompt(
                exec_summary, key_findings, recommendations, tech_details,
                risk_score, risk_level, rag_context, pattern_results
            )
            
            # Generate Report Content
            report_content = "Report generation unavailable."
            if self.model:
                 # Use Robust Helper (expect text)
                 try:
                     report_content, metadata = await safe_generate(
                        self.model,
                        prompt
                     )
                     usage = metadata.get('token_usage', {})
                 except Exception:
                     # Helper logs error, just fallback
                     report_content = self._generate_fallback_report(
                        audit_id, compliance_results, anomaly_results, risk_score, risk_level
                     )
                     usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
            else:
                 # Fallback to template if no API
                 report_content = self._generate_fallback_report(
                     audit_id, compliance_results, anomaly_results, risk_score, risk_level
                 )
                 usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

            # 3. Persist to DB (Async)
            await self._save_to_db_async(audit_id, risk_score, risk_level, report_content)
            
            return {
                "saved_to_db": True,
                "audit_id": audit_id,
                "report": report_content,
                "token_usage": usage
            }
            
        except Exception as e:
            logger.error(f"Error generating report: {str(e)}")
            raise Exception(f"Report generation failed: {str(e)}")

    def _construct_prompt(self, exec_summary, key_findings, recommendations, tech_details, score, level, rag, pattern):
        """Construct prompt using pre-calculated summaries to save tokens"""
        context_text = "\\n".join([f"- {c.get('content')}" for c in rag])
        # Simplify pattern output to save tokens
        patterns = pattern.get("patterns_detected", [])
        if len(str(patterns)) > 500:
            patterns = f"{len(patterns)} patterns detected (see details)"
            
        return f"""
        Generate a professional Blockchain Security Audit Report.
        
        **Audit Context**:
        - Risk Level: {level.upper()} (Score: {score:.2f})
        - Critical Patterns Detected: {patterns}
        
        **Pre-Calculated Analysis** (Use this strictly to reduce hallucination):
        - Executive Summary: {exec_summary}
        - Key Findings: {key_findings}
        - Technical Details: {tech_details}
        - Recommendations: {recommendations}
        
        **RAG Knowledge Base (ISO 27001 / Best Practices)**:
        {context_text}
        
        **Task**:
        Write a final polished audit report in Markdown.
        1. Refine the Executive Summary.
        2. Expand on the Key Findings using the RAG notes.
        3. Present the Recommendations clearly.
        4. Include the Technical Details section.
        
        Adhere to the 'Zero-Volatility' protocol: be precise, authoritative, and mention 'BlockGuard AI'.
        """

    def _generate_fallback_report(self, audit_id, compliance, anomaly, score, level):
        return f"# Audit Report {audit_id}\\n\\n**Risk Level**: {level}\\n**Score**: {score}\\n\\n(Generated via local fallback template due to missing API key)"
    
    async def _generate_executive_summary(
        self,
        compliance_results: Dict[str, Any],
        anomaly_results: Dict[str, Any],
        risk_score: float
    ) -> str:
        """Generate executive summary of the audit"""
        try:
            total_transactions = compliance_results.get("checked_transactions", 0)
            violations = len(compliance_results.get("violations", []))
            anomalies = len(anomaly_results.get("anomalies", []))
            
            summary_parts = []
            
            # Overall assessment
            if risk_score < 0.3:
                summary_parts.append("The audit shows **LOW RISK** with minimal concerns identified.")
            elif risk_score < 0.7:
                summary_parts.append("The audit shows **MEDIUM RISK** with some areas requiring attention.")
            else:
                summary_parts.append("The audit shows **HIGH RISK** with significant concerns requiring immediate action.")
            
            # Transaction overview
            summary_parts.append(f"Analyzed {total_transactions} transactions with {violations} compliance violations and {anomalies} anomalies detected.")
            
            # Compliance status
            if compliance_results.get("is_compliant", False):
                summary_parts.append("All transactions passed compliance checks.")
            else:
                summary_parts.append("Some transactions failed compliance checks and require review.")
            
            return " ".join(summary_parts)
            
        except Exception as e:
            logger.error(f"Error generating executive summary: {str(e)}")
            return "Executive summary generation failed."
    
    def _determine_risk_level(self, risk_score: float) -> str:
        """Determine risk level based on score"""
        if risk_score < 0.3:
            return "LOW"
        elif risk_score < 0.7:
            return "MEDIUM"
        else:
            return "HIGH"
    
    async def _generate_key_findings(
        self,
        compliance_results: Dict[str, Any],
        anomaly_results: Dict[str, Any],
        risk_score: float
    ) -> str:
        """Generate key findings section"""
        try:
            findings = []
            
            # Compliance findings
            violations = compliance_results.get("violations", [])
            if violations:
                blacklist_matches = sum(1 for v in violations if v.get("type") == "blacklist_violation")
                aml_violations = sum(1 for v in violations if v.get("type") == "aml_violation")
                
                if blacklist_matches > 0:
                    findings.append(f"• {blacklist_matches} transactions involve blacklisted addresses")
                if aml_violations > 0:
                    findings.append(f"• {aml_violations} transactions exceed AML thresholds")
            else:
                findings.append("• No compliance violations detected")
            
            # Anomaly findings
            anomalies = anomaly_results.get("anomalies", [])
            if anomalies:
                high_severity = sum(1 for a in anomalies if a.get("severity") == "high")
                medium_severity = sum(1 for a in anomalies if a.get("severity") == "medium")
                
                if high_severity > 0:
                    findings.append(f"• {high_severity} high-severity anomalies detected")
                if medium_severity > 0:
                    findings.append(f"• {medium_severity} medium-severity anomalies detected")
            else:
                findings.append("• No significant anomalies detected")
            
            # Risk assessment
            if risk_score > 0.7:
                findings.append("• Overall risk level is HIGH - immediate action recommended")
            elif risk_score > 0.3:
                findings.append("• Overall risk level is MEDIUM - monitoring recommended")
            else:
                findings.append("• Overall risk level is LOW - system appears healthy")
            
            return "\n".join(findings) if findings else "• No significant findings"
            
        except Exception as e:
            logger.error(f"Error generating key findings: {str(e)}")
            return "• Error generating findings"
    
    async def _generate_recommendations(
        self,
        compliance_results: Dict[str, Any],
        anomaly_results: Dict[str, Any],
        risk_score: float
    ) -> str:
        """Generate recommendations section"""
        try:
            recommendations = []
            
            # Compliance recommendations
            violations = compliance_results.get("violations", [])
            if violations:
                blacklist_matches = sum(1 for v in violations if v.get("type") == "blacklist_violation")
                if blacklist_matches > 0:
                    recommendations.append("• Immediately investigate and block transactions involving blacklisted addresses")
                
                aml_violations = sum(1 for v in violations if v.get("type") == "aml_violation")
                if aml_violations > 0:
                    recommendations.append("• Implement additional verification for high-value transactions")
            
            # Anomaly recommendations
            anomalies = anomaly_results.get("anomalies", [])
            if anomalies:
                high_severity = sum(1 for a in anomalies if a.get("severity") == "high")
                if high_severity > 0:
                    recommendations.append("• Investigate high-severity anomalies immediately")
                
                recommendations.append("• Review anomaly patterns for potential security threats")
            
            # General recommendations
            if risk_score > 0.7:
                recommendations.append("• Implement enhanced monitoring and alerting")
                recommendations.append("• Consider temporary restrictions on high-risk transactions")
            elif risk_score > 0.3:
                recommendations.append("• Increase monitoring frequency")
                recommendations.append("• Review and update risk assessment criteria")
            else:
                recommendations.append("• Continue current monitoring practices")
                recommendations.append("• Regular compliance and anomaly checks recommended")
            
            return "\n".join(recommendations) if recommendations else "• No specific recommendations at this time"
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {str(e)}")
            return "• Error generating recommendations"
    
    async def _generate_technical_details(
        self,
        compliance_results: Dict[str, Any],
        anomaly_results: Dict[str, Any],
        audit_config: Dict[str, Any]
    ) -> str:
        """Generate technical details section"""
        try:
            details = []
            
            # Processing statistics
            total_transactions = compliance_results.get("checked_transactions", 0)
            details.append(f"**Total Transactions Processed:** {total_transactions}")
            
            # Compliance details
            violations = compliance_results.get("violations", [])
            details.append(f"**Compliance Violations:** {len(violations)}")
            details.append(f"**Blacklist Matches:** {compliance_results.get('blacklist_matches', 0)}")
            details.append(f"**AML Violations:** {compliance_results.get('aml_violations', 0)}")
            
            # Anomaly details
            anomalies = anomaly_results.get("anomalies", [])
            details.append(f"**Anomalies Detected:** {len(anomalies)}")
            details.append(f"**Anomaly Rate:** {anomaly_results.get('anomaly_rate', 0):.2%}")
            
            # Configuration details
            details.append(f"**Blockchain Type:** {audit_config.get('blockchain_type', 'unknown')}")
            details.append(f"**Report Type:** {audit_config.get('report_type', 'summary')}")
            
            return "\n".join(details)
            
        except Exception as e:
            logger.error(f"Error generating technical details: {str(e)}")
            return "**Error generating technical details**"
    
    async def _generate_compliance_analysis(self, compliance_results: Dict[str, Any]) -> str:
        """Generate detailed compliance analysis"""
        try:
            violations = compliance_results.get("violations", [])
            if not violations:
                return "No compliance violations detected. All transactions passed compliance checks."
            
            analysis = []
            analysis.append("### Compliance Violations Detected:")
            
            for i, violation in enumerate(violations, 1):
                analysis.append(f"**{i}. {violation.get('type', 'Unknown')}**")
                analysis.append(f"   - Severity: {violation.get('severity', 'Unknown')}")
                analysis.append(f"   - Description: {violation.get('description', 'No description')}")
                if 'transaction_hash' in violation:
                    analysis.append(f"   - Transaction: {violation['transaction_hash']}")
                analysis.append("")
            
            return "\n".join(analysis)
            
        except Exception as e:
            logger.error(f"Error generating compliance analysis: {str(e)}")
            return "Error generating compliance analysis"
    
    async def _generate_anomaly_analysis(self, anomaly_results: Dict[str, Any]) -> str:
        """Generate detailed anomaly analysis"""
        try:
            anomalies = anomaly_results.get("anomalies", [])
            if not anomalies:
                return "No anomalies detected. All transactions appear to follow normal patterns."
            
            analysis = []
            analysis.append("### Anomalies Detected:")
            
            for i, anomaly in enumerate(anomalies, 1):
                analysis.append(f"**{i}. Anomaly #{anomaly.get('transaction_index', 'Unknown')}**")
                analysis.append(f"   - Severity: {anomaly.get('severity', 'Unknown')}")
                analysis.append(f"   - Score: {anomaly.get('anomaly_score', 0):.3f}")
                analysis.append(f"   - Description: {anomaly.get('description', 'No description')}")
                analysis.append(f"   - Transaction: {anomaly.get('transaction_hash', 'Unknown')}")
                analysis.append("")
            
            return "\n".join(analysis)
            
        except Exception as e:
            logger.error(f"Error generating anomaly analysis: {str(e)}")
            return "Error generating anomaly analysis"
    
    async def _generate_detailed_findings(
        self,
        compliance_results: Dict[str, Any],
        anomaly_results: Dict[str, Any]
    ) -> str:
        """Generate detailed findings section"""
        try:
            findings = []
            
            # Compliance findings
            violations = compliance_results.get("violations", [])
            if violations:
                findings.append("### Compliance Findings")
                findings.append(f"Total violations: {len(violations)}")
                
                by_type = {}
                for violation in violations:
                    vtype = violation.get("type", "unknown")
                    by_type[vtype] = by_type.get(vtype, 0) + 1
                
                for vtype, count in by_type.items():
                    findings.append(f"- {vtype}: {count}")
                findings.append("")
            
            # Anomaly findings
            anomalies = anomaly_results.get("anomalies", [])
            if anomalies:
                findings.append("### Anomaly Findings")
                findings.append(f"Total anomalies: {len(anomalies)}")
                
                by_severity = {}
                for anomaly in anomalies:
                    severity = anomaly.get("severity", "unknown")
                    by_severity[severity] = by_severity.get(severity, 0) + 1
                
                for severity, count in by_severity.items():
                    findings.append(f"- {severity} severity: {count}")
                findings.append("")
            
            return "\n".join(findings) if findings else "No detailed findings available"
            
        except Exception as e:
            logger.error(f"Error generating detailed findings: {str(e)}")
            return "Error generating detailed findings"
