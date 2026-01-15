"""
Agent Orchestrator with parallel execution and Pydantic schemas
"""

import asyncio
import yaml
import os
import logging
import time
import uuid
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field, ValidationError

from agents.compliance_checker import ComplianceChecker
from agents.anomaly_detector import AnomalyDetector
from agents.pattern_detector import PatternDetector
from agents.risk_assessor import RiskAssessor
from agents.report_generator import ReportGenerator
from rag.rag_pipeline import RagPipeline
from utils.exceptions import AgentException, TimeoutException

logger = logging.getLogger(__name__)


# Pydantic schemas for agent results
class AgentResultSchema(BaseModel):
    """Base schema for agent results"""
    issues: List[Any] = []
    confidence: float = Field(ge=0.0, le=1.0, default=0.0)
    summary: str = ""
    recommendations: List[str] = []
    raw_data: Dict[str, Any] = {}


class ComplianceResultSchema(AgentResultSchema):
    """Schema for compliance checker results"""
    is_compliant: bool = True
    violations: List[Dict[str, Any]] = []


class AnomalyResultSchema(AgentResultSchema):
    """Schema for anomaly detector results"""
    anomalies: List[Dict[str, Any]] = []
    total_transactions: int = 0


class PatternResultSchema(AgentResultSchema):
    """Schema for pattern detector results"""
    patterns_detected: List[Any] = []
    overall_risk: str = "UNKNOWN"
    token_usage: Dict[str, int] = {}


class RiskResultSchema(AgentResultSchema):
    """Schema for risk assessor results"""
    risk_score: float = Field(ge=0.0, le=100.0, default=0.0)


class AgentOrchestrator:
    """
    Orchestrates multiple agents with parallel execution and timeout handling
    """
    
    def __init__(
        self, 
        compliance_checker: Optional[Any] = None,
        anomaly_detector: Optional[Any] = None,
        pattern_detector: Optional[Any] = None,
        risk_assessor: Optional[Any] = None,
        rag_pipeline: Optional[Any] = None,
        report_generator: Optional[Any] = None
    ):
        """Initialize orchestrator with optional existing agents"""
        self.compliance_checker = compliance_checker or ComplianceChecker()
        self.anomaly_detector = anomaly_detector or AnomalyDetector()
        self.pattern_detector = pattern_detector or PatternDetector()
        self.risk_assessor = risk_assessor or RiskAssessor()
        self.rag_pipeline = rag_pipeline or RagPipeline()
        self.report_generator = report_generator or ReportGenerator()
        
        # Load configuration
        self.config = self._load_config()
        self.agent_timeouts = self.config.get('agent_timeouts', {
            'compliance_checker': 15,
            'anomaly_detector': 10,
            'pattern_detector': 20,
            'risk_assessor': 5,
            'rag_pipeline': 120
        })
        
        # Throttling
        # Limit global concurrent agent executions to avoid 429s
        # Default to 4 (safe for free tier with multiple agents/audit)
        concurrency_limit = self.config.get('concurrency_limit', 4)
        self.semaphore = asyncio.Semaphore(concurrency_limit)
        logger.info(f"Initialized AgentOrchestrator with concurrency limit: {concurrency_limit}")
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from weights.yaml"""
        config_path = os.path.join('config', 'weights.yaml')
        
        if not os.path.exists(config_path):
            logger.warning(f"Config file not found: {config_path}. Using defaults.")
            return {}
        
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
                logger.info(f"Loaded configuration from {config_path}")
                return config
        except Exception as e:
            logger.error(f"Failed to load config: {str(e)}")
            return {}
    
    async def run_audit(
        self,
        transaction_data: List[Dict[str, Any]],
        query: str,
        blockchain_type: str,
        audit_config: Dict[str, Any] = {},
        ghost_mode: bool = False
    ) -> Dict[str, Any]:
        """
        Run all agents in parallel and generate comprehensive report
        
        Args:
            transaction_data: List of transactions to analyze
            query: User query for RAG
            blockchain_type: Blockchain type
            audit_config: Audit configuration
            ghost_mode: If True, skip PDF generation and database persistence (Metrics only)
            
        Returns:
            Comprehensive audit results
        """
        try:
            start_time = time.time()
            logger.info(f"🚀 Starting audit for {len(transaction_data)} transactions on {blockchain_type} {'(Ghost Mode)' if ghost_mode else ''}")
            
            # Merge config with defaults
            merged_config = {**audit_config}
            
            # Validate inputs
            if not transaction_data:
                logger.error("❌ No transaction data provided")
                raise ValueError("InputError: No transaction data provided")
            
            # Extract contract source with strict priority
            # 1. Check audit_config (highest priority - set by backend for direct uploads/address fetches)
            contract_code = audit_config.get('contract_code')
            
            # 2. Check individual transaction contexts
            if not contract_code and transaction_data:
                contract_code = transaction_data[0].get("contract_source")
            
            # Strict Validation Logic
            if not contract_code:
                 logger.error("❌ STRICT MODE: No contract source code found. Audit aborted.")
                 raise ValueError("InputError: Missing contract source code. Audit requires valid Solidity code.")

            # Validate it is actually code (not just random string or bytecode)
            if not self._is_code_input(contract_code):
                 logger.error("❌ STRICT MODE: Input provided is NOT valid Solidity source code.")
                 raise ValueError("InputError: Invalid Solidity source code provided.")
            
            logger.info(f"✅ Contract source confirmed ({len(contract_code)} chars)")
            
            # Add to config for all agents
            merged_config['contract_code'] = contract_code
            merged_config['risk_weights'] = merged_config.get('risk_weights', self.config.get('risk_weights', {}))
            
            # Run agents in parallel with timeouts
            agent_results = await self._run_agents_parallel(
                transaction_data,
                blockchain_type,
                merged_config
            )
            
            # Validate results with Pydantic
            validated_results = self._validate_agent_results(agent_results)
            
            # Run RAG pipeline for retrieval/context
            rag_result = await self._run_rag_with_timeout(query, validated_results)
            rag_context = rag_result.get("retrieved_chunks", [])
            
            # Generate Persistent Report (Skip in Ghost Mode)
            if ghost_mode:
                logger.info("👻 Ghost Mode: Skipping PDF generation and report persistence.")
                report_data = {
                    "audit_id": f"ghost-{uuid.uuid4()}",
                    "summary": "Ghost Mode - Report Generation Skipped",
                    "timestamp": datetime.utcnow().isoformat(),
                    "token_usage": {}
                }
            else:
                report_data = await self.report_generator.generate_report(
                    audit_id=transaction_data[0].get("hash", "manual_audit"),
                    compliance_results=validated_results.get("ComplianceChecker", {}),
                    anomaly_results=validated_results.get("AnomalyDetector", {}),
                    risk_score=validated_results.get("RiskAssessor", {}).get("risk_score", 0.0),
                    audit_config=merged_config,
                    rag_context=rag_context,
                    pattern_results=validated_results.get("PatternDetector", {})
                )
            
            # --- TOKEN USAGE AGGREGATION ---
            total_usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
            
            def add_usage(source_usage: Dict[str, int]):
                if not source_usage: return
                total_usage["prompt_tokens"] += source_usage.get("prompt_tokens", 0)
                total_usage["completion_tokens"] += source_usage.get("completion_tokens", 0)
                total_usage["total_tokens"] += source_usage.get("total_tokens", 0)

            # 1. Pattern Detector Usage
            add_usage(validated_results.get("PatternDetector", {}).get("token_usage"))
            
            # 2. RAG Pipeline Usage
            add_usage(rag_result.get("token_usage"))
            
            # 3. Report Generator Usage
            add_usage(report_data.get("token_usage"))
            
            elapsed = time.time() - start_time
            logger.info(f"✅ Audit Complete in {elapsed:.2f}s. Tokens: {total_usage.get('total_tokens', 0)}")

            return {
                "agent_results": validated_results,
                "rag_report": rag_result, # Keep for backward compatibility
                "persistent_report": report_data,
                "usage_metadata": total_usage
            }
            
        except Exception as e:
            logger.error(f"Audit orchestration failed: {str(e)}", exc_info=True)
            raise AgentException(f"Audit orchestration failed: {str(e)}")
    
    def _is_code_input(self, input_data: str) -> bool:
        """
        Determine if input is source code (Static) or address/hash (Dynamic).
        """
        if not input_data:
            return False
            
        # Check for file extension or solidity keywords
        if input_data.endswith('.sol') or 'pragma solidity' in input_data:
            return True
            
        # Check for address format (Dynamic)
        if input_data.startswith('0x') and len(input_data) in [42, 66]:
            return False
            
        # Default to False if unsure (run everything to be safe)
        return False

    async def _run_agents_parallel(
        self,
        transaction_data: List[Dict[str, Any]],
        blockchain_type: str,
        audit_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Run all agents in parallel with individual timeouts
        
        Args:
            transaction_data: Transaction data
            blockchain_type: Blockchain type
            audit_config: Audit configuration
            
        Returns:
            Dictionary of agent results
        """
        # Create tasks with timeouts
        contract_code = audit_config.get('contract_code', '')
        is_static_analysis = self._is_code_input(contract_code)
        
        # Helper to run with semaphore and timeout
        async def run_agent_guard(coro, timeout_sub):
            async with self.semaphore:
                return await asyncio.wait_for(coro, timeout=timeout_sub)

        if is_static_analysis:
            logger.info("Skipping Compliance and Anomaly Agents (Static Mode).")
            # Create completed tasks with mock results immediately
            compliance_task = asyncio.create_task(self._create_mock_result_task({
                "is_compliant": True, 
                "violations": [],
                "summary": "Skipped (Static Mode)",
                "issues": []
            }))
            anomaly_task = asyncio.create_task(self._create_mock_result_task({
                "anomalies": [],
                "total_transactions": 0, 
                "summary": "Skipped (Static Mode)",
                "issues": []
            }))
        else:
            # Dynamic Mode - Run All Agents
            compliance_task = asyncio.create_task(
                run_agent_guard(
                    self.compliance_checker.check_compliance(
                        transaction_data,
                        blockchain_type,
                        audit_config
                    ),
                    self.agent_timeouts['compliance_checker']
                )
            )
            
            anomaly_task = asyncio.create_task(
                run_agent_guard(
                    self.anomaly_detector.detect_anomalies(
                        transaction_data,
                        blockchain_type
                    ),
                    self.agent_timeouts['anomaly_detector']
                )
            )
        
        pattern_task = asyncio.create_task(
            run_agent_guard(
                self.pattern_detector.detect_patterns(
                    transaction_data,
                    blockchain_type,
                    audit_config
                ),
                self.agent_timeouts['pattern_detector']
            )
        )
        
        # Gather results, handling timeouts and failures
        results = await asyncio.gather(
            compliance_task,
            anomaly_task,
            pattern_task,
            return_exceptions=True
        )
        
        compliance_results, anomaly_results, pattern_results = results
        
        # Handle failures
        if isinstance(compliance_results, Exception):
            logger.error(f"Compliance checker failed: {str(compliance_results)}")
            compliance_results = self._create_fallback_result("compliance", str(compliance_results))
        
        if isinstance(anomaly_results, Exception):
            logger.error(f"Anomaly detector failed: {str(anomaly_results)}")
            anomaly_results = self._create_fallback_result("anomaly", str(anomaly_results))
        
        if isinstance(pattern_results, Exception):
            logger.error(f"Pattern detector failed: {str(pattern_results)}")
            pattern_results = self._create_fallback_result("pattern", str(pattern_results))
        
        # Run risk assessment
        try:
            risk_results = await asyncio.wait_for(
                self.risk_assessor.assess_risk(
                    compliance_results,
                    anomaly_results,
                    audit_config,
                    pattern_results
                ),
                timeout=self.agent_timeouts['risk_assessor']
            )
        except Exception as e:
            logger.error(f"Risk assessor failed: {str(e)}")
            risk_results = self._create_fallback_result("risk", str(e))
        
        return {
            "ComplianceChecker": compliance_results,
            "AnomalyDetector": anomaly_results,
            "PatternDetector": pattern_results,
            "RiskAssessor": risk_results
        }
    
    async def _create_mock_result_task(self, result: Dict[str, Any]):
        """Helper to create an awaitable task returning a mock result"""
        return result
    
    def _create_fallback_result(self, agent_type: str, error: str) -> Dict[str, Any]:
        """Create fallback result for failed agent"""
        return {
            "issues": [],
            "confidence": 0.0,
            "summary": f"{agent_type} agent failed: {error}",
            "recommendations": [],
            "raw_data": {
                "error": error,
                "fallback": True
            }
        }
    
    def _validate_agent_results(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate agent results with Pydantic schemas
        
        Args:
            results: Raw agent results
            
        Returns:
            Validated results
        """
        validated = {}
        
        # Validate each agent result
        for agent_name, result in results.items():
            try:
                if agent_name == "ComplianceChecker":
                    schema = ComplianceResultSchema(**result)
                elif agent_name == "AnomalyDetector":
                    schema = AnomalyResultSchema(**result)
                elif agent_name == "PatternDetector":
                    schema = PatternResultSchema(**result)
                elif agent_name == "RiskAssessor":
                    # Convert 0-1 risk score to 0-100 scale
                    if 'risk_score' in result and result['risk_score'] <= 1.0:
                        result['risk_score'] = result['risk_score'] * 100
                    schema = RiskResultSchema(**result)
                else:
                    schema = AgentResultSchema(**result)
                
                validated[agent_name] = schema.dict()
                
            except ValidationError as e:
                logger.warning(f"Validation failed for {agent_name}: {str(e)}")
                # Use original result if validation fails
                validated[agent_name] = result
        
        return validated
    
    async def _run_rag_with_timeout(
        self,
        query: str,
        agent_outputs: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Run RAG pipeline with timeout
        
        Args:
            query: User query
            agent_outputs: Agent outputs
            
        Returns:
            RAG result
        """
        try:
            # RAG pipeline run_rag is synchronous, so wrap it
            result = await asyncio.wait_for(
                asyncio.to_thread(
                    self.rag_pipeline.run_rag,
                    query,
                    agent_outputs
                ),
                timeout=self.agent_timeouts['rag_pipeline']
            )
            return result
        except asyncio.TimeoutError:
            logger.error(f"RAG pipeline timed out after {self.agent_timeouts['rag_pipeline']}s")
            return {
                "report": "RAG pipeline timed out",
                "retrieved_chunks": [],
                "agent_context": agent_outputs,
                "error": "Timeout"
            }
        except Exception as e:
            logger.error(f"RAG pipeline failed: {str(e)}")
            return {
                "report": f"RAG generation failed: {str(e)}",
                "retrieved_chunks": [],
                "agent_context": agent_outputs,
                "error": str(e)
            }