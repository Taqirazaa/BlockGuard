import logging
import subprocess
import tempfile
import os
import json
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)

class SlitherAnalyzer:
    """
    Wrapper for Slither static analyzer to detect vulnerabilities in Solidity contracts.
    """

    @staticmethod
    def analyze_contract(file_path: str) -> Dict[str, Any]:
        """
        Runs Slither on a Solidity file and returns the analysis results.

        Args:
            file_path: Absolute path to the Solidity contract file.

        Returns:
            Dict containing:
                - success: bool
                - vulnerabilities: List[Dict]
                - summary: str
                - raw_results: Dict (optional, if verbose needed)
        """
        if not os.path.exists(file_path):
            return {
                "success": False,
                "error": f"File not found: {file_path}",
                "vulnerabilities": []
            }

        try:
            if not os.path.exists(file_path):
                 logger.error(f"File not found just before execution: {file_path}")

            # Run Slither with JSON output
            # We use --json - to output to stdout
            command = ["slither", file_path, "--json", "-"]
            
            # On Windows, using shell=True is often necessary for command-line tools that are shims (like slither)
            use_shell = os.name == 'nt'
            if use_shell:
                # When using shell=True on Windows, passing a list can be problematic. Join it.
                # Also normalize path separators to forward slashes to avoid escape issues in cmd
                safe_path = file_path.replace(os.sep, '/')
                command = f'slither "{safe_path}" --json -'
            
            logger.info(f"Running Slither command: {command}")
            
            result = subprocess.run(
                command, 
                capture_output=True, 
                text=True, 
                encoding='utf-8',
                errors='replace', # Prevent UnicodeDecodeError
                check=False, # Slither often returns non-zero exit code if issues found
                shell=use_shell
            )

            stdout = result.stdout
            stderr = result.stderr
            
            # Debug logging
            if result.returncode != 0:
                 logger.warning(f"Slither return code: {result.returncode}")
                 logger.warning(f"Slither stdout length: {len(stdout) if stdout else 0}")
                 logger.warning(f"Slither stderr length: {len(stderr) if stderr else 0}")

            if not stdout.strip():
                # Sometimes slither fails and writes to stderr
                if stderr:
                    logger.warning(f"Slither produced no stdout. Stderr: {stderr}")
                    # Common error: missing solc or version mismatch
                    if "solc" in stderr and ("not found" in stderr or "Error" in stderr):
                         return {
                            "success": False,
                            "error": f"Solidity compiler issue. Check logs. Stderr: {stderr[:200]}...",
                            "vulnerabilities": []
                        }

                return {
                    "success": False,
                    "error": f"Slither returned empty output. Stderr: {stderr[:500] if stderr else 'None'}",
                    "log": stderr,
                    "vulnerabilities": []
                }

            try:
                data = json.loads(stdout)
            except json.JSONDecodeError:
                # Fallback: sometimes slither prints logs before the json
                # Try to find the JSON part
                try:
                    lines = stdout.splitlines()
                    json_start = -1
                    for i, line in enumerate(lines):
                        if line.startswith("{"):
                            json_start = i
                            break
                    if json_start != -1:
                        json_str = "\n".join(lines[json_start:])
                        data = json.loads(json_str)
                    else:
                        raise ValueError("No JSON found")
                except Exception as e:
                    return {
                        "success": False,
                        "error": f"Failed to parse Slither JSON: {str(e)} - Output fragment: {stdout[:200]}",
                        "vulnerabilities": []
                    }

            findings = []
            if "results" in data and "detectors" in data["results"]:
                for detector in data["results"]["detectors"]:
                    finding = {
                        "check": detector.get("check", "unknown"),
                        "impact": detector.get("impact", "unknown"),
                        "confidence": detector.get("confidence", "unknown"),
                        "description": detector.get("description", "No description"),
                        "first_markdown_element": detector.get("first_markdown_element", "")
                    }
                    findings.append(finding)

            return {
                "success": True,
                "vulnerabilities": findings,
                "count": len(findings),
                "summary": f"Slither found {len(findings)} issues."
            }

        except Exception as e:
            logger.error(f"Slither analysis execution failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "vulnerabilities": []
            }

    @staticmethod
    def analyze_code(code: str) -> Dict[str, Any]:
        """
        Analyzes raw Solidity code by writing it to a temporary file first.
        """
        # Create temp file in current directory to avoid potential path/permission issues with system temp
        with tempfile.NamedTemporaryFile(mode='w', suffix='.sol', delete=False, encoding='utf-8', dir=os.getcwd()) as tmp:
            tmp.write(code)
            tmp_path = tmp.name
        
        try:
            return SlitherAnalyzer.analyze_contract(tmp_path)
        finally:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except:
                    pass
