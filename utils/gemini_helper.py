"""
Gemini Helper Utility
Unified Gemini call with robust parsing, retries, and token control.
"""

import json
import logging
import re
import asyncio
from typing import Dict, Any, Optional
import google.generativeai as genai

logger = logging.getLogger(__name__)

async def call_gemini_with_robust_parsing(
    model,
    prompt: str,
    context: str = "analysis",
    api_key: Optional[str] = None,
    expect_json: bool = True,
    max_output_tokens: Optional[int] = None  # ✅ FIXED: Added parameter
) -> Any:
    """
    Unified Gemini call with robust JSON parsing, timeout enforcement, and fallback.
    
    Args:
        model: Gemini model instance
        prompt: The prompt to send
        context: Context for logging
        api_key: API key for fallback instantiation
        expect_json: If True, parses output as JSON.
        max_output_tokens: Hard limit for output tokens (crucial for cost control)
    """
    try:
        logger.info(f"{context}: Sending prompt (len: {len(prompt)})")
        
        # Configure generation config if max_tokens is set
        gen_config = None
        if max_output_tokens:
            gen_config = genai.types.GenerationConfig(max_output_tokens=max_output_tokens)

        # Async call with retry logic
        max_retries = 5
        base_delay = 2
        
        response = None
        
        for attempt in range(max_retries):
            try:
                # ✅ FIXED: Pass generation_config to control token usage
                response = await model.generate_content_async(
                    prompt,
                    generation_config=gen_config,
                    request_options={'timeout': 120}
                )
                break # Success
            except Exception as e:
                is_last_attempt = attempt == max_retries - 1
                error_str = str(e).lower()
                
                # Check for recoverable errors
                if "429" in error_str or "resource exhausted" in error_str:
                    if is_last_attempt: raise e
                    delay = (base_delay * (2 ** attempt)) + (asyncio.get_event_loop().time() % 1)
                    logger.warning(f"{context}: Rate limit (429). Retrying in {delay:.2f}s")
                    await asyncio.sleep(delay)
                    continue
                elif "503" in error_str or "deadline" in error_str:
                    if is_last_attempt: raise e
                    delay = base_delay * (2 ** attempt)
                    await asyncio.sleep(delay)
                    continue
                else:
                    # Non-retriable error (like 400 Bad Request or 404)
                    raise e

        # Log raw output
        raw_text = response.text
        logger.info(f"{context}: Response received ({len(raw_text)} chars)")
        
        # Extract Token Usage
        usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
        if hasattr(response, 'usage_metadata'):
            usage = {
                "prompt_tokens": response.usage_metadata.prompt_token_count,
                "completion_tokens": response.usage_metadata.candidates_token_count,
                "total_tokens": response.usage_metadata.total_token_count
            }
        
        if not expect_json:
            return raw_text, usage
        
        # Extract JSON
        parsed = extract_json_from_text(raw_text)
        if parsed:
            return parsed, usage
        else:
            logger.warning(f"{context}: JSON parsing failed")
            return create_fallback_response(context, "JSON parsing failed"), usage
            
    except Exception as e:
        logger.error(f"{context}: Call failed: {str(e)}")
        # Provide a safe fallback so the audit doesn't crash
        empty_usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
        if expect_json:
            return create_fallback_response(context, str(e)), empty_usage
        return f"Error: {str(e)}", empty_usage

def extract_json_from_text(text: str) -> Optional[Dict[str, Any]]:
    """Extract JSON from Gemini response text"""
    cleaned = text.replace("```json", "").replace("```", "").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Regex fallback
        json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
        matches = re.findall(json_pattern, cleaned, re.DOTALL)
        if matches:
            try:
                return json.loads(matches[0])
            except:
                pass
    return None

def create_fallback_response(context: str, error: str) -> Dict[str, Any]:
    """Create structured fallback response"""
    return {
        "patterns": [],
        "risk_level": "UNKNOWN",
        "compliance_status": "UNKNOWN",
        "confidence_score": 0.0,
        "recommendations": ["Manual review required."],
        "explanation": f"Automated analysis failed: {error}",
        "error": error
    }