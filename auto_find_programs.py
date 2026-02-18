"""
🔍 AUTO-SEARCH NEW BUG BOUNTY PROGRAMS
Control total del navegador para buscar automáticamente
"""

import subprocess
import os
import time
from playwright.sync_api import sync_playwright
import json

def auto_search_programs():
    """Buscar automáticamente programas nuevos con 0 reports"""
    
    print("\n🤖 BÚSQUEDA AUTOMÁTICA - PROGRAMAS NUEVOS")
    print("="*70)
    
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    
    print("\n[*] Lanzando Chrome con control total...")
    
    subprocess.Popen([
        chrome_path,
        '--remote-debugging-port=9222',
        '--user-data-dir=' + os.path.join(os.path.expanduser("~"), "chrome_h1_auto"),
        '--start-maximized',
    ])
    
    time.sleep(5)
    
    playwright = sync_playwright().start()
    
    try:
        browser = playwright.chromium.connect_over_cdp('http://localhost:9222')
        context = browser.contexts[0] if browser.contexts else browser.new_context()
        page = context.pages[0] if context.pages else context.new_page()
        
        print("✅ Control del navegador obtenido\n")
        
        # Ir a HackerOne directory
        print("[*] Navegando a HackerOne Directory...")
        page.goto('https://hackerone.com/directory/programs', wait_until='domcontentloaded', timeout=30000)
        
        time.sleep(3)
        
        print("✅ Página cargada")
        
        # Screenshot inicial
        page.screenshot(path='hackerone_directory.png')
        print("📸 Screenshot: hackerone_directory.png\n")
        
        # Extraer programas de la página
        print("[*] Extrayendo programas de la página actual...")
        
        # Esperar a que carguen los programas
        time.sleep(3)
        
        # Intentar extraer información de programas
        programs_data = page.evaluate('''() => {
            const programs = [];
            
            // Buscar elementos de programa (pueden variar según el HTML de HackerOne)
            const programElements = document.querySelectorAll('[class*="program"], [data-testid*="program"], article, [class*="card"]');
            
            programElements.forEach(el => {
                const text = el.innerText;
                const links = el.querySelectorAll('a');
                
                // Buscar nombre del programa
                let name = '';
                let url = '';
                
                links.forEach(link => {
                    const href = link.getAttribute('href');
                    if (href && href.includes('/')) {
                        const parts = href.split('/').filter(p => p);
                        if (parts.length > 0 && !parts[0].includes('?')) {
                            name = parts[parts.length - 1];
                            url = href;
                        }
                    }
                });
                
                if (name && text) {
                    // Verificar si menciona reports
                    const hasZeroReports = text.includes('0 reports') || 
                                          text.includes('No reports') ||
                                          !text.match(/\\d+ reports/);
                    
                    // Verificar si ofrece bounty
                    const offersBounty = text.toLowerCase().includes('bounty') ||
                                        text.includes('$');
                    
                    programs.push({
                        name: name,
                        url: url,
                        text_preview: text.substring(0, 200),
                        likely_zero_reports: hasZeroReports,
                        offers_bounty: offersBounty
                    });
                }
            });
            
            return programs;
        }''')
        
        print(f"\n✓ {len(programs_data)} programas encontrados en página\n")
        
        # Filtrar los más prometedores
        promising = []
        
        for prog in programs_data:
            # Filtrar por 0 reportes y bounty
            if prog.get('likely_zero_reports') and prog.get('offers_bounty'):
                promising.append(prog)
                print(f"  🎯 {prog['name']}")
                print(f"     Zero reports: {prog['likely_zero_reports']}")
                print(f"     Has bounty: {prog['offers_bounty']}")
                print(f"     Preview: {prog['text_preview'][:100]}...")
                print()
        
        if not promising:
            print("\n⚠️  No se encontraron programas con filtro automático")
            print("   Usando todos los programas encontrados...\n")
            promising = programs_data[:10]  # Primeros 10
        
        # Tomar los primeros 5 más prometedores
        selected = promising[:5]
        
        print(f"\n✅ {len(selected)} PROGRAMAS SELECCIONADOS:\n")
        
        for i, prog in enumerate(selected, 1):
            print(f"  [{i}] {prog['name']}")
        
        # Guardar
        with open('auto_selected_programs.json', 'w') as f:
            json.dump(selected, f, indent=2)
        
        print(f"\n💾 Guardado en: auto_selected_programs.json")
        
        # Ahora visitar cada programa para obtener detalles
        print(f"\n🔍 Obteniendo detalles de cada programa...\n")
        
        detailed_programs = []
        
        for prog in selected:
            name = prog['name']
            print(f"\n{'='*70}")
            print(f"📋 Analizando: {name}")
            print(f"{'='*70}")
            
            try:
                # Construir URL
                if prog['url'].startswith('http'):
                    url = prog['url']
                else:
                    url = f"https://hackerone.com/{name}"
                
                print(f"  URL: {url}")
                
                # Navegar
                response = page.goto(url, wait_until='domcontentloaded', timeout=20000)
                
                time.sleep(3)
                
                # Screenshot
                page.screenshot(path=f'program_{name.replace("/", "_")}.png')
                print(f"  📸 Screenshot guardado")
                
                # Extraer scope
                scope_info = page.evaluate('''() => {
                    // Buscar scope
                    const scopeElements = document.querySelectorAll('[class*="scope"], [class*="Scope"], [class*="asset"]');
                    const scopeTexts = Array.from(scopeElements).map(el => el.innerText).join('\\n');
                    
                    // Buscar bounty info
                    const bountyElements = document.querySelectorAll('[class*="bounty"], [class*="Bounty"], [class*="reward"]');
                    const bountyTexts = Array.from(bountyElements).map(el => el.innerText).join('\\n');
                    
                    return {
                        scope: scopeTexts.substring(0, 500),
                        bounty: bountyTexts.substring(0, 300)
                    };
                }''')
                
                if scope_info['scope']:
                    print(f"\n  📍 Scope:")
                    print(f"    {scope_info['scope'][:200]}...")
                
                if scope_info['bounty']:
                    print(f"\n  💰 Bounty:")
                    print(f"    {scope_info['bounty'][:150]}...")
                
                detailed_programs.append({
                    'name': name,
                    'url': url,
                    'scope_preview': scope_info['scope'][:500],
                    'bounty_preview': scope_info['bounty'][:300]
                })
                
                time.sleep(2)
            
            except Exception as e:
                print(f"  ✗ Error: {str(e)[:100]}")
        
        # Guardar detalles
        with open('programs_detailed.json', 'w') as f:
            json.dump(detailed_programs, f, indent=2)
        
        print(f"\n\n{'='*70}")
        print(f"✅ BÚSQUEDA AUTOMÁTICA COMPLETADA")
        print(f"{'='*70}")
        
        print(f"\n📊 Resultados:")
        print(f"  - Programas encontrados: {len(programs_data)}")
        print(f"  - Prometedores: {len(promising)}")
        print(f"  - Seleccionados: {len(selected)}")
        print(f"  - Con detalles: {len(detailed_programs)}")
        
        print(f"\n💾 Archivos generados:")
        print(f"  - auto_selected_programs.json")
        print(f"  - programs_detailed.json")
        print(f"  - {len(selected)} screenshots")
        
        # Seleccionar el MEJOR para empezar
        if detailed_programs:
            best = detailed_programs[0]
            
            print(f"\n🎯 RECOMENDACIÓN - EMPEZAR CON:")
            print(f"  Programa: {best['name']}")
            print(f"  URL: {best['url']}")
            
            return best
        
        return None
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None
    
    finally:
        print(f"\n⏳ Navegador permanece abierto para revisión manual...")
        print(f"   Presiona CTRL+C para cerrar")
        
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
    best_program = auto_search_programs()
    
    if best_program:
        print(f"\n\n🚀 PRÓXIMO PASO:")
        print(f"   Ejecutar reconocimiento en: {best_program['name']}")
        print(f"   Comando: python scriptingpro.py reconocer -d {best_program['name']}")
