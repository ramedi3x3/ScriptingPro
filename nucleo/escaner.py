"""
Scripting Pro - Base Scanner Framework
Clase base para todos los escaners de vulnerabilidades
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import concurrent.futures
from typing import List, Dict, Optional
from abc import ABC, abstractmethod
import time

from nucleo.utilidades import Logger, FileManager, Deduplicator
from nucleo.cliente_http import SmartHTTPClient, RateLimiter


class Finding:
    """
    Clase para representar un hallazgo de vulnerabilidad
    """
    
    def __init__(self, vuln_type: str, url: str, severity: str = "medium"):
        """
        Initialize finding
        
        Args:
            vuln_type: Type of vulnerability (XSS, SQLi, IDOR, etc.)
            url: Vulnerable URL
            severity: Severity level (critical, high, medium, low, info)
        """
        self.vuln_type = vuln_type
        self.url = url
        self.severity = severity
        self.parameters = {}
        self.payload = ""
        self.evidence = ""
        self.description = ""
        self.remediation = ""
        self.cvss_score = 0.0
        self.timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
    
    def to_dict(self) -> Dict:
        """Convert finding to dictionary"""
        return {
            'type': self.vuln_type,
            'url': self.url,
            'severity': self.severity,
            'parameters': self.parameters,
            'payload': self.payload,
            'evidence': self.evidence,
            'description': self.description,
            'remediation': self.remediation,
            'cvss_score': self.cvss_score,
            'timestamp': self.timestamp
        }


class BaseScanner(ABC):
    """
    Clase base abstracta para todos los escaners
    """
    
    def __init__(self, config: Dict = None):
        """
        Initialize base scanner
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.logger = Logger(verbose=self.config.get('verbose', False))
        self.http_client = SmartHTTPClient(config)
        self.rate_limiter = RateLimiter(
            requests_per_second=self.config.get('rate_limiting', {}).get('requests_por_segundo', 10)
        )
        self.dedup = Deduplicator()
        self.findings = []
        self.targets_scanned = 0
        self.vulnerabilities_found = 0
    
    @abstractmethod
    def scan_target(self, target: str) -> List[Finding]:
        """
        Scan a single target
        
        Args:
            target: URL or endpoint to scan
            
        Returns:
            List of findings
        """
        pass
    
    def scan_multiple(self, targets: List[str], max_workers: int = 5) -> List[Finding]:
        """
        Scan multiple targets concurrently
        
        Args:
            targets: List of URLs/endpoints to scan
            max_workers: Number of concurrent threads
            
        Returns:
            List of all findings
        """
        self.logger.info(f"Iniciando escaneo de {len(targets)} targets")
        
        all_findings = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_target = {executor.submit(self._scan_with_rate_limit, target): target for target in targets}
            
            for future in concurrent.futures.as_completed(future_to_target):
                target = future_to_target[future]
                try:
                    findings = future.result()
                    all_findings.extend(findings)
                    self.targets_scanned += 1
                    self.vulnerabilities_found += len(findings)
                    
                    if findings:
                        self.logger.success(f"[{target}] Encontrada(s) {len(findings)} vulnerabilidad(es)")
                    else:
                        self.logger.debug(f"[{target}] No se encontraron vulnerabilidades")
                        
                except Exception as e:
                    self.logger.error(f"Error escaneando {target}: {str(e)}")
        
        self.findings = all_findings
        self.logger.success(f"Escaneo completado: {self.vulnerabilities_found} vulnerabilidades en {self.targets_scanned} targets")
        
        return all_findings
    
    def _scan_with_rate_limit(self, target: str) -> List[Finding]:
        """Scan target with rate limiting"""
        self.rate_limiter.wait()
        return self.scan_target(target)
    
    def save_results(self, output_file: str):
        """
        Save findings to JSON file
        
        Args:
            output_file: Output file path
        """
        results = {
            'scanner': self.__class__.__name__,
            'targets_scanned': self.targets_scanned,
            'vulnerabilities_found': self.vulnerabilities_found,
            'findings': [f.to_dict() for f in self.findings]
        }
        
        FileManager.save_json(output_file, results)
        self.logger.success(f"Resultados guardados en {output_file}")
    
    def get_statistics(self) -> Dict:
        """Get scan statistics"""
        severity_counts = {
            'critical': 0,
            'high': 0,
            'medium': 0,
            'low': 0,
            'info': 0
        }
        
        for finding in self.findings:
            severity = finding.severity.lower()
            if severity in severity_counts:
                severity_counts[severity] += 1
        
        return {
            'total_findings': len(self.findings),
            'targets_scanned': self.targets_scanned,
            'severity_breakdown': severity_counts
        }


if __name__ == "__main__":
    # Test (abstract class can't be instantiated directly)
    logger = Logger()
    logger.success("Base Scanner Framework cargado correctamente")
