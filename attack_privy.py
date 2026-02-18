"""
PRIVY ATTACK - Chrome REAL con Multi-Port
Conexión robusta con intentos en múltiples puertos
"""
# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import subprocess
import os
import time
from playwright.sync_api import sync_playwright
import json

def find_available_port():
    """Encontrar puerto disponible entre 9222-9226"""
    import socket
    
    for port in range(9222, 9227):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('127.0.0.1', port))
            sock.close()
            
            if result != 0:
                # Puerto está libre
                return port
        except:
            continue
    
    return 9222  # Default fallback

def attack_privy():
    """Atacar Privy con Chrome REAL del usuario"""
    
    print("\n" + "="*70)
    print("PRIVY ATTACK - 0 REPORTES")
    print("="*70)
    print("Target: privy.io / app.privy.io")
    print("Bounty: $100+")
    print("Sector: Auth/Identity/Web3")
    print("="*70)
    
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    
    # Cerrar Chrome existente
    print("\n[*] Cerrando Chrome existente...")
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], 
                      capture_output=True, timeout=5)
        time.sleep(3)
    except:
        pass
    
    # Encontrar puerto disponible
    port = find_available_port()
    print(f"\n[*] Puerto seleccionado: {port}")
    
    print(f"[*] Lanzando Chrome REAL con perfil DEFAULT...")
    
    # Lanzar Chrome
    chrome_process = subprocess.Popen([
        chrome_path,
        f'--remote-debugging-port={port}',
        '--start-maximized',
        'https://privy.io'
    ])
    
    print("Esperando a que Chrome inicie...")
    time.sleep(10)  # Espera más larga
    
    print("✅ Chrome lanzado\n")
    
    playwright = sync_playwright().start()
    
    print(f"[*] Conectando a Chrome en puerto {port}...")
    
    # Reintentar conexión
    browser = None
    for attempt in range(5):
        try:
            browser = playwright.chromium.connect_over_cdp(f'http://localhost:{port}')
            print("✅ Conectado!\n")
            break
        except Exception as e:
            if attempt < 4:
                print(f"  Reintento {attempt + 1}/5...")
                time.sleep(4)
            else:
                print(f"\n❌ Error de conexión después de 5 intentos")
                print(f"   Error: {str(e)[:100]}")
                
                # Intentar con otro puerto
                port = port + 1
                if port < 9227:
                    print(f"\n[*] Intentando puerto alternativo: {port}")
                    
                    # Reiniciar Chrome en nuevo puerto
                    try:
                        chrome_process.kill()
                        time.sleep(2)
                    except:
                        pass
                    
                    subprocess.Popen([
                        chrome_path,
                        f'--remote-debugging-port={port}',
                        '--start-maximized',
                        'https://privy.io'
                    ])
                    
                    time.sleep(8)
                    
                    try:
                        browser = playwright.chromium.connect_over_cdp(f'http://localhost:{port}')
                        print("✅ Conectado en puerto alternativo!\n")
                        break
                    except:
                        print("❌ Fallo también en puerto alternativo")
                        return None
                else:
                    return None
    
    if not browser:
        print("\n❌ No se pudo conectar a Chrome")
        return None
    
    try:
        context = browser.contexts[0] if browser.contexts else browser.new_context()
        page = context.pages[0] if context.pages else context.new_page()
        
        print("="*70)
        print("FASE 1: RECONOCIMIENTO INICIAL")
        print("="*70)
        
        print(f"\nURL: {page.url}")
        print(f"Título: {page.title()}")
        
        time.sleep(3)
        
        # Screenshot
        page.screenshot(path='privy_initial.png')
        print("\n📸 Screenshot: privy_initial.png")
        
        # Buscar dominios principales
        print("\n[*] Identificando dominios...")
        
        domains = [
            'privy.io',
            'app.privy.io',
            'api.privy.io',
            'auth.privy.io',
            'dashboard.privy.io'
        ]
        
        active_domains = []
        
        for domain in domains:
            url = f"https://{domain}"
            print(f"\n  Testing: {domain}")
            
            try:
                response = page.goto(url, wait_until='domcontentloaded', timeout=15000)
                
                status = response.status if response else 0
                print(f"    Status: {status}")
                
                if status == 200:
                    active_domains.append(domain)
                    
                    # Screenshot
                    page.screenshot(path=f'privy_{domain.replace(".", "_")}.png')
                    print(f"    📸 Screenshot guardado")
                
                time.sleep(2)
            
            except Exception as e:
                print(f"    ✗ Error: {str(e)[:50]}")
        
        print(f"\n✅ {len(active_domains)} dominios activos:")
        for d in active_domains:
            print(f"  → {d}")
        
        # Análisis JavaScript
        print("\n" + "="*70)
        print("FASE 2: ANÁLISIS JAVASCRIPT")
        print("="*70)
        
        if active_domains:
            main_domain = active_domains[0]
            print(f"\n[*] Analizando: {main_domain}")
            
            page.goto(f"https://{main_domain}", wait_until='domcontentloaded', timeout=15000)
            time.sleep(3)
            
            # Extraer scripts
            scripts = page.evaluate('''() => {
                const scripts = [];
                document.querySelectorAll('script[src]').forEach(script => {
                    scripts.push(script.src);
                });
                return scripts;
            }''')
            
            print(f"\n  → {len(scripts)} scripts encontrados")
            
            # Buscar endpoints en  JavaScript
            api_endpoints = set()
            
            for i, script_url in enumerate(scripts[:5]):
                print(f"\n  [{i+1}] {script_url[:60]}...")
                
                try:
                    js_response = page.goto(script_url, timeout=10000)
                    js_code = page.content()
                    
                    # Buscar patrones de API
                    import re
                    patterns = [
                        r'["\'/]api/v\d+/[\w/-]+',
                        r'https?://[a-zA-Z0-9.-]+\.privy\.io/[\w/-]+',
                        r'/auth/[\w/-]+',
                        r'/user/[\w/-]+',
                        r'/verify/[\w/-]+'
                    ]
                    
                    for pattern in patterns:
                        matches = re.findall(pattern, js_code)
                        api_endpoints.update(matches)
                    
                    page.goto(f"https://{main_domain}", timeout=10000)
                    time.sleep(1)
                
                except Exception as e:
                    print(f"    ✗ Error: {str(e)[:40]}")
            
            if api_endpoints:
                print(f"\n  🎯 {len(api_endpoints)} endpoints encontrados:")
                for endpoint in list(api_endpoints)[:15]:
                    print(f"    → {endpoint}")
        
        # GraphQL Testing
        print("\n" + "="*70)
        print("FASE 3: GRAPHQL TESTING")
        print("="*70)
        
        graphql_endpoints = [
            '/graphql',
            '/api/graphql',
            '/v1/graphql'
        ]
        
        for endpoint in graphql_endpoints:
            url = f"https://{main_domain}{endpoint}"
            print(f"\n  Testing: {endpoint}")
            
            try:
                introspection = {
                    "query": "{ __schema { types { name } } }"
                }
                
                response = page.evaluate(f'''
                    fetch('{url}', {{
                        method: 'POST',
                        headers: {{'Content-Type': 'application/json'}},
                        body: JSON.stringify({json.dumps(introspection)})
                    }}).then(r => r.json())
                ''')
                
                if response and '__schema' in str(response):
                    print(f"    🚨 GraphQL Introspection HABILITADO!")
                    
                    with open('privy_graphql_schema.json', 'w') as f:
                        json.dump(response, f, indent=2)
                    
                    print(f"    💾 Schema guardado")
            
            except Exception as e:
                print(f"    ✗ {str(e)[:40]}")
        
        # Resumen
        print("\n" + "="*70)
        print("✅ RECONOCIMIENTO COMPLETADO")
        print("="*70)
        
        print(f"\n📊 Resultados:")
        print(f"  - Dominios activos: {len(active_domains)}")
        print(f"  - API endpoints: {len(api_endpoints)}")
        print(f"  - Screenshots: {len(active_domains) + 1}")
        
        print(f"\n🎯 PRÓXIMO PASO:")
        print(f"  → Testing específico de Auth/Identity")
        print(f"  → MFA bypass attempts")
        print(f"  → OAuth flow analysis")
        
        return {
            'domains': active_domains,
            'endpoints': list(api_endpoints)
        }
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None
    
    finally:
        print(f"\n⏳ Chrome permanece abierto para testing manual...")
        print(f"   Presiona CTRL+C para cerrar\n")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n⚠️  Cerrando...")
            
            try:
                browser.close()
            except:
                pass
            
            try:
                playwright.stop()
            except:
                pass


if __name__ == "__main__":
    results = attack_privy()
    
    if results:
        print(f"\n🚀 Reconocimiento exitoso!")
        print(f"   Continuar con testing avanzado...")
