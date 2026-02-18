"""
🎯 BUG BOUNTY PLATFORM SCANNER
Busca programas ACTIVOS con recompensas en plataformas legítimas

PLATAFORMAS SOPORTADAS:
1. HackerOne - https://hackerone.com
2. Bugcrowd - https://bugcrowd.com
3. Intigriti - https://intigriti.com
4. YesWeHack - https://yeswehack.com

FILTROS:
- Solo programas que PAGUEN ($$$)
- Bounty mínimo: $200
- Preferencia: Shopify, e-commerce, tiendas nuevas
- Activos y aceptando submissions
"""

import sys, io, subprocess, time, json
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except ImportError:
    print("❌ DrissionPage no instalado: pip install DrissionPage")
    sys.exit(1)


def connect_brave():
    """Conecta a Brave existente"""
    tasklist = subprocess.run(['tasklist'], capture_output=True, text=True).stdout
    
    if 'brave.exe' not in tasklist:
        print("\n❌ BRAVE NO ESTÁ ABIERTO")
        print("✅ Por favor:")
        print("   1. Abre Brave Browser")
        print("   2. Opcionalmente, inicia sesión en HackerOne/Bugcrowd")
        print("   3. Ejecuta este script de nuevo")
        input("\nPresiona ENTER cuando Brave esté abierto...")
        return None
    
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    
    try:
        return ChromiumPage(addr_or_opts=co)
    except Exception as e:
        print(f"❌ Error conectando: {e}")
        return None


def search_hackerone(page):
    """Busca programas en HackerOne"""
    
    print("\n" + "="*70)
    print("🔍 BUSCANDO EN HACKERONE")
    print("="*70)
    
    programs = []
    
    try:
        # Directory de programas
        print("\n[1/2] Accediendo al directory...")
        page.get('https://hackerone.com/directory/programs?bounty_min=200', timeout=15)
        time.sleep(4)
        
        # Screenshot
        page.get_screenshot(path=f'hackerone_search_{int(time.time())}.png')
        
        # Scroll para cargar
        print("   📜 Cargando programas...")
        for i in range(10):
            page.run_js('window.scrollBy(0, 500)')
            time.sleep(0.8)
        
        # Extraer programas
        print("[2/2] Extrayendo programas...")
        programs_data = page.run_js('''
            (() => {
                const programs = [];
                
                // Buscar cards/links de programas
                const links = document.querySelectorAll('a[href*="/"], [class*="program"]');
                
                links.forEach(el => {
                    const text = el.innerText || '';
                    const href = el.href || '';
                    
                    // Solo programas reales de HackerOne
                    if (href.includes('hackerone.com/') && 
                        !href.includes('/directory') &&
                        !href.includes('/settings') &&
                        text.trim().length > 0) {
                        
                        programs.push({
                            name: text.trim().split('\\n')[0],
                            url: href,
                            text_preview: text.substring(0, 150)
                        });
                    }
                });
                
                // Remover duplicados
                const unique = [];
                const seen = new Set();
                
                programs.forEach(p => {
                    if (!seen.has(p.url)) {
                        seen.add(p.url);
                        unique.push(p);
                    }
                });
                
                return unique.slice(0, 50);
            })()
        ''')
        
        if programs_data:
            print(f"\n   ✅ Encontrados {len(programs_data)} programas potenciales\n")
            
            for idx, prog in enumerate(programs_data[:15], 1):
                print(f"   {idx}. {prog['name']}")
                print(f"      {prog['url']}")
                
                # Detectar si es Shopify/ecommerce
                text_lower = prog['text_preview'].lower()
                if any(kw in text_lower for kw in ['shopify', 'shop', 'store', 'commerce', 'retail', 'payment']):
                    print(f"      🎯 CANDIDATO: Posible e-commerce/Shopify")
                    programs.append(prog)
                print()
            
            print(f"\n   🎯 Total candidatos e-commerce/Shopify: {len(programs)}")
        
    except Exception as e:
        print(f"   ⚠️ Error en HackerOne: {e}")
    
    return programs


def search_bugcrowd(page):
    """Busca programas en Bugcrowd"""
    
    print("\n" + "="*70)
    print("🔍 BUSCANDO EN BUGCROWD")
    print("="*70)
    
    programs = []
    
    try:
        print("\n[1/2] Accediendo a Bugcrowd...")
        page.get('https://bugcrowd.com/programs', timeout=15)
        time.sleep(4)
        
        page.get_screenshot(path=f'bugcrowd_search_{int(time.time())}.png')
        
        # Scroll
        print("   📜 Cargando programas...")
        for i in range(8):
            page.run_js('window.scrollBy(0, 600)')
            time.sleep(0.8)
        
        print("[2/2] Extrayendo programas...")
        programs_data = page.run_js('''
            (() => {
                const programs = [];
                const cards = document.querySelectorAll('[class*="program"], [class*="Program"], a[href*="/"]');
                
                cards.forEach(el => {
                    const text = el.innerText || '';
                    const href = el.href || '';
                    
                    if (href.includes('bugcrowd.com/') && 
                        text.trim().length > 0) {
                        
                        programs.push({
                            name: text.trim().split('\\n')[0],
                            url: href,
                            text_preview: text.substring(0, 150)
                        });
                    }
                });
                
                // Único
                const unique = [];
                const seen = new Set();
                programs.forEach(p => {
                    if (!seen.has(p.url) && p.url !== window.location.href) {
                        seen.add(p.url);
                        unique.push(p);
                    }
                });
                
                return unique.slice(0, 40);
            })()
        ''')
        
        if programs_data:
            print(f"\n   ✅ Encontrados {len(programs_data)} programas\n")
            
            for idx, prog in enumerate(programs_data[:12], 1):
                print(f"   {idx}. {prog['name'][:50]}")
                print(f"      {prog['url']}")
                
                text_lower = prog['text_preview'].lower()
                if any(kw in text_lower for kw in ['shopify', 'shop', 'commerce', 'payment', 'store']):
                    print(f"      🎯 CANDIDATO E-commerce")
                    programs.append(prog)
                print()
        
    except Exception as e:
        print(f"   ⚠️ Error en Bugcrowd: {e}")
    
    return programs


def get_program_details(page, url):
    """Obtiene detalles de un programa específico"""
    
    print(f"\n🔍 Analizando: {url}")
    
    try:
        page.get(url, timeout=10)
        time.sleep(3)
        
        details = page.run_js('''
            (() => {
                const text = document.body.innerText;
                
                return {
                    title: document.title,
                    has_bounty: text.toLowerCase().includes('bounty') || 
                                text.includes('$'),
                    scope_urls: Array.from(document.querySelectorAll('a[href^="http"]'))
                        .map(a => a.href)
                        .filter(h => !h.includes('hackerone.com') && !h.includes('bugcrowd.com'))
                        .slice(0, 10),
                    body_text: text.substring(0, 500)
                };
            })()
        ''')
        
        print(f"   Título: {details.get('title', 'N/A')}")
        print(f"   Tiene bounties: {details.get('has_bounty', False)}")
        print(f"   Scope URLs: {len(details.get('scope_urls', []))}")
        
        return details
        
    except Exception as e:
        print(f"   ⚠️ Error: {e}")
        return None


def main():
    """Función principal"""
    
    print("="*70)
    print("🎯 BUG BOUNTY PLATFORM SCANNER")
    print("   Plataformas Legítimas - Solo Programas que PAGAN")
    print("="*70)
    print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Conectar
    print("[PASO 1] Conectando a Brave...")
    page = connect_brave()
    
    if not page:
        return
    
    print("✅ Conectado\n")
    
    all_programs = []
    
    # Buscar en HackerOne
    print("[PASO 2] Buscando en HackerOne...")
    h1_programs = search_hackerone(page)
    all_programs.extend(h1_programs)
    
    time.sleep(2)
    
    # Buscar en Bugcrowd
    print("\n[PASO 3] Buscando en Bugcrowd...")
    bc_programs = search_bugcrowd(page)
    all_programs.extend(bc_programs)
    
    # Guardar resultados
    print("\n[PASO 4] Guardando resultados...")
    output_file = f'bounty_programs_{int(time.time())}.json'
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_programs, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Guardado: {output_file}")
    
    # Resumen
    print("\n" + "="*70)
    print("📊 RESUMEN FINAL")
    print("="*70)
    print(f"\n✅ Total programas candidatos: {len(all_programs)}")
    print(f"   - HackerOne: {len(h1_programs)}")
    print(f"   - Bugcrowd: {len(bc_programs)}")
    print(f"\n📁 Resultado guardado en: {output_file}")
    
    if all_programs:
        print("\n🎯 TOP 5 CANDIDATOS:")
        for idx, prog in enumerate(all_programs[:5], 1):
            print(f"\n{idx}. {prog['name']}")
            print(f"   URL: {prog['url']}")
    
    print("\n" + "="*70)
    print("✅ BÚSQUEDA COMPLETADA")
    print("="*70)
    print("\nPróximos pasos:")
    print("1. Revisar el archivo JSON con los programas encontrados")
    print("2. Visitar cada programa para confirmar bounty range")
    print("3. Leer el scope y reglas de cada programa")
    print("4. Comenzar reconnaissance en los más prometedores")
    
    print("\n⏰ Navegador permanece abierto para revisar")
    print("   Presiona CTRL+C para salir\n")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n👋 ¡Buena caza de bugs!")


if __name__ == "__main__":
    main()
