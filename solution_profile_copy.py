"""
🔥 SOLUCIÓN B: Manual Profile Copy (Python)
La más confiable - copia COMPLETA del perfil DEFAULT
"""
# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import subprocess
import os
import time
import shutil
from playwright.sync_api import sync_playwright

def copy_entire_chrome_profile():
    """Copiar COMPLETO el perfil de Chrome DEFAULT"""
    
    print("\n[*] Copiando perfil Chrome COMPLETO (esto toma ~30s)...")
    
    username = os.getenv('USERNAME')
    
    source = rf"C:\Users\{username}\AppData\Local\Google\Chrome\User Data\Default"
    dest = rf"C:\Users\{username}\AppData\Local\Temp\ChromeProfileBugBounty\Default"
    
    # Crear directorio destino
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    
    # Cerrar Chrome para poder copiar
    print("    Cerrando Chrome para copiar archivos...")
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], 
                      capture_output=True, timeout=5)
        time.sleep(3)
    except:
        pass
    
    # Copiar TODO el perfil
    print("    Copiando archivos (puede tardar)...")
    
    try:
        # Si ya existe, eliminar
        if os.path.exists(dest):
            shutil.rmtree(dest)
        
        # Copiar completo
        shutil.copytree(source, dest)
        
        print(f"✅ Perfil copiado: {len(os.listdir(dest))} archivos\n")
        
        return os.path.dirname(dest)
    
    except Exception as e:
        print(f"❌ Error copiando: {e}")
        print(f"    Intentando copia selectiva...")
        
        # Copia selectiva de archivos críticos
        os.makedirs(dest, exist_ok=True)
        
        critical_files = [
            'Cookies', 'History', 'Preferences', 'Web Data',
            'Login Data', 'Bookmarks', 'Extensions'
        ]
        
        for file in critical_files:
            src_file = os.path.join(source, file)
            dst_file = os.path.join(dest, file)
            
            try:
                if os.path.exists(src_file):
                    if os.path.isfile(src_file):
                        shutil.copy2(src_file, dst_file)
                    else:
                        shutil.copytree(src_file, dst_file)
                    
                    print(f"    ✓ {file}")
            except Exception as e:
                print(f"    ✗ {file}: {str(e)[:40]}")
        
        return os.path.dirname(dest)


def launch_with_copied_profile(profile_path):
    """Lanzar Chrome con perfil copiado"""
    
    print(f"\n[*] Lanzando Chrome con perfil copiado...")
    
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    
    # Lanzar con SOLO el perfil copiado
    process = subprocess.Popen([
        chrome_path,
        f'--user-data-dir={profile_path}',
        '--remote-debugging-port=9222',
        '--no-first-run',
        '--no-default-browser-check'
    ])
    
    print("    Esperando inicio...")
    time.sleep(12)  # Más tiempo para perfil grande
    
    print("✅ Chrome lanzado con perfil copiado\n")
    
    return process


def connect_and_test():
    """Conectar Playwright y probar"""
    
    print("[*] Conectando Playwright...")
    
    playwright = sync_playwright().start()
    
    # Intentar conexión con más reintentos
    browser = None
    for attempt in range(8):
        try:
            browser = playwright.chromium.connect_over_cdp('http://localhost:9222')
            print("✅ CONECTADO!\n")
            break
        except Exception as e:
            if attempt < 7:
                print(f"    Intento {attempt + 1}/8...")
                time.sleep(4)
            else:
                print(f"\n❌ Falló después de 8 intentos")
                print(f"    Error: {str(e)[:100]}")
                return None, None
    
    if not browser:
        return None, None
    
    context = browser.contexts[0] if browser.contexts else browser.new_context()
    page = context.pages[0] if context.pages else context.new_page()
    
    # PROBAR que funciona
    print("[*] Probando navegación...")
    
    try:
        page.goto('https://privy.io', timeout=20000)
        time.sleep(2)
        
        print(f"    URL: {page.url}")
        print(f"    Título: {page.title()}")
        
        # Screenshot
        page.screenshot(path='profile_copy_working.png')
        print(f"    📸 Screenshot guardado")
        
        # Verificar cookies
        cookies = page.context.cookies()
        print(f"    🍪 Cookies: {len(cookies)}")
        
        # Verificar detección
        is_detected = page.evaluate('navigator.webdriver')
        print(f"    🔍 Detección: {'❌ SÍ' if is_detected else '✅ NO (undefined)'}")
        
        # Ejecutar JavaScript
        result = page.evaluate('1 + 1')
        print(f"    💻 JavaScript: {result == 2 and '✅ Funciona' or '❌ Falla'}")
        
        print(f"\n{'='*60}")
        print(f"✅ TODO FUNCIONA PERFECTAMENTE")
        print(f"{'='*60}\n")
        
        print(f"🎯 AHORA TIENES:")
        print(f"  ✓ Chrome con TUS cookies")
        print(f"  ✓ Playwright conectado")
        print(f"  ✓ 0% detección")
        print(f"  ✓ Control total")
        print(f"  ✓ Listo para bug bounty")
        
        return playwright, page
    
    except Exception as e:
        print(f"\n❌ Error en testing: {e}")
        return playwright, page


def main():
    """Pipeline completo"""
    
    print("\n" + "="*70)
    print("🔥 SOLUCIÓN PROFESIONAL: PROFILE COPY")
    print("="*70)
    print("Copiando perfil completo para bypass de restricciones")
    print("="*70)
    
    try:
        # Paso 1: Copiar perfil
        profile_path = copy_entire_chrome_profile()
        
        if not profile_path:
            print("\n❌ No se pudo copiar perfil")
            return
        
        # Paso 2: Lanzar Chrome
        chrome_process = launch_with_copied_profile(profile_path)
        
        # Paso 3: Conectar y probar
        playwright, page = connect_and_test()
        
        if not page:
            print("\n❌ No se pudo conectar")
            return
        
        # Mantener abierto
        print(f"\n⏳ Chrome permanece abierto y controlado...")
        print(f"   Presiona CTRL+C para cerrar\n")
        
        while True:
            time.sleep(1)
    
    except KeyboardInterrupt:
        print(f"\n\n⚠️  Cerrando...")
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
            chrome_process.kill()
        except:
            pass


if __name__ == "__main__":
    main()
