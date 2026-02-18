"""
CHROME REAL + BUSCAR PROGRAMAS EN HACKERONE
Usa perfil DEFAULT del usuario (todas las cookies/sesiones)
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

def search_hackerone_with_real_chrome():
    """Buscar programas en HackerOne con Chrome REAL del usuario"""
    
    print("\n🔥 CHROME REAL - BÚSQUEDA HACKERONE")
    print("="*70)
    print("Usando TU perfil (todas tus sesiones)")
    print("="*70)
    
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    
    # Cerrar cualquier Chrome abierto
    print("\n[*] Cerrando Chrome existente...")
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], 
                      capture_output=True, timeout=5)
        time.sleep(2)
    except:
        pass
    
    print("[*] Lanzando Chrome REAL con TU perfil...")
    
    # SIN --user-data-dir = usa perfil DEFAULT
    subprocess.Popen([
        chrome_path,
        '--remote-debugging-port=9222',
        '--start-maximized',
    ])
    
    print("Esperando a que Chrome inicie completamente...")
    time.sleep(8)  # Aumentado de 5 a 8 segundos
    
    print("✅ Chrome lanzado con tu perfil DEFAULT\n")
    
    playwright = sync_playwright().start()
    
    print("[*] Conectando a Chrome (puede tardar)...")
    
    # Reintentar conexión
    browser = None
    for attempt in range(3):
        try:
            browser = playwright.chromium.connect_over_cdp('http://localhost:9222')
            break
        except Exception as e:
            if attempt < 2:
                print(f"  Reintento {attempt + 1}/3...")
                time.sleep(3)
            else:
                raise e
    
    try:
        context = browser.contexts[0] if browser.contexts else browser.new_context()
        page = context.pages[0] if context.pages else context.new_page()
        
        print("✅ Playwright conectado - Control total del navegador\n")
        
        # Navegar a HackerOne
        print("[*] Navegando a HackerOne Directory...")
        page.goto('https://hackerone.com/directory/programs', 
                 wait_until='domcontentloaded', timeout=30000)
        
        time.sleep(4)
        
        print("✅ Página cargada\n")
        
        # Screenshot
        page.screenshot(path='hackerone_logged.png')
        print("📸 Screenshot: hackerone_logged.png\n")
        
        # Verificar si está logueado
        print("[*] Verificando sesión...")
        
        is_logged = page.evaluate('''() => {
            // Buscar indicadores de login
            const body = document.body.innerText;
            return !body.includes('Log in') || body.includes('Profile') || body.includes('Settings');
        }''')
        
        if is_logged:
            print("✅ Sesión activa detectada\n")
        else:
            print("⚠️  No detecté sesión - pero puede estar logueado")
            print("   Continúo con búsqueda...\n")
        
        # Scroll para cargar más programas
        print("[*] Cargando programas (scroll)...")
        
        for i in range(3):
            page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            time.sleep(1)
        
        print("✅ Programas cargados\n")
        
        # Extraer programas
        print("[*] Extrayendo programas...\n")
        
        programs = page.evaluate('''() => {
            const results = [];
            
            // Buscar todos los links de programas
            const links = document.querySelectorAll('a[href^="/"]');
            
            links.forEach(link => {
                const href = link.getAttribute('href');
                
                // Filtrar solo programas (no /directory, /hacktivity, etc)
                if (href && 
                    !href.includes('directory') && 
                    !href.includes('hacktivity') &&
                    !href.includes('leaderboard') &&
                    href.split('/').length === 2) {
                    
                    const name = href.replace('/', '');
                    
                    if (name && name.length > 2) {
                        // Obtener texto del elemento padre para info
                        const parentText = link.closest('div, article, li')?.innerText || '';
                        
                        results.push({
                            name: name,
                            url: `https://hackerone.com${href}`,
                            context: parentText.substring(0, 300)
                        });
                    }
                }
            });
            
            // Eliminar duplicados
            const unique = [];
            const seen = new Set();
            
            results.forEach(prog => {
                if (!seen.has(prog.name)) {
                    seen.add(prog.name);
                    unique.push(prog);
                }
            });
            
            return unique;
        }''')
        
        print(f"✅ {len(programs)} programas únicos encontrados\n")
        
        # Filtrar por programas nuevos/con pocos reportes
        print("[*] Filtrando programas prometedores...\n")
        
        promising = []
        
        for prog in programs:
            context = prog['context'].lower()
            
            # Buscar indicadores de programa nuevo/sin reportes
            is_new = any(keyword in context for keyword in [
                '2025', '2026', 'new', 'launched', 'recent'
            ])
            
            has_zero_reports = '0 reports' in context or 'no reports' in context
            
            has_bounty = '$' in context or 'bounty' in context
            
            # Filtrar programas muy conocidos/antiguos
            is_old = any(keyword in prog['name'].lower() for keyword in [
                'google', 'facebook', 'twitter', 'microsoft', 
                'apple', 'amazon', 'netflix'
            ])
            
            if (is_new or has_zero_reports or not is_old) and has_bounty:
                promising.append(prog)
        
        if not promising:
            # Si no encontramos con filtros, tomar primeros 15
            print("  ⚠️  Filtro automático no encontró resultados")
            print("  → Usando primeros 15 programas\n")
            promising = programs[:15]
        
        print(f"✅ {len(promising)} programas seleccionados como prometedores\n")
        
        # Mostrar primeros 10
        print("🎯 PROGRAMAS SELECCIONADOS:\n")
        
        for i, prog in enumerate(promising[:10], 1):
            print(f"  [{i}] {prog['name']}")
            if '0 reports' in prog['context'].lower():
                print(f"      ⭐ Posiblemente 0 reportes")
            print()
        
        # Guardar
        with open('hackerone_programs_found.json', 'w') as f:
            json.dump(promising, f, indent=2)
        
        print(f"💾 Lista completa guardada: hackerone_programs_found.json")
        
        # Analizar el primero en detalle
        if promising:
            first = promising[0]
            
            print(f"\n{'='*70}")
            print(f"🔍 ANALIZANDO: {first['name']}")
            print(f"{'='*70}\n")
            
            print(f"[*] Navegando a programa...")
            page.goto(first['url'], wait_until='domcontentloaded', timeout=20000)
            
            time.sleep(3)
            
            # Screenshot
            page.screenshot(path=f"program_{first['name']}.png")
            print(f"📸 Screenshot guardado\n")
            
            # Extraer detalles
            details = page.evaluate('''() => {
                const body = document.body.innerText;
                
                return {
                    has_bounty: body.includes('$') || body.toLowerCase().includes('bounty'),
                    in_scope: body.toLowerCase().includes('scope'),
                    full_text: body.substring(0, 2000)
                };
            }''')
            
            print(f"  Bounty: {'✅' if details['has_bounty'] else '❌'}")
            print(f"  Scope visible: {'✅' if details['in_scope'] else '❌'}")
            print(f"\n  Texto preview:")
            print(f"  {details['full_text'][:400]}...\n")
            
            print(f"{'='*70}")
            print(f"🎯 RECOMENDACIÓN: Empezar con {first['name']}")
            print(f"{'='*70}\n")
            
            return first
        
        return None
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None
    
    finally:
        print(f"\n⏳ Chrome permanece abierto...")
        print(f"   Puedes revisar manualmente los programas")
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
    best = search_hackerone_with_real_chrome()
    
    if best:
        print(f"\n🚀 PRÓXIMO PASO:")
        print(f"   Reconocimiento: python scriptingpro.py reconocer -d {best['name']}")
        print(f"   O atacar directo: python atacar_{best['name']}.py")
