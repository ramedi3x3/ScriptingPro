"""
Verificar qué está mostrando el Chrome controlado por Playwright
"""
# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
import time

print("\n🔍 VERIFICANDO CHROME CONTROLADO\n")

playwright = sync_playwright().start()

try:
    # Conectar al Chrome existente
    browser = playwright.chromium.connect_over_cdp('http://localhost:9222')
    context = browser.contexts[0] if browser.contexts else browser.new_context()
    page = context.pages[0] if context.pages else context.new_page()
    
    print(f"✅ Conectado a Chrome")
    print(f"\nURL actual: {page.url}")
    print(f"Título: {page.title()}")
    
    # Screenshot de lo que REALMENTE se ve
    page.screenshot(path='chrome_real_view.png', full_page=True)
    print(f"\n📸 Screenshot guardado: chrome_real_view.png")
    
    # Obtener contenido HTML
    content = page.content()
    
    # Verificar si es página de error
    if 'ERR_' in content or 'error' in content.lower()[:500]:
        print(f"\n⚠️ PÁGINA DE ERROR DETECTADA")
        print(f"Contenido (primeros 500 chars):")
        print(content[:500])
    else:
        print(f"\n✅ Página parece normal")
        print(f"Longitud HTML: {len(content)} bytes")
    
    # Verificar conectividad desde el navegador
    print(f"\n[*] Verificando conectividad desde navegador...")
    
    can_reach_google = page.evaluate('''async () => {
        try {
            const response = await fetch('https://www.google.com');
            return response.ok;
        } catch (e) {
            return false;
        }
    }''')
    
    print(f"Puede alcanzar Google: {'✅ SÍ' if can_reach_google else '❌ NO'}")
    
    # Ver qué tabs están abiertas
    all_pages = context.pages
    print(f"\n📑 Tabs abiertas: {len(all_pages)}")
    
    for i, p in enumerate(all_pages):
        print(f"  [{i+1}] {p.url} - {p.title()[:50]}")
    
    # Intentar navegar a Google para probar
    print(f"\n[*] Intentando navegar a Google...")
    
    try:
        response = page.goto('https://www.google.com', timeout=10000)
        print(f"  Status: {response.status if response else 'None'}")
        
        page.screenshot(path='google_test.png')
        print(f"  📸 Screenshot de Google guardado")
        
        time.sleep(2)
        
        # Ver contenido
        google_content = page.content()
        if 'google' in google_content.lower()[:200]:
            print(f"  ✅ Google cargó correctamente")
        else:
            print(f"  ❌ Google NO cargó correctamente")
            print(f"  Contenido: {google_content[:200]}")
    
    except Exception as e:
        print(f"  ❌ Error navegando a Google: {e}")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()

finally:
    try:
        playwright.stop()
    except:
        pass

print(f"\n✅ Verificación completada")
print(f"Revisa los screenshots:")
print(f"  - chrome_real_view.png")
print(f"  - google_test.png")
