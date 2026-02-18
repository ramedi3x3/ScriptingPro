"""
👻 DEMO: CONTROL AUTOMÁTICO DE BRAVE
Verás el navegador moverse solo - ES MÁGICO!
"""

import sys, io, subprocess, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except ImportError:
    print("ERROR: Instala DrissionPage primero")
    print("pip install DrissionPage")
    sys.exit(1)


def magic_demo():
    """Demostración mágica de control automático"""
    
    print("="*70)
    print("👻 PREPARANDO MAGIA...")
    print("="*70)
    
    # Verificar Brave
    print("\n[1/3] Verificando que Brave esté abierto...")
    tasklist = subprocess.run(['tasklist'], capture_output=True, text=True).stdout
    
    if 'brave.exe' not in tasklist:
        print("❌ Brave no está abierto")
        print("✅ SOLUCIÓN: Abre Brave manualmente primero")
        return
    
    print("✅ Brave detectado\n")
    
    # Conectar
    print("[2/3] Conectando a Brave...")
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    
    try:
        page = ChromiumPage(addr_or_opts=co)
        print("✅ CONECTADO!\n")
    except Exception as e:
        print(f"❌ Error: {e}")
        return
    
    # ¡AHORA LA MAGIA! 🎩✨
    print("="*70)
    print("✨ ¡COMIENZA LA MAGIA! ✨")
    print("="*70)
    print("\n¡Mira el navegador! Se está moviendo solo...\n")
    
    time.sleep(1)
    
    # Paso 1: Google
    print("🌐 [PASO 1] Navegando a Google...")
    page.get('https://www.google.com', timeout=10)
    time.sleep(2)
    
    print(f"   ✅ Llegamos a: {page.title}")
    
    # Paso 2: Scroll
    print("\n📜 [PASO 2] Haciendo scroll automático...")
    for i in range(3):
        scroll = 200 * (i+1)
        page.run_js(f'window.scrollTo(0, {scroll})')
        print(f"   ↓ Scroll a {scroll}px")
        time.sleep(0.5)
    
    # Paso 3: HackerOne
    print("\n🎯 [PASO 3] Navegando a HackerOne...")
    page.get('https://hackerone.com/directory/programs', timeout=10)
    time.sleep(2)
    
    print(f"   ✅ Llegamos a: {page.title}")
    
    # Paso 4: Scroll suave
    print("\n🌊 [PASO 4] Scroll suave como humano...")
    for i in range(5):
        page.run_js(f'window.scrollBy(0, {100 + i*50})')
        time.sleep(0.3)
    
    # Paso 5: Screenshot
    print("\n📸 [PASO 5] Capturando screenshot...")
    page.get_screenshot(path='hackerone_magic.png')
    print("   ✅ Guardado: hackerone_magic.png")
    
    # Paso 6: Extraer datos
    print("\n🔍 [PASO 6] Extrayendo datos de la página...")
    
    title = page.title
    url = page.url
    
    print(f"   📋 Título: {title}")
    print(f"   🌐 URL: {url}")
    
    # Buscar links
    links = page.run_js('''
        (() => {
            const links = [];
            document.querySelectorAll('a').forEach(a => {
                if (a.href.includes('hackerone.com') && a.textContent.trim()) {
                    links.push(a.textContent.trim());
                }
            });
            return links.slice(0, 5);
        })()
    ''')
    
    if links:
        print(f"\n   🔗 Primeros links encontrados:")
        for link in links:
            print(f"      → {link}")
    
    # Paso 7: Volver a Google
    print("\n↩️  [PASO 7] Volviendo a Google...")
    page.get('https://www.google.com')
    time.sleep(1)
    
    # Paso 8: Buscar en Google
    print("\n🔎 [PASO 8] Buscando en Google...")
    
    search_box = page.ele('@name=q')
    if search_box:
        print("   ⌨️  Escribiendo: 'bug bounty programs'")
        search_box.input('bug bounty programs')
        time.sleep(1)
        
        print("   ⏎ Presionando ENTER...")
        search_box.input('\n')
        time.sleep(2)
        
        print(f"   ✅ Resultados: {page.title}")
    
    # FIN
    print("\n" + "="*70)
    print("✨ ¡MAGIA COMPLETADA! ✨")  
    print("="*70)
    print("""
¿Viste cómo el navegador se movía solo?

Eso es DrissionPage en acción:
✅ Puedes controlar el navegador desde Python
✅ Hacer scroll, clicks, escribir texto
✅ Extraer datos
✅ Tomar screenshots
✅ Ejecutar JavaScript

¡Así automatizaremos el bug hunting! 🚀
    """)
    
    print("\n⏳ Navegador permanece abierto...")
    print("   Presiona CTRL+C para cerrar\n")
    
    # Mantener
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n👋 ¡Adiós!")


if __name__ == "__main__":
    magic_demo()
