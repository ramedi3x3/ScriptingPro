"""
Scripting Pro - Cliente HTTP Inteligente
HTTP client con manejo de sesiones, WAF detection, y proxy support
"""

import requests
import random
import time
from typing import Dict, Optional, List
from urllib.parse import urlparse
import urllib3

# Desactivar warnings de SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class SmartHTTPClient:
    """
    Cliente HTTP avanzado con características para pentesting
    """
    
    def __init__(self, config: Dict = None):
        """
        Initialize HTTP client
        
        Args:
            config: Configuration dictionary with proxy, timeouts, user agents, etc.
        """
        self.config = config or {}
        self.session = requests.Session()
        self.user_agents = self._load_user_agents()
        self.waf_detected = False
        
        # Configure session
        self._setup_session()
    
    def _load_user_agents(self) -> List[str]:
        """Load user agents from config"""
        return self.config.get('user_agents', [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
        ])
    
    def _setup_session(self):
        """Setup session with default configuration"""
        # Set proxy if configured
        if self.config.get('proxy', {}).get('habilitado', False):
            proxy_http = self.config['proxy'].get('http')
            proxy_https = self.config['proxy'].get('https')
            self.session.proxies = {
                'http': proxy_http,
                'https': proxy_https
            }
        
        # Set timeout
        self.timeout = (
            self.config.get('timeouts', {}).get('conexion', 10),
            self.config.get('timeouts', {}).get('lectura', 30)
        )
        
        # Disable SSL verification if configured
        self.verify_ssl = self.config.get('proxy', {}).get('verificar_ssl', True)
    
    def _get_random_user_agent(self) -> str:
        """Get random user agent"""
        return random.choice(self.user_agents)
    
    def _prepare_headers(self, headers: Optional[Dict] = None) -> Dict:
        """Prepare request headers with random user agent"""
        default_headers = {
            'User-Agent': self._get_random_user_agent(),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        if headers:
            default_headers.update(headers)
        
        return default_headers
    
    def get(self, url: str, params: Optional[Dict] = None, 
            headers: Optional[Dict] = None, allow_redirects: bool = True) -> requests.Response:
        """
        Execute GET request
        
        Args:
            url: Target URL
            params: Query parameters
            headers: Custom headers
            allow_redirects: Follow redirects
            
        Returns:
            Response object
        """
        try:
            headers = self._prepare_headers(headers)
            response = self.session.get(
                url,
                params=params,
                headers=headers,
                timeout=self.timeout,
                verify=self.verify_ssl,
                allow_redirects=allow_redirects
            )
            
            # Check for WAF
            self._check_waf_response(response)
            
            return response
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Request failed: {str(e)}")
    
    def post(self, url: str, data: Optional[Dict] = None, 
             json_data: Optional[Dict] = None, headers: Optional[Dict] = None) -> requests.Response:
        """
        Execute POST request
        
        Args:
            url: Target URL
            data: Form data
            json_data: JSON payload
            headers: Custom headers
            
        Returns:
            Response object
        """
        try:
            headers = self._prepare_headers(headers)
            response = self.session.post(
                url,
                data=data,
                json=json_data,
                headers=headers,
                timeout=self.timeout,
                verify=self.verify_ssl
            )
            
            # Check for WAF
            self._check_waf_response(response)
            
            return response
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Request failed: {str(e)}")
    
    def _check_waf_response(self, response: requests.Response):
        """
        Check if response indicates WAF detection
        """
        waf_indicators = [
            'cloudflare',
            'incapsula',
            'imperva',
            'akamai',
            'denied',
            'blocked',
            'forbidden',
            'captcha'
        ]
        
        # Check in response body (case insensitive)
        body = response.text.lower()
        for indicator in waf_indicators:
            if indicator in body:
                self.waf_detected = True
                return
        
        # Check status codes
        if response.status_code in [406, 429, 503]:
            self.waf_detected = True
    
    def detect_waf(self, url: str) -> bool:
        """
        Actively detect WAF by analyzing responses
        
        Args:
            url: Target URL to test
            
        Returns:
            True if WAF detected, False otherwise
        """
        # Test with suspicious payloads
        test_payloads = [
            "' OR '1'='1",
            "<script>alert(1)</script>",
            "../../etc/passwd"
        ]
        
        for payload in test_payloads:
            try:
                response = self.get(url, params={'test': payload})
                if response.status_code in [403, 406, 429, 503]:
                    return True
                
                if self.waf_detected:
                    return True
                    
            except Exception:
                pass
        
        return False
    
    def rate_limit_wait(self):
        """
        Wait to respect rate limiting
        """
        if self.config.get('rate_limiting', {}).get('activado', False):
            delay = self.config['rate_limiting'].get('delay_ms', 100) / 1000.0
            time.sleep(delay)
    
    def is_accessible(self, url: str) -> bool:
        """
        Check if URL is accessible
        
        Args:
            url: URL to check
            
        Returns:
            True if accessible (status 200-399), False otherwise
        """
        try:
            response = self.get(url, allow_redirects=True)
            return 200 <= response.status_code < 400
        except Exception:
            return False
    
    def get_status_code(self, url: str) -> Optional[int]:
        """
        Get status code for URL
        
        Args:
            url: Target URL
            
        Returns:
            Status code or None if failed
        """
        try:
            response = self.get(url, allow_redirects=False)
            return response.status_code
        except Exception:
            return None
    
    def get_headers_dict(self, url: str) -> Dict:
        """
        Get response headers as dictionary
        
        Args:
            url: Target URL
            
        Returns:
            Dictionary of response headers
        """
        try:
            response = self.get(url, allow_redirects=False)
            return dict(response.headers)
        except Exception:
            return {}
    
    def close(self):
        """Close session"""
        self.session.close()


class RateLimiter:
    """
    Rate limiter para evitar baneos y respetar límites
    """
    
    def __init__(self, requests_per_second: int = 10):
        """
        Initialize rate limiter
        
        Args:
            requests_per_second: Maximum requests per second
        """
        self.requests_per_second = requests_per_second
        self.min_interval = 1.0 / requests_per_second
        self.last_request_time = 0
    
    def wait(self):
        """Wait if necessary to respect rate limit"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.min_interval:
            sleep_time = self.min_interval - time_since_last
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()


if __name__ == "__main__":
    # Test
    client = SmartHTTPClient()
    response = client.get("https://example.com")
    print(f"Status: {response.status_code}")
    print(f"WAF Detected: {client.waf_detected}")
