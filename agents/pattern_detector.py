"""
Compliance Pattern Detector Agent
Uses Gemini to detect complex compliance patterns and suspicious behaviors
"""

import asyncio
import json
import logging
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
import google.generativeai as genai
from dotenv import load_dotenv
load_dotenv()
from blockchain.slither_analyzer import SlitherAnalyzer
from utils.model_manager import get_model, safe_generate_json

logger = logging.getLogger(__name__)

class PatternDetector:
    """Agent responsible for detecting complex compliance patterns using Gemini"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the Pattern Detector with Gemini using tiered model management
        
        Args:
            api_key: Gemini API key. If None, will try to get from environment
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        
        if self.api_key:
            try:
                # Use 'standard' tier for pattern detection (gemini-2.5-flash)
                self.model = get_model("standard")
                self.is_available = True
                logger.info("✅ PatternDetector initialized with STANDARD tier model")
            except Exception as e:
                logger.warning(f"PatternDetector initialization failed: {str(e)}")
                self.model = None
                self.is_available = False
        else:
            logger.warning("PatternDetector: No GEMINI_API_KEY found")
            self.model = None
            self.is_available = False
            
        # Pattern detection prompts
        self.pattern_prompts = {
            "transaction_analysis": """
            Analyze the following blockchain transaction data for compliance patterns and suspicious activities.
            
            Transaction Data:
            {transaction_data}
            
            Blockchain Type: {blockchain_type}
            
            Look for patterns such as:
            1. Information security vulnerabilities
            2. Access control violations
            3. Data integrity issues
            4. Authentication bypass attempts
            5. Unauthorized access patterns
            6. Security control failures
            7. Incident response gaps
            8. Risk management deficiencies
            9. Compliance monitoring failures
            10. Asset management violations
            11. Business continuity risks
            12. Supplier security issues
            13. Legal and regulatory non-compliance
            14. Management oversight gaps
            15. Security policy violations
            
            Provide a detailed analysis with:
            - Risk level (LOW, MEDIUM, HIGH, CRITICAL)
            - Pattern type detected
            - Confidence score (0-100)
            - Detailed explanation
            - Regulatory implications
            - Recommended actions
            
            Return your analysis in JSON format.
            """,
            
            "batch_analysis": """
            Analyze this batch of blockchain transactions for compliance patterns and suspicious activities.
            
            Transactions: {transaction_batch}
            Blockchain Type: {blockchain_type}
            Analysis Context: {analysis_context}
            
            Focus on:
            1. Cross-transaction security patterns
            2. Network security analysis (address relationships)
            3. Temporal security patterns
            4. Data flow security analysis
            5. ISO 27001 compliance across the batch
            6. Emerging security threat patterns
            7. Information security control gaps
            8. Risk management deficiencies
            9. Incident response readiness
            10. Business continuity vulnerabilities
            
            Provide:
            - Overall risk assessment
            - Individual transaction risks
            - Pattern summaries
            - Regulatory compliance status
            - Recommendations
            
            Return in JSON format.
            """,
            
            "regulatory_focus": """
            Perform a focused regulatory compliance analysis for {regulatory_framework}.
            
            Transaction Data: {transaction_data}
            Blockchain Type: {blockchain_type}
            Jurisdiction: {jurisdiction}
            
            Analyze against {regulatory_framework} requirements:
            - Information Security Management System (ISMS) compliance
            - Risk assessment and management
            - Security controls implementation
            - Data protection and privacy
            - Access control and authentication
            - Incident management and response
            - Business continuity planning
            - Security monitoring and logging
            - Compliance monitoring and auditing
            - Management review and improvement
            
            For ISO 27001 specifically, focus on:
            - Annex A controls implementation
            - Risk treatment plans
            - Security policies and procedures
            - Asset management and classification
            - Human resource security
            - Physical and environmental security
            - Operations security
            - Communications security
            - System acquisition and maintenance
            - Supplier relationships
            - Information security incident management
            - Business continuity management
            - Compliance with legal and regulatory requirements
            
            Provide detailed compliance assessment in JSON format.
            """
        }
    
    async def detect_patterns(
        self,
        transaction_data: List[Dict[str, Any]],
        blockchain_type: str,
        analysis_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Detect compliance patterns in transaction data using Gemini
        
        Args:
            transaction_data: List of transaction dictionaries
            blockchain_type: Type of blockchain
            analysis_context: Additional context for analysis
            
        Returns:
            Dictionary containing pattern detection results
        """
        try:
            logger.info(f"Starting pattern detection for {len(transaction_data)} transactions")
            
            if not self.is_available or not self.model:
                return {
                    "patterns_detected": [],
                    "issues": [],
                    "overall_risk": "UNKNOWN",
                    "compliance_status": "UNKNOWN",
                    "recommendations": ["Pattern detection unavailable - Gemini API key not configured"],
                    "analysis_summary": "Pattern detection service unavailable",
                    "error": "Gemini API key not configured"
                }
            
            if not transaction_data:
                return {
                    "patterns_detected": [],
                    "issues": [],
                    "overall_risk": "LOW",
                    "compliance_status": "COMPLIANT",
                    "recommendations": [],
                    "analysis_summary": "No transactions to analyze"
                }
                
            # Extract contract_code from context for validation
            contract_code = analysis_context.get('contract_code') if analysis_context else None
            
            # Strict Mode: Contract code is MANDATORY
            if not contract_code or len(str(contract_code)) < 10:
                 logger.error("STRICT MODE: PatternDetector received no contract code.")
                 return {
                     "patterns_detected": [],
                     "issues": [{"type": "InputError", "severity": "critical", "message": "No contract code provided for analysis"}],
                     "overall_risk": "UNKNOWN",
                     "compliance_status": "UNKNOWN", 
                     "recommendations": ["Upload valid Solidity contract", "Check system logs"],
                     "analysis_summary": "Analysis aborted: No contract code provided.",
                     "error": "InputError: Missing contract_code"
                 }
            
            # Run Slither Static Analysis if contract code is available
            slither_findings = []
            if contract_code and len(str(contract_code)) > 10:
                try:
                    logger.info("Running Slither static analysis...")
                    slither_result = await asyncio.to_thread(SlitherAnalyzer.analyze_code, contract_code)
                    if slither_result.get("success"):
                        slither_findings = slither_result.get("vulnerabilities", [])
                        logger.info(f"Slither found {len(slither_findings)} potential vulnerabilities.")
                        
                        # Add findings to context for Gemini to review
                        if not analysis_context:
                            analysis_context = {}
                        analysis_context["slither_static_analysis"] = slither_findings
                    else:
                        logger.warning(f"Slither analysis failed: {slither_result.get('error')}")
                except Exception as ex:
                    logger.error(f"Error running Slither: {str(ex)}")

            # Choose analysis approach based on data size and context
            if len(transaction_data) == 1:
                result = await self._analyze_single_transaction(
                    transaction_data[0], blockchain_type, analysis_context
                )
            else:
                result = await self._analyze_batch_transactions(
                    transaction_data, blockchain_type, analysis_context
                )
            
            logger.info(f"Pattern detection completed. Found {len(result.get('patterns_detected', []))} patterns")
            return result
        except Exception as e:
            logger.error(f"Error in pattern detection: {str(e)}")
            raise Exception(f"Pattern detection failed: {str(e)}")
    
    async def _analyze_single_transaction(
        self,
        transaction: Dict[str, Any],
        blockchain_type: str,
        analysis_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Analyze a single transaction for compliance patterns"""
        try:
            # Prepare context for prompt
            contract_code = analysis_context.get('contract_code')
            context_str = json.dumps(analysis_context or {}, indent=2)
            
            prompt = self.pattern_prompts["transaction_analysis"].format(
                transaction_data=json.dumps(transaction, indent=2),
                blockchain_type=blockchain_type,
                analysis_context=context_str
            )
            
            # Explicitly include contract code in analysis if available
            if contract_code:
                prompt += f"\n\nContract Source Code:\n{contract_code[:2000]}... (truncated)\n"
            
            full_prompt = f"""You are an expert blockchain compliance analyst. Analyze transactions for regulatory compliance and suspicious patterns.
            Input Data:
            {prompt}
            
            Instructions:
            1. Analyze the transaction details and available contract context.
            2. Identify any patterns like Reentrancy, Front-running, or Compliance violations.
            3. Return a JSON object with:
               - "patterns": list of detected patterns (strings or dicts)
               - "risk_level": LOW, MEDIUM, HIGH, or CRITICAL
               - "compliance_status": COMPLIANT, PARTIAL, NON-COMPLIANT
               - "confidence_score": 0-100 (float)
               - "explanation": Detailed summary
               - "recommendations": List of actionable steps
               - "regulatory_implications": List of implications
            
            Always respond with VALID JSON only. Do not add markdown code fences.
            """
            
            # Call Gemini
            try:
                analysis, metadata = await safe_generate_json(
                    self.model, 
                    full_prompt,
                    context="single_transaction_pattern_detection"
                )
                usage = metadata.get('token_usage', {})
                
                # Log raw response
                logger.info(f"Gemini Raw Response: {json.dumps(analysis)}")

            except Exception as parse_error:
                logger.error(f"Gemini parsing failed: {parse_error}")
                
                # Recover Slither findings if available
                slither_issues = analysis_context.get("slither_static_analysis", []) if analysis_context else []
                overall_risk = "HIGH" if slither_issues else "UNKNOWN"
                
                return {
                    "error": "ModelError",
                    "patterns_detected": slither_issues, # Use Slither findings as fallback patterns
                    "issues": slither_issues + [{"type": "ModelError", "message": f"LLM Analysis failed: {str(parse_error)}"}],
                    "overall_risk": overall_risk,
                    "compliance_status": "NON-COMPLIANT" if slither_issues else "UNKNOWN",
                    "confidence_score": 100.0 if slither_issues else 0.0,
                    "summary": f"LLM Analysis failed. Found {len(slither_issues)} static analysis issues.",
                    "recommendations": ["Review static analysis findings", "Retry LLM analysis later"],
                    "analysis_summary": "Partial analysis (Static only) due to model error."
                }
            
            confidence = max(float(analysis.get("confidence_score", 0)), 0.1)
            summary = analysis.get("explanation", "") or "Analysis completed."
            
            # Merge Slither findings with LLM findings
            slither_issues = analysis_context.get("slither_static_analysis", []) if analysis_context else []
            llm_patterns = analysis.get("patterns", []) or []
            
            # Combine findings (avoid duplicates if possible, but simple concat is safer for now)
            # If LLM failed (fallback response), llm_patterns might be empty, so Slither provides value.
            all_patterns = slither_issues + llm_patterns
            
            return {
                "patterns_detected": all_patterns,
                "issues": all_patterns,
                "overall_risk": "HIGH" if slither_issues else analysis.get("risk_level", "LOW"),
                "compliance_status": "NON-COMPLIANT" if slither_issues else analysis.get("compliance_status", "COMPLIANT"),
                "confidence_score": confidence,
                "confidence": confidence / 100.0,
                "recommendations": analysis.get("recommendations", []) or ["Review transaction details"],
                "analysis_summary": summary,
                "summary": summary,  
                "regulatory_implications": analysis.get("regulatory_implications", []),
                "transaction_hash": transaction.get("hash", "unknown"),
                "raw_data": analysis,
                "token_usage": usage
            }
            
        except Exception as e:
            logger.error(f"Error analyzing single transaction: {str(e)}")
            return {
                "error": "ProcessingError",
                "issues": [{"type": "ProcessingError", "message": str(e)}],
                "summary": f"Processing failed: {str(e)}",
                "overall_risk": "UNKNOWN",
                "confidence": 0.0
            }
    
    async def _analyze_batch_transactions(
        self,
        transactions: List[Dict[str, Any]],
        blockchain_type: str,
        analysis_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Analyze a batch of transactions for compliance patterns"""
        try:
            context_info = analysis_context or {}
            context_str = json.dumps(context_info, indent=2) if context_info else "No additional context"
            
            prompt = self.pattern_prompts["batch_analysis"].format(
                transaction_batch=json.dumps(transactions, indent=2),
                blockchain_type=blockchain_type,
                analysis_context=context_str
            )
            
            # Use Gemini to generate analysis
            full_prompt = f"""You are an expert blockchain compliance analyst specializing in batch transaction analysis. Identify patterns across multiple transactions. Always respond with valid JSON.

{prompt}"""
            
            # Use robust Gemini helper
            analysis, metadata = await safe_generate_json(
                self.model,
                full_prompt,
                context="batch_pattern_detection"
            )
            usage = metadata.get('token_usage', {})
            
            return {
                "patterns_detected": analysis.get("patterns", []),
                "issues": analysis.get("patterns", []),
                "overall_risk": analysis.get("overall_risk", "LOW"),
                "compliance_status": analysis.get("compliance_status", "COMPLIANT"),
                "individual_risks": analysis.get("individual_risks", []),
                "pattern_summaries": analysis.get("pattern_summaries", []),
                "recommendations": analysis.get("recommendations", []),
                "analysis_summary": analysis.get("analysis_summary", ""),
                "summary": analysis.get("analysis_summary", ""),
                "confidence": 0.85,
                "total_transactions": len(transactions),
                "high_risk_transactions": analysis.get("high_risk_transactions", []),
                "compliance_gaps": analysis.get("compliance_gaps", []),
                "token_usage": usage
            }
            
        except Exception as e:
            logger.error(f"Error analyzing batch transactions: {str(e)}")
            return self._create_fallback_batch_response(transactions, str(e))
    
    async def analyze_regulatory_compliance(
        self,
        transaction_data: List[Dict[str, Any]],
        blockchain_type: str,
        regulatory_framework: str,
        jurisdiction: str = "US"
    ) -> Dict[str, Any]:
        """
        Perform focused regulatory compliance analysis
        
        Args:
            transaction_data: List of transaction dictionaries
            blockchain_type: Type of blockchain
            regulatory_framework: Regulatory framework to analyze against (e.g., "FATF", "FINCEN", "EU_AMLD")
            jurisdiction: Jurisdiction for compliance analysis
            
        Returns:
            Dictionary containing regulatory compliance analysis
        """
        try:
            logger.info(f"Starting regulatory compliance analysis for {regulatory_framework}")
            
            if not self.is_available or not self.model:
                return {
                    "regulatory_framework": regulatory_framework,
                    "jurisdiction": jurisdiction,
                    "compliance_status": "UNKNOWN",
                    "compliance_score": 0,
                    "violations": [],
                    "recommendations": [],
                    "analysis_summary": "Regulatory analysis unavailable - Gemini API key not configured"
                }
            
            if not transaction_data:
                return {
                    "regulatory_framework": regulatory_framework,
                    "jurisdiction": jurisdiction,
                    "compliance_status": "UNKNOWN",
                    "compliance_score": 0,
                    "violations": [],
                    "recommendations": [],
                    "analysis_summary": "No transactions to analyze"
                }
            
            prompt = self.pattern_prompts["regulatory_focus"].format(
                transaction_data=json.dumps(transaction_data, indent=2),
                blockchain_type=blockchain_type,
                regulatory_framework=regulatory_framework,
                jurisdiction=jurisdiction
            )
            
            # Use Gemini to generate analysis
            full_prompt = f"""You are a regulatory compliance expert specializing in {regulatory_framework} requirements. Provide detailed compliance analysis. Always respond with valid JSON.

{prompt}"""
            
            # Use robust Gemini helper with api_key parameter
            analysis, metadata = await safe_generate_json(
                self.model,
                full_prompt,
                context="regulatory_compliance_analysis"
            )
            usage = metadata.get('token_usage', {})
            
            return {
                "regulatory_framework": regulatory_framework,
                "jurisdiction": jurisdiction,
                "compliance_status": analysis.get("compliance_status", "UNKNOWN"),
                "compliance_score": analysis.get("compliance_score", 0),
                "violations": analysis.get("violations", []),
                "requirements_met": analysis.get("requirements_met", []),
                "requirements_failed": analysis.get("requirements_failed", []),
                "recommendations": analysis.get("recommendations", []),
                "risk_assessment": analysis.get("risk_assessment", {}),
                "reporting_obligations": analysis.get("reporting_obligations", []),
                "analysis_summary": analysis.get("analysis_summary", ""),
                "token_usage": usage
            }
            
        except Exception as e:
            logger.error(f"Error in regulatory compliance analysis: {str(e)}")
            return self._create_fallback_response(transaction_data[0] if transaction_data else {}, f"Regulatory compliance analysis failed: {str(e)}")
    
    def _create_fallback_response(self, transaction: Dict[str, Any], error_msg: str) -> Dict[str, Any]:
        """Create a fallback response when Gemini analysis fails"""
        return {
            "patterns_detected": [],
            "issues": [],
            "overall_risk": "UNKNOWN",
            "compliance_status": "UNKNOWN",
            "confidence_score": 0,
            "confidence": 0.0,
            "recommendations": [f"Manual review required due to analysis error: {error_msg}"],
            "analysis_summary": f"Pattern detection failed: {error_msg}",
            "summary": f"Pattern detection failed: {error_msg}",
            "regulatory_implications": [],
            "transaction_hash": transaction.get("hash", "unknown"),
            "error": error_msg
        }
    
    def _create_fallback_batch_response(self, transactions: List[Dict[str, Any]], error_msg: str) -> Dict[str, Any]:
        """Create a fallback response for batch analysis when Gemini fails"""
        return {
            "patterns_detected": [],
            "issues": [],
            "overall_risk": "UNKNOWN",
            "compliance_status": "UNKNOWN",
            "individual_risks": [],
            "pattern_summaries": [],
            "recommendations": [f"Manual review required due to analysis error: {error_msg}"],
            "analysis_summary": f"Batch pattern detection failed: {error_msg}",
            "summary": f"Batch pattern detection failed: {error_msg}",
            "confidence": 0.0,
            "total_transactions": len(transactions),
            "high_risk_transactions": [],
            "compliance_gaps": [],
            "error": error_msg
        }
    
    async def get_pattern_insights(
        self,
        pattern_type: str,
        blockchain_type: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Get insights about specific pattern types
        
        Args:
            pattern_type: Type of pattern to analyze (e.g., "money_laundering", "sanctions_evasion")
            blockchain_type: Type of blockchain
            context: Additional context
            
        Returns:
            Dictionary containing pattern insights
        """
        try:
            prompt = f"""
            Provide detailed insights about {pattern_type} patterns in {blockchain_type} blockchain transactions.
            
            Context: {json.dumps(context or {}, indent=2)}
            
            Include:
            - Common indicators
            - Detection techniques
            - Regulatory implications
            - Prevention strategies
            - Case studies (if applicable)
            - Best practices
            
            Return in JSON format.
            """
            
            # Use Gemini to generate analysis
            full_prompt = f"""You are an expert in blockchain compliance and financial crime detection. Provide detailed insights about specific pattern types.

{prompt}"""
            
            response = await asyncio.to_thread(
                self.model.generate_content,
                full_prompt
            )
            
            text = response.text.replace("```json", "").replace("```", "").strip()
            insights = json.loads(text)
            
            return {
                "pattern_type": pattern_type,
                "blockchain_type": blockchain_type,
                "insights": insights,
                "generated_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting pattern insights: {str(e)}")
            return {
                "pattern_type": pattern_type,
                "blockchain_type": blockchain_type,
                "error": str(e),
                "insights": {}
            }
