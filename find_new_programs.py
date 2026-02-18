"""
🔍 FIND NEW BUG BOUNTY PROGRAMS WITH 0 REPORTS
Usar Chrome REAL para buscar en HackerOne
"""

import subprocess
import os
import time
from playwright.sync_api import sync_playwright

def find_new_programs():
    """Buscar programas nuevos en HackerOne con Chrome REAL"""
    
    print("\n🔍 BUSCANDO PROGRAMAS NUEVOS - 0 REPORTES")
    print("="*70)
    
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    
    print("\n[*] Lanzando Chrome REAL...")
    
    # Lanzar Chrome
    subprocess.Popen([
        chrome_path,
        '--remote-debugging-port=9222',
        '--user-data-dir=' + os.path.join(os.path.expanduser("~"), "chrome_h1_search"),
        '--start-maximized',
        'https://hackerone.com/directory/programs'
    ])
    
    time.sleep(5)
    
    print("✅ Chrome abierto en HackerOne Directory\n")
    
    # Conectar Playwright
    playwright = sync_playwright().start()
    
    try:
        browser = playwright.chromium.connect_over_cdp('http://localhost:9222')
        context = browser.contexts[0] if browser.contexts else browser.new_context()
        page = context.pages[0] if context.pages else context.new_page()
        
        print("✅ Playwright conectado\n")
        
        print("="*70)
        print("📋 INSTRUCCIONES PARA USUARIO:")
        print("="*70)
        print("\n1. En el navegador Chrome que se abrió:")
        print("   - Ve a la pestaña 'Directory'")
        print("   - Filtros a aplicar:")
        print("     ✓ Launch Date: 2025 - 2026 (más recientes)")
        print("     ✓ Disclosed Reports: 0")
        print("     ✓ Managed: Any")
        print("     ✓ Bounty: Offers Bounties")
        print("\n2. Ordena por:")
        print("   - Launch Date (Newest first)")
        print("   O")
        print("   - Maximum Bounty (High to Low)")
        print("\n3. Busca programas que:")
        print("   ✓ Tengan scope amplio")
        print("   ✓ NO requieran login (preferiblemente)")
        print("   ✓ Sean tech/fintech/crypto")
        print("\n4. Cuando encuentres 3-5 buenos candidatos:")
        print("   - Escribe sus nombres aquí")
        
        print("\n" + "="*70)
        print("⏳ ESPERANDO LISTA DE PROGRAMAS...")
        print("="*70)
        
        programs = []
        
        print("\n📝 Ingresa nombres de programas (uno por línea)")
        print("   Escribe 'done' cuando termines:\n")
        
        while True:
            program = input("Programa: ").strip()
            
            if program.lower() == 'done':
                break
            
            if program:
                programs.append(program)
                print(f"  ✓ Agregado: {program}")
        
        if programs:
            print(f"\n✅ {len(programs)} programas seleccionados:")
            for i, prog in enumerate(programs, 1):
                print(f"  {i}. {prog}")
            
            # Guardar
            with open('new_programs_list.txt', 'w') as f:
                for prog in programs:
                    f.write(f"{prog}\n")
            
            print(f"\n💾 Lista guardada en: new_programs_list.txt")
            
            # Ahora vamos a cada programa para obtener detalles
            print(f"\n🔍 Obteniendo detalles de cada programa...")
            
            program_details = []
            
            for program in programs:
                print(f"\n[*] Analizando: {program}")
                
                # Buscar el programa
                search_url = f"https://hackerone.com/{program}"
                
                try:
                    page.goto(search_url, wait_until='domcontentloaded', timeout=15000)
                    time.sleep(3)
                    
                    # Extraer información
                    title = page.title()
                    url = page.url
                    
                    print(f"  URL: {url}")
                    print(f"  Título: {title}")
                    
                    # Screenshot
                    page.screenshot(path=f'program_{program.replace("/", "_")}.png')
                    print(f"  📸 Screenshot guardado")
                    
                    # Intentar extraer scope
                    try:
                        # Esperar a que cargue la página
                        time.sleep(2)
                        
                        # Buscar scope info
                        scope_text = page.evaluate('''() => {
                            const scopeElements = document.querySelectorAll('[class*="scope"], [class*="Scope"]');
                            return Array.from(scopeElements).map(el => el.innerText).join('\\n');
                        }''')
                        
                        if scope_text:
                            print(f"  Scope encontrado:")
                            print(f"    {scope_text[:200]}...")
                    
                    except:
                        pass
                    
                    program_details.append({
                        'name': program,
                        'url': url,
                        'title': title
                    })
                
                except Exception as e:
                    print(f"  ✗ Error: {str(e)[:50]}")
                
                time.sleep(2)
            
            # Guardar detalles
            import json
            with open('new_programs_details.json', 'w') as f:
                json.dump(program_details, f, indent=2)
            
            print(f"\n💾 Detalles guardados en: new_programs_details.json")
            
            print(f"\n" + "="*70)
            print(f"✅ BÚSQUEDA COMPLETADA")
            print(f"="*70)
            print(f"\nProgramas encontrados: {len(programs)}")
            print(f"\n🎯 PRÓXIMO PASO:")
            print(f"  - Elegir el programa más prometedor")
            print(f"  - Iniciar reconocimiento con scriptingpro.py")
            print(f"  - Testing con Chrome REAL")
        
        else:
            print("\n⚠️  No se ingresaron programas")
        
        # Mantener abierto
        print(f"\n⏳ Navegador permanece abierto...")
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
    find_new_programs()
