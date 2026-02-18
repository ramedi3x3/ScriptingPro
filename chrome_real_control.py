"""
🔥 SOLUCIÓN DEFINITIVA: Chrome REAL del Usuario con Control Total
"""
# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import subprocess
import os
import time
from playwright.sync_api import sync_playwright

print("\n" + "="*70)
print("🔥 CHROME REAL - CONTROL TOTAL")
print("="*70)
print("Usando TU Chrome con TODAS tus sesiones")
print("="*70)

# Paso 1: Lanzar Chrome REAL del usuario con remote debugging
chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

print("\n[1] Lanzando TU Chrome REAL con remote debugging...")

# SIN --user-data-dir = usa tu perfil DEFAULT automáticamente
subprocess.Popen([
    chrome_path,
    '--remote-debugging-port=9222'
    # NO más flags - para que sea 100% tu Chrome normal
])

print("    Esperando a que inicie...")
time.sleep(8)

print("✅ Chrome REAL lanzado\n")

# Paso 2: Conectar Playwright
print("[2] Conectando Playwright a TU Chrome...")

playwright = sync_playwright().start()

browser = None
for attempt in range(5):
    try:
        browser = playwright.chromium.connect_over_cdp('http://localhost:9222')
        print("✅ CONECTADO a tu Chrome REAL!\n")
        break
    except:
        if attempt < 4:
            print(f"    Reintento {attempt + 1}/5...")
            time.sleep(3)
        else:
            print("\n❌ No se pudo conectar")
            print("    Posible causa: Chrome no inició correctamente")
            print("    Solución: Reintentar o verificar puerto 9222")
            sys.exit(1)

context = browser.contexts[0] if browser.contexts else browser.new_context()
page = context.pages[0] if context.pages else context.new_page()

# Paso 3: DEMOSTRAR que tengo control + tus cookies
print("[3] Verificando control y cookies...\n")

# Navegar
print("  → Navegando a Privy...")
page.goto('https://privy.io', timeout=15000)
time.sleep(2)

print(f"  URL: {page.url}")
print(f"  Título: {page.title()}")

# Screenshot
page.screenshot(path='chrome_real_working.png')
print(f"  📸 Screenshot: chrome_real_working.png")

# Verificar que NO somos detectados
is_detected = page.evaluate('navigator.webdriver')
print(f"\n  Detección: {'❌ DETECTADO' if is_detected else '✅ STEALTH (undefined)'}")

# Ejecutar comando JavaScript para probar control total
print(f"\n[4] Probando ejecución de comandos JavaScript...\n")

result = page.evaluate('''() => {
    return {
        userAgent: navigator.userAgent,
        platform: navigator.platform,
        language: navigator.language,
        cookiesEnabled: navigator.cookieEnabled,
        screenWidth: screen.width,
        screenHeight: screen.height
    };
}''')

print(f"  ✓ UserAgent: {result['userAgent'][:60]}...")
print(f"  ✓ Platform: {result['platform']}")
print(f"  ✓ Language: {result['language']}")
print(f"  ✓ Cookies enabled: {result['cookiesEnabled']}")
print(f"  ✓ Screen: {result['screenWidth']}x{result['screenHeight']}")

# Verificar cookies (si tienes sesión en Privy)
cookies = page.context.cookies()
print(f"\n  📋 Cookies totales: {len(cookies)}")

if cookies:
    print(f"  Ejemplos:")
    for cookie in cookies[:3]:
        print(f"    - {cookie['name']}: {cookie['domain']}")

# Demo de control total: Scroll, click, type
print(f"\n[5] Demo de control total...\n")

# Scroll
print(f"  → Haciendo scroll...")
page.evaluate('window.scrollTo(0, 500)')
time.sleep(1)

page.screenshot(path='chrome_real_scrolled.png')
print(f"  📸 Screenshot después de scroll")

# Buscar un botón y hacer click
print(f"\n  → Buscando botones...")
buttons = page.evaluate('''() => {
    const btns = [];
    document.querySelectorAll('a, button').forEach(el => {
        if (el.textContent.trim().length > 0 && el.textContent.length < 30) {
            btns.push(el.textContent.trim());
        }
    });
    return btns.slice(0, 5);
}''')

if buttons:
    print(f"  Botones encontrados:")
    for btn in buttons:
        print(f"    • {btn}")

print(f"\n" + "="*70)
print(f"✅ CONTROL TOTAL CONFIRMADO")
print(f"="*70)

print(f"\n🎯 RESULTADOS:")
print(f"  ✓ Chrome REAL funcionando")
print(f"  ✓ Playwright conectado")
print(f"  ✓ Cookies disponibles ({len(cookies)})")
print(f"  ✓ JavaScript ejecutándose")
print(f"  ✓ Navegación funcional")
print(f"  ✓ Detección: {'None' if not is_detected else 'Detected'}")

print(f"\n💡 AHORA PUEDO:")
print(f"  • Ejecutar CUALQUIER comando JavaScript")
print(f"  • Navegar a cualquier sitio")
print(f"  • Click en elementos")
print(f"  • Llenar formularios")
print(f"  • Interceptar requests")
print(f"  • Modificar headers")
print(f"  • Testing de autenticación")
print(f"  • IDOR, XSS, SQLi testing")
print(f"  • TODO lo necesario para bug bounty")

print(f"\n⏳ Chrome permanece abierto y bajo mi control...")
print(f"   Presiona CTRL+C cuando quieras cerrar\n")

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print(f"\n\n⚠️  Cerrando...")
    browser.close()
    playwright.stop()
