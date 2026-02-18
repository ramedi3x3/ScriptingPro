"""
🔥 IMPLEMENTACIÓN: Subdomain Takeover Scanner
Uno de los bugs MÁS PAGADOS y fáciles de encontrar
"""

import dns.resolver
import requests
import json
from concurrent.futures import ThreadPoolExecutor
import time

class SubdomainTakeoverScanner:
    """Detectar subdominios vulnerables a takeover"""
    
    # Fingerprints de servicios vulnerables
    VULNERABLE_SERVICES = {
        'github': {
            'cname_contains': ['github.io'],
            'error_msg': ['There isn\'t a GitHub Pages site here', '404'],
            'severity': 'CRITICAL',
            'bounty_estimate': '$5,000 - $10,000'
        },
        'heroku': {
            'cname_contains': ['herokuapp.com'],
            'error_msg': ['no such app', 'There\'s nothing here'],
            'severity': 'CRITICAL',
            'bounty_estimate': '$5,000 - $10,000'
        },
        'aws_s3': {
            'cname_contains': ['s3.amazonaws.com', 's3-website'],
            'error_msg': ['NoSuchBucket', 'The specified bucket does not exist'],
            'severity': 'CRITICAL',
            'bounty_estimate': '$3,000 - $7,000'
        },
        'azure': {
            'cname_contains': ['azurewebsites.net', 'cloudapp.azure.com'],
            'error_msg': ['404'],
            'severity': 'HIGH',
            'bounty_estimate': '$2,000 - $5,000'
        },
        'shopify': {
            'cname_contains': ['myshopify.com'],
            'error_msg': ['Sorry, this shop is currently unavailable'],
            'severity': 'HIGH',
            'bounty_estimate': '$2,000 - $5,000'
        },
    }
    
    def __init__(self, subdomains_file):
        self.subdomains = self._load_subdomains(subdomains_file)
        self.findings = []
    
    def _load_subdomains(self, file_path):
        """Cargar lista de subdominios"""
        try:
            with open(file_path, 'r') as f:
                # El archivo de recon tiene formato JSON
                data = json.load(f)
                return data.get('subdomains', [])
        except:
            # Si es texto plano
            with open(file_path, 'r') as f:
                return [line.strip() for line in f if line.strip()]
   
    def check_cname(self, subdomain):
        """Verificar CNAME del subdominio"""
        try:
            answers = dns.resolver.resolve(subdomain, 'CNAME')
            cname = str(answers[0].target).rstrip('.')
            return cname
        except:
            return None
    
    def check_http_response(self, subdomain):
        """Verificar respuesta HTTP"""
        for protocol in ['https', 'http']:
            try:
                url = f"{protocol}://{subdomain}"
                response = requests.get(url, timeout=10, allow_redirects=False)
                return {
                    'status': response.status_code,
                    'body': response.text[:1000],
                    'headers': dict(response.headers)
                }
            except requests.exceptions.SSLError:
                continue
            except Exception as e:
                continue
        
        return None
    
    def is_vulnerable(self, subdomain, cname, http_response):
        """Determinar si es vulnerable a takeover"""
        if not cname:
            return None
        
        for service_name, fingerprint in self.VULNERABLE_SERVICES.items():
            # Check CNAME
            cname_match = any(
                pattern in cname.lower() 
                for pattern in fingerprint['cname_contains']
            )
            
            if not cname_match:
                continue
            
            # Check error message en HTTP response
            if http_response:
                body = http_response.get('body', '').lower()
                error_match = any(
                    error.lower() in body
                    for error in fingerprint['error_msg']
                )
                
                if error_match:
                    return {
                        'service': service_name,
                        'cname': cname,
                        'severity': fingerprint['severity'],
                        'bounty_estimate': fingerprint['bounty_estimate'],
                        'proof': body[:200]
                    }
        
        return None
    
    def scan_subdomain(self, subdomain):
        """Escanear un subdominio"""
        print(f"[*] Escaneando: {subdomain}")
        
        # 1. Get CNAME
        cname = self.check_cname(subdomain)
        
        if not cname:
            return None
        
        print(f"  → CNAME: {cname}")
        
        # 2. Check HTTP
        http_response = self.check_http_response(subdomain)
        
        # 3. Check vulnerability
        vulnerability = self.is_vulnerable(subdomain, cname, http_response)
        
        if vulnerability:
            print(f"  🚨 VULNERABLE TO TAKEOVER!")
            print(f"     Service: {vulnerability['service']}")
            print(f"     Severity: {vulnerability['severity']}")
            print(f"     Bounty: {vulnerability['bounty_estimate']}")
            
            self.findings.append({
                'subdomain': subdomain,
                **vulnerability
            })
        
        time.sleep(0.5)  # Rate limiting
        return vulnerability
    
    def scan_all(self):
        """Escanear todos los subdominios"""
        print("\n🔍 SUBDOMAIN TAKEOVER SCANNER")
        print("="*70)
        print(f"Subdominios a escanear: {len(self.subdomains)}\n")
        
        # Escanear en paralelo
        with ThreadPoolExecutor(max_workers=10) as executor:
            results = executor.map(self.scan_subdomain, self.subdomains)
        
        # Resumen
        print("\n" + "="*70)
        print("📊 RESULTADOS")
        print("="*70)
        
        if self.findings:
            print(f"\n🚨 {len(self.findings)} VULNERABILIDADES ENCONTRADAS!\n")
            
            for i, finding in enumerate(self.findings, 1):
                print(f"\n[{i}] {finding['subdomain']}")
                print(f"    CNAME: {finding['cname']}")
                print(f"    Service: {finding['service']}")
                print(f"    Severity: {finding['severity']}")
                print(f"    Bounty Estimate: {finding['bounty_estimate']}")
            
            # Guardar reporte
            with open('subdomain_takeover_findings.json', 'w') as f:
                json.dump(self.findings, f, indent=2)
            
            print(f"\n💾 Reporte guardado: subdomain_takeover_findings.json")
            print("\n🎯 NEXT STEPS:")
            print("   1. Verificar manualmente cada finding")
            print("   2. Tomar ownership del servicio (GitHub/Heroku/etc)")
            print("   3. Crear PoC con HTML benigno")
            print("   4. Screenshot de la prueba")
            print("   5. Reportar en HackerOne INMEDIATAMENTE")
            
        else:
            print("\n✓ No se encontraron takeovers obvios")
            print("  Recomendación: Review manual de CNAMEs sospechosos")
        
        print("\n" + "="*70)


def main():
    # Usar archivo de reconocimiento de DoorDash
    recon_file = 'salida/reconocimiento/doordash.com/recon_doordash.com.json'
    
    scanner = SubdomainTakeoverScanner(recon_file)
    scanner.scan_all()


if __name__ == "__main__":
    main()
