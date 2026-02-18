"""
🎯 HACKERONE TARGET FINDER
Conecta a Brave EXISTENTE y busca programas de bug bounty
"""

import sys, io, subprocess, time, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except ImportError:
    print("ERROR: DrissionPage no instalado")
    print("Instalar con: pip install DrissionPage")
    sys.exit(1)

def connect_brave():
    """Conecta al Brave que ya está abierto"""
    
    # Verificar que Brave esté corriendo
    tasklist = subprocess.run(['tasklist'], capture_output=True, text=True).stdout
    
    if 'brave.exe' not in tasklist:
        print("ERROR: Brave no está corriendo")
        print("SOLUCIÓN: Abre Brave manualmente primero")
        return None
    
    # Configurar
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    
    try:
        page = ChromiumPage(addr_or_opts=co)
        print("✅ Conectado a Brave exitosamente\n")
        return page
    except Exception as e:
        print(f"ERROR al conectar: {e}")
        return None

def find_hackerone_programs():
    """Buscar programas en HackerOne"""
    
    print("="*70)
    print("🎯 HACKERONE TARGET FINDER")
    print("="*70)
    
    page = connect_brave()
    if not page:
        sys.exit(1)
    
    # Navegar a HackerOne
    print("Navegando a HackerOne directory...")
    page.get('https://hackerone.com/directory/programs', timeout=15)
    time.sleep(3)
    
    print(f"✅ Título: {page.title}")
    print(f"✅ URL: {page.url}\n")
    
    # Screenshot
    page.get_screenshot(path='hackerone_directory.png')
    print("📸 Screenshot: hackerone_directory.png\n")
    
    # Extraer programas
    print("="*70)
    print("EXTRAYENDO PROGRAMAS")
    print("="*70)
    
    programs = page.run_js('''
        (() => {
            const programs = [];
            
            // Buscar todas las cards de programas
            const cards = document.querySelectorAll('[class*="program"], [data-test-id*="program"]');
            
            cards.forEach(card => {
                try {
                    // Intentar extraer nombre
                    let name = '';
                    const nameEl = card.querySelector('h3, h2, [class*="name"], [data-test-id*="name"]');
                    if (nameEl) name = nameEl.textContent.trim();
                    
                    // Intentar extraer bounty
                    let bounty = '';
                    const bountyEl = card.querySelector('[class*="bounty"], [class*="reward"]');
                    if (bountyEl) bounty = bountyEl.textContent.trim();
                    
                    // Intentar extraer link
                    let url = '';
                    const linkEl = card.querySelector('a[href*="/"]');
                    if (linkEl) url = linkEl.href;
                    
                    if (name && name.length > 0) {
                        programs.push({
                            name: name,
                            bounty: bounty || 'N/A',
                            url: url || 'N/A'
                        });
                    }
                } catch(e) {}
            });
            
            return programs;
        })()
    ''')
    
    if programs and len(programs) > 0:
        print(f"\n✅ {len(programs)} programas encontrados:\n")
        
        # Filtrar solo los que tienen bounty
        bounty_programs = [p for p in programs if '$' in p.get('bounty', '') or 'bounty' in p.get('bounty', '').lower()]
        
        if bounty_programs:
            print(f"💰 {len(bounty_programs)} con bounties pagados:\n")
            for i, prog in enumerate(bounty_programs[:15], 1):
                print(f"{i}. {prog['name']}")
                print(f"   💰 {prog['bounty']}")
                if prog['url'] != 'N/A':
                    print(f"   🔗 {prog['url']}")
                print()
        else:
            # Mostrar todos
            for i, prog in enumerate(programs[:15], 1):
                print(f"{i}. {prog['name']}")
                if prog['bounty'] != 'N/A':
                    print(f"   💰 {prog['bounty']}")
                if prog['url'] != 'N/A':
                    print(f"   🔗 {prog['url']}")
                print()
        
        # Guardar
        with open('hackerone_programs.json', 'w', encoding='utf-8') as f:
            json.dump(programs, f, indent=2, ensure_ascii=False)
        
        print("\n💾 Guardado: hackerone_programs.json")
    else:
        print("\n⚠️ No se pudieron extraer automáticamente")
        print("   Pero el navegador está abierto en HackerOne")
    
    # Recomendaciones
    print("\n" + "="*70)
    print("🎯 RECOMENDACIONES PARA ELEGIR")
    print("="*70)
    print("""
BUSCA PROGRAMAS CON:
✅ Bounty > $100 (evita VDP)
✅ Scope amplio (api.*, *.example.com)
✅ Response time rápido
✅ Resolved reports > 10 (activo)

BUENOS TARGETS PARA EMPEZAR:
🔥 APIs REST/GraphQL
🔥 Aplicaciones SaaS
🔥 Plataformas crypto/fintech
🔥 E-commerce

EVITAR:
❌ Google, Facebook, Microsoft (muy competidos)
❌ "VDP only" (sin pago)
❌ Scope muy limitado

TÉCNICAS A APLICAR:
1. Reconocimiento agresivo (subdominios, puertos)
2. Fuzzing de endpoints
3. Bypass de 403/401
4. IDOR testing
5. GraphQL introspection
6. Parameter pollution
    """)
    
    print("\n⏳ Navegador permanece abierto...")
    print("   Elige un programa y dime cuál atacamos\n")
    
    # Mantener abierto
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n⚠️ Cerrando...")


if __name__ == "__main__":
    find_hackerone_programs()
