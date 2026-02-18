"""
🔥 NEON BRAZIL LIVE TESTING
Chrome REAL + Testing visible para el usuario
"""

import subprocess
import os
import time
from playwright.sync_api import sync_playwright

def neon_live_testing():
    """Testing de Neon Brazil en vivo"""
    
    print("\n🔥 NEON BRAZIL - LIVE TESTING")
    print("="*70)
    print("Target: https://www.neon.com.br")
    print("Bounty: $50 - $2,500")
    print("Reportes: 18 (código menos maduro)")
    print("="*70)
    
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    
    print("\n[*] Lanzando Chrome REAL...")
    print("    (Navegador visible para el usuario)")
    
    # Lanzar Chrome SIN headless
    subprocess.Popen([
        chrome_path,
        '--remote-debugging-port=9222',
        '--user-data-dir=' + os.path.join(os.path.expanduser("~"), "chrome_neon_live"),
        '--start-maximized',  # Pantalla completa
        'https://www.neon.com.br'
    ])
    
    time.sleep(5)
    
    print("✅ Chrome abierto - Usuario puede ver navegación\n")
    
    # Conectar Playwright
    playwright = sync_playwright().start()
    
    try:
        browser = playwright.chromium.connect_over_cdp('http://localhost:9222')
        context = browser.contexts[0] if browser.contexts else browser.new_context()
        page = context.pages[0] if context.pages else context.new_page()
        
        print("✅ Playwright conectado - Controlando navegador\n")
        
        # FASE 1: RECONOCIMIENTO INICIAL
        print("="*70)
        print("🔍 FASE 1: RECONOCIMIENTO INICIAL")
        print("="*70)
        
        print(f"\nURL: {page.url}")
        print(f"Título: {page.title()}")
        
        # Screenshot inicial
        page.screenshot(path='neon_initial.png')
        print("\n📸 Screenshot: neon_initial.png")
        
        # Esperar carga completa
        print("\n[*] Esperando carga completa...")
        time.sleep(3)
        
        # Analizar página
        print("\n[*] Analizando estructura de la página...")
        
        # Buscar formularios
        forms = page.query_selector_all('form')
        print(f"  📝 Formularios: {len(forms)}")
        
        # Buscar inputs
        inputs = page.query_selector_all('input')
        print(f"  🔤 Inputs: {len(inputs)}")
        
        # Buscar botones
        buttons = page.query_selector_all('button')
        print(f"  🔘 Botones: {len(buttons)}")
        
        # FASE 2: JAVASCRIPT ANALYSIS
        print("\n" + "="*70)
        print("🔍 FASE 2: JAVASCRIPT ANALYSIS")
        print("="*70)
        
        print("\n[*] Extrayendo scripts...")
        
        scripts = page.query_selector_all('script[src]')
        print(f"  → {len(scripts)} scripts externos")
        
        # Buscar endpoints en JavaScript
        print("\n[*] Buscando endpoints API en JavaScript...")
        
        api_endpoints = set()
        
        for i, script in enumerate(scripts[:5]):
            src = script.get_attribute('src')
            if not src:
                continue
            
            print(f"\n  [{i+1}] Analizando: {src[:50]}...")
            
            try:
                if not src.startswith('http'):
                    from urllib.parse import urljoin
                    src = urljoin(page.url, src)
                
                # Navegar al script
                js_response = page.goto(src, timeout=10000)
                js_code = page.content()
                
                # Buscar patrones de API
                import re
                patterns = [
                    r'["\'/]api/v\d+/[\w/-]+',
                    r'https?://[a-zA-Z0-9.-]+\.neon\.com\.br/[\w/-]+',
                ]
                
                for pattern in patterns:
                    matches = re.findall(pattern, js_code)
                    api_endpoints.update(matches)
                
                # Volver a la página principal
                page.goto('https://www.neon.com.br', timeout=10000)
                
                time.sleep(0.5)
            
            except Exception as e:
                print(f"    ✗ Error: {str(e)[:50]}")
        
        if api_endpoints:
            print(f"\n  🎯 {len(api_endpoints)} API endpoints encontrados:")
            for endpoint in list(api_endpoints)[:10]:
                print(f"    → {endpoint}")
        
        # FASE 3: NAVIGATION TESTING
        print("\n" + "="*70)
        print("🔍 FASE 3: TESTING DE NAVEGACIÓN")
        print("="*70)
        
        paths_to_test = [
            '/login',
            '/cadastro',  # Registro en portugués
            '/api',
            '/swagger',
            '/docs',
        ]
        
        print("\n[*] Probando paths comunes...")
        
        for path in paths_to_test:
            url = f"https://www.neon.com.br{path}"
            print(f"\n  Testing: {path}")
            
            try:
                response = page.goto(url, wait_until='domcontentloaded', timeout=10000)
                
                print(f"    Status: {response.status}")
                print(f"    URL final: {page.url}")
                
                if response.status == 200:
                    # Screenshot
                    filename = f'neon{path.replace("/", "_")}.png'
                    page.screenshot(path=filename)
                    print(f"    📸 Screenshot: {filename}")
                
                # Volver a home
                page.goto('https://www.neon.com.br', timeout=10000)
                
                time.sleep(2)
            
            except Exception as e:
                print(f"    ✗ Error: {str(e)[:50]}")
        
        # FASE 4: INTERACTIVE PROMPT
        print("\n" + "="*70)
        print("👤 FASE 4: INTERACCIÓN CON USUARIO")
        print("="*70)
        
        print("\n📌 El navegador está abierto y bajo control.")
        print("   Puedes ver todo lo que hago en tiempo real.")
        print("\n¿Qué quieres que haga?")
        print("  1. Buscar formulario de registro y analizarlo")
        print("  2. Probar crear cuenta")
        print("  3. Buscar APIs públicas")
        print("  4. Testing manual mientras observas")
        print("  5. Continuar con testing automatizado avanzado")
        
        choice = input("\n👤 Tu elección (1-5): ").strip()
        
        if choice == '1':
            print("\n[*] Buscando formulario de registro...")
            # Buscar link de registro
            cadastro_links = page.query_selector_all('a[href*="cadastro"], a[href*="registro"], a:has-text("Abrir conta")')
            
            print(f"  → {len(cadastro_links)} links encontrados")
            
            if cadastro_links:
                print(f"  [*] Haciendo clic en formulario de registro...")
                cadastro_links[0].click()
                
                time.sleep(3)
                page.screenshot(path='neon_registro_form.png')
                print(f"  📸 Screenshot: neon_registro_form.png")
                
                # Analizar formulario
                inputs = page.query_selector_all('input')
                print(f"\n  📝 Inputs del formulario:")
                
                for inp in inputs:
                    name = inp.get_attribute('name')
                    input_type = inp.get_attribute('type')
                    placeholder = inp.get_attribute('placeholder')
                    
                    print(f"    → Name: {name}, Type: {input_type}, Placeholder: {placeholder}")
        
        elif choice == '5':
            print("\n[*] Ejecutando testing automatizado avanzado...")
            # Continuar con más testing
        
        # MANTENER ABIERTO
        print("\n" + "="*70)
        print("⏳ NAVEGADOR PERMANECE ABIERTO")
        print("="*70)
        print("\nEl navegador sigue bajo mi control.")
        print("Puedes observar y yo puedo ejecutar comandos.")
        print("\nPresiona CTRL+C para cerrar")
        
        while True:
            time.sleep(1)
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Cerrando...")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        try:
            browser.close()
        except:
            pass
        
        try:
            playwright.stop()
        except:
            pass


if __name__ == "__main__":
    neon_live_testing()
