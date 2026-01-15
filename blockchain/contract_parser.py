import re
import os
import logging

logger = logging.getLogger(__name__)

class ContractParser:
    def __init__(self, file_path):
        self.file_path = file_path
        self.code = self._read_file()
        # Create a cleaned version for analysis (no comments/strings)
        self.clean_code = self._remove_comments_and_strings(self.code) if self.code else ""
    
    def _read_file(self):
        """Reads file safely with error handling."""
        if not os.path.exists(self.file_path):
            logger.error(f"File not found: {self.file_path}")
            return None
            
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error reading file {self.file_path}: {e}")
            return None

    def get_contract_summary(self):
        """Returns summary with names and detected risks."""
        if not self.code:
            return {'error': 'File could not be read'}

        contract_names = self._extract_contract_names()
        risky_opcodes = self._scan_risky_opcodes()
        
        return {
            'contract_names': contract_names, # Now returns a list
            'main_contract': contract_names[0] if contract_names else None,
            'risky_opcodes': risky_opcodes
        }

    def _extract_contract_names(self):
        """Extracts ALL contract names defined in the file."""
        # Finds 'contract Name', 'interface Name', 'library Name'
        matches = re.findall(r'(?:contract|interface|library)\s+(\w+)', self.clean_code)
        return matches

    def _scan_risky_opcodes(self):
        """Scans for risky patterns in CLEANED code (ignoring comments)."""
        risky = []
        # Added 'assembly' as it's a common hiding spot for risks
        patterns = ['delegatecall', 'selfdestruct', 'tx.origin', 'assembly']
        
        for op in patterns:
            # Use word boundaries to avoid matching "undelegatecall" etc.
            if re.search(r'\b' + re.escape(op) + r'\b', self.clean_code):
                risky.append(op)
        return risky

    def _remove_comments_and_strings(self, text):
        """
        Removes C-style comments (// and /* */) and string literals 
        to prevent false positives in static analysis.
        """
        pattern = r"""
            # Match string literals (double or single quote)
            (
                "[^"\\]*(?:\\.[^"\\]*)*"  |  
                '[^'\\]*(?:\\.[^'\\]*)*'
            )
            |
            # Match C-style block comments
            (
                /\*.*?\*/
            )
            |
            # Match C-style single-line comments
            (
                //.*?$
            )
        """
        # Compile regex with VERBOSE flag to handle formatting/comments in regex
        regex = re.compile(pattern, re.VERBOSE | re.MULTILINE | re.DOTALL)

        def _replacer(match):
            # If the 1st group (string) matched, return it (keep strings? No, usually ignore for opcode checks)
            # Actually, for opcode checks, we usually want to ignore strings too so we don't flag print statements.
            # So we return empty string for ALL matches.
            return ""

        return regex.sub(_replacer, text)