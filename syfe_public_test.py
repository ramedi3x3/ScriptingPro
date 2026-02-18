"""
Syfe Security Testing - SIN LOGIN
Testing de endpoints públicos y reconocimiento
"""

import requests
import json
from urllib.parse import urljoin
import time

class SyfePublicTesting:
    """Testing público de Syfe sin autenticación"""
    
    def __init__(self):
        self.base_url = "https://www.syfe.com"
        self.findings = []
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def test_1_information_disclosure(self):
        """TEST 1: Information Disclosure en archivos públicos"""
        print("\n" + "="*70)
        print("🔍 TEST 1: INFORMATION DISCLOSURE")
        print("="*70)
        
        endpoints = [
            '/robots.txt',
            '/sitemap.xml',
            '/.well-known/security.txt',
            '/api',
            '/api/v1',
            '/api/v2',
            '/graphql',
            '/.git/config',
            '/.env',
            '/config.json',
            '/package.json',
            '/composer.json',
        ]
        
        for endpoint in endpoints:
            url = urljoin(self.base_url, endpoint)
            print(f"\n[*] Testing: {endpoint}")
            
            try:
                response = self.session.get(url, timeout=10)
                
                if response.status_code == 200:
                    print(f"  ✓ {response.status_code} - Archivo accesible")
                    
                    # Verificar si tiene información sensible
                    content = response.text[:500]
                    print(f"  → Preview: {content[:100]}...")
                    
                    if endpoint in ['/robots.txt', '/sitemap.xml']:
                        # Estos son normales
                        print("  ℹ️  Archivo público legítimo")
                    else:
                        # Potencial finding
                        self.findings.append({
                            'type': 'Information Disclosure',
                            'endpoint': endpoint,
                            'status': response.status_code,
                            'severity': 'LOW-MEDIUM'
                        })
                        print(f"  ⚠️  Potencial disclosure")
                
                elif response.status_code == 403:
                    print(f"  ✓ {response.status_code} - Protegido")
                elif response.status_code == 404:
                    print(f"  ✗ {response.status_code} - No existe")
                else:
                    print(f"  ? {response.status_code}")
                
                time.sleep(0.5)
            
            except Exception as e:
                print(f"  ✗ Error: {str(e)[:50]}")
    
    def test_2_api_endpoints(self):
        """TEST 2: API Endpoints Discovery"""
        print("\n" + "="*70)
        print("🔑 TEST 2: API ENDPOINTS DISCOVERY")
        print("="*70)
        
        api_endpoints = [
            '/api/health',
            '/api/status',
            '/api/version',
            '/api/config',
            '/api/users',
            '/api/portfolio',
            '/api/accounts',
            '/api/transactions',
            '/api/v1/health',
            '/api/v1/config',
            '/api/v2/portfolio',
        ]
        
        for endpoint in api_endpoints:
            url = urljoin(self.base_url, endpoint)
            print(f"\n[*] Testing: {endpoint}")
            
            try:
                response = self.session.get(url, timeout=10)
                
                if response.status_code == 200:
                    print(f"  🎯 {response.status_code} - API activo!")
                    
                    try:
                        data = response.json()
                        print(f"  → JSON Response: {str(data)[:150]}...")
                        
                        self.findings.append({
                            'type': 'API Endpoint Found',
                            'endpoint': endpoint,
                            'status': 200,
                            'severity': 'INFO'
                        })
                    except:
                        print(f"  → Text Response")
                
                elif response.status_code == 401:
                    print(f"  ℹ️  {response.status_code} - Requiere auth (existe)")
                elif response.status_code == 403:
                    print(f"  ✓ {response.status_code} - Existe pero protegido")
                elif response.status_code == 404:
                    print(f"  ✗ {response.status_code} - No existe")
                else:
                    print(f"  ? {response.status_code}")
                
                time.sleep(0.5)
            
            except Exception as e:
                print(f"  ✗ Error: {str(e)[:50]}")
    
    def test_3_graphql(self):
        """TEST 3: GraphQL Introspection"""
        print("\n" + "="*70)
        print("📊 TEST 3: GRAPHQL INTROSPECTION")
        print("="*70)
        
        graphql_paths = ['/graphql', '/api/graphql', '/v1/graphql']
        
        introspection_query = {
            "query": "{ __schema { types { name } } }"
        }
        
        for path in graphql_paths:
            url = urljoin(self.base_url, path)
            print(f"\n[*] Testing: {path}")
            
            try:
                response = self.session.post(
                    url,
                    json=introspection_query,
                    timeout=10
                )
                
                if response.status_code == 200:
                    print(f"  🚨 GraphQL encontrado!")
                    
                    try:
                        data = response.json()
                        
                        if 'data' in data and '__schema' in data['data']:
                            print(f"  ⚠️  INTROSPECTION HABILITADO!")
                            
                            types = data['data']['__schema']['types']
                            print(f"  → {len(types)} tipos encontrados")
                            
                            self.findings.append({
                                'type': 'GraphQL Introspection Enabled',
                                'endpoint': path,
                                'severity': 'MEDIUM',
                                'types_count': len(types)
                            })
                        else:
                            print(f"  ✓ GraphQL existe pero introspection bloqueado")
                    
                    except:
                        print(f"  ? Respuesta no estándar")
                
                elif response.status_code == 404:
                    print(f"  ✗ No existe")
                else:
                    print(f"  ? {response.status_code}")
                
                time.sleep(0.5)
            
            except Exception as e:
                print(f"  ✗ Error: {str(e)[:50]}")
    
    def test_4_subdomain_takeover_check(self):
        """TEST 4: Basic CNAME check para subdomain takeover"""
        print("\n" + "="*70)
        print("🌐 TEST 4: SUBDOMAIN CNAME CHECK")
        print("="*70)
        
        common_subdomains = [
            'api',
            'dev',
            'staging',
            'test',
            'admin',
            'portal',
            'app',
            'www',
        ]
        
        print("\n[*] Probando subdominos comunes...")
        
        for subdomain in common_subdomains:
            url = f"https://{subdomain}.syfe.com"
            print(f"\n  Testing: {subdomain}.syfe.com")
            
            try:
                response = self.session.get(url, timeout=10)
                
                if response.status_code == 200:
                    print(f"    ✓ ACTIVO - {response.status_code}")
                elif response.status_code in [301, 302]:
                    print(f"    → Redirect - {response.status_code}")
                else:
                    print(f"    ? {response.status_code}")
                
                time.sleep(0.5)
            
            except requests.exceptions.SSLError:
                print(f"    ⚠️  SSL Error (no existe o mal configurado)")
            except requests.exceptions.ConnectionError:
                print(f"    ✗ No existe")
            except Exception as e:
                print(f"    ✗ {str(e)[:50]}")
    
    def test_5_cors_misconfiguration(self):
        """TEST 5: CORS Misconfiguration"""
        print("\n" + "="*70)
        print("🔐 TEST 5: CORS MISCONFIGURATION")
        print("="*70)
        
        print(f"\n[*] Testing CORS en {self.base_url}")
        
        malicious_origins = [
            'https://evil.com',
            'http://localhost',
            'null',
        ]
        
        for origin in malicious_origins:
            print(f"\n  Origin: {origin}")
            
            try:
                headers = {'Origin': origin}
                response = self.session.get(self.base_url, headers=headers, timeout=10)
                
                acao = response.headers.get('Access-Control-Allow-Origin', 'Not Set')
                acac = response.headers.get('Access-Control-Allow-Credentials', 'Not Set')
                
                print(f"    Access-Control-Allow-Origin: {acao}")
                print(f"    Access-Control-Allow-Credentials: {acac}")
                
                if acao == origin:
                    print(f"    🚨 CORS MISCONFIGURED!")
                    
                    self.findings.append({
                        'type': 'CORS Misconfiguration',
                        'origin': origin,
                        'severity': 'MEDIUM',
                        'acao': acao,
                        'acac': acac
                    })
                else:
                    print(f"    ✓ CORS configurado correctamente")
                
                time.sleep(0.5)
            
            except Exception as e:
                print(f"    ✗ Error: {str(e)[:50]}")
    
    def run_all_tests(self):
        """Ejecutar todos los tests"""
        print("\n🎯 SYFE PUBLIC SECURITY TESTING")
        print("="*70)
        print("Target: https://www.syfe.com")
        print("Testing: Endpoints públicos SIN autenticación")
        print("="*70)
        
        # Ejecutar tests
        self.test_1_information_disclosure()
        self.test_2_api_endpoints()
        self.test_3_graphql()
        self.test_4_subdomain_takeover_check()
        self.test_5_cors_misconfiguration()
        
        # Resumen
        print("\n" + "="*70)
        print("📊 RESUMEN DE FINDINGS")
        print("="*70)
        
        if self.findings:
            print(f"\n🎯 {len(self.findings)} hallazgos potenciales:\n")
            
            for i, finding in enumerate(self.findings, 1):
                print(f"[{i}] {finding['type']}")
                print(f"    Severity: {finding.get('severity', 'N/A')}")
                for key, value in finding.items():
                    if key not in ['type', 'severity']:
                        print(f"    {key}: {value}")
                print()
            
            # Guardar
            with open('syfe_public_findings.json', 'w') as f:
                json.dump(self.findings, f, indent=2)
            
            print(f"\n💾 Guardado en: syfe_public_findings.json")
        
        else:
            print("\n✓ No se encontraron vulnerabilidades obvias en endpoints públicos")
            print("  Recomendación:")
            print("  - Testing más profundo requiere autenticación")
            print("  - O probar otro target de la lista")
        
        print("\n" + "="*70)
        print("✅ Testing público completado")


def main():
    tester = SyfePublicTesting()
    tester.run_all_tests()


if __name__ == "__main__":
    main()
