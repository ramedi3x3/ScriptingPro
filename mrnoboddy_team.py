"""
🎭 MrNoboddy Team - Stealth Browser with Manual Login Checkpoints
Bug Bounty Testing System with Maximum Anti-Detection
"""

from playwright.sync_api import sync_playwright, Page, BrowserContext
import time
import random
import json
from typing import Dict, List, Optional

class StealthBrowser:
    """Navegador con todas las medidas anti-detección"""
    
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
    
    def start(self):
        """Iniciar navegador stealth"""
        print("\n🎭 Iniciando StealthBrowser...")
        
        self.playwright = sync_playwright().start()
        
        # Launch con flags anti-detección
        self.browser = self.playwright.chromium.launch(
            headless=False,  # VISIBLE para login manual
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-infobars',
                '--window-position=0,0',
                '--ignore-certificate-errors',
                '--disable-extensions',
                '--disable-gpu',
                '--disable-background-networking',
                '--disable-features=TranslateUI',
                '--hide-scrollbars',
                '--mute-audio',
            ]
        )
        
        # Contexto con configuración realista
        self.context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            locale='en-US',
            timezone_id='America/New_York',
            permissions=['geolocation', 'notifications'],
            geolocation={'latitude': 40.7128, 'longitude': -74.0060},
            color_scheme='light',
        )
        
        # Inyectar scripts anti-detección
        self.context.add_init_script("""
            // Eliminar indicadores de automation
            Object.defineProperty(navigator, 'webdriver', {
                get: () => false,
            });
            
            // Simular plugins
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5],
            });
            
            // Chrome runtime
            window.chrome = { runtime: {} };
            
            // Languages
            Object.defineProperty(navigator, 'languages', {
                get: () => ['en-US', 'en'],
            });
            
            // Hardwarec Concurrency
            Object.defineProperty(navigator, 'hardwareConcurrency', {
                get: () => 8,
            });
            
            // Device Memory
            Object.defineProperty(navigator, 'deviceMemory', {
                get: () => 8,
            });
        """)
        
        self.page = self.context.new_page()
        print("✅ Navegador stealth iniciado")
        
        return self.page
    
    def human_delay(self, min_sec=1, max_sec=3):
        """Delay como humano"""
        time.sleep(random.uniform(min_sec, max_sec))
    
    def human_scroll(self, page: Page):
        """Scroll como humano"""
        for _ in range(random.randint(2, 4)):
            scroll_amount = random.randint(100, 400)
            page.evaluate(f'window.scrollBy(0, {scroll_amount})')
            time.sleep(random.uniform(0.5, 1.2))
    
    def close(self):
        """Cerrar navegador"""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()


class BugBountyTester:
    """Sistema completo de testing con checkpoints de login manual"""
    
    def __init__(self, target_url: str):
        self.target_url = target_url
        self.browser = StealthBrowser()
        self.page = None
        self.cookies = []
        self.findings = []
    
    def start_reconnaissance(self):
        """Fase 1: Reconocimiento inicial"""
        print("\n" + "="*70)
        print("🔍 FASE 1: RECONOCIMIENTO")
        print("="*70)
        
        self.page = self.browser.start()
        
        # Navegar al target (usar 'load' en vez de 'networkidle' para sitios lentos)
        print(f"\n[*] Navegando a {self.target_url}...")
        try:
            self.page.goto(self.target_url, wait_until='load', timeout=60000)
        except Exception as e:
            print(f"  ⚠️  Timeout o error, pero continuando: {str(e)[:100]}")
            # Intentar cargar la URL actual si falló
            try:
                self.page.reload(wait_until='load', timeout=30000)
            except:
                pass
        
        self.browser.human_delay(2, 4)
        
        # Screenshot inicial
        timestamp = int(time.time())
        screenshot_path = f"reconnaissance_{timestamp}.png"
        self.page.screenshot(path=screenshot_path)
        print(f"📸 Screenshot: {screenshot_path}")
        
        # Explorar sitio público
        print("\n[*] Explorando sitio público...")
        self.browser.human_scroll(self.page)
        
        # Buscar endpoints interesantes
        print("\n[*] Buscando endpoints...")
        self._discover_endpoints()
        
        return self.page
    
    def _discover_endpoints(self):
        """Descubrir endpoints públicos"""
        endpoints_to_check = [
            '/robots.txt',
            '/sitemap.xml',
            '/.well-known/api',
            '/api/',
            '/graphql',
        ]
        
        for endpoint in endpoints_to_check:
            try:
                url = self.target_url.rstrip('/') + endpoint
                response = self.page.goto(url, wait_until='load', timeout=5000)
                
                if response and response.status == 200:
                    print(f"  ✓ Found: {endpoint} (Status: {response.status})")
                    self.findings.append({
                        'type': 'Endpoint Discovery',
                        'url': url,
                        'status': response.status
                    })
            except:
                pass
    
    def detect_login_required(self) -> bool:
        """Detectar si requiere login"""
        print("\n[*] Detectando requisitos de autenticación...")
        
        # Buscar indicadores de login
        login_indicators = [
            'login',
            'sign in',
            'log in',
            'signin',
            'authenticate',
            'register',
            'sign up'
        ]
        
        page_content = self.page.content().lower()
        
        for indicator in login_indicators:
            if indicator in page_content:
                print(f"  ⚠️  Detectado indicador de login: '{indicator}'")
                return True
        
        print("  ℹ️  No se detectó requisito de login")
        return False
    
    def checkpoint_manual_login(self) -> Dict:
        """CHECKPOINT: Pausa para login manual del usuario"""
        print("\n" + "="*70)
        print("⏸️  CHECKPOINT: LOGIN MANUAL REQUERIDO")
        print("="*70)
        print(f"\n📍 URL Actual: {self.page.url}")
        print("\n🔐 INSTRUCCIONES PARA EL USUARIO:")
        print("   1. El navegador está ABIERTO y VISIBLE")
        print("   2. La página de login está cargada")
        print("   3. INICIA SESIÓN MANUALMENTE en el navegador")
        print("   4. Completa 2FA/verificación si es necesaria")
        print("   5. Espera a que cargue tu dashboard/home")
        print("\n" + "-"*70)
        
        # Screenshot del login
        screenshot_path = f"login_checkpoint_{int(time.time())}.png"
        self.page.screenshot(path=screenshot_path)
        print(f"📸 Screenshot guardado: {screenshot_path}")
        
        print("\n⏳ BOT EN PAUSA...")
        print("   Presiona ENTER cuando hayas completado el login: ", end='')
        input()  # Espera hasta que usuario presione Enter
        
        print("\n✅ Login confirmado por usuario")
        print("🔄 Extrayendo cookies de sesión...")
        
        # Extraer cookies automáticamente
        self.cookies = self.page.context.cookies()
        print(f"🍪 Cookies extraídas: {len(self.cookies)}")
        
        # Guardar cookies
        cookies_file = f"session_cookies_{int(time.time())}.json"
        with open(cookies_file, 'w') as f:
            json.dump(self.cookies, f, indent=2)
        print(f"💾 Cookies guardadas en: {cookies_file}")
        
        return {
            'success': True,
            'cookies': self.cookies,
            'url': self.page.url
        }
    
    def test_authenticated_endpoints(self):
        """Fase 2: Testing post-autenticación"""
        print("\n" + "="*70)
        print("🎯 FASE 2: TESTING AUTENTICADO")
        print("="*70)
        
        # Esperar a que cargue bien
        self.browser.human_delay(2, 3)
        
        # Test 1: IDOR en perfil de usuario
        print("\n[*] Test 1: IDOR en perfiles...")
        self._test_idor_profiles()
        
        # Test 2: Information Disclosure
        print("\n[*] Test 2: Information Disclosure...")
        self._test_information_disclosure()
        
        # Test 3: Business Logic
        print("\n[*] Test 3: Business Logic...")
        self._test_business_logic()
        
        return self.findings
    
    def _test_idor_profiles(self):
        """Buscar IDORs en perfiles"""
        current_url = self.page.url
        
        # Intentar acceder a otros IDs de usuario
        for user_id in range(1, 20):
            try:
                test_url = f"{current_url.split('?')[0]}?user_id={user_id}"
                self.page.goto(test_url, timeout=5000)
                time.sleep(0.5)
                
                content = self.page.content()
                
                if "forbidden" not in content.lower() and "unauthorized" not in content.lower():
                    print(f"  ⚠️  POTENTIAL IDOR: user_id={user_id}")
                    self.findings.append({
                        'type': 'IDOR',
                        'severity': 'HIGH',
                        'url': test_url,
                        'user_id': user_id
                    })
            except:
                pass
    
    def _test_information_disclosure(self):
        """Buscar Information Disclosure"""
        # Ver si hay datos sensibles en el HTML
        content = self.page.content()
        
        sensitive_patterns = [
            ('api_key', 'API Key Exposure'),
            ('secret', 'Secret Exposure'),
            ('password', 'Password in Source'),
            ('token', 'Token Exposure'),
        ]
        
        for pattern, name in sensitive_patterns:
            if pattern in content.lower():
                print(f"  ⚠️  {name} detected")
                self.findings.append({
                    'type': 'Information Disclosure',
                    'pattern': pattern,
                    'severity': 'MEDIUM'
                })
   
    def _test_business_logic(self):
        """Probar lógica de negocio"""
        # Este es específico de cada aplicación
        print("  ℹ️  Business logic testing requiere análisis manual")
    
    def generate_report(self):
        """Generar reporte de hallazgos"""
        print("\n" + "="*70)
        print("📊 REPORTE DE HALLAZGOS")
        print("="*70)
        
        if not self.findings:
            print("\n✓ No se encontraron vulnerabilidades en testing automatizado")
            print("  Recomendación: Testing manual de lógica de negocio")
        else:
            print(f"\n🎯 TOTAL DE HALLAZGOS: {len(self.findings)}")
            
            for i, finding in enumerate(self.findings, 1):
                print(f"\n[{i}] {finding.get('type', 'Unknown')}")
                print(f"    Severity: {finding.get('severity', 'N/A')}")
                if 'url' in finding:
                    print(f"    URL: {finding['url']}")
                if 'note' in finding:
                    print(f"    Note: {finding['note']}")
            
            # Guardar reporte
            report_file = f"bug_report_{int(time.time())}.json"
            with open(report_file, 'w') as f:
                json.dump(self.findings, f, indent=2)
            
            print(f"\n💾 Reporte guardado: {report_file}")
        
        print("\n" + "="*70)
    
    def run_full_test(self):
        """Ejecutar workflow completo"""
        try:
            # Fase 1: Recon
            self.start_reconnaissance()
            
            # Detectar si requiere login
            needs_login = self.detect_login_required()
            
            if needs_login:
                # CHECKPOINT - Login manual
                login_result = self.checkpoint_manual_login()
                
                if login_result['success']:
                    # Fase 2: Testing autenticado
                    self.test_authenticated_endpoints()
            else:
                print("\n[*] Continuando con testing público...")
                # Testing sin autenticación
            
            # Generar reporte
            self.generate_report()
            
        except KeyboardInterrupt:
            print("\n\n⚠️  Testing interrumpido por usuario")
        finally:
            print("\n🔄 Cerrando navegador...")
            self.browser.close()
            print("✅ Testing completado")


# ==================== MAIN ====================

def main():
    print("="*70)
    print("🎭 MRNOBODDY TEAM - Bug Bounty Testing System")
    print ("="*70)
    print("\nEsperando que usuario cierre navegador y cambie IP...")
    print("Presiona ENTER cuando estés listo: ", end='')
    input()
    
    # Target
    target_url = input("\n🎯 Ingresa URL del target: ").strip()
    
    if not target_url:
        print("❌ URL requerida")
        return
    
    # Iniciar testing
    tester = BugBountyTester(target_url)
    tester.run_full_test()


if __name__ == "__main__":
    main()
