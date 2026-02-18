"""
Scripting Pro - Escáner IDOR
Detección de vulnerabilidades IDOR (Insecure Direct Object References)
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
from typing import List, Dict
import re

from nucleo.escaner import BaseScanner, Finding


class IDORScanner(BaseScanner):
    """
    Escáner de vulnerabilidades IDOR
    Detecta: Acceso no autorizado a objetos, IDs predecibles, falta de autorización
    """
    
    def __init__(self, config: Dict = None):
        """Initialize IDOR Scanner"""
        super().__init__(config)
        self.test_range = config.get('escaners', {}).get('idor', {}).get('rango_ids', 100)
    
    def scan_target(self, target: str) -> List[Finding]:
        """
        Scan target URL for IDOR vulnerabilities
        
        Args:
            target: Target URL with ID parameters
            
        Returns:
            List of IDOR findings
        """
        findings = []
        
        # Parse URL
        parsed_url = urlparse(target)
        params = parse_qs(parsed_url.query)
        
        if not params:
            self.logger.debug(f"No hay parámetros en {target}")
            return findings
        
        self.logger.debug(f"Probando IDOR en {target}")
        
        # Find potential ID parameters
        id_params = self._find_id_parameters(params)
        
        if not id_params:
            self.logger.debug("No se encontraron parámetros de ID")
            return findings
        
        # Test each ID parameter
        for param_name, original_value in id_params.items():
            # Test numeric IDs
            if original_value.isdigit():
                finding = self._test_numeric_idor(target, param_name, int(original_value))
                if finding:
                    findings.append(finding)
            
            # Test sequential patterns
            finding = self._test_sequential_access(target, param_name, original_value)
            if finding:
                findings.append(finding)
        
        return findings
    
    def _find_id_parameters(self, params: Dict) -> Dict[str, str]:
        """
        Find parameters that likely contain IDs
        
        Args:
            params: Query parameters
            
        Returns:
            Dictionary of ID parameters
        """
        id_params = {}
        id_keywords = ['id', 'user', 'account', 'profile', 'doc', 'file', 'order', 'invoice', 'uid']
        
        for param_name, values in params.items():
            param_lower = param_name.lower()
            value = values[0] if values else ''
            
            # Check if parameter name suggests it's an ID
            for keyword in id_keywords:
                if keyword in param_lower:
                    id_params[param_name] = value
                    break
            
            # Check if value looks like an ID (numeric or UUID pattern)
            if value.isdigit() or self._is_uuid(value):
                id_params[param_name] = value
        
        return id_params
    
    def _is_uuid(self, value: str) -> bool:
        """Check if value matches UUID pattern"""
        uuid_pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
        return bool(re.match(uuid_pattern, value, re.IGNORECASE))
    
    def _test_numeric_idor(self, url: str, param_name: str, original_id: int) -> Finding:
        """
        Test for IDOR with numeric IDs
        
        Args:
            url: Target URL
            param_name: Parameter with ID
            original_id: Original ID value
            
        Returns:
            Finding if vulnerable, None otherwise
        """
        try:
            # Get baseline response with original ID
            baseline_response = self.http_client.get(url)
            baseline_status = baseline_response.status_code
            baseline_length = len(baseline_response.text)
            
            # Test with different IDs
            test_ids = []
            
            # Try IDs around the original
            for offset in [-2, -1, 1, 2]:
                test_id = original_id + offset
                if test_id > 0:
                    test_ids.append(test_id)
            
            # Try common IDs
            test_ids.extend([1, 2, 100, 1000])
            
            accessible_ids = []
            
            for test_id in test_ids[:10]:  # Limit to 10 tests
                test_url = self._modify_id_parameter(url, param_name, str(test_id))
                test_response = self.http_client.get(test_url)
                
                # If we get successful response (200) with different content
                if test_response.status_code == 200:
                    test_length = len(test_response.text)
                    
                    # If response is similar length but different, likely IDOR
                    if abs(test_length - baseline_length) > 50 and test_length > 100:
                        accessible_ids.append(test_id)
            
            # If we can access multiple different IDs, likely IDOR
            if len(accessible_ids) >= 2:
                finding = Finding(
                    vuln_type="IDOR (Insecure Direct Object Reference)",
                    url=url,
                    severity="high"
                )
                finding.parameters = {param_name: str(original_id)}
                finding.payload = f"IDs accesibles: {accessible_ids}"
                finding.evidence = f"Se pudo acceder a {len(accessible_ids)} objetos diferentes sin autorización"
                finding.description = f"IDOR en parámetro '{param_name}' - IDs predecibles y accesibles"
                finding.remediation = "Implementar control de acceso basado en sesión. Verificar que el usuario tiene permiso para acceder al objeto solicitado."
                finding.cvss_score = 7.5
                
                return finding
                
        except Exception as e:
            self.logger.debug(f"Error probando IDOR numérico: {str(e)}")
        
        return None
    
    def _test_sequential_access(self, url: str, param_name: str, original_value: str) -> Finding:
        """
        Test for sequential access patterns
        
        Args:
            url: Target URL
            param_name: Parameter name
            original_value: Original parameter value
            
        Returns:
            Finding if vulnerable, None otherwise
        """
        try:
            # Get baseline
            baseline_response = self.http_client.get(url)
            
            # Try modifying the value slightly
            test_values = []
            
            # If alphanumeric, try incrementing
            if original_value.isalnum():
                # Try changing last character
                if len(original_value) > 1:
                    test_values.append(original_value[:-1] + 'a')
                    test_values.append(original_value[:-1] + 'b')
                    if original_value[-1].isdigit():
                        last_digit = int(original_value[-1])
                        test_values.append(original_value[:-1] + str((last_digit + 1) % 10))
            
            # Try common patterns
            test_values.extend(['admin', 'test', 'user1', 'user2'])
            
            for test_value in test_values[:5]:  # Limit tests
                test_url = self._modify_id_parameter(url, param_name, test_value)
                test_response = self.http_client.get(test_url)
                
                # If we get different valid response
                if test_response.status_code == 200 and len(test_response.text) > 100:
                    # Check if content is meaningfully different
                    if test_response.text != baseline_response.text:
                        finding = Finding(
                            vuln_type="IDOR (Predictable References)",
                            url=test_url,
                            severity="medium"
                        )
                        finding.parameters = {param_name: test_value}
                        finding.payload = f"Valor modificado: {test_value}"
                        finding.evidence = "Se pudo acceder a objeto diferente modificando el ID"
                        finding.description = f"IDOR con referencias predecibles en '{param_name}'"
                        finding.remediation = "Usar referencias indirectas (mapeo session-to-object) y validar autorización"
                        finding.cvss_score = 6.5
                        
                        return finding
                        
        except Exception as e:
            self.logger.debug(f"Error probando acceso secuencial: {str(e)}")
        
        return None
    
    def _modify_id_parameter(self, url: str, param_name: str, new_value: str) -> str:
        """
        Modify ID parameter in URL
        
        Args:
            url: Original URL
            param_name: Parameter to modify
            new_value: New value
            
        Returns:
            Modified URL
        """
        parsed_url = urlparse(url)
        params = parse_qs(parsed_url.query)
        params[param_name] = [new_value]
        
        new_query = urlencode(params, doseq=True)
        return urlunparse((
            parsed_url.scheme,
            parsed_url.netloc,
            parsed_url.path,
            parsed_url.params,
            new_query,
            parsed_url.fragment
        ))


if __name__ == "__main__":
    # Test
    scanner = IDORScanner({'verbose': True})
    findings = scanner.scan_target("https://example.com/profile?user_id=123")
    print(f"Encontradas {len(findings)} vulnerabilidades IDOR")
