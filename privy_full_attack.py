"""
🔥 PRIVY FULL ATTACK - Chrome Stealth Verificado
Ataque completo con sistema funcionando
"""
# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import subprocess
import os
import time
import shutil
from playwright.sync_api import sync_playwright
import json
import requests

def setup_stealth_profile():
    """Setup perfil stealth con cookies"""
    
    print("\n[SETUP] Preparando Chrome Stealth...")
    
    username = os.getenv('USERNAME')
    stealth_profile = rf"C:\Users\{username}\AppData\Local\Temp\chrome_stealth_privy"
    
    # Crear directorio
    os.makedirs(os.path.join(stealth_profile, "Default"), exist_ok=True)
    
    print("✅ Perfil stealth creado\n")
    
    return stealth_profile


def launch_chrome_stealth(profile_dir):
    """Lanzar Chrome con flags anti-detección"""
    
    print("[LAUNCH] Iniciando Chrome Stealth...")
    
    # Cerrar Chrome existente
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], 
                      capture_output=True, timeout=3)
        time.sleep(2)
    except:
        pass
    
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    
    subprocess.Popen([
        chrome_path,
        f'--user-data-dir={profile_dir}',
        '--remote-debugging-port=9222',
        '--disable-blink-features=AutomationControlled',
        '--exclude-switches=enable-automation',
        '--disable-features=IsolateOrigins,site-per-process',
        '--no-first-run',
        '--no-default-browser-check',
        '--start-maximized',
        'https://privy.io'
    ])
    
    print("Esperando inicio...")
    time.sleep(10)
    print("✅ Chrome lanzado\n")


def connect_playwright():
    """Conectar Playwright"""
    
    print("[CONNECT] Conectando Playwright...")
    
    playwright = sync_playwright().start()
    
    for attempt in range(5):
        try:
            browser = playwright.chromium.connect_over_cdp('http://localhost:9222')
            context = browser.contexts[0] if browser.contexts else browser.new_context()
            page = context.pages[0] if context.pages else context.new_page()
            
            print("✅ Playwright conectado\n")
            return playwright, page
        except:
            if attempt < 4:
                print(f"  Reintento {attempt + 1}/5...")
                time.sleep(3)
    
    return None, None


def phase_1_reconnaissance(page):
    """FASE 1: Reconocimiento"""
    
    print("\n" + "="*70)
    print("FASE 1: RECONOCIMIENTO")
    print("="*70)
    
    findings = []
    
    # Verificar stealth
    print("\n[1.1] Verificando anti-detección...")
    
    is_detected = page.evaluate('navigator.webdriver')
    
    if is_detected:
        print("  ⚠️ ADVERTENCIA: Detectado como bot")
        findings.append({'type': 'DETECTION', 'severity': 'HIGH', 'detail': 'navigator.webdriver = true'})
    else:
        print("  ✅ Stealth OK (navigator.webdriver = undefined)")
    
    # Screenshot inicial
    page.screenshot(path='privy_1_homepage.png')
    print("\n[1.2] Screenshot: privy_1_homepage.png")
    
    # Subdomain enumeration
    print("\n[1.3] Enumerando subdominios...")
    
    # Subdominios comunes para auth/identity services
    subdomains = [
        'www', 'api', 'auth', 'login', 'dashboard', 'app',
        'console', 'admin', 'portal', 'docs', 'developer',
        'staging', 'test', 'dev', 'sandbox'
    ]
    
    active_subs = []
    
    for sub in subdomains:
        domain = f"{sub}.privy.io" if sub != 'www' else 'privy.io'
        
        try:
            # Usar requests para velocidad
            response = requests.get(f"https://{domain}", timeout=5, allow_redirects=False)
            
            if response.status_code in [200, 301, 302]:
                active_subs.append(domain)
                print(f"  ✓ {domain} ({response.status_code})")
        except:
            pass
    
    print(f"\n  → {len(active_subs)} subdominios activos")
    
    # Analizar homepage
    print("\n[1.4] Analizando homepage...")
    
    page.goto('https://privy.io', wait_until='domcontentloaded', timeout=15000)
    time.sleep(2)
    
    # Extraer links
    links = page.evaluate('''() => {
        const links = [];
        document.querySelectorAll('a[href]').forEach(a => {
            const href = a.href;
            if (href.includes('privy.io') || href.startsWith('/')) {
                links.push(href);
            }
        });
        return [...new Set(links)];
    }''')
    
    print(f"  → {len(links)} links únicos encontrados")
    
    # Buscar endpoints interesantes
    interesting = []
    keywords = ['api', 'auth', 'login', 'signup', 'register', 'dashboard', 'console']
    
    for link in links:
        if any(kw in link.lower() for kw in keywords):
            interesting.append(link)
    
    if interesting:
        print(f"\n  🎯 {len(interesting)} links interesantes:")
        for link in interesting[:10]:
            print(f"    → {link}")
    
    return {
        'detected': is_detected,
        'active_subdomains': active_subs,
        'interesting_links': interesting,
        'findings': findings
    }


def phase_2_api_discovery(page):
    """FASE 2: Descubrimiento de APIs"""
    
    print("\n" + "="*70)
    print("FASE 2: API DISCOVERY")
    print("="*70)
    
    findings = []
    
    # JavaScript analysis (arreglado)
    print("\n[2.1] Analizando JavaScript...")
    
    page.goto('https://privy.io', wait_until='domcontentloaded', timeout=15000)
    time.sleep(2)
    
    # Extraer scripts
    script_urls = page.evaluate('''() => {
        const scripts = [];
        document.querySelectorAll('script[src]').forEach(s => {
            scripts.push(s.src);
        });
        return scripts;
    }''')
    
    print(f"  → {len(script_urls)} scripts encontrados")
    
    # Analizar contenido de scripts
    api_endpoints = set()
    
    for i, script_url in enumerate(script_urls[:5]):
        print(f"\n  [{i+1}] {script_url[:50]}...")
        
        try:
            # Obtener contenido del script
            js_content = requests.get(script_url, timeout=10).text
            
            # Buscar patrones de API (usando Python, no JavaScript regex)
            import re
            patterns = [
                r'"(/api/[^"]+)"',
                r"'(/api/[^']+)'",
                r'"(https://[a-z0-9.-]+\.privy\.io/[^"]+)"',
                r'/auth/[a-z0-9/-]+',
                r'/v\d+/[a-z0-9/-]+'
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, js_content)
                api_endpoints.update(matches)
            
            if i == 0:  # Solo primero para no saturar
                # Buscar keys/secrets
                secret_patterns = [
                    r'["\']api[_-]?key["\']:\s*["\']([^"\']+)["\']',
                    r'["\']secret["\']:\s*["\']([^"\']+)["\']',
                    r'["\']token["\']:\s*["\']([^"\']+)["\']'
                ]
                
                for pattern in secret_patterns:
                    secrets = re.findall(pattern, js_content, re.IGNORECASE)
                    if secrets:
                        print(f"    🚨 Posible secret encontrado!")
                        findings.append({
                            'type': 'SECRET_EXPOSURE',
                            'severity': 'CRITICAL',
                            'detail': f"Secret en {script_url[:50]}"
                        })
        
        except Exception as e:
            print(f"    ✗ Error: {str(e)[:40]}")
    
    if api_endpoints:
        print(f"\n  🎯 {len(api_endpoints)} API endpoints:")
        for ep in list(api_endpoints)[:15]:
            print(f"    → {ep}")
    
    # GraphQL testing
    print("\n[2.2] Testing GraphQL...")
    
    graphql_endpoints = ['/graphql', '/api/graphql', '/v1/graphql', '/api/v1/graphql']
    
    for endpoint in graphql_endpoints:
        url = f"https://privy.io{endpoint}"
        
        try:
            introspection_query = {"query": "{__schema{types{name}}}"}
            
            response = requests.post(
                url,
                json=introspection_query,
                timeout=10,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if '__schema' in str(data):
                    print(f"  🚨 GraphQL found at: {endpoint}")
                    print(f"     Introspection: ENABLED")
                    
                    findings.append({
                        'type': 'GRAPHQL_INTROSPECTION',
                        'severity': 'MEDIUM',
                        'endpoint': endpoint
                    })
        except:
            pass
    
    return {
        'api_endpoints': list(api_endpoints),
        'findings': findings
    }


def phase_3_auth_testing(page):
    """FASE 3: Testing de Autenticación"""
    
    print("\n" + "="*70)
    print("FASE 3: AUTHENTICATION TESTING")
    print("="*70)
    
    findings = []
    
    # Buscar login/signup
    print("\n[3.1] Buscando formularios de auth...")
    
    page.goto('https://privy.io', wait_until='domcontentloaded', timeout=15000)
    time.sleep(2)
    
    # Buscar botones de login/signup
    auth_buttons = page.evaluate('''() => {
        const buttons = [];
        document.querySelectorAll('a, button').forEach(el => {
            const text = el.textContent.toLowerCase();
            const href = el.href || '';
            
            if (text.includes('login') || text.includes('sign in') || 
                text.includes('signup') || text.includes('sign up') ||
                text.includes('get started')) {
                buttons.push({
                    text: el.textContent.trim(),
                    href: href,
                    tag: el.tagName
                });
            }
        });
        return buttons;
    }''')
    
    if auth_buttons:
        print(f"  → {len(auth_buttons)} botones de auth:")
        for btn in auth_buttons[:5]:
            print(f"    • {btn['text']}: {btn.get('href', 'N/A')[:50]}")
    
    # Intentar acceder a dashboard sin auth
    print("\n[3.2] Testing acceso sin autenticación...")
    
    protected_urls = [
        'https://dashboard.privy.io',
        'https://console.privy.io',
        'https://app.privy.io',
        'https://privy.io/dashboard',
        'https://privy.io/console'
    ]
    
    for url in protected_urls:
        try:
            response = requests.get(url, timeout=10, allow_redirects=False)
            
            if response.status_code == 200:
                print(f"  🚨 Acceso sin auth: {url} (200 OK)")
                findings.append({
                    'type': 'NO_AUTH_REQUIRED',
                    'severity': 'HIGH',
                    'url': url
                })
            elif response.status_code in [301, 302]:
                print(f"  ✓ Redirect: {url} → {response.headers.get('Location', 'N/A')[:40]}")
        except:
            pass
    
    return {'findings': findings}


def generate_report(all_findings):
    """Generar reporte final"""
    
    print("\n" + "="*70)
    print("📊 REPORTE FINAL")
    print("="*70)
    
    critical = [f for f in all_findings if f and f.get('severity') == 'CRITICAL']
    high = [f for f in all_findings if f and f.get('severity') == 'HIGH']
    medium = [f for f in all_findings if f and f.get('severity') == 'MEDIUM']
    
    print(f"\n🎯 RESUMEN:")
    print(f"  - Critical: {len(critical)}")
    print(f"  - High: {len(high)}")
    print(f"  - Medium: {len(medium)}")
    print(f"  - Total: {len(all_findings)}")
    
    if critical:
        print(f"\n🚨 CRITICAL:")
        for f in critical:
            print(f"  → {f['type']}: {f.get('detail', 'N/A')}")
    
    if high:
        print(f"\n⚠️ HIGH:")
        for f in high:
            print(f"  → {f['type']}: {f.get('detail', f.get('url', 'N/A'))}")
    
    # Guardar
    with open('privy_findings.json', 'w') as f:
        json.dump(all_findings, f, indent=2)
    
    print(f"\n💾 Reporte guardado: privy_findings.json")


def main():
    """Pipeline completo de ataque"""
    
    print("\n" + "="*70)
    print("🔥 PRIVY FULL ATTACK")
    print("="*70)
    print("Target: privy.io")
    print("Bounty: $100+")
    print("Reportes: 0")
    print("="*70)
    
    try:
        # Setup
        profile = setup_stealth_profile()
        launch_chrome_stealth(profile)
        playwright, page = connect_playwright()
        
        if not page:
            print("\n❌ Error conectando Playwright")
            return
        
        all_findings = []
        
        # Ejecutar fases
        recon = phase_1_reconnaissance(page)
        all_findings.extend(recon['findings'])
        
        api = phase_2_api_discovery(page)
        all_findings.extend(api['findings'])
        
        auth = phase_3_auth_testing(page)
        all_findings.extend(auth['findings'])
        
        # Reporte
        generate_report(all_findings)
        
        # Mantener abierto
        print(f"\n⏳ Chrome permanece abierto para testing manual...")
        print(f"   Presiona CTRL+C para cerrar\n")
        
        while True:
            time.sleep(1)
    
    except KeyboardInterrupt:
        print("\n\n⚠️ Cerrando...")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        try:
            playwright.stop()
        except:
            pass


if __name__ == "__main__":
    main()
