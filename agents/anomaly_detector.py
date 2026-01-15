"""
Anomaly Detector Agent
Uses IsolationForest for anomaly detection in blockchain transactions
"""

import asyncio
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)

class AnomalyDetector:
    """Agent responsible for detecting anomalous patterns in blockchain transactions"""
    
    def __init__(self):
        self.isolation_forest = IsolationForest(
            contamination=0.1,  # Expected proportion of anomalies
            random_state=42,
            n_estimators=100
        )
        self.scaler = StandardScaler()
        self.is_trained = False
        
    async def detect_anomalies(
        self, 
        transaction_data: List[Dict[str, Any]], 
        blockchain_type: str
    ) -> Dict[str, Any]:
        """
        Detect anomalies in transaction data using IsolationForest
        
        Args:
            transaction_data: List of transaction dictionaries
            blockchain_type: Type of blockchain
            
        Returns:
            Dictionary containing anomaly detection results
        """
        try:
            logger.info(f"Starting anomaly detection for {len(transaction_data)} transactions")
            
            if len(transaction_data) < 2:
                return {
                    "issues": [],
                    "confidence": 1.0,
                    "summary": "Insufficient data for anomaly detection (need at least 2 transactions).",
                    "raw_data": {
                        "anomaly_scores": [],
                        "total_transactions": len(transaction_data),
                        "anomaly_rate": 0.0
                    },
                    "anomalies": [],
                    "is_anomalous": False
                }
            
            # Prepare features for anomaly detection
            features = await self._prepare_features(transaction_data, blockchain_type)
            
            # Always retrain model for different blockchain types or if not trained
            if not self.is_trained or not hasattr(self, '_last_blockchain_type') or self._last_blockchain_type != blockchain_type:
                await self._train_model(features)
                self._last_blockchain_type = blockchain_type
            
            # Detect anomalies
            anomaly_scores = self.isolation_forest.decision_function(features)
            anomaly_predictions = self.isolation_forest.predict(features)
            
            # Identify anomalous transactions
            anomalies = []
            for i, (prediction, score) in enumerate(zip(anomaly_predictions, anomaly_scores)):
                if prediction == -1:  # Anomaly detected
                    anomaly_info = {
                        "transaction_index": i,
                        "transaction_hash": transaction_data[i].get("hash", f"tx_{i}"),
                        "anomaly_score": float(score),
                        "severity": self._calculate_severity(score),
                        "features": {
                            "value": transaction_data[i].get("value", 0),
                            "gas_used": transaction_data[i].get("gas_used", 0),
                            "gas_price": transaction_data[i].get("gas_price", 0),
                            "timestamp": transaction_data[i].get("timestamp", 0)
                        },
                        "description": self._generate_anomaly_description(transaction_data[i], score)
                    }
                    anomalies.append(anomaly_info)
            
            logger.info(f"Anomaly detection completed. Found {len(anomalies)} anomalies")
            
            return {
                "issues": anomalies,
                "confidence": 0.85, # Model based
                "summary": f"Detected {len(anomalies)} anomalies in {len(transaction_data)} transactions.",
                "raw_data": {
                    "anomaly_scores": anomaly_scores.tolist(),
                    "total_transactions": len(transaction_data),
                    "anomaly_rate": len(anomalies) / len(transaction_data) if transaction_data else 0
                },
                # Backward compatibility
                "anomalies": anomalies,
                "is_anomalous": len(anomalies) > 0
            }
            
        except Exception as e:
            logger.error(f"Error in anomaly detection: {str(e)}")
            raise Exception(f"Anomaly detection failed: {str(e)}")
    
    async def _prepare_features(self, transaction_data: List[Dict[str, Any]], blockchain_type: str) -> np.ndarray:
        """Prepare feature matrix for anomaly detection"""
        try:
            features = []
            
            for tx in transaction_data:
                feature_vector = []
                
                # Extract numerical features
                feature_vector.append(float(tx.get("value", 0)))
                feature_vector.append(float(tx.get("gas_used", 0)))
                feature_vector.append(float(tx.get("gas_price", 0)))
                feature_vector.append(float(tx.get("timestamp", 0)))
                
                # Add blockchain-specific features
                if blockchain_type.lower() == "ethereum":
                    feature_vector.append(float(tx.get("gas_limit", 0)))
                    feature_vector.append(1 if tx.get("is_contract_creation", False) else 0)
                elif blockchain_type.lower() == "bitcoin":
                    feature_vector.append(float(tx.get("input_count", 0)))
                    feature_vector.append(float(tx.get("output_count", 0)))
                
                # Add time-based features
                timestamp = tx.get("timestamp", 0)
                if timestamp > 0:
                    # Hour of day (0-23)
                    feature_vector.append((timestamp // 3600) % 24)
                    # Day of week (0-6)
                    feature_vector.append((timestamp // 86400) % 7)
                else:
                    feature_vector.extend([0, 0])
                
                features.append(feature_vector)
            
            return np.array(features)
            
        except Exception as e:
            logger.error(f"Error preparing features: {str(e)}")
            raise Exception(f"Feature preparation failed: {str(e)}")
    
    async def _train_model(self, features: np.ndarray):
        """Train the IsolationForest model"""
        try:
            # Scale features
            features_scaled = self.scaler.fit_transform(features)
            
            # Train the model
            self.isolation_forest.fit(features_scaled)
            self.is_trained = True
            
            logger.info("IsolationForest model trained successfully")
            
        except Exception as e:
            logger.error(f"Error training model: {str(e)}")
            raise Exception(f"Model training failed: {str(e)}")
    
    def _calculate_severity(self, anomaly_score: float) -> str:
        """Calculate severity level based on anomaly score"""
        if anomaly_score < -0.5:
            return "high"
        elif anomaly_score < -0.2:
            return "medium"
        else:
            return "low"
    
    def _generate_anomaly_description(self, transaction: Dict[str, Any], score: float) -> str:
        """Generate human-readable description of the anomaly"""
        descriptions = []
        
        value = float(transaction.get("value", 0))
        if value > 1000000:  # High value transaction
            descriptions.append("Unusually high transaction value")
        
        gas_used = float(transaction.get("gas_used", 0))
        gas_price = float(transaction.get("gas_price", 0))
        if gas_used > 1000000:  # High gas usage
            descriptions.append("Excessive gas consumption")
        
        if gas_price > 100:  # High gas price
            descriptions.append("Unusually high gas price")
        
        if not descriptions:
            descriptions.append("Transaction pattern deviates from normal behavior")
        
        return "; ".join(descriptions)
