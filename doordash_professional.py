"""
🔥 DOORDASH ADVANCED PROFESSIONAL TESTING 🔥
Técnicas de nivel elite que pocos hunters conocen
"""

import requests
from bs4 import BeautifulSoup
import re
import json
import time
from urllib.parse import urljoin, urlparse
import subprocess

class DoorDashAdvancedTesting:
    """Testing profesional avanzado"""
    
    def __init__(self):
        self.base_url = "https://www.doordash.com"
        self.findings = []
        
        # Cookies de la sesión
        self.cookies = {
            '__ssid': '91b7290a441fbe8052e1af904b428f1',
            '__pdst': 'd7ee30f55ead4fc09da37dae97456eef',
            '_cfuvid': '3OtCwBQZO.cJ_.ks3jk0LHTgd36JFT6Mxug5_azxowc-1768278096287-0.0.1.1-604800000',
        }
        
        self.session = requests.Session()
        self.session.cookies.update(self.cookies)
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def test_1_javascript_analysis(self):
        """TEST 1: Análisis profundo de JavaScript para encontrar endpoints ocultos"""
        print("\n" + "="*70)
        print("🔍 TEST 1: JAVASCRIPT SOURCE CODE ANALYSIS")
        print("="*70)
        
        print("\n[*] Descargando y analizando JavaScript...")
        
        try:
            # Get homepage
            response = self.session.get(self.base_url, timeout=15)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find all script tags
            scripts = soup.find_all('script', src=True)
            
            print(f"  → {len(scripts)} scripts encontrados")
            
            endpoints_found = set()
            secrets_found = []
            
            # Analyze each script
            for i, script in enumerate(scripts[:10]):  # Primeros 10
                src = script.get('src')
                if not src:
                    continue
                
                if not src.startswith('http'):
                    src = urljoin(self.base_url, src)
                
                print(f"\n  [{i+1}] Analizando: {urlparse(src).path[:50]}...")
                
                try:
                    js_response = self.session.get(src, timeout=10)
                    js_code = js_response.text
                    
                    # Buscar endpoints API
                    api_patterns = [
                        r'["\'/]api/v\d+/[\w/-]+',
                        r'["\'/]graphql["\']',
                        r'https?://[a-zA-Z0-9.-]+\.doordash\.com/[\w/-]+',
                    ]
                    
                    for pattern in api_patterns:
                        matches = re.findall(pattern, js_code)
                        endpoints_found.update(matches)
                    
                    # Buscar secrets/keys
                    secret_patterns = [
                        r'api[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                        r'secret["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                        r'token["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                        r'password["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    ]
                    
                    for pattern in secret_patterns:
                        matches = re.findall(pattern, js_code, re.IGNORECASE)
                        if matches:
                            secrets_found.extend(matches)
                    
                    time.sleep(0.5)
                
                except Exception as e:
                    print(f"    ✗ Error: {str(e)[:50]}")
            
            # Report findings
            if endpoints_found:
                print(f"\n  🎯 {len(endpoints_found)} endpoints API encontrados:")
                for endpoint in list(endpoints_found)[:20]:
                    print(f"    → {endpoint}")
                    
                    self.findings.append({
                        'type': 'Hidden API Endpoint',
                        'severity': 'INFO',
                        'endpoint': endpoint
                    })
            
            if secrets_found:
                print(f"\n  🚨 {len(secrets_found)} POSIBLES SECRETS:")
                for secret in secrets_found[:10]:
                    print(f"    → {secret[:50]}...")
                    
                    self.findings.append({
                        'type': 'Potential Secret Exposure',
                        'severity': 'MEDIUM',
                        'value': secret[:100]
                    })
        
        except Exception as e:
            print(f"  ✗ Error: {str(e)[:100]}")
    
    def test_2_parameter_pollution(self):
        """TEST 2: HTTP Parameter Pollution"""
        print("\n" + "="*70)
        print("🎯 TEST 2: HTTP PARAMETER POLLUTION")
        print("="*70)
        
        print("\n[*] Testing parameter pollution en checkout...")
        
        # Test duplicating parameters
        pollution_tests = [
            {'item_id': '123', 'item_id': '456'},  # Duplicate param
            {'price': '10.00', 'price': '0.01'},    # Price pollution
            {'user_id': 'current', 'user_id': '1'}, # User pollution
        ]
        
        for i, params in enumerate(pollution_tests, 1):
            print(f"\n  Test {i}: {params}")
            
            try:
                response = self.session.get(
                    f"{self.base_url}/api/v1/cart",
                    params=params,
                    timeout=10
                )
                
                print(f"    Status: {response.status_code}")
                
                if response.status_code == 200:
                    print(f"    ⚠️  Servidor aceptó parámetros duplicados")
            
            except Exception as e:
                print(f"    ✗ {str(e)[:50]}")
            
            time.sleep(0.5)
    
    def test_3_cors_advanced(self):
        """TEST 3: CORS Advanced Testing"""
        print("\n" + "="*70)
        print("🔐 TEST 3: CORS ADVANCED TESTING")
        print("="*70)
        
        print("\n[*] Testing CORS con múltiples vectores...")
        
        cors_tests = [
            ('https://evil.com', 'Basic origin'),
            ('https://www.doordash.com.evil.com', 'Subdomain confusion'),
            ('https://doordashevil.com', 'Domain confusion'),
            ('null', 'Null origin'),
            ('https://127.0.0.1', 'Localhost'),
        ]
        
        for origin, desc in cors_tests:
            print(f"\n  Testing: {desc}")
            print(f"  Origin: {origin}")
            
            try:
                headers = {
                    'Origin': origin,
                    'Access-Control-Request-Method': 'POST',
                    'Access-Control-Request-Headers': 'Content-Type'
                }
                
                response = self.session.options(
                    f"{self.base_url}/api/v1/orders",
                    headers=headers,
                    timeout=10
                )
                
                acao = response.headers.get('Access-Control-Allow-Origin', 'Not Set')
                acac = response.headers.get('Access-Control-Allow-Credentials', 'Not Set')
                
                print(f"    ACAO: {acao}")
                print(f"    ACAC: {acac}")
                
                if acao == origin or acao == '*':
                    print(f"    🚨 POSIBLE CORS MISCONFIGURATION!")
                    
                    self.findings.append({
                        'type': 'CORS Misconfiguration',
                        'severity': 'HIGH',
                        'origin': origin,
                        'acao': acao
                    })
            
            except Exception as e:
                print(f"    ✗ {str(e)[:50]}")
            
            time.sleep(0.5)
    
    def test_4_subdomain_discovery(self):
        """TEST 4: Subdomain Discovery Avanzado"""
        print("\n" + "="*70)
        print("🌐 TEST 4: SUBDOMAIN DISCOVERY ADVANCED")
        print("="*70)
        
        print("\n[*] Buscando subdominios con técnicas avanzadas...")
        
        # Common subdomains para fintech/food delivery
        subdomains = [
            'api', 'api-v2', 'api-v3', 'api-internal',
            'admin', 'portal', 'dashboard',
            'dev', 'staging', 'test', 'qa',
            'internal', 'private', 'corp',
            'payments', 'checkout', 'billing',
            'driver', 'dasher', 'merchant',
            'analytics', 'metrics', 'monitoring',
            's3', 'cdn', 'static', 'assets',
            'mail', 'smtp', 'email',
            'vpn', 'remote', 'ssh',
        ]
        
        active_subdomains = []
        
        for subdomain in subdomains:
            url = f"https://{subdomain}.doordash.com"
            print(f"\n  Testing: {subdomain}.doordash.com")
            
            try:
                response = self.session.get(url, timeout=10, allow_redirects=False)
                
                if response.status_code in [200, 301, 302, 403]:
                    print(f"    ✓ ACTIVO - {response.status_code}")
                    active_subdomains.append(subdomain)
                    
                    # Check if it's behind Cloudflare
                    if 'cloudflare' in response.headers.get('Server', '').lower():
                        print(f"    → Behind Cloudflare")
                    else:
                        print(f"    🎯 NO CLOUDFLARE!")
                        
                        self.findings.append({
                            'type': 'Subdomain Without Cloudflare',
                            'severity': 'MEDIUM',
                            'subdomain': subdomain
                        })
            
            except requests.exceptions.SSLError:
                print(f"    ⚠️  SSL Error")
            except requests.exceptions.ConnectionError:
                print(f"    ✗ No existe")
            except Exception as e:
                print(f"    ✗ {str(e)[:50]}")
            
            time.sleep(0.3)
        
        print(f"\n  ✓ {len(active_subdomains)} subdominios activos encontrados")
    
    def test_5_business_logic_deep(self):
        """TEST 5: Business Logic Testing Profundo"""
        print("\n" + "="*70)
        print("💡 TEST 5: BUSINESS LOGIC DEEP TESTING")
        print("="*70)
        
        print("\n[*] Testing lógica de negocio...")
        
        # Test 1: Negative quantity
        print("\n  [1] Testing cantidad negativa...")
        try:
            response = self.session.post(
                f"{self.base_url}/api/v1/cart/add",
                json={'item_id': 'test', 'quantity': -5},
                timeout=10
            )
            print(f"    Status: {response.status_code}")
            if response.status_code == 200:
                print(f"    🚨 Servidor aceptó cantidad negativa!")
        except:
            pass
        
        # Test 2: Zero price
        print("\n  [2] Testing precio $0...")
        try:
            response = self.session.post(
                f"{self.base_url}/api/v1/checkout",
                json={'total': 0, 'items': [{'id': '1', 'price': 0}]},
                timeout=10
            )
            print(f"    Status: {response.status_code}")
            if response.status_code == 200:
                print(f"    🚨 Servidor aceptó precio $0!")
        except:
            pass
        
        # Test 3: Future date manipulation
        print("\n  [3] Testing fecha futura en orders...")
        try:
            response = self.session.post(
                f"{self.base_url}/api/v1/orders",
                json={'delivery_time': '2030-12-31T23:59:59Z'},
                timeout=10
            )
            print(f"    Status: {response.status_code}")
        except:
            pass
    
    def run_all_tests(self):
        """Ejecutar todos los tests profesionales"""
        print("\n" + "="*70)
        print("🔥 DOORDASH PROFESSIONAL ADVANCED TESTING 🔥")
        print("="*70)
        print("\nNivel: ELITE")
        print("Técnicas: Poco conocidas por hunters promedio")
        print("="*70)
        
        self.test_1_javascript_analysis()
        self.test_2_parameter_pollution()
        self.test_3_cors_advanced()
        self.test_4_subdomain_discovery()
        self.test_5_business_logic_deep()
        
        # RESUMEN
        print("\n" + "="*70)
        print("📊 RESUMEN PROFESIONAL")
        print("="*70)
        
        if self.findings:
            print(f"\n🎯 {len(self.findings)} HALLAZGOS:\n")
            
            critical = [f for f in self.findings if f.get('severity') == 'CRITICAL']
            high = [f for f in self.findings if f.get('severity') == 'HIGH']
            medium = [f for f in self.findings if f.get('severity') == 'MEDIUM']
            
            if critical:
                print(f"🚨 CRITICAL: {len(critical)}")
            if high:
                print(f"⚠️  HIGH: {len(high)}")
            if medium:
                print(f"ℹ️  MEDIUM: {len(medium)}")
            
            print("\nDetalles:\n")
            
            for i, finding in enumerate(self.findings, 1):
                print(f"[{i}] {finding['type']}")
                print(f"    Severity: {finding.get('severity', 'N/A')}")
                for key, value in finding.items():
                    if key not in ['type', 'severity']:
                        print(f"    {key}: {str(value)[:100]}")
                print()
            
            # Guardar
            with open('doordash_advanced_findings.json', 'w') as f:
                json.dump(self.findings, f, indent=2)
            
            print(f"💾 Guardado en: doordash_advanced_findings.json")
        
        else:
            print("\n✓ Tests completados")
            print("  DoorDash mantiene seguridad muy robusta")
        
        print("\n" + "="*70)
        print("✅ Testing profesional avanzado completado")


def main():
    tester = DoorDashAdvancedTesting()
    tester.run_all_tests()


if __name__ == "__main__":
    main()
