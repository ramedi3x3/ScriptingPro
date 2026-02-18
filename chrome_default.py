"""
Chrome REAL con Perfil DEFAULT (NO temporal)
Esto evita bloqueos de conexión
"""

import subprocess
import time
import os
from playwright.sync_api import sync_playwright

class ChromeDefaultProfile:
    """Usar perfil DEFAULT de Chrome (sin perfil temporal)"""
    
    def __init__(self, target_url):
        self.target_url = target_url
        self.chrome_process = None
        self.playwright = None
        self.browser = None
        self.page = None
    
    def find_chrome(self):
        """Encontrar Chrome"""
        paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        ]
        
        for path in paths:
            if os.path.exists(path):
                return path
        
        return None
    
    def launch_chrome_default_profile(self):
        """Lanzar Chrome con perfil DEFAULT (no temporal)"""
        chrome_path = self.find_chrome()
        
        if not chrome_path:
            print("❌ Chrome no encontrado")
            return False
        
        print("✅ Chrome encontrado")
        
        # Cerrar Chrome existente
        print("\n[*] Cerrando Chrome existente...")
        try:
            subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], 
                         capture_output=True, timeout=5)
            time.sleep(2)
        except:
            pass
        
        print("[*] Lanzando Chrome con perfil DEFAULT...")
        
        # SIN --user-data-dir = usa perfil default
        # Esto mantiene tu conexión normal
        cmd = [
            chrome_path,
            '--remote-debugging-port=9222',
            '--no-first-run',
            '--no-default-browser-check',
        ]
        
        self.chrome_process = subprocess.Popen(cmd)
        time.sleep(4)  # Esperar más para que inicie bien
        
        print("✅ Chrome lanzado con perfil DEFAULT")
        print("   (Usa tu internet normal, sin bloqueos)")
        
        return True
    
    def connect_playwright(self):
        """Conectar Playwright"""
        print("\n[*] Conectando Playwright...")
        
        try:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.connect_over_cdp('http://localhost:9222')
            
            # Usar contexto existente o crear nuevo
            if len(self.browser.contexts) > 0:
                context = self.browser.contexts[0]
            else:
                context = self.browser.new_context()
            
            # Usar página existente o crear nueva
            if len(context.pages) > 0:
                self.page = context.pages[0]
            else:
                self.page = context.new_page()
            
            print("✅ Playwright conectado")
            return True
        
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
    
    def navigate_safe(self):
        """Navegar de forma segura"""
        print(f"\n[*] Navegando a {self.target_url}...")
        
        try:
            # Navegar sin esperar networkidle (más tolerante)
            self.page.goto(self.target_url, wait_until='domcontentloaded', timeout=45000)
            
            # Dar tiempo a que cargue
            time.sleep(3)
            
            print(f"✅ Página cargada: {self.page.url}")
            return True
        
        except Exception as e:
            print(f"⚠️  Error navegando: {str(e)[:100]}")
            print("   Pero Chrome está abierto, puedes navegar manualmente")
            return False
    
    def wait_for_user(self):
        """Esperar indicaciones del usuario"""
        print("\n" + "="*70)
        print("🎯 CHROME LISTO PARA EXPLORAR")
        print("="*70)
        print(f"\n📍 Target: {self.target_url}")
        print("\n📌 AHORA TÚ:")
        print("   1. Ve a la ventana de Chrome que se abrió")
        print("   2. Verifica que la página carga normal")
        print("   3. Puedes navegar donde quieras")
        print("   4. Explora el sitio manualmente")
        print("\n💬 Cuando termines de explorar:")
        print("   - Escribe 'listo' si quieres continuar testing")
        print("   - Escribe 'siguiente' si este target no vale la pena")
        print("\n⏳ Chrome permanecerá abierto...")
        print("="*70)
        
        while True:
            decision = input("\n👤 Tú: ").strip().lower()
            
            if 'listo' in decision or 'continuar' in decision:
                print("\n✅ Continuando con testing automatizado...")
                return 'continue'
            elif 'siguiente' in decision or 'skip' in decision:
                print("\n➡️  Próximo target...")
                return 'next'
            else:
                print("⏳ Esperando... (escribe 'listo' o 'siguiente')")
    
    def run(self):
        """Ejecutar flujo completo"""
        print("\n🎭 CHROME con PERFIL DEFAULT")
        print("="*70)
        print("Ventaja: Internet funciona normal (sin bloqueos)")
        print("="*70)
        
        # Lanzar Chrome
        if not self.launch_chrome_default_profile():
            return False
        
        # Conectar Playwright
        if not self.connect_playwright():
            return False
        
        # Navegar
        self.navigate_safe()
        
        # Esperar usuario
        decision = self.wait_for_user()
        
        return decision
    
    def close(self):
        """Cerrar"""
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


def main():
    target = "https://www.syfe.com"
    
    chrome = ChromeDefaultProfile(target)
    
    try:
        result = chrome.run()
        
        if result == 'continue':
            print("\n🚀 Listo para testing avanzado")
            print("   Próximo: Burp Emulator o manual testing")
        elif result == 'next':
            print("\n✅ Exploramos Syfe")
            print("   Target siguiente: Neon Brazil o Whoop")
        
        print("\n⏳ Chrome permanecerá abierto...")
        print("   Presiona CTRL+C para cerrar")
        
        # Mantener abierto
        while True:
            time.sleep(1)
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Cerrando...")
    finally:
        chrome.close()
        print("✅ Sesión terminada")


if __name__ == "__main__":
    main()
