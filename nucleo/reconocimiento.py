"""
Scripting Pro - Motor de Reconocimiento
Sistema completo para descubrimiento de superficie de ataque
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests
import dns.resolver
import json
import re
import concurrent.futures
from typing import List, Dict, Set, Optional
from urllib.parse import urlparse
import time

from nucleo.utilidades import Logger, Deduplicator, URLParser, FileManager
from nucleo.cliente_http import SmartHTTPClient


class SubdomainEnumerator:
    """
    Enumerador de subdominios usando múltiples fuentes
    """
    
    def __init__(self, domain: str, config: Dict = None):
        """
        Initialize subdomain enumerator
        
        Args:
            domain: Target domain
            config: Configuration dictionary
        """
        self.domain = domain
        self.config = config or {}
        self.logger = Logger(verbose=self.config.get('verbose', False))
        self.subdomains = set()
        self.dedup = Deduplicator()
    
    def enumerate_all(self, sources: List[str] = None) -> Set[str]:
        """
        Enumerate subdomains from all sources
        
        Args:
            sources: List of sources to use (default: all)
            
        Returns:
            Set of discovered subdomains
        """
        if sources is None:
            sources = ['crtsh', 'wayback', 'threatcrowd', 'hackertarget']
        
        self.logger.info(f"Enumerando subdominios de {self.domain}")
        
        for source in sources:
            try:
                self.logger.debug(f"Consultando fuente: {source}")
                
                if source == 'crtsh':
                    results = self._enum_crtsh()
                elif source == 'wayback':
                    results = self._enum_wayback()
                elif source == 'threatcrowd':
                    results = self._enum_threatcrowd()
                elif source == 'hackertarget':
                    results = self._enum_hackertarget()
                else:
                    continue
                
                # Add to main set (deduplication)
                for subdomain in results:
                    if not self.dedup.is_duplicate(subdomain):
                        self.subdomains.add(subdomain)
                
                self.logger.success(f"[{source}] Encontrados {len(results)} subdominios")
                
            except Exception as e:
                self.logger.error(f"Error en fuente {source}: {str(e)}")
        
        self.logger.success(f"Total: {len(self.subdomains)} subdominios únicos")
        return self.subdomains
    
    def _enum_crtsh(self) -> Set[str]:
        """Enumerate subdomains from crt.sh (Certificate Transparency)"""
        subdomains = set()
        url = f"https://crt.sh/?q=%.{self.domain}&output=json"
        
        try:
            response = requests.get(url, timeout=30)
            if response.status_code == 200:
                data = response.json()
                for entry in data:
                    name_value = entry.get('name_value', '')
                    # Parse multiple domains (some entries have multiple)
                    for subdomain in name_value.split('\n'):
                        subdomain = subdomain.strip().lower()
                        if subdomain and subdomain.endswith(self.domain):
                            # Remove wildcard asterisks
                            subdomain = subdomain.replace('*.', '')
                            subdomains.add(subdomain)
        except Exception as e:
            self.logger.debug(f"crt.sh error: {str(e)}")
        
        return subdomains
    
    def _enum_wayback(self) -> Set[str]:
        """Enumerate subdomains from Wayback Machine"""
        subdomains = set()
        url = f"http://web.archive.org/cdx/search/cdx?url=*.{self.domain}/*&output=json&fl=original&collapse=urlkey"
        
        try:
            response = requests.get(url, timeout=30)
            if response.status_code == 200:
                data = response.json()
                for entry in data[1:]:  # Skip header
                    if entry:
                        url_str = entry[0]
                        domain = URLParser.extract_domain(url_str)
                        if domain and domain.endswith(self.domain):
                            subdomains.add(domain)
        except Exception as e:
            self.logger.debug(f"Wayback error: {str(e)}")
        
        return subdomains
    
    def _enum_threatcrowd(self) -> Set[str]:
        """Enumerate subdomains from ThreatCrowd"""
        subdomains = set()
        url = f"https://www.threatcrowd.org/searchApi/v2/domain/report/?domain={self.domain}"
        
        try:
            response = requests.get(url, timeout=30)
            if response.status_code == 200:
                data = response.json()
                for subdomain in data.get('subdomains', []):
                    subdomains.add(subdomain.lower())
        except Exception as e:
            self.logger.debug(f"ThreatCrowd error: {str(e)}")
        
        return subdomains
    
    def _enum_hackertarget(self) -> Set[str]:
        """Enumerate subdomains from HackerTarget"""
        subdomains = set()
        url = f"https://api.hackertarget.com/hostsearch/?q={self.domain}"
        
        try:
            response = requests.get(url, timeout=30)
            if response.status_code == 200:
                lines = response.text.split('\n')
                for line in lines:
                    if ',' in line:
                        subdomain = line.split(',')[0].strip().lower()
                        if subdomain and subdomain.endswith(self.domain):
                            subdomains.add(subdomain)
        except Exception as e:
            self.logger.debug(f"HackerTarget error: {str(e)}")
        
        return subdomains


class PortScanner:
    """
    Escáner de puertos usando Nmap
    """
    
    def __init__(self, config: Dict = None):
        """
        Initialize port scanner
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.logger = Logger(verbose=self.config.get('verbose', False))
    
    def scan(self, target: str, ports: str = None, fast: bool = False) -> Dict:
        """
        Scan ports on target
        
        Args:
            target: IP or domain to scan
            ports: Port specification (e.g., "80,443" or "1-1000")
            fast: Use fast scan mode (common ports only)
            
        Returns:
            Dictionary with scan results
        """
        try:
            import nmap
            nm = nmap.PortScanner()
            
            # Definir puertos a escanear
            if ports:
                port_spec = ports
            elif fast:
                # Puertos más comunes
                port_spec = "21,22,23,25,53,80,110,111,135,139,143,443,445,993,995,1723,3306,3389,5900,8080,8443"
            else:
                # Top 1000 ports
                port_spec = "-"
            
            self.logger.info(f"Escaneando puertos en {target}")
            
            # Ejecutar scan (-T4 para velocidad, -F para fast scan de top 100)
            arguments = '-sV -T4' if not fast else '-F -T4'
            nm.scan(hosts=target, ports=port_spec if ports else None, arguments=arguments)
            
            results = {
                'target': target,
                'open_ports': [],
                'services': {}
            }
            
            # Procesar resultados
            for host in nm.all_hosts():
                for proto in nm[host].all_protocols():
                    ports_list = nm[host][proto].keys()
                    for port in ports_list:
                        port_info = nm[host][proto][port]
                        if port_info['state'] == 'open':
                            results['open_ports'].append(port)
                            results['services'][port] = {
                                'name': port_info.get('name', 'unknown'),
                                'product': port_info.get('product', ''),
                                'version': port_info.get('version', ''),
                                'extrainfo': port_info.get('extrainfo', '')
                            }
            
            self.logger.success(f"Encontrados {len(results['open_ports'])} puertos abiertos")
            return results
            
        except ImportError:
            self.logger.error("python-nmap no está instalado. Instala con: pip install python-nmap")
            return {'target': target, 'open_ports': [], 'services': {}, 'error': 'nmap not installed'}
        except Exception as e:
            self.logger.error(f"Error en escaneo: {str(e)}")
            return {'target': target, 'open_ports': [], 'services': {}, 'error': str(e)}


class TechnologyDetector:
    """
    Detector de tecnologías web (stack tecnológico)
    """
    
    def __init__(self, config: Dict = None):
        """
        Initialize technology detector
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.logger = Logger(verbose=self.config.get('verbose', False))
        self.http_client = SmartHTTPClient(config)
    
    def detect(self, url: str) -> Dict:
        """
        Detect technologies used by website
        
        Args:
            url: Target URL
            
        Returns:
            Dictionary with detected technologies
        """
        technologies = {
            'server': None,
            'frameworks': [],
            'cms': [],
            'languages': [],
            'javascript_libs': [],
            'cdn': [],
            'analytics': []
        }
        
        try:
            response = self.http_client.get(url)
            headers = response.headers
            html = response.text
            
            # Detect from headers
            if 'Server' in headers:
                technologies['server'] = headers['Server']
            
            if 'X-Powered-By' in headers:
                technologies['frameworks'].append(headers['X-Powered-By'])
            
            # Detect CMS
            cms_patterns = {
                'WordPress': [r'/wp-content/', r'/wp-includes/', r'<meta name="generator" content="WordPress'],
                'Drupal': [r'/sites/default/', r'Drupal.settings'],
                'Joomla': [r'/components/com_', r'/templates/'],
                'Magento': [r'/skin/frontend/', r'Mage.Cookies']
            }
            
            for cms, patterns in cms_patterns.items():
                for pattern in patterns:
                    if re.search(pattern, html, re.IGNORECASE):
                        technologies['cms'].append(cms)
                        break
            
            # Detect JavaScript libraries
            js_libs = {
                'jQuery': r'jquery[.-](\d+\.?\d*\.?\d*)',
                'React': r'react[.-](\d+\.?\d*\.?\d*)',
                'Angular': r'angular[.-](\d+\.?\d*\.?\d*)',
                'Vue.js': r'vue[.-](\d+\.?\d*\.?\d*)',
                'Bootstrap': r'bootstrap[.-](\d+\.?\d*\.?\d*)'
            }
            
            for lib, pattern in js_libs.items():
                if re.search(pattern, html, re.IGNORECASE):
                    technologies['javascript_libs'].append(lib)
            
            # Detect CDN
            cdn_patterns = {
                'Cloudflare': r'cloudflare',
                'Akamai': r'akamai',
                'Fastly': r'fastly'
            }
            
            for cdn, pattern in cdn_patterns.items():
                if re.search(pattern, str(headers), re.IGNORECASE):
                    technologies['cdn'].append(cdn)
            
            # Detect Analytics
            if 'google-analytics' in html.lower() or 'ga.js' in html.lower():
                technologies['analytics'].append('Google Analytics')
            
            self.logger.success(f"Tecnologías detectadas en {url}")
            return technologies
            
        except Exception as e:
            self.logger.error(f"Error detectando tecnologías: {str(e)}")
            return technologies


class ReconEngine:
    """
    Motor principal de reconocimiento que orquesta todos los módulos
    """
    
    def __init__(self, domain: str, config: Dict = None):
        """
        Initialize reconnaissance engine
        
        Args:
            domain: Target domain
            config: Configuration dictionary
        """
        self.domain = domain
        self.config = config or {}
        self.logger = Logger(verbose=self.config.get('verbose', False))
        
        self.subdomains = set()
        self.live_hosts = []
        self.port_scan_results = {}
        self.technologies = {}
    
    def run_full_recon(self, deep: bool = False) -> Dict:
        """
        Run full reconnaissance workflow
        
        Args:
            deep: Enable deep scanning (slower but more thorough)
            
        Returns:
            Dictionary with all reconnaissance results
        """
        self.logger.info(f"Iniciando reconocimiento completo de {self.domain}")
        
        # Step 1: Subdomain Enumeration
        self.logger.info("[1/4] Enumeración de subdominios...")
        enum = SubdomainEnumerator(self.domain, self.config)
        self.subdomains = enum.enumerate_all()
        
        # Step 2: Check live hosts
        self.logger.info("[2/4] Verificando hosts activos...")
        self.live_hosts = self._check_live_hosts(list(self.subdomains))
        
        # Step 3: Port scanning (only on live hosts)
        if deep:
            self.logger.info("[3/4] Escaneando puertos...")
            scanner = PortScanner(self.config)
            for host in self.live_hosts[:5]:  # Limit to first 5 to avoid taking too long
                scan_result = scanner.scan(host, fast=not deep)
                self.port_scan_results[host] = scan_result
        
        # Step 4: Technology detection
        self.logger.info("[4/4] Detectando tecnologías...")
        detector = TechnologyDetector(self.config)
        for host in self.live_hosts[:10]:  # Limit to first 10
            url = f"https://{host}"
            try:
                tech = detector.detect(url)
                self.technologies[host] = tech
            except Exception:
                pass
        
        # Compile results
        results = {
            'domain': self.domain,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'subdomains': list(self.subdomains),
            'live_hosts': self.live_hosts,
            'port_scans': self.port_scan_results,
            'technologies': self.technologies,
            'stats': {
                'total_subdomains': len(self.subdomains),
                'live_hosts': len(self.live_hosts),
                'scanned_hosts': len(self.port_scan_results)
            }
        }
        
        self.logger.success("Reconocimiento completado")
        self.logger.info(f"Subdominios: {len(self.subdomains)} | Live: {len(self.live_hosts)}")
        
        return results
    
    def _check_live_hosts(self, hosts: List[str], max_workers: int = 10) -> List[str]:
        """
        Check which hosts are live (responding)
        
        Args:
            hosts: List of hostnames to check
            max_workers: Number of concurrent threads
            
        Returns:
            List of live hosts
        """
        live = []
        http_client = SmartHTTPClient(self.config)
        
        def check_host(host):
            for protocol in ['https', 'http']:
                url = f"{protocol}://{host}"
                if http_client.is_accessible(url):
                    return host
            return None
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            results = executor.map(check_host, hosts)
            for result in results:
                if result:
                    live.append(result)
        
        return live
    
    def save_results(self, output_file: str):
        """Save results to JSON file"""
        results = {
            'domain': self.domain,
            'subdomains': list(self.subdomains),
            'live_hosts': self.live_hosts,
            'port_scans': self.port_scan_results,
            'technologies': self.technologies
        }
        
        FileManager.save_json(output_file, results)
        self.logger.success(f"Resultados guardados en {output_file}")


if __name__ == "__main__":
    # Test
    engine = ReconEngine("example.com")
    results = engine.run_full_recon()
    print(json.dumps(results, indent=2))
