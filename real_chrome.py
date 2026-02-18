"""
🎭 MrNoboddy v3.0 - Conectar a Chrome REAL del usuario
SOLUCIÓN DEFINITIVA: Usar el Chrome instalado con remote debugging
"""

from playwright.sync_api import sync_playwright
import subprocess
import time
import os

class RealChromeConnector:
    """Conectar al Chrome REAL del usuario - Zero Detection"""
    
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.chrome_process = None
    
    def find_chrome_path(self):
        """Encontrar Chrome instalado"""
        possible_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe"),
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        return None
    
    def launch_chrome_with_debugging(self):
        """Lanzar Chrome REAL con remote debugging"""
        chrome_path = self.find_chrome_path()
        
        if not chrome_path:
            print("❌ No se encontró Google Chrome instalado")
            print("   Instala Chrome desde: https://www.google.com/chrome/")
            return None
        
        print(f"✅ Chrome encontrado: {chrome_path}")
        print("\n[*] Cerrando todos los Chrome abiertos...")
        
        # Cerrar Chrome existentes
        try:
            subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], 
                         capture_output=True, timeout=5)
            time.sleep(2)
        except:
            pass
        
        # Lanzar Chrome con debugging
        print("[*] Lanzando Chrome con remote debugging...")
        
        debug_port = 9222
        user_data_dir = os.path.join(os.path.expanduser("~"), "chrome_debug_profile")
        
        cmd = [
            chrome_path,
            f'--remote-debugging-port={debug_port}',
            f'--user-data-dir={user_data_dir}',
            '--no-first-run',
            '--no-default-browser-check',
        ]
        
        self.chrome_process = subprocess.Popen(cmd)
        print(f"✅ Chrome lanzado en puerto {debug_port}")
        
        time.sleep(3)  # Esperar a que Chrome inicie
        
        return f'http://localhost:{debug_port}'
    
    def connect_to_chrome(self, target_url):
        """Conectar Playwright al Chrome real"""
        print("\n🎭 MRNOBODDY V3.0 - CHROME REAL")
        print("="*70)
        print("Ventaja: 0% detección (es TU Chrome real)")
        print("="*70)
        
        # Lanzar Chrome
        endpoint = self.launch_chrome_with_debugging()
        
        if not endpoint:
            return None
        
        # Conectar Playwright
        print("\n[*] Conectando Playwright al Chrome...")
        self.playwright = sync_playwright().start()
        
        try:
            self.browser = self.playwright.chromium.connect_over_cdp(endpoint)
            
            # Usar contexto existente o crear nuevo
            if len(self.browser.contexts) > 0:
                self.context = self.browser.contexts[0]
            else:
                self.context = self.browser.new_context()
            
            # Crear página
            if len(self.context.pages) > 0:
                self.page = self.context.pages[0]
            else:
                self.page = self.context.new_page()
            
            print("✅ Conectado al Chrome REAL")
            
            # Navegar a target
            print(f"\n[*] Navegando a {target_url}...")
            self.page.goto(target_url, wait_until='load', timeout=60000)
            
            print(f"\n✅ Página cargada: {self.page.url}")
            
            return self.page
            
        except Exception as e:
            print(f"❌ Error conectando: {e}")
            return None
    
    def wait_for_user_login(self):
        """Esperar login manual"""
        print("\n" + "="*70)
        print("⏸️  CHECKPOINT: LOGIN MANUAL")
        print("="*70)
        print(f"\n🔐 URL Actual: {self.page.url}")
        print("\n📌 INSTRUCCIONES:")
        print("   1. El navegador Chrome está ABIERTO")
        print("   2. Haz LOGIN MANUALMENTE")
        print("   3. Completa 2FA si es necesario")
        print("   4. Escribe: 'ya estoy dentro' cuando termines")
        print("\n⏳ Esperando...")
        print("="*70)
        
        while True:
            user_input = input("\n👤 Tú: ").strip().lower()
            
            if 'dentro' in user_input or 'listo' in user_input:
                print("\n✅ Login confirmado!")
                break
            else:
                print("⏳ Esperando... (escribe 'ya estoy dentro')")
        
        # Extraer cookies
        print("\n[*] Extrayendo cookies...")
        cookies = self.page.context.cookies()
        print(f"🍪 {len(cookies)} cookies extraídas")
        
        return cookies
    
    def test_authenticated(self):
        """Testing post-auth"""
        print("\n" + "="*70)
        print("🎯 TESTING POST-AUTENTICACIÓN")
        print("="*70)
        
        print("\n[*] El navegador está listo para testing")
        print("   Puedes:")
        print("   - Navegar manualmente y yo observo")
        print("   - Dejarme hacer testing automatizado")
        print("\n⏳ Navegador permanecerá abierto...")
        print("   Presiona CTRL+C para cerrar")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n⚠️  Cerrando...")
    
    def close(self):
        """Cerrar conexión"""
        if self.browser:
            try:
                self.browser.close()
            except:
                pass
        
        if self.playwright:
            try:
                self.playwright.stop()
            except:
                pass
        
        if self.chrome_process:
            try:
                self.chrome_process.terminate()
            except:
                pass


def main():
    target_url = "https://www.syfe.com"
    
    connector = RealChromeConnector()
    
    try:
        # Conectar a Chrome real
        page = connector.connect_to_chrome(target_url)
        
        if not page:
            print("\n❌ No se pudo conectar")
            return
        
        # Checkpoint login
        cookies = connector.wait_for_user_login()
        
        # Testing
        connector.test_authenticated()
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrumpido")
    except Exception as e:
        print(f"\n❌ Error: {e}")
    finally:
        connector.close()
        print("✅ Cerrado")


if __name__ == "__main__":
    main()
