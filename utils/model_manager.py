"""
Model Manager for BlockGuard
Implements tiered model cascading with automatic retry and failover logic
"""

import os
import time
import logging
from typing import Optional, Dict, Any, Tuple
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Configure logging
logger = logging.getLogger(__name__)

# Model tier configuration
MODELS = {
    "lite": "gemini-2.5-flash-lite",      # User requested: Best option
    "standard": "gemini-2.5-flash-lite",  # User requested: Best option
    "smart": "gemini-2.5-flash-lite",     # Unified to best option
    "ultra": "gemini-1.5-flash-lite",     # Fallback standard (supported)
    "backup": "gemini-1.5-flash-lite"     # Reliable backup (supported)
}

# Global API key configuration
_api_key_configured = False

def _ensure_api_key():
    """Ensure Gemini API key is configured"""
    global _api_key_configured
    
    if not _api_key_configured:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY not found in environment. "
                "Please set it in your .env file."
            )
        
        genai.configure(api_key=api_key)
        _api_key_configured = True
        logger.info("✅ Gemini API configured successfully")


def get_model(tier: str) -> genai.GenerativeModel:
    """
    Get a GenerativeModel instance for the specified tier.
    
    Args:
        tier: Model tier ('lite', 'standard', 'smart', 'ultra', 'backup')
        
    Returns:
        Configured GenerativeModel instance
        
    Raises:
        ValueError: If tier is invalid
    """
    if tier not in MODELS:
        raise ValueError(
            f"Invalid tier '{tier}'. Must be one of: {list(MODELS.keys())}"
        )
    
    _ensure_api_key()
    
    model_name = MODELS[tier]
    logger.info(f"🎯 Assigned tier: {tier.upper()} → {model_name}")
    
    return genai.GenerativeModel(model_name)


import asyncio

async def safe_generate(
    model: genai.GenerativeModel,
    prompt: str,
    max_retries: int = 2,
    retry_delay: int = 5,
    raise_on_failure: bool = True,
    **generation_kwargs
) -> Tuple[str, Dict[str, Any]]:
    """
    Safely generate content with automatic retry and failover logic.
    
    Args:
        model: GenerativeModel instance
        prompt: Text prompt for generation
        max_retries: Maximum retry attempts (default: 2)
        retry_delay: Base delay in seconds between retries (default: 5)
        raise_on_failure: If False, return fallback text instead of raising (default: True)
        **generation_kwargs: Additional kwargs for generate_content()
        
    Returns:
        Tuple of (generated_text, metadata_dict)
    """
    attempt = 0
    last_error = None
    
    while attempt <= max_retries:
        try:
            logger.debug(f"🔄 Generation attempt {attempt + 1}/{max_retries + 1}")
            
            response = await model.generate_content_async(prompt, **generation_kwargs)
            
            # Extract metadata
            metadata = {
                "model": model.model_name,
                "attempt": attempt + 1,
                "token_usage": {
                    "prompt_tokens": getattr(response, 'prompt_token_count', 0) or 0,
                    "completion_tokens": getattr(response, 'candidates_token_count', 0) or 0,
                    "total_tokens": getattr(response, 'total_token_count', 0) or 0
                }
            }
            
            logger.info(
                f"✅ Generation successful on attempt {attempt + 1} "
                f"(model: {model.model_name}, tokens: {metadata['token_usage'].get('total_tokens', 'N/A')})"
            )
            
            return response.text, metadata
            
        except Exception as e:
            last_error = e
            error_type = type(e).__name__
            error_msg = str(e)
            
            # Check if it's a ResourceExhausted (429) error
            is_rate_limit = (
                "429" in error_msg or
                "ResourceExhausted" in error_type or
                "quota" in error_msg.lower() or
                "rate limit" in error_msg.lower()
            )
            
            if is_rate_limit:
                logger.warning(
                    f"⚠️  Rate limit hit on attempt {attempt + 1}: {error_msg}"
                )
                
                if attempt < max_retries:
                    wait_time = retry_delay * (2 ** attempt)  # Exponential backoff
                    logger.info(f"⏳ Waiting {wait_time}s before retry...")
                    await asyncio.sleep(wait_time)
                    attempt += 1
                    continue
                else:
                    logger.error(
                        f"❌ Max retries ({max_retries}) exceeded for rate limit. "
                        f"Attempting failover to backup tier..."
                    )
                    break
            else:
                # Non-rate-limit error - log and re-raise
                logger.error(
                    f"❌ Non-recoverable error on attempt {attempt + 1}: "
                    f"{error_type}: {error_msg}"
                )
                raise
    
    # If we get here, all retries failed - try backup tier
    logger.warning("🔄 Initiating failover to BACKUP tier...")
    
    try:
        backup_model = get_model("backup")
        logger.info(
            f"🚨 FAILOVER: Switching from {model.model_name} → {backup_model.model_name}"
        )
        
        response = await backup_model.generate_content_async(prompt, **generation_kwargs)
        
        metadata = {
            "model": backup_model.model_name,
            "failover": True,
            "original_model": model.model_name,
            "token_usage": {
                "prompt_tokens": getattr(response, 'prompt_token_count', 0) or 0,
                "completion_tokens": getattr(response, 'candidates_token_count', 0) or 0,
                "total_tokens": getattr(response, 'total_token_count', 0) or 0
            }
        }
        
        logger.info(
            f"✅ Backup tier generation successful "
            f"(tokens: {metadata['token_usage'].get('total_tokens', 'N/A')})"
        )
        
        return response.text, metadata
        
    except Exception as backup_error:
        error_msg = f"All generation attempts failed. Original: {last_error}. Backup: {backup_error}"
        logger.error(f"❌ CRITICAL: Backup tier also failed: {type(backup_error).__name__}: {str(backup_error)}")
        
        if not raise_on_failure:
             logger.warning("🛡️ Suppressing crash due to raise_on_failure=False. Returning fallback response.")
             return "Generation failed due to API limits or errors.", {
                 "model": "fallback",
                 "failover": True,
                 "error": error_msg,
                 "token_usage": {"total_tokens": 0}
             }
             
        raise Exception(error_msg)


def get_tier_info() -> Dict[str, str]:
    """
    Get information about all available tiers.
    
    Returns:
        Dictionary mapping tier names to model names
    """
    return MODELS.copy()


def create_model(tier: str = "standard") -> genai.GenerativeModel:
    """
    Convenience function to create a model with the specified tier.
    Alias for get_model().
    
    Args:
        tier: Model tier (default: 'standard')
        
    Returns:
        Configured GenerativeModel instance
    """
    return get_model(tier)


# --- JSON Parsing Utilities ---

import json
import re

def extract_json_from_text(text: str) -> Optional[Dict[str, Any]]:
    """Extract JSON from Gemini response text"""
    if not text:
        return None
        
    # Remove markdown code blocks
    cleaned = text.replace("```json", "").replace("```", "").strip()
    
    # Try direct parsing
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass
    
    # Try to find JSON object with regex
    json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
    matches = re.findall(json_pattern, cleaned, re.DOTALL)
    
    for match in matches:
        try:
            return json.loads(match)
        except json.JSONDecodeError:
            continue
    
    # Try to find list if object failed
    list_pattern = r'\[.*\]'
    matches = re.findall(list_pattern, cleaned, re.DOTALL)
    for match in matches:
        try:
            return json.loads(match)
        except json.JSONDecodeError:
            continue
            
    return None

def create_fallback_response(context: str, error: str) -> Dict[str, Any]:
    """Create structured fallback response"""
    return {
        "patterns": [],
        "risk_level": "UNKNOWN",
        "compliance_status": "UNKNOWN",
        "confidence_score": 0.0,
        "recommendations": [f"Analysis failed: {error}. Manual review required."],
        "explanation": f"Automated {context} could not be completed due to: {error}",
        "regulatory_implications": [],
        "error": error
    }

async def safe_generate_json(
    model: genai.GenerativeModel,
    prompt: str,
    context: str = "analysis",
    **generation_kwargs
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """
    Safely generate and parse JSON content.
    Wraps safe_generate with JSON extraction.
    
    Returns:
        Tuple of (parsed_json, metadata)
    """
    try:
        # Use raise_on_failure=False to prevent crashes on 429s (return fallback text instead)
        text, metadata = await safe_generate(
            model, 
            prompt, 
            raise_on_failure=False, 
            **generation_kwargs
        )
        
        # Check if we got a fallback error response
        if metadata.get("model") == "fallback":
             logger.warning(f"⚠️ Received fallback text for {context}: {text}")
             return create_fallback_response(context, metadata.get("error", "Unknown error")), metadata
        
        parsed = extract_json_from_text(text)
        if parsed:
            logger.info(f"✅ JSON parsed successfully for {context}")
            return parsed, metadata
        else:
            logger.warning(f"⚠️ Failed to parse JSON for {context}. Text length: {len(text)}")
            return create_fallback_response(context, "JSON parsing failed"), metadata
            
    except Exception as e:
        logger.error(f"❌ safe_generate_json failed for {context}: {str(e)}")
        # Construct error metadata
        metadata = {"error": str(e), "failed": True}
        return create_fallback_response(context, str(e)), metadata
