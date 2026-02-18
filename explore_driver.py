"""
Exploración manual de driver.doordash.com con control real del navegador
"""

from playwright.sync_api import sync_playwright
import time
import subprocess
import os

def explore_driver_manually():
    """Explorar driver.doordash.com manualmente con control del navegador"""
    
    print("\n🔍 EXPLORACIÓN MANUAL - driver.doordash.com")
    print("="*70)
    
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    
    print("\n[*] Lanzando Chrome...")
    subprocess.Popen([
        chrome_path,
        '--remote-debugging-port=9222',
        '--user-data-dir=' + os.path.join(os.path.expanduser("~"), "chrome_driver_explore"),
        'https://driver.doordash.com'
    ])
    
    time.sleep(5)
    
    playwright = sync_playwright().start()
    
    try:
        browser = playwright.chromium.connect_over_cdp('http://localhost:9222')
        context = browser.contexts[0] if browser.contexts else browser.new_context()
        page = context.pages[0] if context.pages else context.new_page()
        
        print("✅ Conectado\n")
        
        print(f"URL actual: {page.url}")
        print(f"Título: {page.title()}")
        
        # Esperar carga
        time.sleep(3)
        
        # Capturar screenshot
        page.screenshot(path='driver_doordash_initial.png')
        print("\n📸 Screenshot: driver_doordash_initial.png")
        
        # Analizar página
        content = page.content()
        
        # Buscar formularios
        forms = page.query_selector_all('form')
        print(f"\n📝 Formularios encontrados: {len(forms)}")
        
        # Buscar inputs
        inputs = page.query_selector_all('input')
        print(f"🔤 Inputs encontrados: {len(inputs)}")
        
        for i, inp in enumerate(inputs[:10]):
            input_type = inp.get_attribute('type')
            input_name = inp.get_attribute('name')
            input_id = inp.get_attribute('id')
            
            print(f"  [{i+1}] Type: {input_type}, Name: {input_name}, ID: {input_id}")
        
        # Buscar links
        links = page.query_selector_all('a')
        hrefs = []
        
        for link in links[:20]:
            href = link.get_attribute('href')
            if href and 'driver' in href:
                hrefs.append(href)
        
        print(f"\n🔗 Links relevantes:")
        for href in set(hrefs):
            print(f"  → {href}")
        
        # Buscar JavaScript APIs
        print(f"\n🔍 Buscando JavaScript APIs...")
        
        api_calls = page.evaluate('''() => {
            const apis = [];
            
            // Intentar obtener info del window
            if (window.DD) apis.push('window.DD exists');
            if (window.DoorDash) apis.push('window.DoorDash exists');
            if (window.API_URL) apis.push('API_URL: ' + window.API_URL);
            if (window.config) apis.push('window.config exists');
            
            return apis;
        }''')
        
        if api_calls:
            print(f"  JavaScript globals encontrados:")
            for api in api_calls:
                print(f"  → {api}")
        
        # Intentar navegar a paths comunes
        paths_to_try = [
            '/api',
            '/login',
            '/dashboard',
            '/earnings',
            '/orders',
        ]
        
        print(f"\n🚀 Probando paths comunes...")
        
        for path in paths_to_try:
            url = f"https://driver.doordash.com{path}"
            print(f"\n  Testing: {path}")
            
            try:
                response = page.goto(url, wait_until='domcontentloaded', timeout=10000)
                
                print(f"    Status: {response.status}")
                print(f"    URL final: {page.url}")
                
                if response.status == 200:
                    # Screenshot
                    page.screenshot(path=f'driver_doordash{path.replace("/", "_")}.png')
                    print(f"    📸 Screenshot guardada")
                
                time.sleep(2)
            
            except Exception as e:
                print(f"    ✗ Error: {str(e)[:50]}")
        
        # RESUMEN
        print(f"\n\n{'='*70}")
        print(f"📊 RESUMEN DE EXPLORACIÓN")
        print(f"{'='*70}")
        print(f"\n💡 driver.doordash.com es:")
        
        if "login" in page.url.lower() or len(forms) > 0:
            print(f"  → Portal de login para dashers/drivers")
            print(f"  → {len(forms)} formularios de autenticación")
            print(f"  → Requiere cuenta de dasher para explorar más")
            print(f"\n🎯 PRÓXIMO PASO:")
            print(f"  1. Crear cuenta de dasher (si es gratis)")
            print(f"  2. Login y testing autenticado")
            print(f"  3. Buscar IDOR en driver earnings/orders")
        else:
            print(f"  → Página pública o error")
        
        print(f"\n✅ Exploración completada")
        print(f"   Screenshots guardadas para análisis")
        
        print(f"\n⏳ Navegador permanece abierto...")
        print(f"   Puedes navegar manualmente")
        print(f"   Presiona CTRL+C para cerrar")
        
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
    explore_driver_manually()
