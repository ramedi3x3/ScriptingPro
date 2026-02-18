"""
🔥 SOLUCIÓN PROFESIONAL: Chrome Stealth + Cookies del Usuario
Combina lo mejor: cookies reales + 0% detección
"""
# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import subprocess
import os
import time
import shutil
import sqlite3
from playwright.sync_api import sync_playwright

def copy_chrome_cookies():
    """Copiar cookies de Chrome DEFAULT a perfil stealth"""
    
    print("\n[*] Copiando cookies de Chrome DEFAULT...")
    
    username = os.getenv('USERNAME')
    
    # Rutas
    default_profile = rf"C:\Users\{username}\AppData\Local\Google\Chrome\User Data\Default"
    stealth_profile = rf"C:\Users\{username}\AppData\Local\Temp\chrome_stealth_bugbounty"
    
    # Crear directorio stealth
    stealth_default = os.path.join(stealth_profile, "Default")
    os.makedirs(stealth_default, exist_ok=True)
    
    # Archivos a copiar
    files_to_copy = [
        'Cookies',
        'Preferences',
        'Local State'
    ]
    
    for filename in files_to_copy:
        source = os.path.join(default_profile if filename != 'Local State' else rf"C:\Users\{username}\AppData\Local\Google\Chrome\User Data", filename)
        dest = os.path.join(stealth_default if filename != 'Local State' else stealth_profile, filename)
        
        try:
            if os.path.exists(source):
                # Si es Cookies, cerramos Chrome primero para unlock
                if filename == 'Cookies':
                    print("  → Cerrando Chrome para copiar cookies...")
                    try:
                        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], 
                                     capture_output=True, timeout=5)
                        time.sleep(2)
                    except:
                        pass
                
                shutil.copy2(source, dest)
                print(f"  ✓ {filename} copiado")
            else:
                print(f"  ⚠ {filename} no encontrado (skip)")
        
        except Exception as e:
            print(f"  ✗ Error copiando {filename}: {str(e)[:50]}")
    
    print(f"✅ Cookies copiadas a perfil stealth\n")
    
    return stealth_profile


def launch_stealth_chrome(profile_dir, target_url="https://privy.io"):
    """Lanzar Chrome con perfil stealth + flags anti-detección"""
    
    print("[*] Lanzando Chrome STEALTH...")
    
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    port = 9222
    
    # Flags anti-detección profesionales
    chrome_args = [
        chrome_path,
        f'--user-data-dir={profile_dir}',
        f'--remote-debugging-port={port}',
        
        # Anti-detección
        '--disable-blink-features=AutomationControlled',
        '--exclude-switches=enable-automation',
        '--disable-features=IsolateOrigins,site-per-process',
        
        # Performance & stealth
        '--no-first-run',
        '--no-default-browser-check',
        '--disable-popup-blocking',
        '--disable-infobars',
        
        # Start
        '--start-maximized',
        target_url
    ]
    
    process = subprocess.Popen(chrome_args)
    
    print("Esperando a que Chrome inicie...")
    time.sleep(8)
    
    print(f"✅ Chrome STEALTH lanzado en puerto {port}\n")
    
    return port, process


def connect_playwright(port):
    """Conectar Playwright con reintentos"""
    
    print(f"[*] Conectando Playwright a puerto {port}...")
    
    playwright = sync_playwright().start()
    
    browser = None
    for attempt in range(5):
        try:
            browser = playwright.chromium.connect_over_cdp(f'http://localhost:{port}')
            print("✅ Playwright conectado!\n")
            break
        except Exception as e:
            if attempt < 4:
                print(f"  Reintento {attempt + 1}/5...")
                time.sleep(3)
            else:
                print(f"\n❌ Error: {str(e)[:100]}")
                return None, None
    
    if not browser:
        return None, None
    
    context = browser.contexts[0] if browser.contexts else browser.new_context()
    page = context.pages[0] if context.pages else context.new_page()
    
    return playwright, page


def test_privy(page):
    """Testing de Privy con 0% detección"""
    
    print("="*70)
    print("PRIVY RECONNAISSANCE - STEALTH MODE")
    print("="*70)
    
    print(f"\nURL actual: {page.url}")
    print(f"Título: {page.title()}")
    
    time.sleep(2)
    
    # Verificar que NO somos detectados
    print("\n[*] Verificando detección...")
    
    is_automated = page.evaluate('''() => {
        return navigator.webdriver || window.navigator.webdriver;
    }''')
    
    if is_automated:
        print("  ⚠️ ADVERTENCIA: navigator.webdriver = true (detectable)")
    else:
        print("  ✅ navigator.webdriver = undefined (stealth OK)")
    
    # Screenshot
    page.screenshot(path='privy_stealth.png')
    print("\n📸 Screenshot: privy_stealth.png")
    
    # Buscar dominios
    print("\n[*] Probando dominios principales...")
    
    domains = [
        'privy.io',
        'app.privy.io',
        'api.privy.io',
        'auth.privy.io',
        'docs.privy.io'
    ]
    
    active = []
    
    for domain in domains:
        url = f"https://{domain}"
        print(f"\n  → {domain}")
        
        try:
            response = page.goto(url, wait_until='domcontentloaded', timeout=15000)
            
            status = response.status if response else 0
            print(f"     Status: {status}")
            
            if status == 200:
                active.append(domain)
                
                # Check for Cloudflare block
                content = page.content()
                if 'cloudflare' in content.lower() and 'checking' in content.lower():
                    print(f"     ⚠️ Cloudflare challenge detectado")
                else:
                    print(f"     ✅ Acceso OK")
                
                page.screenshot(path=f'privy_{domain.replace(".", "_")}.png')
            
            time.sleep(2)
        
        except Exception as e:
            print(f"     ✗ Error: {str(e)[:40]}")
    
    # JavaScript analysis
    if active:
        print(f"\n[*] Analizando JavaScript en {active[0]}...")
        
        page.goto(f"https://{active[0]}", timeout=15000)
        time.sleep(2)
        
        endpoints = page.evaluate('''() => {
            const endpoints = new Set();
            
            // Buscar en window
            for (let key in window) {
                if (typeof window[key] === 'string') {
                    if (window[key].includes('/api/') || window[key].includes('/auth/')) {
                        endpoints.add(window[key]);
                    }
                }
            }
            
            // Buscar en scripts
            document.querySelectorAll('script').forEach(script => {
                const text = script.textContent;
                const matches = text.match(/["\\']/api\\/[\\w\\/\\-]+["\\']/g) || [];
                matches.forEach(m => endpoints.add(m.replace(/["\\']/g, '')));
            });
            
            return Array.from(endpoints);
        }''')
        
        if endpoints:
            print(f"\n  🎯 {len(endpoints)} API endpoints encontrados:")
            for ep in endpoints[:10]:
                print(f"     → {ep}")
    
    # Resumen
    print(f"\n{'='*70}")
    print(f"✅ RECONNAISSANCE COMPLETADO")
    print(f"{'='*70}")
    
    print(f"\n📊 Resultados:")
    print(f"  - Dominios activos: {len(active)}")
    print(f"  - Detección: {'❌ DETECTADO' if is_automated else '✅ STEALTH OK'}")
    print(f"  - Screenshots: {len(active) + 1}")
    
    return {
        'active_domains': active,
        'detected': is_automated
    }


def main():
    """Pipeline completo: cookies + stealth + testing"""
    
    print("\n" + "="*70)
    print("🔥 PROFESSIONAL BUG BOUNTY SETUP")
    print("="*70)
    print("Método: Chrome Stealth + Cookies del Usuario")
    print("Target: Privy (0 reportes, $100+ bounty)")
    print("="*70)
    
    try:
        # Paso 1: Copiar cookies
        stealth_profile = copy_chrome_cookies()
        
        # Paso 2: Lanzar Chrome stealth
        port, process = launch_stealth_chrome(stealth_profile)
        
        # Paso 3: Conectar Playwright
        playwright, page = connect_playwright(port)
        
        if not page:
            print("\n❌ No se pudo conectar Playwright")
            return
        
        # Paso 4: Testing
        results = test_privy(page)
        
        # Mantener abierto
        print(f"\n⏳ Chrome permanece abierto para testing manual...")
        print(f"   Presiona CTRL+C para cerrar\n")
        
        while True:
            time.sleep(1)
    
    except KeyboardInterrupt:
        print("\n\n⚠️ Cerrando...")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        try:
            playwright.stop()
        except:
            pass
        
        try:
            process.kill()
        except:
            pass


if __name__ == "__main__":
    main()
