"""
🔄 Auto-Recovery System con VPN Rotation
Detecta navegador colgado → Reinicia → Cambia IP
"""

import subprocess
import time
import os
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

class AutoRecoverySystem:
    """Sistema de auto-recuperación con rotación de VPN"""
    
    def __init__(self, target_url, max_retries=3):
        self.target_url = target_url
        self.max_retries = max_retries
        self.current_retry = 0
        self.chrome_process = None
        self.playwright = None
        self.browser = None
        self.page = None
    
    def check_vpn_status(self):
        """Verificar si AVG VPN está corriendo"""
        try:
            # Buscar proceso de AVG VPN
            result = subprocess.run(
                ['tasklist', '/FI', 'IMAGENAME eq AVGSecureVPN.exe'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if 'AVGSecureVPN.exe' in result.stdout:
                print("  ✓ AVG Secure VPN detectado (corriendo)")
                return True
            else:
                print("  ⚠️  AVG Secure VPN no está corriendo")
                return False
        except Exception as e:
            print(f"  ✗ Error verificando VPN: {e}")
            return False
    
    def close_all_chrome(self):
        """Cerrar todos los Chrome abiertos"""
        print("\n[*] Cerrando Chrome...")
        try:
            subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], 
                         capture_output=True, timeout=5)
            time.sleep(2)
            print("  ✓ Chrome cerrado")
        except:
            print("  ℹ️  Chrome ya estaba cerrado")
    
    def prompt_vpn_change(self):
        """Pedir al usuario que cambie el servidor VPN"""
        print("\n" + "="*70)
        print("🔄 CAMBIO DE IP REQUERIDO")
        print("="*70)
        print("\n📌 INSTRUCCIONES:")
        print("   1. Abre AVG Secure VPN")
        print("   2. Cambia a un servidor diferente de USA")
        print("   3. Espera a que conecte")
        print("   4. Verifica tu nueva IP en: https://ipinfo.io")
        print("\n⏳ Cuando hayas cambiado la IP, presiona ENTER: ", end='')
        input()
        print("  ✓ IP cambiada confirmada")
    
    def launch_chrome(self):
        """Lanzar Chrome con remote debugging"""
        chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        
        if not os.path.exists(chrome_path):
            chrome_path = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
        
        if not os.path.exists(chrome_path):
            print("❌ Chrome no encontrado")
            return False
        
        print(f"\n[*] Lanzando Chrome...")
        
        user_data_dir = os.path.join(os.path.expanduser("~"), "chrome_debug_vpn")
        
        cmd = [
            chrome_path,
            '--remote-debugging-port=9222',
            f'--user-data-dir={user_data_dir}',
            '--no-first-run',
        ]
        
        self.chrome_process = subprocess.Popen(cmd)
        time.sleep(3)
        
        print("  ✓ Chrome lanzado")
        return True
    
    def connect_playwright(self):
        """Conectar Playwright al Chrome"""
        print("[*] Conectando Playwright...")
        
        try:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.connect_over_cdp('http://localhost:9222')
            
            if len(self.browser.contexts) > 0:
                context = self.browser.contexts[0]
            else:
                context = self.browser.new_context()
            
            if len(context.pages) > 0:
                self.page = context.pages[0]
            else:
                self.page = context.new_page()
            
            print("  ✓ Playwright conectado")
            return True
        
        except Exception as e:
            print(f"  ✗ Error conectando: {e}")
            return False
    
    def test_connection(self):
        """Probar si la conexión funciona"""
        print(f"\n[*] Testing conexión con {self.target_url}...")
        
        try:
            # Intentar cargar la página con timeout de 30s
            self.page.goto(self.target_url, wait_until='load', timeout=30000)
            
            # Verificar que cargó
            title = self.page.title()
            
            if title:
                print(f"  ✓ Conexión OK - Título: {title[:50]}")
                return True
            else:
                print("  ⚠️  Página cargó pero sin título")
                return False
        
        except PlaywrightTimeout:
            print("  ✗ TIMEOUT - Navegador colgado")
            return False
        
        except Exception as e:
            print(f"  ✗ Error: {str(e)[:100]}")
            return False
    
    def cleanup(self):
        """Limpiar recursos"""
        try:
            if self.browser:
                self.browser.close()
        except:
            pass
        
        try:
            if self.playwright:
                self.playwright.stop()
        except:
            pass
        
        try:
            if self.chrome_process:
                self.chrome_process.terminate()
        except:
            pass
    
    def run_with_auto_recovery(self):
        """Ejecutar con auto-recuperación"""
        print("\n🔄 AUTO-RECOVERY SYSTEM")
        print("="*70)
        print(f"Target: {self.target_url}")
        print(f"Max retries: {self.max_retries}")
        print("="*70)
        
        while self.current_retry < self.max_retries:
            print(f"\n🔄 Intento {self.current_retry + 1}/{self.max_retries}")
            print("-"*70)
            
            # 1. Verificar VPN
            self.check_vpn_status()
            
            # 2. Cerrar Chrome anterior
            self.close_all_chrome()
            
            # 3. Lanzar Chrome
            if not self.launch_chrome():
                self.current_retry += 1
                continue
            
            # 4. Conectar Playwright
            if not self.connect_playwright():
                self.current_retry += 1
                self.cleanup()
                continue
            
            # 5. Probar conexión
            if self.test_connection():
                print("\n✅ Sistema listo y funcionando!")
                print(f"   URL actual: {self.page.url}")
                return self.page
            
            # Si falló, pedir cambio de VPN
            print("\n⚠️  Navegador colgado - Se requiere cambio de IP")
            
            self.cleanup()
            
            if self.current_retry < self.max_retries - 1:
                self.prompt_vpn_change()
            
            self.current_retry += 1
        
        print("\n❌ Máximo de reintentos alcanzado")
        print("   Verifica:")
        print("   - VPN está conectado")
        print("   - Internet funciona")
        print("   - Target no está bloqueando tu IP")
        
        return None
    
    def wait_for_manual_login(self):
        """Esperar login manual del usuario"""
        print("\n" + "="*70)
        print("🔐 LOGIN MANUAL")
        print("="*70)
        print(f"\n📍 URL: {self.page.url}")
        print("\n📌 INSTRUCCIONES:")
        print("   1. Haz login en el navegador Chrome")
        print("   2. Completa 2FA si es necesario")
        print("   3. Cuando estés dentro, escribe: 'listo'")
        print("\n⏳ Esperando...")
        
        while True:
            user_input = input("\n👤 Tú: ").strip().lower()
            
            if 'listo' in user_input or 'dentro' in user_input:
                print("\n✅ Login confirmado!")
                break
            else:
                print("⏳ Esperando... (escribe 'listo' cuando termines)")
        
        # Extraer cookies
        print("\n[*] Extrayendo cookies...")
        cookies = self.page.context.cookies()
        print(f"  🍪 {len(cookies)} cookies extraídas")
        
        return cookies


def main():
    """Main con auto-recovery"""
    target = "https://www.doordash.com"
    
    recovery = AutoRecoverySystem(target, max_retries=3)
    
    try:
        # Intentar conectar con auto-recovery
        page = recovery.run_with_auto_recovery()
        
        if not page:
            print("\n❌ No se pudo establecer conexión estable")
            return
        
        # Esperar login manual
        cookies = recovery.wait_for_manual_login()
        
        # Ahora puedes hacer testing
        print("\n" + "="*70)
        print("🎯 SISTEMA LISTO PARA TESTING")
        print("="*70)
        print("\nEl navegador está:")
        print("  ✓ Conectado con IP limpia")
        print("  ✓ Autenticado en DoorDash")
        print("  ✓ Listo para exploit testing")
        print("\n⏳ El navegador permanecerá abierto...")
        print("   Presiona CTRL+C para cerrar")
        
        # Mantener abierto
        while True:
            time.sleep(1)
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Cerrando...")
    finally:
        recovery.cleanup()
        print("✅ Cerrado")


if __name__ == "__main__":
    main()
